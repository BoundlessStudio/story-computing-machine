"""Replicate the frozen human-fiction test on separate voting sessions and source shards."""

import argparse
import hashlib
import shutil
import sqlite3
import tempfile
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from rank_arena import ASK, EXCLUDE, REV, ROOT, conversation, files
from rank_data import ART, DB, HERE, WORK, draw, partition
from rank_eval import paired, summarize
from top1 import ARMS, read
from top1_sample import digest, dump, normalized
from writer_judge import DEFAULT, file_digest, load_release

HASHES = {
    2: "c633264fe8f0fa26cc9aa49961a75dc428791f70c7a476cbed766963b88bee24",
    3: "5bcf04c9f4488006a4a7ee944d886ee123e118b7f7d2db04b4ff6dbd8125e6b0",
}
NAME = "arena-replication"


def fetch(shard, expected=None):
    expected = expected or HASHES[shard]
    name = f"train-{shard:05d}-of-00007.parquet"
    path = WORK / "arena-source" / name
    if not path.is_file():
        with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
            pending = Path(tmp) / name
            with (
                urllib.request.urlopen(f"{ROOT}/resolve/{REV}/data/{name}", timeout=150) as src,
                pending.open("wb") as dest,
            ):
                shutil.copyfileobj(src, dest)
            with pending.open("rb") as stream:
                if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
                    raise ValueError("The new Arena shard digest differs")
            pending.replace(path)
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
            raise ValueError("Cached Arena shard differs")
    return path


def eligible_rows(shard, path):
    import pyarrow.parquet as pq

    columns = [
        "id",
        "evaluation_session_id",
        "language",
        "is_code",
        "category_tag",
        "conversation_a",
        "conversation_b",
        "model_a",
        "model_b",
        "winner",
    ]
    for batch in pq.ParquetFile(path).iter_batches(columns=columns, batch_size=100):
        for r in batch.to_pylist():
            if (
                r["language"] != "en"
                or r["is_code"]
                or not ((r["category_tag"] or {}).get("creative_writing_v0.1") or {}).get("creative_writing")
            ):
                continue
            sides = {s: conversation(r["conversation_" + s]) for s in "ab"}
            if not all(sides.values()):
                continue
            prompt, a = sides["a"]
            other, b = sides["b"]
            if (
                prompt != other
                or a == b
                or len(prompt.split()) > 180
                or min(len(a.split()), len(b.split())) < 150
                or not ASK.search(prompt)
                or EXCLUDE.search(prompt)
            ):
                continue
            label = r["winner"]
            if label not in ("model_a", "model_b", "tie", "both_bad", "tie (bothbad)"):
                continue
            pid = r["id"]
            order = "ab" if int(draw("arena-alias", pid), 16) % 2 else "ba"
            mapping = dict(zip(("c001", "c002"), order, strict=True))
            stories = {c: sides[s][1] for c, s in mapping.items()}
            preferred = next((c for c, s in mapping.items() if label == "model_" + s), None)
            record = {
                "prompt_id": pid,
                "shard": shard,
                "session_sha256": digest(r["evaluation_session_id"] or pid),
                "prompt_sha256": digest(prompt),
                "candidate_sha256": {c: digest(t) for c, t in stories.items()},
                "source_sides": list(order),
                "source_models": {c: r["model_" + s] for c, s in mapping.items()},
                "label": label,
                "preferred": preferred,
            }
            yield draw("arena", pid), normalized(prompt), record, {"prompt": prompt, "stories": stories}


def prepare(check_first=False):
    load_release(ART / "frozen.json")
    original = read(ART / "arena" / "manifest.json")["prompts"]
    with sqlite3.connect(DB) as con:
        titles = {r[0] for r in con.execute("SELECT title_key FROM source_titles")}
        stories = {r[0] for r in con.execute("SELECT DISTINCT sha FROM fingerprints")}
    sessions = set()
    if check_first:
        sources = dict(enumerate(files()))
    else:
        with ThreadPoolExecutor(2) as pool:
            sources = dict(zip(HASHES, pool.map(fetch, HASHES), strict=True))
        titles.update(normalized(d["prompt"]) for d in read(WORK / "arena" / "payloads.json").values())
        sessions.update(r["session_sha256"] for r in original)
        stories.update(c for r in original for c in r["candidate_sha256"].values())
    pool = [row for shard, path in sources.items() for row in eligible_rows(shard, path)]
    records, inputs = [], {}
    counts = {True: 0, False: 0}
    for _, title, r, data in sorted(pool, key=lambda x: x[0]):
        decisive = r["preferred"] is not None
        hashes = set(r["candidate_sha256"].values())
        if (
            counts[decisive] >= (120 if decisive else 40)
            or title in titles
            or r["session_sha256"] in sessions
            or hashes & stories
        ):
            continue
        counts[decisive] += 1
        titles.add(title)
        sessions.add(r["session_sha256"])
        stories.update(hashes)
        records.append(r)
        inputs[r["prompt_id"]] = data
    if check_first:
        if records != original:
            raise ValueError("Independent sample reconstruction differs")
        print("Independently reconstructed original Arena manifest", counts)
        return
    dump(
        ART / NAME / "manifest.json",
        {
            "source": ROOT,
            "revision": REV,
            "shard_sha256": HASHES,
            "excludes": file_digest(ART / "arena" / "manifest.json"),
            "prompts": records,
        },
    )
    dump(WORK / NAME / "payloads.json", inputs)
    print("Replication eligible", len(pool), "distinct sampled", counts)


