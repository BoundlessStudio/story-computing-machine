"""Sample public prompts and run the preregistered blind Writer comparison."""

import argparse
import hashlib
import sqlite3
import tempfile
from pathlib import Path

from engine import HERE, ROOT, digest, draft, dump, model_settings, now, read
from rank_data import ART as JUDGE_EVIDENCE
from rank_data import DB, HASHES, WP, partition
from top1_sample import ART as EARLIER_EVIDENCE
from top1_sample import CACHE, PARQUET_REV, corpus, normalized, title
from writer_judge import file_digest

ART = HERE / "evaluations" / "writer-2026-11-27"
WORK = ROOT / "tmp" / "writer-tuning-2026-11-27"
SEED = "scm-writer-tuning-v1"
SHARDS = {
    "development": (3, HASHES[3]),
    "confirmation": (4, "8a80e44e02bfb9e63ec847331e30ebc5183077d94dffd45fbc4fc18b15affb3c"),
}
INSTRUCTIONS = (
    "writer/brief.md",
    "writer/causal-repair.md",
    "writer/payoff.md",
    "judge/reader-notes.md",
    "judge/check-figures.md",
    "judge/repair-lost.md",
)


def draw(*parts):
    return digest("\n".join((SEED, *map(str, parts))))


def candidates(split):
    from pyarrow.parquet import ParquetFile

    shard, sha = SHARDS[split]
    path = CACHE / f"shard-{shard}.parquet"
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != sha:
            raise ValueError(f"Source shard {shard} differs")
    columns = ["post_title", "post_text", "post_scores"]
    index = 0
    options, titles = [], set()
    for batch in ParquetFile(path).iter_batches(batch_size=1024, columns=columns):
        for r in batch.to_pylist():
            pid = f"s{shard}-{index:06d}"
            index += 1
            full_title = r["post_title"] or ""
            key = normalized(full_title)
            if key:
                titles.add(key)
            if (
                not key
                or (r["post_scores"] or 0) < 100
                or not WP.match(full_title)
                or partition(pid) == "sealed"
            ):
                continue
            body, _ = corpus.prompt_body(r["post_text"])
            heading = title(full_title)
            prompt = heading + ("\n\n" + body if body else "")
            options.append((draw(split, pid), key, {"id": pid, "prompt": prompt, "sha256": digest(prompt)}))
    return sorted(options), titles


def settings():
    spec = read(ART / "settings.json")
    for name, sha in spec["instructions_sha256"].items():
        if file_digest(ROOT / name) != sha:
            raise ValueError(f"Writing instructions differ at {name}")
    if file_digest(ART / "PROTOCOL.md") != spec["protocol_sha256"]:
        raise ValueError("Writer study protocol differs")
    return spec


def prepare():
    recipe = read(HERE / "recipe.json")
    pointer = ROOT / "judge" / "writer-judge.json"
    release = read(pointer)
    release_path = ROOT / "judge" / release["release"]
    if file_digest(release_path) != release["sha256"]:
        raise ValueError("The active Judge differs from its release pointer")
    dump(
        ART / "settings.json",
        {
            "recipe": recipe,
            "models": model_settings(recipe),
            "judge_release": release_path.relative_to(ROOT).as_posix(),
            "judge_release_sha256": release["sha256"],
            "instructions_sha256": {n: file_digest(ROOT / n) for n in INSTRUCTIONS},
            "protocol_sha256": file_digest(ART / "PROTOCOL.md"),
        },
    )
    with sqlite3.connect(DB) as con:
        blocked = {r[0] for r in con.execute("SELECT title_key FROM source_titles")}
    for path in (
        EARLIER_EVIDENCE / "manifest.json",
        JUDGE_EVIDENCE / "confirm" / "manifest.json",
        JUDGE_EVIDENCE / "confirm-fusion" / "manifest.json",
    ):
        blocked.update(normalized(row["title"]) for row in read(path)["prompts"])
    for split, (shard, sha) in SHARDS.items():
        options, titles = candidates(split)
        chosen = []
        for _, key, row in options:
            if key not in blocked:
                chosen.append(row)
                blocked.add(key)
            if len(chosen) == 80:
                break
        if len(chosen) != 80:
            raise ValueError(f"Only {len(chosen)} distinct {split} prompts")
        blocked.update(titles)
        dump(
            ART / split / "prompts.json",
            {
                "source_revision": PARQUET_REV,
                "source_shard": shard,
                "source_sha256": sha,
                "seed": SEED,
                "prompts": chosen,
            },
        )
        print(f"Selected {len(chosen)} {split} prompts", flush=True)


def prompts_of(split):
    rows = read(ART / split / "prompts.json")["prompts"]
    if (
        len(rows) != 80
        or len({r["id"] for r in rows}) != len(rows)
        or any(digest(r["prompt"]) != r["sha256"] for r in rows)
    ):
        raise ValueError(f"The {split} prompt manifest differs")
    return {r["id"]: r["prompt"] for r in rows}


def initial(split, jobs):
    spec = settings()
    return draft(
        prompts_of(split),
        range(1, spec["recipe"]["initial_drafts"] + 1),
        WORK / split / "generation",
        spec["models"],
        jobs,
    )


def partitions(prompts):
    rows = list(prompts.items())
    return [dict(rows[i : i + 20]) for i in range(0, len(rows), 20)]


