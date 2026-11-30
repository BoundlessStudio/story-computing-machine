"""Draw the separate field-fusion test after verifying its change was selected on tuning."""

import argparse
import bisect
import hashlib
import itertools
import shutil
import sqlite3
import tempfile
import urllib.request
from pathlib import Path

from rank_data import ART, DB, HERE, WORK, WP, draw, rows, thread
from top1 import read
from top1_sample import CACHE, PARQUET_REV, SOURCE_BASE, dump, normalized
from writer_judge import file_digest

SHA = "8a80e44e02bfb9e63ec847331e30ebc5183077d94dffd45fbc4fc18b15affb3c"
NAME = "confirm-fusion"


def prepare():
    import pyarrow.parquet as pq

    decision = read(ART / "field-fusion" / "decision.json")
    if (
        not decision["advance"]
        or decision["implementation_sha256"] != file_digest(HERE / "field_fusion.py")
        or decision["protocol_sha256"] != file_digest(ART / "FIELD-FUSION.md")
    ):
        raise ValueError("The field challenger has not qualified or differs from the selected version")
    with sqlite3.connect(DB) as con:
        titles = {r[0] for r in con.execute("SELECT title_key FROM source_titles")}
        stories = {r[0] for r in con.execute("SELECT DISTINCT sha FROM fingerprints")}
    for pid, r in rows(3):
        titles.add(normalized(r["post_title"]))
        entry = thread(pid, r)
        if entry:
            stories.update(c["sha256"] for c in entry[0]["candidates"])
    path = CACHE / "shard-4.parquet"
    if not path.is_file():
        with tempfile.TemporaryDirectory(dir=CACHE) as temp:
            pending = Path(temp) / "shard-4.parquet"
            with (
                urllib.request.urlopen(
                    f"{SOURCE_BASE}/{PARQUET_REV}/default/train/0004.parquet",
                    timeout=180,
                ) as src,
                pending.open("wb") as dest,
            ):
                shutil.copyfileobj(src, dest)
            with pending.open("rb") as stream:
                if hashlib.file_digest(stream, "sha256").hexdigest() != SHA:
                    raise ValueError("The downloaded Reddit shard differs")
            pending.replace(path)
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != SHA:
            raise ValueError("The Reddit holdout file differs")
    parquet = pq.ParquetFile(path)
    metadata = parquet.read(columns=["post_title", "post_scores"]).to_pylist()
    candidates = [
        f"s4-{i:06d}"
        for i, row in enumerate(metadata)
        if (row["post_scores"] or 0) >= 100
        and WP.match(row["post_title"] or "")
        and normalized(row["post_title"]) not in titles
    ]
    candidates.sort(key=lambda p: draw("fusion-confirm", p))
    ends = list(
        itertools.accumulate(parquet.metadata.row_group(i).num_rows for i in range(parquet.num_row_groups))
    )
    selected = []
    payload = {}
    for start in range(0, len(candidates), 360):
        block = candidates[start : start + 360]
        locations = {}
        for p in block:
            i = int(p.split("-")[1])
            group = bisect.bisect_right(ends, i)
            locations.setdefault(group, []).append((p, i - (ends[group - 1] if group else 0)))
        entries = {}
        for group, locs in locations.items():
            table = parquet.read_row_group(group)
            for p, index in locs:
                entries[p] = thread(p, table.slice(index, 1).to_pylist()[0])
        for p in block:
            if not entries[p]:
                continue
            record, data = entries[p]
            title = normalized(record["title"])
            hashes = {c["sha256"] for c in record["candidates"]}
            if title in titles or stories & hashes:
                continue
            titles.add(title)
            stories.update(hashes)
            selected.append(record)
            payload[p] = data
            if len(selected) == 240:
                dump(
                    ART / NAME / "manifest.json",
                    {
                        "source_revision": PARQUET_REV,
                        "source_shards": {"4": SHA},
                        "seed_label": "fusion-confirm",
                        "decision_sha256": file_digest(ART / "field-fusion" / "decision.json"),
                        "protocol_sha256": file_digest(ART / "FIELD-CONFIRMATION.md"),
                        "prompts": selected,
                    },
                )
                dump(WORK / NAME / "payloads.json", payload)
                print(
                    "Independent field confirmation",
                    len(selected),
                    "prompts",
                    sum(len(r["candidates"]) for r in selected),
                    "stories",
                    flush=True,
                )
                return
    raise ValueError("Too few new eligible fields")


