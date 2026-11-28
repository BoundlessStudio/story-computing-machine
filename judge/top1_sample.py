"""Prepare the pre-registered full-thread sample. Only this step needs pyarrow."""
import argparse
import hashlib
import html
import json
import os
import re
import shutil
import sys
import tempfile
import unicodedata
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "dataset"))
import build as corpus

SEED = "scm-top1-v1-20261127"
ART = HERE / "evaluations" / "top1-2026-11-27"
CACHE = HERE.parent / "tmp" / "top1-source"
PARQUET_REV = "44c826904b0852a6e3bc6b06c294122d230e92ff"
SOURCE_BASE = "https://huggingface.co/datasets/euclaise/WritingPrompts_preferences/resolve"
SOURCE_HASHES = ["d17cd265d4c9ddd0f7ae91a4955a42ccffd14704bce79413798596734d1fdb54",
                 "68dc8df091c6deada66c9e199912a7b995f9ce59f4a4e7181aefdc35ee293cd9",
                 "a350610b0dad34e98f5ba3a1306b753cdb8395d7f0b61a2faee29c5eb74cea2a"]


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def draw(*labels):
    return digest("\n".join((SEED, *map(str, labels))))


def title(text):
    return re.sub(r"^\s*\[\s*WP\s*\]\s*", "", html.unescape(text or ""), flags=re.I).strip()


def normalized(text):
    return " ".join(re.findall(r"[^\W_]+", unicodedata.normalize("NFKC", title(text)).casefold()))


def dump(path, obj):
    payload = json.dumps(obj, ensure_ascii=False, indent=2) + "\n"
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=path.parent, prefix=".pending-") as folder:
            temp = Path(folder) / "record"
            temp.write_bytes(payload.encode("utf-8"))
            try:
                os.link(temp, path)  # Publish once, without replacing a completed concurrent call.
            except FileExistsError:
                pass
    if path.read_text(encoding="utf-8") != payload:
        raise ValueError(f"Existing evidence differs: {path}")


def fetch_sources(directory):
    directory.mkdir(parents=True, exist_ok=True)
    for i, expected in enumerate(SOURCE_HASHES):
        path = directory / f"shard-{i}.parquet"
        if path.exists():
            continue  # prepare checks all three, including pre-existing files.
        url = f"{SOURCE_BASE}/{PARQUET_REV}/default/train/{i:04d}.parquet"
        with tempfile.NamedTemporaryFile(dir=directory, delete=False) as dest:
            pending = Path(dest.name)
        try:
            with urllib.request.urlopen(url, timeout=150) as src, pending.open("wb") as dest:
                shutil.copyfileobj(src, dest)
            with pending.open("rb") as stream:
                if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
                    raise ValueError(f"Source digest differs: {url}")
            pending.replace(path)
        finally:
            pending.unlink(missing_ok=True)


def prepare(source_dir=CACHE, output=ART):
    import pyarrow.parquet as pq
    paths = [source_dir / f"shard-{i}.parquet" for i in range(3)]
    checksums = []
    for path in paths:
        with path.open("rb") as stream:
            checksums.append(hashlib.file_digest(stream, "sha256").hexdigest())
    if checksums != SOURCE_HASHES:
        raise ValueError("Local shards differ from the registered corpus")
    seen = set()
    for path in paths[:2]:
        for batch in pq.ParquetFile(path).iter_batches(columns=["post_title"]):
            seen.update(normalized(s) for s in batch.column(0).to_pylist())
    pf = pq.ParquetFile(paths[2])
    candidates = []
    row_index = 0
    for group in range(pf.num_row_groups):
        rows = pf.read_row_group(group, columns=["post_title", "post_scores"]).to_pylist()
        for index, row in enumerate(rows):
            raw = row["post_title"] or ""
            pid = f"s2-{row_index:06d}"
            if (row["post_scores"] or 0) >= 100 and re.match(r"\s*\[\s*WP\s*\]", raw, re.I) and normalized(raw) not in seen:
                candidates.append((draw(pid), group, index, pid))
            row_index += 1
    # Read the source groups only for the current block of IDs in hash order.
    candidates.sort()
    manifest, payload = [], {}
    for offset in range(0, len(candidates), 128):
        block = candidates[offset:offset + 128]
        rows = {}
        for group in sorted({c[1] for c in block}):
            table = pf.read_row_group(group)
            for _, g, index, pid in block:
                if g == group:
                    rows[pid] = table.slice(index, 1).to_pylist()[0]
        for _, _, _, pid in block:
            row = rows[pid]
            key = normalized(row["post_title"])
            if key in seen or not row["comment_texts"] or len(row["comment_texts"]) < 3:
                continue
            stories = []
            for j, (raw, score, when) in enumerate(zip(row["comment_texts"], row["comment_scores"], row["comment_times"], strict=True)):
                pars = corpus.clean(raw)[0]
                if pars and corpus.is_story(raw, pars):
                    text = "\n\n".join(pars)
                    stories.append((int(score), j, int(when), text))
            stories.sort(key=lambda item: (-item[0], item[1]))
            if len(stories) < 3 or stories[0][0] < 20 or stories[0][0] == stories[1][0]:
                continue
            seen.add(key)
            offsets = sorted((s[1] for s in stories), key=lambda j: draw("identity", pid, j))
            aliases = {j: f"c{i:03d}" for i, j in enumerate(offsets, 1)}
            body, omissions = corpus.prompt_body(row["post_text"])
            heading = title(row["post_title"])
            prompt = heading + ("\n\n" + body if body else "")
            field = [{"id": aliases[j], "comment_offset": j, "rank": rank, "votes": score,
                      "created_utc": when, "sha256": digest(text)}
                     for rank, (score, j, when, text) in enumerate(stories, 1)]
            manifest.append({"prompt_id": pid, "title": heading, "prompt_sha256": digest(prompt),
                             "body_omissions": omissions, "included_body": body,
                             "candidates": field, "bracket": sorted(aliases.values(), key=lambda a: draw("bracket", pid, a))})
            payload[pid] = {"prompt": prompt, "stories": {aliases[j]: text for _, j, _, text in stories}}
            if len(manifest) == 80:
                break
        if len(manifest) == 80:
            break
    if len(manifest) != 80:
        raise ValueError("Insufficient eligible prompts")
    dump(output / "manifest.json", {"seed": SEED, "source_urls": [corpus.SOURCE % i for i in range(3)],
                                    "parquet_sha256": checksums, "prompts": manifest})
    dump(source_dir / "payloads.json", payload)
    print(f"{len(manifest)} prompts, {sum(len(p['bracket']) for p in manifest)} stories")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, default=CACHE)
    parser.add_argument("--output", type=Path, default=ART)
    parser.add_argument("--fetch", action="store_true", help="Download any missing shards at their pinned revision")
    args = parser.parse_args()
    if args.fetch:
        fetch_sources(args.source_dir)
    prepare(args.source_dir, args.output)
