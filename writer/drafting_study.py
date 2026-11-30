"""Test a focused change to the first-draft brief on matched prompts."""

import argparse
import json
import re
from zipfile import ZipFile

from compare import archive, archived, read_comparison, write_zip
from engine import (
    HERE,
    OPENING,
    WRITER_SYSTEM,
    call,
    digest,
    draft,
    dump,
    parallel,
    story,
)
from study import ART, WORK, draw, prompts_of, settings
from writer_judge import file_digest

MODE = "premise-stakes"
OUT = ART / "drafting"
OLD = "He wants it to be about something big, with real danger and something that costs, and not a household errand."
MARKS = {"water": r"\bwater\b", "river": r"\briver\b", "flood": r"\bflood\w*\b"}


def chosen(split):
    prompts = prompts_of(split)
    pids = sorted(prompts, key=lambda p: draw(MODE, p))[:40]
    return {p: prompts[p] for p in pids}


def freeze():
    source = (HERE / "brief.md").read_text(encoding="utf-8").strip()
    if source.count(OLD) != 1:
        raise ValueError("The stakes sentence differs from the incumbent brief")
    brief = source.replace(OLD, (HERE / "premise-stakes.md").read_text(encoding="utf-8").strip())
    packet = {
        "brief": brief,
        "source_brief_sha256": digest(source),
        "protocol_sha256": file_digest(OUT / "PROTOCOL.md"),
        "settings_sha256": file_digest(ART / "settings.json"),
        "implementation_sha256": file_digest(HERE / "drafting_study.py"),
        "prompts": {s: {p: digest(t) for p, t in chosen(s).items()} for s in ("development", "confirmation")},
    }
    dump(OUT / "freeze.json", packet)
    return packet


def terms(stories):
    return {
        name: sum(bool(re.search(pattern, text, re.IGNORECASE)) for text in stories.values())
        for name, pattern in MARKS.items()
    }


def check_responses(path, prompts, versions, packet, spec):
    incumbent = (HERE / "brief.md").read_text(encoding="utf-8").strip()
    with ZipFile(path) as bundle:
        expected = sorted(f"{name}/{p}.json" for name in versions for p in prompts)
        if sorted(bundle.namelist()) != expected:
            raise ValueError("The drafting experiment response archive differs")
        for name, rows in versions.items():
            brief = incumbent if name == "current" else packet["brief"]
            for p, text in rows.items():
                record = json.loads(bundle.read(f"{name}/{p}.json"))
                message = f"{WRITER_SYSTEM}\n\n{OPENING}\n\n{brief}\n\nWriting prompt\n{prompts[p]}\n"
                if (
                    digest(message) != record["request_sha256"]
                    or story(record["raw"]) != text
                    or record["models"] != [spec["models"]["writer"]["model"]]
                    or record["tool_events"] != 0
                ):
                    raise ValueError(f"Draft request or response differs for {p} and {name}")


def run(split, jobs, live):
    packet = freeze()
    spec = settings()
    prompts = chosen(split)
    folder = OUT / split
    raw = WORK / "drafting" / split
    if live:
        current = draft(prompts, [1], WORK / split / "generation", spec["models"], jobs, False)

        def make(p):
            message = f"{OPENING}\n\n{packet['brief']}\n\nWriting prompt\n{prompts[p]}\n"
            return call(raw / f"{p}.json", spec["models"]["writer"], message, WRITER_SYSTEM, story)

        versions = {
            "current": {p: rows["d1"] for p, rows in current.items()},
            MODE: parallel(MODE, jobs, list(prompts), make),
        }
        archive(folder, versions)
        write_zip(
            folder / "writer-responses.zip",
            {
                f"{arm}/{p}.json": path.read_bytes()
                for p in prompts
                for arm, path in (
                    ("current", WORK / split / "generation" / f"{p}-draft-1.json"),
                    (MODE, raw / f"{p}.json"),
                )
            },
        )
    else:
        versions = archived(folder)
    check_responses(folder / "writer-responses.zip", prompts, versions, packet, spec)
    metrics = {"prompt": terms(prompts), **{arm: terms(rows) for arm, rows in versions.items()}}
    dump(folder / "terms.json", metrics)
    print(split, "terms", metrics, flush=True)
    return read_comparison(prompts, versions, MODE, spec, folder / "comparison", jobs, live)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("run", "replay"))
    parser.add_argument("--split", choices=("development", "confirmation"), required=True)
    parser.add_argument("--jobs", type=int, default=16)
    args = parser.parse_args()
    run(args.split, args.jobs, args.action == "run")