def decide():
    folder = ART / "field-fusion"
    freeze = read(folder / "decision.json")
    if file_digest(HERE / "field_fusion.py") != freeze["implementation_sha256"]:
        raise ValueError("Field scoring differs from the frozen source")
    rows = read(ART / NAME / "manifest.json")
    if rows["decision_sha256"] != file_digest(folder / "decision.json") or rows[
        "protocol_sha256"
    ] != file_digest(ART / "FIELD-CONFIRMATION.md"):
        raise ValueError("Holdout was issued under a different protocol")
    for split in ("tune", "confirm", NAME):
        baseline = read(ART / "astra" / split / "results.json")["per_prompt"]
        records = read(folder / split / "predictions.json")
        if len(records) != len(baseline) or any(
            r["prompt_id"] != b["prompt_id"]
            or r["preferred"] != b["top"]
            or any(r["predictions"][arm]["choice"] != b[arm]["champion"] for arm in ("judge", "plain"))
            for r, b in zip(records, baseline, strict=True)
        ):
            raise ValueError("Fusion input disagrees with an incumbent ballot replay")
    m = read(folder / NAME / "metrics.json")
    stats = m["readers"]
    chosen = str(freeze["weight"])
    if m["selected"] != chosen:
        raise ValueError("A different blend was selected on the holdout")
    correct = {n: stats[n]["forced"]["correct"] for n in (chosen, "trained", "plain", "judge")}
    deploy = (
        correct[chosen] > max(correct["trained"], correct["plain"]) and correct[chosen] >= correct["judge"]
    )
    dump(
        folder / "release.json",
        {
            "use_fusion": deploy,
            "weight": freeze["weight"],
            "correct": correct,
            "prompts": len(rows["prompts"]),
            "evidence_sha256": file_digest(folder / NAME / "metrics.json"),
            "study_sha256": file_digest(folder / "decision.json"),
        },
    )
    print("Independent whole-field choice", correct, "use fused ranking", deploy)


def incumbent_release(base):
    from rank_eval import interval, paired

    decide()
    directory = ART / "field-fusion"
    decision = read(directory / "release.json")
    heldout = [read(directory / split / "predictions.json") for split in ("confirm", NAME)]
    methods = ("judge", "plain", "trained", str(decision["weight"]))

    def scores(records):
        return {
            method: interval([r["predictions"][method]["choice"] == r["preferred"] for r in records])
            for method in methods
        }

    for records in heldout:
        retrieval = scores(records)
        if decision["use_fusion"] or retrieval["judge"]["correct"] < max(
            v["correct"] for v in retrieval.values()
        ):
            raise ValueError("The field confirmation does not support the established seven-question reader")
    combined = [r for records in heldout for r in records]
    if len({r["prompt_id"] for r in combined}) != len(combined):
        raise ValueError("The two field tests overlap")
    proof = directory / "incumbent-evidence.json"
    dump(
        proof,
        {
            "field_selector": "judge",
            "confirmation_sha256": file_digest(directory / "release.json"),
            "holdouts": {split: scores(rows) for split, rows in zip(("confirm", NAME), heldout, strict=True)},
            "across_holdouts": scores(combined),
            "paired": {m: paired(combined, "judge", m) for m in methods if m != "judge"},
        },
    )
    profile = read(base)
    profile["reader"]["field"]["incumbent"] = "judge"
    profile["field_validation"] = {
        "description": "Use the established seven-question bracket for first place; retain the trained order below it.",
        "base_sha256": file_digest(base),
        "evidence": proof.relative_to(HERE).as_posix(),
        "evidence_sha256": file_digest(proof),
    }
    output = ART / "active-field-release.json"
    dump(output, profile)
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "decide"), nargs="?", default="prepare")
    prepare() if parser.parse_args().action == "prepare" else decide()
