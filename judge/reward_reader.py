"""Score complete drafts with pinned scalar preference models in a dedicated local runtime."""

import argparse
import hashlib
import json
import shutil
import tempfile
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from importlib import metadata
from pathlib import Path

from rank_data import ART, WORK, draw
from top1 import read
from top1_sample import digest, dump

MODELS = {
    "literary": (
        "SAA-Lab/Llama8B-CreativeWritingVerifier",
        "81e7bc150b17012c856eb39172c1b15fccd239b5",
    ),
    "general": (
        "Skywork/Skywork-Reward-V2-Qwen3-0.6B",
        "8c14a4e9e6321deaf572544339b16b8d6bbe8886",
    ),
}
FOLDER = WORK / "reward-models"
CHUNK = 16 * 1024 * 1024


def checked_file(path, record):
    if not path.is_file() or path.stat().st_size != record["bytes"]:
        return False
    if "sha256" in record:
        with path.open("rb") as stream:
            return hashlib.file_digest(stream, "sha256").hexdigest() == record["sha256"]
    data = path.read_bytes()
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest() == record["git_blob"]


def download_parts(url, target, size, cache, workers=6):
    """Resume completed ranges and verify each HTTP range before assembling the checked checkpoint."""
    cache.mkdir(parents=True, exist_ok=True)
    starts = range(0, size, CHUNK)

    def piece(start):
        end = min(size, start + CHUNK) - 1
        path = cache / f"{start:012d}.part"
        if path.is_file() and path.stat().st_size == end - start + 1:
            return path
        request = urllib.request.Request(
            url + f"?download=true&part={start}",
            headers={"Range": f"bytes={start}-{end}"},
        )
        for attempt in range(4):
            try:
                with urllib.request.urlopen(request, timeout=120) as src:
                    if src.status != 206 or src.headers.get("Content-Range") != f"bytes {start}-{end}/{size}":
                        raise ValueError("The checkpoint host returned another byte range")
                    data = src.read(end - start + 2)
                    if len(data) != end - start + 1:
                        raise OSError("Incomplete checkpoint range")
                with tempfile.NamedTemporaryFile(dir=cache, delete=False) as f:
                    pending = Path(f.name)
                    f.write(data)
                pending.replace(path)
                return path
            except OSError:
                if attempt == 3:
                    raise
                time.sleep(2**attempt)

    with ThreadPoolExecutor(workers) as pool, target.open("wb") as dest:
        for path in pool.map(piece, starts):
            with path.open("rb") as src:
                shutil.copyfileobj(src, dest, 1024 * 1024)


def fetch(name):
    repo, rev = MODELS[name]
    folder = FOLDER / name
    folder.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(
        f"https://huggingface.co/api/models/{repo}/revision/{rev}?blobs=true",
        timeout=60,
    ) as src:
        meta = json.load(src)
    if meta["sha"] != rev:
        raise ValueError("Reward model revision differs")
    entries = [
        f
        for f in meta["siblings"]
        if "/" not in f["rfilename"] and f["rfilename"].endswith((".json", ".safetensors", ".txt", ".jinja"))
    ]

    def fetch_one(entry):
        filename = entry["rfilename"]
        path = folder / filename
        lfs = entry.get("lfs")
        record = {
            "bytes": entry["size"],
            **({"sha256": lfs["sha256"]} if lfs else {"git_blob": entry["blobId"]}),
        }

        if not path.exists():
            with tempfile.TemporaryDirectory(dir=folder) as tmp:
                pending = Path(tmp) / filename
                url = f"https://huggingface.co/{repo}/resolve/{rev}/{filename}"
                if entry["size"] >= 128 * 1024 * 1024:
                    download_parts(
                        url,
                        pending,
                        entry["size"],
                        FOLDER / ".ranges" / name / filename,
                    )
                else:
                    with (
                        urllib.request.urlopen(url, timeout=300) as src,
                        pending.open("wb") as dest,
                    ):
                        shutil.copyfileobj(src, dest, length=4 * 1024 * 1024)
                if not checked_file(pending, record):
                    raise ValueError(f"Invalid reward checkpoint file {filename}")
                pending.replace(path)
        elif not checked_file(path, record):
            raise ValueError(f"Cached reward model differs: {filename}")
        return filename, record

    with ThreadPoolExecutor(3) as pool:
        checked = dict(pool.map(fetch_one, entries))
    dump(
        ART / "reward-trial" / (name + "-source.json"),
        {"repo": repo, "revision": rev, "files": checked},
    )
    print(
        "Verified checkpoint",
        name,
        sum(v["bytes"] for v in checked.values()),
        flush=True,
    )
    return folder


