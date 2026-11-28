"""Train a nonlinear story preference model over frozen prompt and passage embeddings."""

import argparse
import hashlib
import json
import os
import shutil
import sqlite3
import sys
import tempfile
import urllib.request
from pathlib import Path

import numpy as np

from rank_data import ART, DB, WORK, draw
from rank_text import LINK, comparisons
from top1_sample import digest, dump

REV = "1110a243fdf4706b3f48f1d95db1a4f5529b4d41"
BASE = "https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/resolve"
ASSETS = {
    "onnx/model.onnx": "6fd5d72fe4589f189f8ebc006442dbb529bb7ce38f8082112682524616046452",
    "tokenizer.json": "be50c3628f2bf5bb5e3a7f17b1f74611b2561a3a27eeab05e5aa30f411572037",
}
NAMES = ("semantic", "semantic-adjusted")
WEIGHTS = ART / "semantic-weights.npz"
WIDTH = 384


def assets():
    folder = WORK / "minilm"
    folder.mkdir(parents=True, exist_ok=True)
    for name, sha in ASSETS.items():
        path = folder / Path(name).name
        if not path.is_file():
            with tempfile.NamedTemporaryFile(dir=folder, delete=False) as f:
                pending = Path(f.name)
            try:
                with (
                    urllib.request.urlopen(f"{BASE}/{REV}/{name}", timeout=120) as src,
                    pending.open("wb") as dest,
                ):
                    shutil.copyfileobj(src, dest)
                if hashlib.sha256(pending.read_bytes()).hexdigest() != sha:
                    raise ValueError("Incorrect encoder asset")
                pending.replace(path)
            finally:
                pending.unlink(missing_ok=True)
        if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
            raise ValueError(f"Incorrect encoder asset: {path}")
    return folder