def production(split, part, prompts, modes, spec, jobs, cache=None, live=True):
    from flow import write_versions

    folder = ART / split / "production" / f"part-{part:02d}"
    return write_versions(
        prompts, folder, cache or WORK / split, spec["recipe"], spec["models"], modes, jobs, live
    )


def prime(split, part, jobs):
    modes = ["current", "causal-repair", "payoff"] if split == "development" else ["current"]
    prompts = partitions(prompts_of(split))
    if not 1 <= part <= len(prompts):
        raise ValueError("Choose a valid production part")
    return production(split, part, prompts[part - 1], modes, settings(), jobs)


def development_decision():
    scores = {}
    for mode in ("causal-repair", "payoff"):
        path = ART / "development" / mode / "tuning.json"
        stats = read(path)["readers"]
        scores[mode] = {
            "plain": stats["plain"]["net_challenger_preference"],
            "judge": stats["judge"]["net_challenger_preference"],
            "evidence_sha256": file_digest(path),
        }
    eligible = [m for m, r in scores.items() if r["plain"] > 0 and r["judge"] > 0]
    selected = (
        min(eligible, key=lambda m: (-scores[m]["plain"], -scores[m]["judge"], m)) if eligible else None
    )
    files = ("engine.py", "flow.py", "compare.py", "study.py")
    freeze = {
        "selected": selected,
        "scores": scores,
        "settings_sha256": file_digest(ART / "settings.json"),
        "confirmation_prompts_sha256": file_digest(ART / "confirmation" / "prompts.json"),
        "runtime_sha256": {name: file_digest(HERE / name) for name in files},
    }
    path = ART / "development" / "decision.json"
    freeze["recorded_utc"] = read(path)["recorded_utc"] if path.is_file() else now()
    dump(path, freeze)
    print("Development choice", selected or "current", scores, flush=True)
    return freeze


def run_test(split, jobs, live=True):
    from compare import archive, archive_calls, archived, read_comparison, restore_calls

    spec = settings()
    modes = ["causal-repair", "payoff"]
    if split == "confirmation":
        freeze = development_decision()
        if freeze["selected"] is None:
            raise ValueError("The development ballots did not qualify a change for confirmation")
        modes = [freeze["selected"]]
    cohort = ART / split
    prompts = prompts_of(split)
    variants = ["current", *modes]
    calls = cohort / "writer-responses.zip"

    def assemble(cache):
        versions = {mode: {} for mode in variants}
        for index, group in enumerate(partitions(prompts), start=1):
            chunk = production(split, index, group, variants, spec, jobs, cache, live)
            for mode, texts in chunk.items():
                versions[mode].update(texts)
        return versions

    if live:
        versions = assemble(WORK / split)
        archive(cohort, versions)
        archive_calls(calls, WORK / split, variants)
    else:
        with tempfile.TemporaryDirectory(prefix="writer-study-replay-") as folder:
            cache = Path(folder)
            restore_calls(calls, cache, variants)
            versions = assemble(cache)
        if versions != archived(cohort):
            raise ValueError("The recorded Writer pipeline did not reproduce the final stories")
    for mode in modes:
        read_comparison(prompts, versions, mode, spec, cohort / mode, jobs, live)
    if split == "development":
        development_decision()


def publish():
    freeze = development_decision()
    mode = freeze["selected"]
    outcome = {
        "mode": "current",
        "development_sha256": file_digest(ART / "development" / "decision.json"),
        "recipe_sha256": file_digest(HERE / "recipe.json"),
    }
    if mode:
        path = ART / "confirmation" / mode / "tuning.json"
        summary = read(path)
        if summary["challenger"] != mode or summary["prompts"] != len(prompts_of("confirmation")):
            raise ValueError("Confirmation differs from the frozen comparison")
        outcome["confirmation_sha256"] = file_digest(path)
        if (
            summary["plain_positive_p"] < 0.05
            and summary["readers"]["judge"]["net_challenger_preference"] > 0
        ):
            outcome["mode"] = mode
    target = ART / "release.json"
    dump(target, outcome)
    dump(
        HERE / "active.json",
        {"evaluation": target.relative_to(HERE).as_posix(), "sha256": file_digest(target)},
    )
    print("Writer mode", outcome["mode"], flush=True)


def checksums(verify):
    root = ART / "EVIDENCE.sha256"
    files = sorted(
        p
        for p in ART.rglob("*")
        if p.is_file()
        and p.suffix in (".json", ".md", ".zip")
        and not any(n.startswith(".pending-") for n in p.parts)
    )
    text = "".join(f"{file_digest(p)}  {p.relative_to(ART).as_posix()}\n" for p in files)
    if verify or root.is_file():
        if root.read_text(encoding="utf-8") != text:
            raise ValueError("The evidence inventory changed")
    else:
        root.write_text(text, encoding="utf-8", newline="\n")
    print(f"{len(files)} evidence files {'verified' if verify else 'sealed'}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "action", choices=("prepare", "draft", "prime", "compare", "replay", "publish", "seal", "verify")
    )
    parser.add_argument("--split", choices=SHARDS, default="development")
    parser.add_argument("--jobs", type=int, default=16)
    parser.add_argument("--part", type=int, default=1)
    args = parser.parse_args()
    if args.action == "prepare":
        prepare()
    elif args.action == "draft":
        initial(args.split, args.jobs)
    elif args.action == "prime":
        prime(args.split, args.part, args.jobs)
    elif args.action in ("compare", "replay"):
        run_test(args.split, args.jobs, args.action == "compare")
    elif args.action == "publish":
        publish()
    else:
        checksums(args.action == "verify")
