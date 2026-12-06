"""Run and replay the fixed full-Writer stakes comparison on fresh public prompts."""

import argparse
import hashlib
import tempfile
from pathlib import Path

from brief_writer import MODE, REPAIR, write_with_brief, writing_brief
from compare import archive, archive_calls, archived, read_comparison, restore_calls
from drafting_study import terms
from engine import HERE, ROOT, digest, dump, model_settings, now, parallel, read
from flow import write_versions
from rank_data import ART as JUDGE_ART
from rank_data import HASHES, WP, partition
from study import ART as PREVIOUS
from study import SHARDS, partitions
from top1_sample import CACHE, PARQUET_REV, corpus, normalized, title
from writer_judge import file_digest, load_release

ART = HERE / "evaluations" / "premise-stakes-full-2026-11-27"
WORK = ROOT / "tmp" / "writer-full-stakes-2026-11-27"
SEED = "scm-writer-full-stakes-v1"
SIZE = 160
ARMS = ("current", MODE)
SOURCES = [*HASHES, SHARDS["confirmation"][1]]
RUNTIME = (
    "writer/brief_writer.py",
    "writer/stakes_trial.py",
    "writer/engine.py",
    "writer/flow.py",
    "writer/compare.py",
    "writer/study.py",
    "writer/drafting_study.py",
    "judge/writer_tuning.py",
)


def sample():
    from pyarrow.parquet import ParquetFile

    blocked = set()
    for i, expected in enumerate(SOURCES):
        source = CACHE / f"shard-{i}.parquet"
        with source.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
                raise ValueError(f"Unexpected source for shard {i}")
        if i < 4:
            for batch in ParquetFile(source).iter_batches(columns=["post_title"]):
                blocked.update(normalized(t) for t in batch.column(0).to_pylist())
    prior = [
        r
        for split in ("development", "confirmation")
        for r in read(PREVIOUS / split / "prompts.json")["prompts"]
    ]
    used_ids = {r["id"] for r in prior}
    blocked.update(normalized(r["prompt"].split("\n\n")[0]) for r in prior)
    for path in (ROOT / "stories").glob("*/prompt.md"):
        contents = path.read_text(encoding="utf-8-sig").split("## Later direction")[0]
        for paragraph in contents.split("\n\n"):
            blocked.add(normalized(paragraph.strip().lstrip("> ")))
    used_hashes = {r["sha256"] for r in prior}
    for folder in ("arena", "arena-replication", "personal"):
        used_hashes.update(
            r["prompt_sha256"]
            for r in read(JUDGE_ART / folder / "manifest.json")["prompts"]
        )
    rows = []
    offset = 0
    for batch in ParquetFile(CACHE / "shard-4.parquet").iter_batches(
        columns=["post_title", "post_text", "post_scores"]
    ):
        for row in batch.to_pylist():
            pid = f"s4-{offset:06d}"
            offset += 1
            raw = row["post_title"] or ""
            key = normalized(raw)
            if partition(pid) == "sealed":
                blocked.add(key)
            elif (
                key
                and pid not in used_ids
                and WP.match(raw)
                and (row["post_scores"] or 0) >= 100
            ):
                body, _ = corpus.prompt_body(row["post_text"])
                prompt = title(raw) + ("\n\n" + body if body else "")
                sha = digest(prompt)
                if sha not in used_hashes:
                    rows.append(
                        (
                            digest(SEED + "\n" + pid),
                            key,
                            {"id": pid, "prompt": prompt, "sha256": sha},
                        )
                    )
    chosen = []
    for _, key, row in sorted(rows):
        if key in blocked:
            continue
        chosen.append(row)
        blocked.add(key)
        if len(chosen) == SIZE:
            break
    if len(chosen) != SIZE:
        raise ValueError("Insufficient distinct fresh prompts")
    return {
        "revision": PARQUET_REV,
        "source_shard": 4,
        "shards_sha256": SOURCES,
        "seed": SEED,
        "prompts": chosen,
    }


def prepare():
    from write import active_recipe

    manifest = ART / "prompts.json"
    path = ART / "freeze.json"
    dump(manifest, sample())
    if path.exists():
        return frozen()
    previous = PREVIOUS / "release.json"
    pointer = read(HERE / "active.json")
    recipe = active_recipe()
    if HERE / pointer["evaluation"] != previous or recipe["mode"] != REPAIR:
        raise ValueError("The current Writer differs from the intended control")
    spec = read(PREVIOUS / "settings.json")
    models = model_settings(recipe)
    if models != spec["models"]:
        raise ValueError("Writing or reading settings differ from the released recipe")
    reader = read(ROOT / "judge" / "writer-judge.json")
    release = ROOT / "judge" / reader["release"]
    if (
        file_digest(release) != reader["sha256"]
        or reader["sha256"] != spec["judge_release_sha256"]
    ):
        raise ValueError("The active Judge differs from the tested reading instrument")
    load_release(release)
    previous_brief = read(PREVIOUS / "drafting" / "freeze.json")["brief"]
    briefs = {arm: writing_brief(arm) for arm in ARMS}
    if previous_brief != briefs[MODE]:
        raise ValueError("The treatment differs from the first-draft evidence")
    tracked = (
        *RUNTIME,
        *spec["instructions_sha256"],
        "writer/premise-stakes.md",
        "writer/recipe.json",
    )
    record = {
        "recorded_utc": now(),
        "size": SIZE,
        "arms": list(ARMS),
        "briefs": briefs,
        "recipe": recipe,
        "models": models,
        "judge_release": spec["judge_release"],
        "judge_release_sha256": reader["sha256"],
        "baseline": previous.relative_to(HERE).as_posix(),
        "baseline_sha256": pointer["sha256"],
        "files": {n: file_digest(ROOT / n) for n in tracked},
        "prompts_sha256": file_digest(manifest),
        "protocol_sha256": file_digest(ART / "PROTOCOL.md"),
        "plain_positive_p_below": 0.05,
        "judge_net_above": 0,
    }
    dump(path, record)
    return frozen()