def passed(report):
    m = report["readers"]["selected"]["accepted_decisive"]
    return (
        m["n"] >= 25
        and m["wilson95"][0] >= 0.65
        and not any(
            v.get("delta", 0) < 0 and v["exact_mcnemar_p"] < 0.05 for v in report["accepted_paired"].values()
        )
    )


def verify_personal():
    from rank_personal import CASES, personal_record

    personal_record()
    folder = ART / "personal"
    names = ["pre-ballot.json", "historical-record.json"]
    names += [n for case in CASES for n in (f"READ-{case}.md", f"human-{case}.json")]
    first = read(folder / "pre-ballot.json")["cases"]
    cases = {}
    for case in CASES:
        human = read(folder / f"human-{case}.json")
        cases[case] = {
            "human": human["choice"],
            "selected": first[case]["selected"],
            "qualified": first[case]["qualified"],
            "plain": first[case]["comparators"]["plain"]["choice"],
        }
    dump(
        folder / "ballot-evidence.json",
        {"digests": {n: file_digest(folder / n) for n in names}, "cases": cases},
    )
    print("Verified the personal ballots against the prereading predictions")


def verify_samples():
    spec = load_release(ART / "frozen.json")
    for root, key in ((ART, "development_files"), (HERE, "evaluation_files")):
        for name, sha in spec[key].items():
            if file_digest(root / name) != sha:
                raise ValueError(f"Frozen development or evaluation file differs: {name}")
    splits = {
        name: read(ART / name / "manifest.json")["prompts"] for name in ("reader-fit", "tune", "confirm")
    }

    def ids(rows):
        return {r["prompt_id"] for r in rows}

    def hashes(rows):
        return {c["sha256"] for r in rows for c in r["candidates"]}

    def titles(rows):
        return {normalized(r["title"]) for r in rows}

    with sqlite3.connect(DB) as con:
        ordered = [
            r[0] for r in con.execute("SELECT pid FROM fields WHERE usable=1 AND split='study' ORDER BY draw")
        ]
        all_titles = {r[0] for r in con.execute("SELECT title_key FROM source_titles")}
        all_sha = {r[0] for r in con.execute("SELECT DISTINCT sha FROM fingerprints")}
    train = read(ART / "training.json")
    if digest("\n".join(ordered[384:])) != train["ordered_ids_sha256"] or set(ordered[:384]) != ids(
        splits["reader-fit"]
    ):
        raise ValueError("The training IDs differ from the original draw")
    if (
        ids(splits["tune"]) & set(ordered)
        or titles(splits["confirm"]) & all_titles
        or hashes(splits["confirm"]) & all_sha
    ):
        raise ValueError("Holdout leakage in the Reddit sample")
    if any(partition(r["prompt_id"]) != "tune" for r in splits["tune"]):
        raise ValueError("Tuning includes another partition")
    summary = {}
    for split, rows in splits.items():
        if len(ids(rows)) != len(rows) or len(titles(rows)) != len(rows):
            raise ValueError("Repeated prompt")
        summary[split] = {
            "prompts": len(rows),
            "stories": sum(len(r["candidates"]) for r in rows),
            "winner_arrived_earliest": sum(
                min(r["candidates"], key=lambda c: c["rank"])["created_utc"]
                == min(c["created_utc"] for c in r["candidates"])
                for r in rows
            ),
        }
        index = {r["prompt_id"]: sorted(r["candidates"], key=lambda c: c["rank"]) for r in rows}
        for view in ("top-two", "matched"):
            pairs = read(ART / split / view / "manifest.json")["prompts"]
            for pair in pairs:
                candidates = index[pair["prompt_id"]]
                a, b = sorted(
                    (c for c in candidates if c["id"] in pair["candidate_sha256"]), key=lambda c: c["rank"]
                )
                if (
                    pair["preferred"] != a["id"]
                    or a["votes"] <= b["votes"]
                    or (view == "top-two" and [a, b] != candidates[:2])
                ):
                    raise ValueError("Pair label disagrees with source")
                if view == "matched" and (
                    a["votes"] < max(10, 1.5 * max(1, b["votes"]))
                    or a["created_utc"] < b["created_utc"] - 3600
                ):
                    raise ValueError("Unmatched vote comparison")
            summary[split][view] = len(pairs)
    dump(
        ART / "sample-verification.json",
        {
            "frozen_utc": spec["frozen_utc"],
            "supervised_training_prompts": len(ordered) - 384,
            "training_id_sha256": train["ordered_ids_sha256"],
            "reddit": summary,
            "overlap_with_earlier_shards": {"confirm_titles": 0, "confirm_story_hashes": 0},
        },
    )
    print("Verified Reddit partitions, training ID digest, source exclusions and pair labels", summary)


