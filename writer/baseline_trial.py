"""Benchmark the released full Writer against independent single drafts and minimal repair."""

import argparse
import math
import time
from pathlib import Path
from tempfile import TemporaryDirectory

from brief_writer import MODE, REPAIR, write_with_brief, writing_brief
from compare import archive, archive_calls, archived, restore_calls
from engine import (
    HERE,
    OPENING,
    ROOT,
    WRITER_SYSTEM,
    call,
    digest,
    dump,
    model_settings,
    now,
    parallel,
    read,
    story,
)
from flow import revise
from evidence_inventory import all_evidence, check_inventory, evidence_digest
from paired_reader import RETRYABLE, input_keys, pair, read_pairs
from rank_data import ART as JUDGE_ART
from rank_data import HASHES, partition
from stakes_trial import ART as STAKES_ART
from study import ART as PRIOR_ART
from study import SHARDS, candidates
from top1 import TRAITS
from top1_sample import CACHE, PARQUET_REV, normalized
from write import active_recipe
from writer_tuning import comparison
from scipy.stats import binomtest

ART = HERE / "evaluations" / "baseline-2026-11-28"
WORK = ROOT / "tmp" / "writer-baseline-2026-11-28"
SIZE = 96
BLOCK = 12
SEED = "scm-full-writer-plain-baseline-2026-11-28-v1"
FULL = "full-writer"
SINGLES = ("single-plain", "single-brief")
MINIMAL = "minimal-repair"
READERS = ("plain", "judge")
CONTROLS = (*SINGLES, MINIMAL)
INSTRUCTIONS = (
    "writer/brief.md",
    "writer/premise-stakes.md",
    "writer/causal-repair.md",
    "judge/repair-lost.md",
    "judge/reader-notes.md",
    "judge/check-figures.md",
    "judge/judge-0.md",
    "judge/judge-8.md",
)
RUNTIME = (
    "writer/baseline_trial.py",
    "writer/engine.py",
    "writer/flow.py",
    "writer/brief_writer.py",
    "writer/compare.py",
    "judge/paired_reader.py",
    "judge/top1.py",
    "judge/reader_backend.py",
    "judge/writer_tuning.py",
)


def draw(*parts):
    return digest("\n".join((SEED, *parts)))


def sample():
    from pyarrow.parquet import ParquetFile

    prior = read(STAKES_ART / "prompts.json")["prompts"]
    prior += [
        r for s in ("development", "confirmation") for r in read(PRIOR_ART / s / "prompts.json")["prompts"]
    ]
    ids = {r["id"] for r in prior}
    blocked = {normalized(r["prompt"].split("\n\n")[0]) for r in prior}
    hashes = {r["sha256"] for r in prior}
    for folder in ("arena", "arena-replication", "personal"):
        hashes.update(r["prompt_sha256"] for r in read(JUDGE_ART / folder / "manifest.json")["prompts"])
    for path in (ROOT / "stories").glob("*/prompt.md"):
        for paragraph in path.read_text(encoding="utf-8-sig").split("## Later direction")[0].split("\n\n"):
            blocked.add(normalized(paragraph.strip().lstrip("> ")))
    for shard, expected in enumerate([*HASHES, SHARDS["confirmation"][1]]):
        source = CACHE / f"shard-{shard}.parquet"
        if evidence_digest(source) != expected:
            raise ValueError(f"Source shard {shard} differs from its pinned digest")
        offset = 0
        for b in ParquetFile(source).iter_batches(columns=["post_title"]):
            for title in b.column(0).to_pylist():
                if shard < 4 or partition(f"s4-{offset:06d}") == "sealed":
                    blocked.add(normalized(title))
                offset += 1
    options, _ = candidates("confirmation")
    chosen = []
    for _, key, row in sorted(options, key=lambda x: draw(x[2]["id"])):
        if key in blocked or row["id"] in ids or row["sha256"] in hashes:
            continue
        blocked.add(key)
        hashes.add(row["sha256"])
        chosen.append(row)
        if len(chosen) == SIZE:
            break
    if len(chosen) != SIZE:
        raise ValueError("Insufficient unused prompt IDs and titles")
    return {"source_revision": PARQUET_REV, "source_shard": 4, "seed": SEED, "prompts": chosen}


def frozen():
    spec = read(ART / "freeze.json")
    for name, sha in spec["files"].items():
        source = ROOT / name
        if name == "writer/baseline_trial.py":
            source = ART / "acquisition-baseline_trial.py"
        elif name == "writer/brief_writer.py":
            source = HERE / "premise_writer.py"
        if evidence_digest(source) != sha:
            raise ValueError(f"Frozen Writer comparison input differs: {name}")
    rows = read(ART / "prompts.json")["prompts"]
    prompts = {r["id"]: r["prompt"] for r in rows}
    if len(rows) != SIZE or len(prompts) != SIZE or any(r["sha256"] != digest(r["prompt"]) for r in rows):
        raise ValueError("The Writer prompt manifest is incomplete")
    return spec, prompts