def frozen():
    spec = read(ART / "freeze.json")
    files = {ROOT / n: sha for n, sha in spec["files"].items()}
    # Verify the acquisition code under its original manifest keys.
    files[HERE / "premise_writer.py"] = files.pop(HERE / "brief_writer.py")
    files[HERE / "acquisition" / "stakes_trial_2026_11_27.py"] = files.pop(HERE / "stakes_trial.py")
    files.update(
        {
            ART / "PROTOCOL.md": spec["protocol_sha256"],
            ART / "prompts.json": spec["prompts_sha256"],
            HERE / spec["baseline"]: spec["baseline_sha256"],
            ROOT / spec["judge_release"]: spec["judge_release_sha256"],
        }
    )
    for path, sha in files.items():
        if file_digest(path) != sha:
            raise ValueError(f"Frozen trial input differs at {path}")
    if spec["briefs"] != {a: writing_brief(a) for a in ARMS} or spec["size"] != SIZE:
        raise ValueError("Frozen Writer brief or sample size differs")
    return spec


def prompts():
    rows = read(ART / "prompts.json")["prompts"]
    if (
        len(rows) != SIZE
        or len({r["id"] for r in rows}) != SIZE
        or any(digest(r["prompt"]) != r["sha256"] for r in rows)
    ):
        raise ValueError("The paired prompts differ from the fixed cohort")
    return {r["id"]: r["prompt"] for r in rows}


def run_part(arm, number, group, spec, jobs, cache, live):
    directory = ART / arm / "production" / f"part-{number:02d}"
    if arm == "current":
        result = write_versions(
            group,
            directory,
            cache,
            spec["recipe"],
            spec["models"],
            [REPAIR],
            jobs,
            live,
        )[REPAIR]
        if not live:
            parity = write_with_brief(
                group,
                directory,
                cache,
                spec["recipe"],
                spec["models"],
                arm,
                jobs,
                False,
            )
            if parity != result:
                raise ValueError(
                    "Configurable Writer differs from the released control on the same responses"
                )
        return result
    return write_with_brief(
        group, directory, cache, spec["recipe"], spec["models"], arm, jobs, live
    )


def trial(jobs, workers, live):
    spec, broad = frozen(), prompts()
    blocks = partitions(broad)
    tasks = [(arm, idx) for idx in range(len(blocks)) for arm in ARMS]

    def assemble(cache):
        def one(task):
            arm, idx = task
            print(f"{arm} part {idx + 1}/{len(blocks)}", flush=True)
            return run_part(arm, idx + 1, blocks[idx], spec, jobs, cache / arm, live)

        parts = parallel("Production groups", workers, tasks, one)
        return {
            a: {
                p: s
                for key, rows in parts.items()
                if key[0] == a
                for p, s in rows.items()
            }
            for a in ARMS
        }

    if live:
        outputs = assemble(WORK)
        archive(ART, outputs)
        for arm in ARMS:
            archive_calls(ART / arm / "writer-responses.zip", WORK / arm, [REPAIR])
    else:
        outputs = archived(ART)
        with tempfile.TemporaryDirectory(prefix="full-writer-replay-") as folder:
            cache = Path(folder)
            for arm in ARMS:
                restore_calls(ART / arm / "writer-responses.zip", cache / arm, [REPAIR])
            if assemble(cache) != outputs:
                raise ValueError(
                    "The raw requests and readings did not reproduce all final stories"
                )
    summary = read_comparison(
        broad, outputs, MODE, spec, ART / "comparison", jobs * workers, live
    )
    dump(
        ART / "terms.json",
        {
            "prompts": terms(broad),
            **{a: terms(stories) for a, stories in outputs.items()},
        },
    )
    if summary["prompts"] != SIZE or set(summary["per_prompt"]) != set(broad):
        raise ValueError("Final readings do not cover the full cohort")
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "run", "replay", "resample"))
    parser.add_argument(
        "--jobs", type=int, default=8, help="Concurrent calls per production group"
    )
    parser.add_argument(
        "--workers", type=int, default=4, help="Concurrent arm and prompt groups"
    )
    args = parser.parse_args()
    if args.jobs < 1 or args.workers < 1:
        parser.error("Concurrency must be positive")
    if args.action == "prepare":
        print("Frozen", prepare()["size"], "fresh paired prompts")
    elif args.action == "resample":
        if sample() != read(ART / "prompts.json"):
            raise ValueError("Source sampling does not reproduce the manifest")
        print("Full source sample and exclusions verified")
    else:
        trial(args.jobs, args.workers, args.action == "run")
