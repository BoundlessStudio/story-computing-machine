"""Read Writer variants blind and make the same comparisons replayable."""

import tempfile
from pathlib import Path, PurePosixPath
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from engine import ROOT, digest, dump, read
from field_reader import replay_evidence
from rank_pairs import legacy
from scipy.stats import binomtest
from top1 import TRAITS, parse
from writer_judge import (
    draft_text,
    file_digest,
    identify,
    input_key,
    judge,
    load_release,
)
from writer_tuning import comparison, summarize


def write_zip(location, entries):
    if not location.is_file():
        with tempfile.TemporaryDirectory(dir=location.parent, prefix=".pending-") as folder:
            temp = Path(folder) / location.name
            with ZipFile(temp, "w") as bundle:
                for name, data in entries.items():
                    entry = ZipInfo(name)
                    entry.compress_type = ZIP_DEFLATED
                    bundle.writestr(entry, data)
            temp.replace(location)
    with ZipFile(location) as bundle:
        if sorted(bundle.namelist()) != sorted(entries) or any(
            bundle.read(n) != v for n, v in entries.items()
        ):
            raise ValueError(f"Archive differs from the supplied evidence at {location}")


def archive(directory, versions):
    expected = {mode: {pid: digest(text) for pid, text in rows.items()} for mode, rows in versions.items()}
    dump(directory / "story-hashes.json", expected)
    write_zip(
        directory / "stories.zip",
        {f"{mode}/{pid}.md": s.encode("utf-8") for mode, rows in versions.items() for pid, s in rows.items()},
    )
    if archived(directory) != versions:
        raise ValueError("The archived Writer drafts differ from the generated comparison")


def archived(directory):
    expected = read(directory / "story-hashes.json")
    outputs = {mode: {} for mode in expected}
    with ZipFile(directory / "stories.zip") as bundle:
        filenames = [f"{mode}/{pid}.md" for mode, rows in expected.items() for pid in rows]
        if sorted(bundle.namelist()) != sorted(filenames):
            raise ValueError("Unexpected, omitted or duplicate story archive entries")
        for mode, rows in expected.items():
            for pid, sha in rows.items():
                text = bundle.read(f"{mode}/{pid}.md").decode("utf-8")
                if digest(text) != sha:
                    raise ValueError(f"Archived {mode} story differs on {pid}")
                outputs[mode][pid] = text
    return outputs


def archive_calls(location, cache, modes):
    folders = [cache / "generation", *(cache / "revisions" / name for name in modes)]
    entries = {
        file.relative_to(cache).as_posix(): file.read_bytes()
        for folder in folders
        for file in sorted(folder.glob("*.json"))
    }
    write_zip(location, entries)


def restore_calls(location, cache, modes):
    scopes = {("generation",), *(("revisions", mode) for mode in modes)}
    with ZipFile(location) as bundle:
        names = bundle.namelist()
        if len(names) != len(set(names)):
            raise ValueError("Repeated raw Writer response")
        for name in names:
            path = PurePosixPath(name)
            if (
                path.parts[:-1] not in scopes
                or path.suffix != ".json"
                or not path.stem.replace("-", "").isalnum()
            ):
                raise ValueError("Unexpected path in the Writer response archive")
            target = cache.joinpath(*path.parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(bundle.read(name))


def comparative_traits(path, labels):
    readings = {}
    for batch in sorted(path.glob("batch-*.json")):
        record = read(batch)
        tasks = record["tasks"]
        if tasks[0]["arm"] != "judge":
            continue
        for task, row in zip(tasks, parse(record["raw"], len(tasks), "judge"), strict=True):
            pid, order = task["pid"], task["order"]
            readings[pid, order] = {
                name: None if side == "same" else labels[pid][task["sides"][side == "two"]]
                for name, side in row["traits"].items()
            }
    return readings


def positive_p(stats):
    n = stats["challenger"] + stats["incumbent"]
    return binomtest(stats["challenger"], n, p=0.5, alternative="greater").pvalue if n else 1.0


def read_comparison(prompts, versions, mode, spec, directory, jobs, live):
    release = ROOT / spec["judge_release"]
    if file_digest(release) != spec["judge_release_sha256"]:
        raise ValueError("The frozen reading release differs")
    judge_spec = load_release(release)
    runs = ("current", mode)
    payload, labels = {}, {}
    for pid, prompt in prompts.items():
        drafts = [(name, draft_text(versions[name][pid])) for name in runs]
        stories, labels[pid] = identify(drafts)
        payload[pid] = {"prompt": prompt, "stories": stories}
    comparable = {p: data for p, data in payload.items() if len(set(data["stories"].values())) == 2}
    dump(
        directory / "draft-key.json",
        {
            "labels": labels,
            "inputs": input_key(payload),
            "identical": [p for p in payload if p not in comparable],
        },
    )
    judgments, histories, baselines = {}, {}, {}
    if comparable:
        judgments = judge(comparable, directory, judge_spec, replay=not live, jobs=jobs)
        histories = replay_evidence(
            {p: v["stories"] for p, v in input_key(comparable).items()}, directory, comparable
        )
        baselines = legacy(directory / "incumbent" / "pair", comparable, False, 1)
    summary = summarize(payload, labels, judgments, histories, baselines, runs)
    marks = comparative_traits(directory / "incumbent" / "pair" / "pair-ballots", labels)
    if set(marks) != {(p, i) for p in comparable for i in (1, 2)}:
        raise ValueError("The seven-question feature ballots are incomplete")
    for pid, row in summary["per_prompt"].items():
        first, second = (marks.get((pid, i), dict.fromkeys(TRAITS)) for i in (1, 2))
        row["seven_question_traits"] = {t: first[t] if first[t] == second[t] else None for t in TRAITS}
    summary["seven_question_traits"] = {
        t: comparison([row["seven_question_traits"][t] for row in summary["per_prompt"].values()], runs)
        for t in TRAITS
    }
    summary.update(
        prompts=len(prompts),
        identical=len(prompts) - len(comparable),
        challenger=mode,
        plain_positive_p=positive_p(summary["readers"]["plain"]),
    )
    dump(directory / "tuning.json", summary)
    overview = {
        k: (row["incumbent"], row["challenger"], row["unresolved"]) for k, row in summary["readers"].items()
    }
    print(mode, "incumbent / challenger / unresolved", overview, flush=True)
    return summary
