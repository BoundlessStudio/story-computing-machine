"""Prepare a separate human-vote test on publicly released model-written fiction."""

import argparse
import hashlib
import re
import shutil
import sqlite3
import tempfile
import urllib.request
from pathlib import Path

from rank_data import ART, DB, WORK, draw
from top1_sample import digest, dump, normalized

REV = "6322995ab34d7c2693e3f47dd13fa5caa0789a74"
HASHES = [
    "7b871a964dc9b238fe0d59f817dbe1a7a56934e23ec4d989f86e6891e5a891cf",
    "0cd29a6e3261159f41a69b28cd7f08c0bbbc1ef08ba18438d386a1b0c144af8a",
]
ROOT = "https://huggingface.co/datasets/lmarena-ai/arena-human-preference-140k"
ASK = re.compile(
    r"\b(?:write|tell|compose|create|craft|generate|give me)\b(?:\W+\w+){0,12}?\W+"
    r"(?:story|fiction|fable|fairy tale|tale|short narrative)\b",
    re.I,
)
EXCLUDE = re.compile(
    r"https?://|[\w.+-]+@[\w.-]+\.\w+|\b(?:erotic|pornographic|nsfw|social security number)\b", re.I
)


def files():
    folder = WORK / "arena-source"
    folder.mkdir(parents=True, exist_ok=True)
    paths = []
    for i, expected in enumerate(HASHES):
        filename = f"train-{i:05d}-of-00007.parquet"
        path = folder / filename
        if not path.is_file():
            with tempfile.NamedTemporaryFile(dir=folder, delete=False) as f:
                pending = Path(f.name)
            try:
                with (
                    urllib.request.urlopen(f"{ROOT}/resolve/{REV}/data/{filename}", timeout=180) as src,
                    pending.open("wb") as dest,
                ):
                    shutil.copyfileobj(src, dest)
                with pending.open("rb") as f:
                    if hashlib.file_digest(f, "sha256").hexdigest() != expected:
                        raise ValueError("Downloaded Arena digest differs")
                pending.replace(path)
            finally:
                pending.unlink(missing_ok=True)
        with path.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != expected:
                raise ValueError("Arena digest differs")
        paths.append(path)
    return paths


def conversation(conv):
    if len(conv) != 2 or [m["role"] for m in conv] != ["user", "assistant"]:
        return None
    texts = []
    for m in conv:
        if not m["content"] or any(c["type"] != "text" for c in m["content"]):
            return None
        texts.append("\n".join(c["text"] for c in m["content"]).strip())
    return texts


def prepare():
    if not (ART / "frozen.json").exists():
        raise ValueError("Freeze the candidate before opening the transfer test")
    import pyarrow.parquet as pq

    eligible = []
    for i, path in enumerate(files()):
        cols = [
            "id",
            "evaluation_session_id",
            "language",
            "is_code",
            "category_tag",
            "conversation_a",
            "conversation_b",
            "winner",
            "model_a",
            "model_b",
        ]
        for batch in pq.ParquetFile(path).iter_batches(columns=cols, batch_size=100):
            for row in batch.to_pylist():
                if row["language"] != "en" or row["is_code"]:
                    continue
                category = (row["category_tag"] or {}).get("creative_writing_v0.1") or {}
                if not category.get("creative_writing"):
                    continue
                a, b = (conversation(row[f"conversation_{s}"]) for s in "ab")
                if not a or not b or a[0] != b[0] or not ASK.search(a[0]) or EXCLUDE.search(a[0]):
                    continue
                if len(a[0].split()) > 180 or min(len(a[1].split()), len(b[1].split())) < 150 or a[1] == b[1]:
                    continue
                label = row["winner"]
                if label not in ("model_a", "model_b", "tie", "both_bad", "tie (bothbad)"):
                    continue
                pid = row["id"]
                sides = ["a", "b"] if int(draw("arena-alias", pid), 16) % 2 else ["b", "a"]
                data = {
                    "prompt": a[0],
                    "stories": {alias: {"a": a[1], "b": b[1]}[s] for alias, s in zip(("c001", "c002"), sides)},
                }
                target = None if label not in ("model_a", "model_b") else ["c001", "c002"][sides.index(label[-1])]
                rec = {
                    "prompt_id": pid,
                    "shard": i,
                    "session_sha256": digest(row["evaluation_session_id"] or pid),
                    "prompt_sha256": digest(a[0]),
                    "candidate_sha256": {k: digest(v) for k, v in data["stories"].items()},
                    "source_sides": sides,
                    "source_models": {c: row["model_" + s] for c, s in zip(("c001", "c002"), sides, strict=True)},
                    "label": label,
                    "preferred": target,
                }
                eligible.append((draw("arena", pid), normalized(a[0]), rec, data))
    with sqlite3.connect(DB) as con:
        seen_titles = {r[0] for r in con.execute("SELECT title_key FROM source_titles")}
        seen_stories = {r[0] for r in con.execute("SELECT DISTINCT sha FROM fingerprints")}
    seen_sessions, counts = set(), {True: 0, False: 0}
    chosen, payload = [], {}
    for _, key, rec, data in sorted(eligible):
        decisive = rec["preferred"] is not None
        if (
            counts[decisive] >= (120 if decisive else 40)
            or key in seen_titles
            or rec["session_sha256"] in seen_sessions
            or set(rec["candidate_sha256"].values()) & seen_stories
        ):
            continue
        seen_titles.add(key)
        seen_sessions.add(rec["session_sha256"])
        seen_stories.update(rec["candidate_sha256"].values())
        counts[decisive] += 1
        chosen.append(rec)
        payload[rec["prompt_id"]] = data
    dump(
        ART / "arena" / "manifest.json",
        {"source": ROOT, "revision": REV, "shard_sha256": HASHES, "prompts": chosen},
    )
    dump(WORK / "arena" / "payloads.json", payload)
    print("Eligible rows", len(eligible), "distinct sampled", counts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("fetch", "prepare"))
    args = parser.parse_args()
    files() if args.action == "fetch" else prepare()