def prepare():
    path = ART / "freeze.json"
    if not path.exists():
        recipe = active_recipe()
        if recipe["brief"] != MODE or recipe["mode"] != REPAIR:
            raise ValueError("The current Writer release changed")
        dump(ART / "prompts.json", sample())
        active = HERE / read(HERE / "active.json")["evaluation"]
        files = [ROOT / n for n in (*INSTRUCTIONS, *RUNTIME)]
        files += [active, HERE / "recipe.json", ART / "PROTOCOL.md", ART / "prompts.json"]
        original = ART / "acquisition-baseline_trial.py"
        source = HERE / "baseline_trial.py"
        if not original.exists():
            with original.open("x", encoding="utf-8", newline="\n") as output:
                output.write(source.read_text(encoding="utf-8"))
        if evidence_digest(original) != evidence_digest(source):
            raise ValueError("The acquisition source changed before the freeze")
        packet = {
            "recorded_utc": now(),
            "recipe": recipe,
            "models": model_settings(recipe),
            "brief": writing_brief(MODE),
            "size": SIZE,
            "personal_prompts": 3,
            "files": {p.relative_to(ROOT).as_posix(): evidence_digest(p) for p in files},
        }
        dump(path, packet)
    print(f"Frozen {len(frozen()[1])} matched public prompts")


def single_versions(prompts, spec, cache, jobs, live):
    def generate(key):
        arm, pid = key
        opening = OPENING if arm == SINGLES[0] else f"{OPENING}\n\n{spec['brief']}"
        prompt = f"{opening}\n\nWriting prompt\n{prompts[pid]}\n"
        return call(
            cache / arm / "generation" / f"{pid}-single.json",
            spec["models"]["writer"],
            prompt,
            WRITER_SYSTEM,
            story,
            live,
        )

    values = parallel("Independent single drafts", jobs, [(a, p) for p in prompts for a in SINGLES], generate)
    return {a: {p: values[a, p] for p in prompts} for a in SINGLES}


def retry(job):
    for attempt in range(5):
        try:
            return job()
        except (ValueError, RuntimeError) as exc:
            phrases = (*RETRYABLE, "reading ids differ", "invalid observation list or glad rating")
            if attempt == 4 or not any(word in str(exc).casefold() for word in phrases):
                raise
            print(f"Retrying an incomplete stage ({exc})", flush=True)
            time.sleep(attempt + 1)


def pipeline(block, path, spec, cache, jobs, live):
    full = write_with_brief(block, path, cache, spec["recipe"], spec["models"], MODE, jobs, live)
    selection = read(path / "selection/selection.json")["selected"]
    notes = read(path / "observations/observations.json")
    draft = {}
    for pid, row in selection.items():
        response = cache / "generation" / f"{pid}-draft-{row['draft'][1:]}.json"
        draft[pid] = story(read(response)["raw"])
        if digest(draft[pid]) != row["sha256"]:
            raise ValueError(f"Selected draft differs for {pid}")
    minimal = revise("current", block, draft, notes, cache / "revisions/current", spec["models"], jobs, live)
    return {FULL: full, MINIMAL: minimal}


def blocks(prompts):
    entries = list(prompts.items())
    return [dict(entries[start : start + BLOCK]) for start in range(0, len(entries), BLOCK)]


def production(prompts, spec, cache, jobs, workers, live):
    groups = dict(enumerate(blocks(prompts), start=1))

    def group(number):
        path = ART / "production" / f"part-{number:02d}"

        def write_group():
            return pipeline(groups[number], path, spec, cache / FULL, jobs, live)

        return retry(write_group) if live else write_group()

    # The singles are independent and use separate request caches from the full Writer.
    pieces = parallel("Full Writer blocks", workers, list(groups), group)
    outputs = {
        a: {p: text for piece in pieces.values() for p, text in piece[a].items()} for a in (FULL, MINIMAL)
    }
    outputs.update(single_versions(prompts, spec, cache, jobs * workers, live))
    return outputs