def combine():
    names = ("arena", NAME)
    records = [r for split in names for r in read(ART / split / "predictions.json")]
    manifests = [r for split in names for r in read(ART / split / "manifest.json")["prompts"]]
    for key in ("prompt_id", "session_sha256", "prompt_sha256"):
        if len({r[key] for r in manifests}) != len(manifests):
            raise ValueError("Overlapping human preference records")
    answers = [v for r in manifests for v in r["candidate_sha256"].values()]
    if len(set(answers)) != len(answers):
        raise ValueError("The transfer cohorts share response text")
    selected = [r for r in records if r["predictions"]["selected"]["recommended"] is not None]
    pooled = {
        "population": "arena-pooled",
        "prompts": len(records),
        "chance_rate": 0.5,
        "freeze_sha256": file_digest(ART / "frozen.json"),
        "readers": {a: summarize(records, a) for a in ("selected", "learned", "local", *ARMS)},
        "paired": {f"selected_vs_{a}": paired(records, "selected", a) for a in ("local", *ARMS)},
        "accepted_paired": {a: paired(selected, "selected", a) for a in ARMS},
        "cohorts": {n: file_digest(ART / n / "metrics.json") for n in names},
    }
    dump(ART / "arena-pooled" / "metrics.json", pooled)
    return pooled


def activate():
    from field_confirmation import incumbent_release

    freeze = ART / "frozen.json"
    load_release(freeze)
    for r in ("confirm", "confirm/top-two", "confirm/matched", "arena", NAME):
        if read(ART / r / "metrics.json")["freeze_sha256"] != file_digest(freeze):
            raise ValueError("Independent results belong to another release")
    summary = combine()
    flags = {n: passed(read(ART / n / "metrics.json")) for n in ("arena", NAME)}
    flags["pooled"] = passed(summary)
    profile = incumbent_release(freeze) if (ART / "field-fusion" / "release.json").is_file() else freeze
    pointer = {
        "release": profile.relative_to(HERE).as_posix(),
        "sha256": file_digest(profile),
        "human_validation": flags,
        "validation_files": {
            n: file_digest(ART / n / "metrics.json") for n in ("arena", NAME, "arena-pooled")
        },
    }
    if all(flags.values()):
        proof = ART / "arena-pooled" / "metrics.json"
        pointer.update(
            transfer_evidence=proof.relative_to(HERE).as_posix(), transfer_sha256=file_digest(proof)
        )
    if DEFAULT.exists() and read(DEFAULT) != pointer:
        control = read(DEFAULT)
        if control["release"] != freeze.relative_to(HERE).as_posix() or control["sha256"] != file_digest(
            freeze
        ):
            raise ValueError("Another Judge release is active")
        with tempfile.TemporaryDirectory(dir=DEFAULT.parent) as pending:
            update = Path(pending) / DEFAULT.name
            dump(update, pointer)
            update.replace(DEFAULT)
    else:
        dump(DEFAULT, pointer)
    print("Release active", flags, "automatic Writer promotion", load_release()["writer_promotion_verified"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "action",
        choices=("prepare", "verify-first", "verify-personal", "verify-samples", "combine", "activate"),
    )
    action = parser.parse_args().action
    if action == "activate":
        activate()
    elif action == "combine":
        combine()
    elif action == "verify-personal":
        verify_personal()
    elif action == "verify-samples":
        verify_samples()
    else:
        prepare(check_first=action == "verify-first")