def study_controls():
    views = {v: read(WORK / "reader-fit" / v / "payloads.json") for v in ("matched", "top-two")}
    pids = sorted(views["top-two"], key=lambda p: draw("reward-control", p))[:96]
    return {
        p: views[
            min(
                [v for v in views if p in views[v]],
                key=lambda v: draw("reward-view", p, v),
            )
        ][p]
        for p in pids
    }


class RewardReader:
    def __init__(self, name):
        import torch
        from transformers import (
            AutoModelForSequenceClassification,
            AutoTokenizer,
            BitsAndBytesConfig,
        )

        self.name = name
        self.torch = torch
        path = FOLDER / name
        provenance = ART / "reward-trial" / (name + "-source.json")
        if not provenance.exists():
            path = fetch(name)
        else:
            record = read(provenance)
            if record["revision"] != MODELS[name][1] or any(
                not checked_file(path / n, r) for n, r in record["files"].items()
            ):
                raise ValueError("The local reward checkpoint differs from the verified release")
        self.tokenizer = AutoTokenizer.from_pretrained(path, local_files_only=True)
        device = "cuda:0" if torch.cuda.is_available() else "cpu"
        self.device = device
        dtype = torch.float32
        opts = {
            "torch_dtype": dtype,
            "attn_implementation": "sdpa",
            "local_files_only": True,
        }
        if device.startswith("cuda"):
            dtype = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
            opts["torch_dtype"] = dtype
            opts["device_map"] = {"": 0}
            if name == "literary":
                opts["quantization_config"] = BitsAndBytesConfig(
                    load_in_4bit=True,
                    bnb_4bit_quant_type="nf4",
                    bnb_4bit_use_double_quant=True,
                    bnb_4bit_compute_dtype=dtype,
                )
        self.model = AutoModelForSequenceClassification.from_pretrained(path, **opts).eval()
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token
        if self.model.config.pad_token_id is None:
            self.model.config.pad_token_id = self.tokenizer.pad_token_id
        self.library = {
            "device": device,
            "torch": str(torch.__version__),
            "transformers": metadata.version("transformers"),
            "accelerator": torch.cuda.get_device_name(0) if device.startswith("cuda") else "CPU",
            "bitsandbytes": metadata.version("bitsandbytes")
            if name == "literary" and device.startswith("cuda")
            else None,
            "dtype": str(dtype),
            "precision": "NF4 double quantization"
            if name == "literary" and device.startswith("cuda")
            else str(dtype),
        }

    def score(self, prompt, story):
        if self.name == "literary":
            ids = self.tokenizer.encode(story.strip())
            limit = 4096
        else:
            messages = [
                {"role": "user", "content": prompt},
                {"role": "assistant", "content": story},
            ]
            ids = self.tokenizer.apply_chat_template(messages, tokenize=True, add_generation_prompt=False)
            if ids and ids[0] == self.tokenizer.bos_token_id:
                ids = ids[1:]
            limit = 16384
        used = ids[:limit]
        tokens = self.torch.tensor([used], device=self.device, dtype=self.torch.long)
        with self.torch.inference_mode():
            return {
                "score": float(
                    self.model(
                        input_ids=tokens,
                        attention_mask=self.torch.ones_like(tokens),
                        use_cache=False,
                    )
                    .logits.float()
                    .item()
                ),
                "input_tokens": len(ids),
                "scored_tokens": len(used),
                "input_ids_sha256": digest(",".join(map(str, used))),
                "story_sha256": digest(story),
            }


def score_sets(name, splits):
    model = RewardReader(name)
    for split in splits:
        data = study_controls() if split == "study-controls" else read(WORK / split / "payloads.json")
        out = ART / "reward-trial" / split
        records = {}
        cache = WORK / "reward-scores" / name
        for i, (p, d) in enumerate(data.items(), 1):
            records[p] = {}
            for c, story in sorted(d["stories"].items()):
                key = draw(
                    "reward-scalar",
                    name,
                    MODELS[name][1],
                    model.library["precision"],
                    model.library["dtype"],
                    model.library["torch"],
                    d["prompt"],
                    story,
                )
                path = cache / (key + ".json")
                if not path.exists():
                    dump(path, model.score(d["prompt"], story))
                records[p][c] = read(path)
            if i % 20 == 0:
                print(name, split, i, len(data), flush=True)
        dump(
            out / (name + ".json"),
            {
                "checkpoint": MODELS[name][1],
                "runtime": model.library,
                "prompt_sha256": {p: digest(d["prompt"]) for p, d in data.items()},
                "scores": records,
            },
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("fetch", "score"))
    parser.add_argument("model", choices=MODELS)
    parser.add_argument("splits", nargs="*")
    args = parser.parse_args()
    fetch(args.model) if args.action == "fetch" else score_sets(args.model, args.splits)
