"""Rebuild the Writer judge's group-disjoint training, development and confirmation sets."""

import argparse
import hashlib
import itertools
import json
from pathlib import Path
import re
import sqlite3
import tempfile
import urllib.request
import shutil

from top1_sample import (
    ART as OLD,
    CACHE,
    HERE,
    PARQUET_REV,
    SOURCE_BASE,
    SOURCE_HASHES,
    corpus,
    digest,
    dump,
    normalized,
    title,
)

ART = HERE / "evaluations" / "ranker-2026-11-27"
WORK = HERE.parent / "tmp" / "judge-ranker"
DB = WORK / "fields-v1.sqlite"
SEED = "scm-writer-judge-r1"
HASHES = [*SOURCE_HASHES, "ff6db4e250937aa7e4bad147aa533d527a3aedf9c0594f522adc3cf9fd8f2cef"]
WP = re.compile(r"^\s*\[\s*WP\s*\]", re.I)


def draw(*parts):
    return digest("\n".join((SEED, *map(str, parts))))


def source(shard):
    path = CACHE / f"shard-{shard}.parquet"
    if not path.is_file():
        url = f"{SOURCE_BASE}/{PARQUET_REV}/default/train/{shard:04d}.parquet"
        CACHE.mkdir(exist_ok=True, parents=True)
        with tempfile.NamedTemporaryFile(dir=CACHE, delete=False) as f:
            pending = Path(f.name)
        try:
            with urllib.request.urlopen(url, timeout=120) as src, pending.open("wb") as dest:
                shutil.copyfileobj(src, dest)
            with pending.open("rb") as f:
                if hashlib.file_digest(f, "sha256").hexdigest() != HASHES[shard]:
                    raise ValueError("Downloaded source hash differs")
            pending.replace(path)
        finally:
            pending.unlink(missing_ok=True)
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != HASHES[shard]:
            raise ValueError(f"Source hash differs: {path}")
    return path


def partition(pid):
    bucket = int(digest("split 2026-11-26 " + pid), 16) % 100
    return "study" if bucket < 70 else "tune" if bucket < 85 else "sealed"


def rows(shard):
    import pyarrow.parquet as pq

    n = 0
    for batch in pq.ParquetFile(source(shard)).iter_batches(batch_size=128):
        for row in batch.to_pylist():
            yield f"s{shard}-{n:06d}", row
            n += 1


def thread(pid, row):
    if (
        (row["post_scores"] or 0) < 100
        or not WP.match(row["post_title"] or "")
        or len(row["comment_texts"] or []) < 3
    ):
        return None
    found = []
    for i, (raw, votes, time) in enumerate(
        zip(row["comment_texts"], row["comment_scores"], row["comment_times"], strict=True)
    ):
        pars = corpus.clean(raw)[0]
        if pars and corpus.is_story(raw, pars):
            text = "\n\n".join(pars)
            found.append(
                {
                    "comment_offset": i,
                    "votes": int(votes),
                    "created_utc": int(time),
                    "sha256": digest(text),
                    "text": text,
                }
            )
    found.sort(key=lambda s: (-s["votes"], s["comment_offset"]))
    if len(found) < 3 or found[0]["votes"] < 20 or found[0]["votes"] == found[1]["votes"]:
        return None
    aliases = sorted(found, key=lambda s: draw("identity", pid, s["comment_offset"]))
    for rank, s in enumerate(found, 1):
        s["rank"] = rank
    for i, s in enumerate(aliases, 1):
        s["id"] = f"c{i:03d}"
    heading = title(row["post_title"])
    body, omissions = corpus.prompt_body(row["post_text"])
    prompt = heading + ("\n\n" + body if body else "")
    payload = {"prompt": prompt, "stories": {s["id"]: s.pop("text") for s in found}}
    manifest = {
        "prompt_id": pid,
        "title": heading,
        "included_body": body,
        "body_omissions": omissions,
        "prompt_sha256": digest(prompt),
        "bracket": sorted(payload["stories"], key=lambda c: draw("bracket", pid, c)),
        "candidates": found,
    }
    return manifest, payload