class Passages:
    def __init__(self):
        folder = assets()
        optional = WORK / "ort-directml"
        if optional.is_dir() and os.name == "nt":
            sys.path.insert(0, str(optional))
        import onnxruntime as ort
        from tokenizers import Tokenizer

        options = ort.SessionOptions()
        options.enable_mem_pattern = False
        options.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL
        options.intra_op_num_threads = 4
        providers = [
            p
            for p in ("DmlExecutionProvider", "CUDAExecutionProvider", "CPUExecutionProvider")
            if p in ort.get_available_providers()
        ]
        self.session = ort.InferenceSession(str(folder / "model.onnx"), sess_options=options, providers=providers)
        self.tokenizer = Tokenizer.from_file(str(folder / "tokenizer.json"))
        self.tokenizer.no_truncation()
        self.tokenizer.no_padding()
        self.cache = sqlite3.connect(WORK / "embeddings-v1.sqlite", timeout=90)
        self.cache.execute("PRAGMA journal_mode=WAL")
        self.cache.execute("CREATE TABLE IF NOT EXISTS chunks(key TEXT PRIMARY KEY,vec BLOB)")
        self.cache.commit()

    def close(self):
        self.cache.close()

    def encode(self, items):
        """One prompt embedding or three evenly spaced story windows, cached by type and text digest."""
        values = {}
        missing = {}
        for kind, text in items:
            key = kind + digest(text)
            if key in values or key in missing:
                continue
            row = self.cache.execute("SELECT vec FROM chunks WHERE key=?", (key,)).fetchone()
            if row:
                values[key] = np.frombuffer(row[0], dtype="<f4").reshape(-1, WIDTH)
            else:
                missing[key] = (kind, LINK.sub("", text))
        keys = list(missing)
        tokens = (
            self.tokenizer.encode_batch([missing[k][1] for k in keys], add_special_tokens=False) if keys else []
        )
        windows = []
        sizes = []
        for key, encoded in zip(keys, tokens, strict=True):
            ids = encoded.ids
            last = max(0, len(ids) - 94)
            offsets = [0] if missing[key][0] == "p" else [0, last // 2, last]
            sizes.append(len(offsets))
            for start in offsets:
                windows.append([101, *ids[start : start + 94], 102])
        outputs = []
        for start in range(0, len(windows), 32):
            batch = windows[start : start + 32]
            ids = np.zeros((32, 96), dtype=np.int64)
            mask = np.zeros_like(ids)
            for i, w in enumerate(batch):
                ids[i, : len(w)] = w
                mask[i, : len(w)] = 1
            hidden = self.session.run(
                None, {"input_ids": ids, "attention_mask": mask, "token_type_ids": np.zeros_like(ids)}
            )[0][: len(batch)]
            m = mask[: len(batch), :, None].astype(np.float32)
            mean = (hidden * m).sum(axis=1) / m.sum(axis=1)
            outputs.extend(mean / np.maximum(np.linalg.norm(mean, axis=1, keepdims=True), 1e-12))
        offset = 0
        for key, n in zip(keys, sizes, strict=True):
            value = np.array(outputs[offset : offset + n], dtype="<f4")
            values[key] = value
            offset += n
        if missing:
            with self.cache:
                self.cache.executemany(
                    "INSERT OR IGNORE INTO chunks VALUES(?,?)", [(k, values[k].tobytes()) for k in keys]
                )
        return values

    def features(self, items):
        requests = [entry for prompt, story in items for entry in (("p", prompt), ("s", story))]
        em = self.encode(requests)
        rows = []
        for prompt, story in items:
            p = em["p" + digest(prompt)][0]
            a, b, c = em["s" + digest(story)]
            avg = (a + b + c) / 3
            rows.append(
                np.r_[
                    a * 16,
                    b * 16,
                    c * 16,
                    (p * avg) * 256,
                    np.abs(p - avg) * 16,
                    [p @ a, p @ b, p @ c, a @ b, b @ c, a @ c],
                ]
            )
        return np.asarray(rows, dtype=np.float32)


def training():
    encoder = Passages()
    arrays, items, win, lose, gaps, weight, dev = [], [], [], [], [], [], []
    nstories = 0
    try:
        with sqlite3.connect(DB) as con:
            rows = con.execute(
                "SELECT pid,manifest,payload FROM fields WHERE usable=1 AND split='study' ORDER BY draw LIMIT -1 OFFSET 384"
            )
            for i, (pid, m, pay) in enumerate(rows, 1):
                roster = json.loads(m)["candidates"]
                d = json.loads(pay)
                items.extend((d["prompt"], d["stories"][s["id"]]) for s in roster)
                held = int(draw("semantic-early-stop", pid), 16) % 10 == 0
                for a, b, e, w in comparisons(pid, roster):
                    win.append(a + nstories)
                    lose.append(b + nstories)
                    gaps.append(e)
                    weight.append(w)
                    dev.append(held)
                nstories += len(roster)
                if len(items) >= 192:
                    arrays.append(encoder.features(items))
                    items = []
                if i % 1000 == 0:
                    print(f"Encoded {i} training prompts", flush=True)
            if items:
                arrays.append(encoder.features(items))
    finally:
        encoder.close()
    return np.vstack(arrays), *[np.asarray(v) for v in (win, lose, gaps, weight, dev)]


def train():
    import torch
    import torch.nn.functional as F

    x, a, b, e, weight, dev = training()
    torch.set_num_threads(4)
    x = torch.tensor(x)
    a, b = torch.from_numpy(a), torch.from_numpy(b)
    e, weight = torch.tensor(e, dtype=torch.float32), torch.tensor(weight, dtype=torch.float32)
    train_idx = torch.from_numpy(np.flatnonzero(~dev))
    val = torch.from_numpy(np.flatnonzero(dev))
    all_params, records = {}, {}
    for name in NAMES:
        torch.manual_seed(4708)
        net = torch.nn.Sequential(
            torch.nn.Linear(x.shape[1], 64),
            torch.nn.ReLU(),
            torch.nn.Dropout(0.20),
            torch.nn.Linear(64, 1, bias=False),
        )
        gamma = torch.nn.Parameter(
            torch.tensor(1.5 if name.endswith("adjusted") else 0.0), requires_grad=name.endswith("adjusted")
        )
        optimizer = torch.optim.AdamW([*net.parameters(), gamma], lr=0.0007, weight_decay=0.025)
        best = float("inf")
        best_epoch = 0
        for epoch in range(1, 19):
            net.train()
            for batch in train_idx[torch.randperm(len(train_idx))].split(512):
                diff = net(x[a[batch]]).flatten() - net(x[b[batch]]).flatten() + gamma * e[batch]
                loss = (F.softplus(-diff) * weight[batch]).sum() / weight[batch].sum()
                optimizer.zero_grad()
                loss.backward()
                optimizer.step()
            net.eval()
            with torch.no_grad():
                utilities = torch.cat([net(chunk).flatten() for chunk in x.split(2048)])
                diff = utilities[a[val]] - utilities[b[val]] + gamma * e[val]
                value = float((F.softplus(-diff) * weight[val]).sum() / weight[val].sum())
            if value < best - 0.0001:
                best, best_epoch = value, epoch
                for k, v in (("w1", net[0].weight), ("b1", net[0].bias), ("w2", net[3].weight)):
                    all_params[name + "-" + k] = v.detach().cpu().numpy().copy()
                records[name] = {
                    "best_epoch": epoch,
                    "validation_logloss": value,
                    "training_exposure": float(gamma.detach()),
                }
            elif epoch - best_epoch >= 3:
                break
        print(name, records[name], flush=True)
    if WEIGHTS.exists():
        with np.load(WEIGHTS, allow_pickle=False) as previous:
            if any(not np.allclose(p, previous[k], atol=0.0005) for k, p in all_params.items()):
                raise ValueError("Retrained semantic weights differ")
    else:
        np.savez_compressed(WEIGHTS, **all_params)
    dump(
        ART / "semantic-fit.json",
        {
            "base_encoder": BASE,
            "revision": REV,
            "assets": ASSETS,
            "records": records,
            "stories": len(x),
            "training_pairs": len(train_idx),
            "early_stopping_pairs": len(val),
            "weights_sha256": hashlib.sha256(WEIGHTS.read_bytes()).hexdigest(),
        },
    )


def score_semantic(payload, weights_path=WEIGHTS):
    encoder = Passages()
    locs = [(pid, c) for pid, d in payload.items() for c in sorted(d["stories"])]
    result = {pid: {} for pid in payload}
    try:
        with np.load(weights_path, allow_pickle=False) as saved:
            coefs = {k: saved[k] for k in saved.files}
        for i in range(0, len(locs), 192):
            batch = locs[i : i + 192]
            x = encoder.features([(payload[p]["prompt"], payload[p]["stories"][c]) for p, c in batch])
            preds = {}
            for name in NAMES:
                h = np.maximum(0, x @ coefs[name + "-w1"].T + coefs[name + "-b1"])
                preds[name] = (h @ coefs[name + "-w2"].T).ravel()
            for j, (p, c) in enumerate(batch):
                result[p][c] = {name: float(preds[name][j]) for name in NAMES}
    finally:
        encoder.close()
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("train", "score"))
    parser.add_argument("--split", default="tune")
    args = parser.parse_args()
    if args.action == "train":
        train()
    else:
        payload = json.loads((WORK / args.split / "payloads.json").read_text(encoding="utf-8"))
        dump(ART / args.split / "semantic-scores.json", score_semantic(payload))