def materialize(spec, prompts, jobs, workers, live):
    archives = {a: ART / "responses" / f"{a}.zip" for a in (FULL, *SINGLES)}
    attached = {FULL: (REPAIR, "current"), **{a: () for a in SINGLES}}
    if live:
        versions = production(prompts, spec, WORK, jobs, workers, True)
        archive(ART, versions)
        for arm, path in archives.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            archive_calls(path, WORK / arm, attached[arm])
    else:
        with TemporaryDirectory(prefix="writer-proof-") as folder:
            cache = Path(folder)
            for arm, path in archives.items():
                restore_calls(path, cache / arm, attached[arm])
            versions = production(prompts, spec, cache, jobs, workers, False)
        if versions != archived(ART):
            raise ValueError("Offline production did not reproduce every final story")
    return versions


def scored(prompts, versions, other, spec, jobs, live):
    directory = ART / "comparison" / other
    data, key, neutral = {}, {}, []
    for p, prompt in prompts.items():
        row, key[p] = pair(prompt, {a: versions[a][p] for a in (other, FULL)})
        if len(set(row["stories"].values())) == 1:
            neutral.append(p)
        else:
            data[p] = row
    dump(directory / "draft-key.json", {"labels": key, "identical": neutral})
    ballots = {}
    if data:
        ballots = read_pairs(
            directory,
            input_keys(data),
            data,
            arms=READERS,
            live=live,
            workers=jobs,
            backend=spec["models"]["reader"],
        )
    outcomes = {}
    for p in prompts:
        label = key[p]
        row = dict.fromkeys((*READERS, "both_readers"))
        row["traits"] = dict.fromkeys(TRAITS)
        row["order_1"], row["order_2"] = {}, {}
        if p in ballots:
            for arm, entries in ballots[p].items():
                row[arm] = label.get(entries["agreed"])
                row["order_1"][arm] = label[entries["choice"]]
                row["order_2"][arm] = label[entries["reverse"]]
            if row["plain"] == row["judge"]:
                row["both_readers"] = row["plain"]
            row["traits"] = {t: label.get(c) for t, c in ballots[p]["judge"]["traits"].items()}
        outcomes[p] = row
    readers = {
        a: comparison([r[a] for r in outcomes.values()], (other, FULL)) for a in (*READERS, "both_readers")
    }
    traits = {t: comparison([r["traits"][t] for r in outcomes.values()], (other, FULL)) for t in TRAITS}
    plain = readers["plain"]
    decisive = plain["challenger"] + plain["incumbent"]
    p = binomtest(plain["challenger"], decisive, alternative="greater").pvalue if decisive else 1.0
    report = {
        "control": other,
        "prompts": len(prompts),
        "identical": len(neutral),
        "plain_positive_p": p,
        "readers": readers,
        "traits": traits,
        "per_prompt": outcomes,
    }
    output = directory / "result.json"
    if live:
        dump(output, report)
    else:
        saved = read(output)
        for family in ("readers", "traits"):
            for name, stats in report[family].items():
                expected = saved[family][name]["net_exact95"]
                if not all(
                    math.isclose(a, b, abs_tol=1e-12, rel_tol=0)
                    for a, b in zip(stats["net_exact95"], expected, strict=True)
                ):
                    raise ValueError(f"The {family} confidence bounds changed for {name}")
                stats["net_exact95"] = expected
        if report != saved:
            raise ValueError(f"Replay results differ from {output}")
    print(
        other, {a: [v["challenger"], v["incumbent"], v["unresolved"]] for a, v in readers.items()}, flush=True
    )
    return report


def run(jobs, workers, live):
    if live and evidence_digest(ART / "acquisition-baseline_trial.py") != evidence_digest(HERE / "baseline_trial.py"):
        raise ValueError("The acquisition script is archived. Use replay to verify this completed comparison")
    spec, prompts = frozen()
    versions = materialize(spec, prompts, jobs, workers, live)
    results = {a: scored(prompts, versions, a, spec, max(1, jobs * workers), live) for a in CONTROLS}
    main = results[SINGLES[0]]
    dump(
        ART / "decision.json",
        {
            "full_beat_single_plain": main["plain_positive_p"] < 0.05
            and main["readers"]["judge"]["net_challenger_preference"] > 0,
            "results": {a: evidence_digest(ART / "comparison" / a / "result.json") for a in CONTROLS},
        },
    )
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "run", "replay", "seal", "verify"))
    parser.add_argument("--jobs", type=int, default=8)
    parser.add_argument("--workers", type=int, default=5)
    opt = parser.parse_args()
    if opt.jobs < 1 or opt.workers < 1:
        parser.error("Positive concurrency is required")
    if opt.action == "prepare":
        prepare()
    elif opt.action in ("run", "replay"):
        run(opt.jobs, opt.workers, opt.action == "run")
    else:
        print(
            f"{check_inventory(ART / 'EVIDENCE.sha256', all_evidence(ART), opt.action == 'verify')} evidence files checked"
        )


if __name__ == "__main__":
    main()