def database():
    if DB.exists():
        return
    WORK.mkdir(exist_ok=True, parents=True)
    old = {p["prompt_id"] for p in json.loads((OLD / "manifest.json").read_text(encoding="utf-8"))["prompts"]}
    with tempfile.TemporaryDirectory(dir=WORK) as d:
        pending = Path(d) / "fields.sqlite"
        con = sqlite3.connect(pending)
        try:
            con.executescript("""
                CREATE TABLE fields(pid TEXT PRIMARY KEY, split TEXT, draw TEXT, title_key TEXT, manifest TEXT, payload TEXT, usable INT);
                CREATE TABLE source_titles(title_key TEXT PRIMARY KEY);
                CREATE TABLE fingerprints(sha TEXT, pid TEXT, PRIMARY KEY(sha,pid));
            """)
            seen_titles = set()
            for shard in range(3):
                current = set()
                count = 0
                for pid, row in rows(shard):
                    key = normalized(row["post_title"])
                    current.add(key)
                    entry = thread(pid, row)
                    if not entry:
                        continue
                    manifest, payload = entry
                    split = "sealed" if pid in old else partition(pid)
                    usable = int(key not in seen_titles and split != "sealed")
                    con.execute(
                        "INSERT INTO fields VALUES(?,?,?,?,?,?,?)",
                        (
                            pid,
                            split,
                            draw(pid),
                            key,
                            json.dumps(manifest, ensure_ascii=False),
                            json.dumps(payload, ensure_ascii=False) if usable else None,
                            usable,
                        ),
                    )
                    con.executemany(
                        "INSERT OR IGNORE INTO fingerprints VALUES(?,?)",
                        [(c["sha256"], pid) for c in manifest["candidates"]],
                    )
                    count += 1
                seen_titles.update(current)
                con.commit()
                print(f"Indexed shard {shard} with {count} eligible fields", flush=True)
            con.executemany("INSERT INTO source_titles VALUES(?)", [(k,) for k in sorted(seen_titles)])
            # Exclude all copies instead of letting a repeated title or story cross a partition.
            con.executescript("""
                CREATE INDEX field_titles ON fields(title_key);
                UPDATE fields SET usable=0 WHERE title_key IN (SELECT title_key FROM fields GROUP BY title_key HAVING COUNT(*)>1);
                UPDATE fields SET usable=0 WHERE pid IN (
                    SELECT f.pid FROM fingerprints f JOIN
                      (SELECT sha FROM fingerprints GROUP BY sha HAVING COUNT(*)>1) d ON d.sha=f.sha);
                CREATE INDEX draw_index ON fields(split,usable,draw);
            """)
            con.commit()
        finally:
            con.close()
        pending.replace(DB)


def chosen(con, split, count):
    return con.execute(
        "SELECT pid,manifest,payload FROM fields WHERE usable=1 AND split=? ORDER BY draw LIMIT ?", (split, count)
    )


def publish(name, entries):
    manifest, payload = [], {}
    for pid, m, data in entries:
        manifest.append(m)
        payload[pid] = data
    provenance = {"seed": SEED, "source_revision": PARQUET_REV}
    if name == "confirm":
        provenance["source_shards"] = {"3": HASHES[3]}
    dump(ART / name / "manifest.json", {**provenance, "prompts": manifest})
    dump(WORK / name / "payloads.json", payload)
    print(name, len(manifest), "prompts", sum(len(m["bracket"]) for m in manifest), "stories", flush=True)


def development():
    database()
    with sqlite3.connect(DB) as con:
        for name, split, n in (("reader-fit", "study", 384), ("tune", "tune", 192)):
            selected = [(p, json.loads(m), json.loads(data)) for p, m, data in chosen(con, split, n)]
            if len(selected) != n:
                raise ValueError("Insufficient development fields")
            publish(name, selected)
        keys = [
            r[0]
            for r in con.execute(
                "SELECT pid FROM fields WHERE usable=1 AND split='study' ORDER BY draw LIMIT -1 OFFSET 384"
            )
        ]
        dump(
            ART / "training.json",
            {
                "seed": SEED,
                "source_revision": PARQUET_REV,
                "shard_sha256": HASHES[:3],
                "lexical_training_fields": len(keys),
                "ordered_ids_sha256": digest("\n".join(keys)),
                "reader_fit_fields": 384,
                "tuning_fields": 192,
            },
        )


def confirmation():
    if not (ART / "frozen.json").is_file():
        raise ValueError("Freeze the candidate before preparing shard 3")
    database()
    with sqlite3.connect(DB) as con:
        titles = {r[0] for r in con.execute("SELECT title_key FROM source_titles")}
        fingerprints = {r[0] for r in con.execute("SELECT DISTINCT sha FROM fingerprints")}
    import pyarrow.parquet as pq

    table = pq.read_table(source(3), columns=["post_title", "post_scores"])
    ids = []
    for n, row in enumerate(table.to_pylist()):
        if (
            (row["post_scores"] or 0) >= 100
            and WP.match(row["post_title"] or "")
            and normalized(row["post_title"]) not in titles
        ):
            ids.append(f"s3-{n:06d}")
    ids.sort(key=lambda pid: draw(pid))
    pf = pq.ParquetFile(source(3))
    ends = list(itertools.accumulate(pf.metadata.row_group(i).num_rows for i in range(pf.num_row_groups)))
    import bisect

    selected = []
    for offset in range(0, len(ids), 360):
        by_group = {}
        for pid in ids[offset : offset + 360]:
            index = int(pid.split("-")[1])
            group = bisect.bisect_right(ends, index)
            by_group.setdefault(group, []).append((pid, index - (ends[group - 1] if group else 0)))
        entries = {}
        for group, locs in by_group.items():
            t = pf.read_row_group(group)
            for pid, idx in locs:
                entries[pid] = thread(pid, t.slice(idx, 1).to_pylist()[0])
        for pid in ids[offset : offset + 360]:
            if not entries[pid]:
                continue
            m, data = entries[pid]
            key = normalized(m["title"])
            hashes = {c["sha256"] for c in m["candidates"]}
            if key in titles or hashes & fingerprints:
                continue
            titles.add(key)
            fingerprints.update(hashes)
            selected.append((pid, m, data))
            if len(selected) == 240:
                publish("confirm", selected)
                return
    raise ValueError("Insufficient independent fields")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("development", "confirmation"))
    args = parser.parse_args()
    (development if args.action == "development" else confirmation)()
