"""Prepare and verify original generated pairs and Jamie's earlier, version-specific evidence."""

import argparse
import os
import shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from rank_data import ART, OLD, WORK, draw
from reader_backend import backend_settings, codex_read
from top1 import now, read
from top1_personal import historical_prose
from top1_sample import HERE, digest, dump

CASES = {"briefcase": "s1-006261", "dragons": "s2-032068"}
BRIEF = "Write an original, complete short story in reply to this public writing prompt. Make it a story someone would be glad to read through. Use your own approach. Return the story alone, without a title, notes, or commentary. For this reading packet, aim for around 350 words."
SYSTEM = "You are a fiction writer. Use only the supplied writing prompt, and no tools."


def historical():
    directory = OLD / "personal"
    packet = (directory / "READ.md").read_text(encoding="utf-8")
    human = read(directory / "human-ballot.json")
    if digest(packet) != human["packet_sha256"]:
        raise ValueError("Jamie's previously read packet differs")
    head, remainder = packet.split("\n## Draft A\n")
    a, remainder = remainder.split("\n## Draft B\n")
    b, _ = remainder.split("\n## Your ballot\n")
    data = {"machines": {"prompt": head.split("\n", 1)[1].strip(), "stories": {"A": a.strip(), "B": b.strip()}}}
    for name, row in read(directory / "historical-sources.json").items():
        _, path = row["A"]["git_ref"].split(":", 1)
        prompt = (HERE.parent / Path(path).with_name("prompt.md")).read_text(encoding="utf-8")
        prompt = next(line.removeprefix("[WP] ").strip() for line in prompt.splitlines() if "[WP]" in line)
        stories = {c: historical_prose(r["git_ref"]) for c, r in row.items()}
        if any(digest(s) != row[c]["judged_sha256"] for c, s in stories.items()):
            raise ValueError("Historical draft differs")
        data[name] = {"prompt": prompt, "stories": stories}
    return data


def prepare():
    public = read(WORK / "reader-fit" / "payloads.json")
    folder = ART / "personal"
    settings = backend_settings("astra")
    dump(folder / "writer-settings.json", {"system": SYSTEM, "brief": BRIEF, **settings})

    def generate(item):
        case, variant = item
        file = folder / "originals" / f"{case}-{variant}.json"
        if file.exists():
            return
        prompt = public[CASES[case]]["prompt"]
        message = BRIEF + "\n\n" + prompt
        started = now()
        response = codex_read(shutil.which("codex"), settings, message, SYSTEM, 240)
        if not response["raw"].strip():
            raise ValueError("Missing new story")
        dump(
            file,
            {
                "public_prompt_id": CASES[case],
                "request_sha256": digest(message),
                "started_utc": started,
                "finished_utc": now(),
                **response,
            },
        )

    with ThreadPoolExecutor(4) as pool:
        list(pool.map(generate, [(case, i) for case in CASES for i in range(2)]))
    payload = historical()
    for case, pid in CASES.items():
        stories = [read(folder / "originals" / f"{case}-{i}.json")["raw"].strip() for i in range(2)]
        stories.sort(key=lambda s: draw("personal-alias", case, digest(s)))
        if stories[0] == stories[1]:
            raise ValueError("Duplicate new drafts")
        prompt = public[pid]["prompt"]
        payload[case] = {"prompt": prompt, "stories": dict(zip(("A", "B"), stories))}
        packet = f"# Two stories\n\n{prompt}\n\n## A\n\n{stories[0]}\n\n## B\n\n{stories[1]}\n"
        path = folder / f"READ-{case}.md"
        if path.exists() and path.read_text(encoding="utf-8") != packet:
            raise ValueError("Existing personal packet differs")
        path.write_text(packet, encoding="utf-8", newline="\n")
    dump(WORK / "personal" / "payloads.json", payload)
    dump(
        folder / "manifest.json",
        {
            "prompts": [
                {
                    "prompt_id": p,
                    "prompt_sha256": digest(d["prompt"]),
                    "candidate_sha256": {c: digest(s) for c, s in d["stories"].items()},
                }
                for p, d in payload.items()
            ]
        },
    )


def seal_predictions():
    folder = ART / "personal"
    freeze = ART / "frozen.json"
    judgments = read(folder / "writer" / "judgments.json")
    baseline = read(ART / "astra" / "personal" / "baseline-pairs.json")
    records = {}
    for case in CASES:
        packet = folder / f"READ-{case}.md"
        records[case] = {
            "packet_sha256": digest(packet.read_text(encoding="utf-8")),
            "selected": judgments[case]["choice"],
            "qualified": judgments[case]["recommended"],
            "comparators": baseline[case],
        }
    path = folder / "pre-ballot.json"
    timestamp = read(path)["recorded_utc"] if path.exists() else now()
    dump(
        path,
        {
            "recorded_utc": timestamp,
            "frozen_sha256": digest(freeze.read_text(encoding="utf-8")),
            "judgments_sha256": digest((folder / "writer" / "judgments.json").read_text(encoding="utf-8")),
            "cases": records,
        },
    )


def human_ballot(case, choice, response):
    if case not in CASES or choice not in ("A", "B", "no preference") or not response.strip():
        raise ValueError("A personal ballot needs a case, a stated choice and the reader's own response")
    seal_predictions()
    folder = ART / "personal"
    before = folder / "pre-ballot.json"
    path = folder / f"human-{case}.json"
    timestamp = read(path)["recorded_utc"] if path.exists() else now()
    dump(
        path,
        {
            "case": case,
            "choice": choice,
            "response_verbatim": response,
            "recorded_utc": timestamp,
            "packet_sha256": read(before)["cases"][case]["packet_sha256"],
            "pre_ballot_sha256": digest(before.read_text(encoding="utf-8")),
        },
    )


def personal_record():
    folder = ART / "personal"
    judgments = read(folder / "writer" / "judgments.json")
    old = OLD / "personal"
    past = read(old / "human-ballot.json")
    feedback = old / "feedback.json"
    outcome = {
        "feedback_reference": feedback.relative_to(HERE).as_posix(),
        "feedback_sha256": digest(feedback.read_text(encoding="utf-8")),
        "historical": {
            "machines": {
                "human": past["choice"],
                "liked_both": past["likes_both"],
                "scope": "Previously seen blind choice",
            },
            "body": {
                "rejected": "A",
                "scope": "Jamie rejected All My Hands and approved specific parts of Grand Theft Me. No direct pair vote.",
            },
            "town": {
                "restoration_requested": "A",
                "rejected": "B",
                "scope": "Historical restoration request and rejection of the confusing final.",
            },
            "weight": {
                "scope": "Jamie disliked an earlier version and liked the later ending with a reservation about the levitation peer. The exact reviewed versions could not both be recovered."
            },
        },
    }
    for case in ("machines", "body", "town"):
        outcome["historical"][case].update(
            choice=judgments[case]["choice"], qualified=judgments[case]["recommended"]
        )
    dump(folder / "historical-record.json", outcome)
    seal_predictions()
    before = folder / "pre-ballot.json"
    for case in CASES:
        path = folder / f"human-{case}.json"
        if path.exists():
            row = read(path)
            if (
                row["pre_ballot_sha256"] != digest(before.read_text(encoding="utf-8"))
                or row["packet_sha256"] != digest((folder / f"READ-{case}.md").read_text(encoding="utf-8"))
                or row["recorded_utc"] < read(before)["recorded_utc"]
            ):
                raise ValueError("Human ballot differs from the prereading record")
            predictions = read(before)["cases"][case]
            print(case, row["choice"], predictions["selected"], predictions["qualified"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "judge", "seal", "record", "verify"))
    parser.add_argument("--case", choices=CASES)
    parser.add_argument("--choice", choices=("A", "B", "no preference"))
    parser.add_argument("--response")
    args = parser.parse_args()
    action = args.action
    if action == "prepare":
        prepare()
    elif action == "judge":
        from writer_judge import judge, load_release

        spec = load_release(ART / "frozen.json")
        if spec["reader"]["pair"].get("incumbent"):
            baseline = ART / "astra" / "personal"
            destination = ART / "personal" / "writer" / "incumbent" / "pair"
            files = [
                baseline / "reader-settings.json",
                baseline / "baseline-pairs.json",
                *(baseline / "pair-ballots").rglob("*.json"),
            ]
            for file in files:
                target = destination / file.relative_to(baseline)
                if not target.exists():
                    target.parent.mkdir(exist_ok=True, parents=True)
                    os.link(file, target)
                elif target.read_bytes() != file.read_bytes():
                    raise ValueError("The Writer comparison differs from the original personal ballot")
        judge(
            read(WORK / "personal" / "payloads.json"),
            ART / "personal" / "writer",
            spec,
        )
    elif action == "seal":
        seal_predictions()
        personal_record()
    elif action == "record":
        human_ballot(args.case, args.choice, args.response or "")
        personal_record()
    else:
        personal_record()
