"""Count original full-Writer ballots independently and verify the release evidence."""

import argparse
import csv
import io
import json
import math
import os
import re
import tempfile
from collections import Counter
from datetime import datetime
from pathlib import Path
from zipfile import ZipFile

from compare import archived
from engine import HERE, OPENING, WRITER_SYSTEM, digest, dump, read
from stakes_trial import ARMS, ART, MODE, REPAIR, WORK, frozen, prompts
from writer_judge import draft_text, file_digest

READERS = ("plain", "judge")


def save_once(path, data):
    if not path.exists():
        with tempfile.TemporaryDirectory(dir=path.parent, prefix=".pending-") as folder:
            temp = Path(folder) / "record"
            temp.write_bytes(data)
            try:
                os.link(temp, path)
            except FileExistsError:
                pass
    if path.read_bytes() != data:
        raise ValueError(f"Existing evidence differs at {path}")


def exact_positive(wins, losses):
    n = wins + losses
    return sum(math.comb(n, k) for k in range(wins, n + 1)) / 2**n


def capture_writer_attempts():
    archived(ART)
    retries = {}
    for arm in ARMS:
        cache = WORK / arm
        if not (cache / "generation").is_dir():
            raise ValueError("The original Writer acquisition cache is required")
        retries[arm] = {
            p.relative_to(cache).as_posix(): read(p)
            for p in sorted(cache.glob("**/attempts/*.json"))
        }
    dump(ART / "writer-attempts.json", retries)


def count_final(directory, original, versions, treatment, register):
    arms = ("current", treatment)
    key = read(directory / "draft-key.json")
    summary = read(directory / "tuning.json")
    votes = {}
    for path in sorted(
        (directory / "incumbent/pair/pair-ballots").glob("batch-*.json")
    ):
        record = read(path)
        register(record, "reader", "final_pair")
        tasks = record["tasks"]
        if len({t["pid"] for t in tasks}) != len(tasks):
            raise ValueError("Two readings of a prompt shared a final context")
        choices = {}
        for line in record["raw"].splitlines():
            if not line.startswith("PAIR "):
                continue
            _, label, side, confidence = line.split()
            if (
                label in choices
                or side not in ("one", "two")
                or confidence not in ("sure", "fairly", "toss")
            ):
                raise ValueError(f"Invalid pair line in {path.name}")
            choices[label] = (side, confidence)
        for index, task in enumerate(tasks, 1):
            p, reader, order = task["pid"], task["arm"], task["order"]
            label = f"p{index:03d}"
            side, confidence = choices.pop(label)
            aliases = [key["labels"][p][s] for s in task["sides"]]
            if (
                (p, reader, order) in votes
                or reader not in READERS
                or order not in (1, 2)
                or set(aliases) != set(arms)
            ):
                raise ValueError("Repeated or unexpected final pair assignment")
            votes[p, reader, order] = (
                aliases,
                aliases[int(side == "two")],
                confidence,
                f"{path.name}#{label}",
            )
        if choices:
            raise ValueError("Unassigned final pair line")

    rows, counters = [], {r: Counter() for r in (*READERS, "both_readers")}
    for p, prompt in original.items():
        aliases = key["labels"][p]
        observed = {
            a: digest(draft_text(versions[arm][p])) for a, arm in aliases.items()
        }
        if set(aliases.values()) != set(arms) or key["inputs"][p] != {
            "prompt_sha256": digest(prompt),
            "stories": observed,
        }:
            raise ValueError(f"Blind story or prompt hash differs for {p}")
        identical = len(set(observed.values())) == 1
        if (
            identical != (p in key["identical"])
            or identical != summary["per_prompt"][p]["identical"]
        ):
            raise ValueError(f"Identical pair classification differs on {p}")
        row = {"prompt_id": p}
        for reader in READERS:
            picks, orders = [], []
            for order in (1, 2):
                prefix = f"{reader}_{order}"
                if identical:
                    sides, picked, confidence, source = [], "", "", ""
                else:
                    sides, picked, confidence, source = votes.pop((p, reader, order))
                    picks.append(picked)
                    orders.append(sides)
                row.update(
                    {
                        prefix: picked,
                        prefix + "_confidence": confidence,
                        prefix + "_ballot": source,
                    }
                )
            if orders and orders[0] != orders[1][::-1]:
                raise ValueError(f"Orders did not reverse for {reader} on {p}")
            row[reader] = picks[0] if picks and len(set(picks)) == 1 else "unresolved"
        row["both_readers"] = (
            row["plain"] if row["plain"] == row["judge"] else "unresolved"
        )
        for reader, counts in counters.items():
            result = row[reader]
            if result != (summary["per_prompt"][p][reader] or "unresolved"):
                raise ValueError(f"Per-prompt result differs for {reader} on {p}")
            counts[result] += 1
        rows.append(row)
    if (
        votes
        or set(original) != set(summary["per_prompt"])
        or set(original) != set(key["labels"])
    ):
        raise ValueError("A prompt or final reading is unaccounted for")
    totals = {}
    for reader, counts in counters.items():
        wins, losses, unresolved = (
            counts[k] for k in (treatment, "current", "unresolved")
        )
        reported = summary["readers"][reader]
        if (wins, losses, unresolved) != tuple(
            reported[k] for k in ("challenger", "incumbent", "unresolved")
        ):
            raise ValueError("Raw pair counts disagree with the scored summary")
        totals[reader] = {
            "new": wins,
            "current": losses,
            "unresolved": unresolved,
            "one_sided_p": exact_positive(wins, losses),
        }
    if not math.isclose(
        totals["plain"]["one_sided_p"], summary["plain_positive_p"], abs_tol=1e-15
    ):
        raise ValueError("The independently calculated sign test differs")
    return rows, totals


def check_production(arm, prompts, stories, spec, register):
    folder = ART / arm
    expected = set()
    counts = Counter()
    seen = set()
    with ZipFile(folder / "writer-responses.zip") as bundle:
        for part in sorted((folder / "production").glob("part-*")):
            sel = read(part / "selection/selection.json")
            notes = read(part / "observations/observations.json")
            for path in part.glob("selection/*/ballots/batch-*.json"):
                record = read(path)
                register(record, "reader", "selection")
                counts["selection_ballots"] += len(record["tasks"])
            for path in (part / "observations").glob("*-*-*.json"):
                register(read(path), "reader", "observations")
            for p, roster in sel["rosters"].items():
                if (
                    p in seen
                    or set(roster) != {f"d{i + 1}" for i in range(len(roster))}
                    or not 3 <= len(roster) <= 5
                ):
                    raise ValueError("Unexpected or duplicate Writer slate")
                seen.add(p)
                counts["initially_settled"] += sel["initial"][p]["settled"]
                counts["settled_by_five"] += sel["selected"][p]["settled"]
                counts["fourth_drafts"] += len(roster) >= 4
                counts["fifth_drafts"] += len(roster) == 5
                for name, sha in roster.items():
                    entry = f"generation/{p}-draft-{name[1:]}.json"
                    expected.add(entry)
                    record = json.loads(bundle.read(entry))
                    register(record, "writer", "drafting")
                    message = f"{WRITER_SYSTEM}\n\n{OPENING}\n\n{spec['briefs'][arm]}\n\nWriting prompt\n{prompts[p]}\n"
                    if (
                        digest(message) != record["request_sha256"]
                        or digest(record["raw"].strip()) != sha
                    ):
                        raise ValueError(
                            f"Assigned brief or draft text differs at {arm}/{entry}"
                        )
                    counts["drafts"] += 1
                selected = sel["selected"][p]
                final_sha = roster[selected["draft"]]
                if final_sha != selected["sha256"]:
                    raise ValueError("The selected draft hash differs")
                flagged = any(n["lost"] for n in notes[p]["reader"]) or any(
                    n["clash"] for n in notes[p]["checker"]
                )
                if flagged:
                    entry = f"revisions/{REPAIR}/{p}.json"
                    expected.add(entry)
                    record = json.loads(bundle.read(entry))
                    register(record, "writer", "repair")
                    final_sha = digest(record["raw"].strip())
                    counts["repair_requests"] += 1
                if final_sha != digest(stories[p]):
                    raise ValueError(
                        f"Final output differs from the Writer response for {arm}/{p}"
                    )
                counts["edited_stories"] += final_sha != selected["sha256"]
        if (
            len(bundle.namelist()) != len(expected)
            or set(bundle.namelist()) != expected
            or seen != set(prompts)
        ):
            raise ValueError(
                f"Writer responses or production coverage differ for {arm}"
            )
    return dict(counts)


def audit():
    spec, sampled = frozen(), prompts()
    outputs = archived(ART)
    sessions, origins = set(), Counter()
    start = datetime.fromisoformat(spec["recorded_utc"])

    def register(r, role, origin):
        if (
            not r["request_id"]
            or r["request_id"] in sessions
            or r["tool_events"] != 0
            or r["models"] != [spec["models"][role]["model"]]
            or r["stop_reason"] != "turn.completed"
            or not start
            <= datetime.fromisoformat(r["started_utc"])
            <= datetime.fromisoformat(r["finished_utc"])
        ):
            raise ValueError(f"Invalid or reused {origin} request")
        sessions.add(r["request_id"])
        origins[origin] += 1

    production = {
        a: check_production(a, sampled, outputs[a], spec, register) for a in ARMS
    }
    directory = ART / "comparison"
    rows, totals = count_final(directory, sampled, outputs, MODE, register)
    field_marks = 0
    for file in directory.glob("field-ballots/stage-*/batch-*.json"):
        record = read(file)
        register(record, "reader", "final_field")
        field_marks += sum(
            line.startswith("STORY ") for line in record["raw"].splitlines()
        )
    expressions = {
        "water": r"\bwater\b",
        "river": r"\briver\b",
        "flood": r"\bflood\w*\b",
    }
    motif = {
        a: {
            w: sum(bool(re.search(r, s, re.I)) for s in texts.values())
            for w, r in expressions.items()
        }
        for a, texts in {"prompts": sampled, **outputs}.items()
    }
    if motif != read(ART / "terms.json"):
        raise ValueError("Final-story term counts differ")
    buf = io.StringIO()
    table = csv.DictWriter(buf, list(rows[0]), dialect="excel-tab", lineterminator="\n")
    table.writeheader()
    table.writerows(rows)
    save_once(directory / "ballots.tsv", buf.getvalue().encode("utf-8"))
    pair_count = sum(
        bool(row[f"{reader}_{order}"])
        for row in rows
        for reader in READERS
        for order in (1, 2)
    )
    if field_marks != pair_count:
        raise ValueError(
            "Individual story ratings do not cover both orders of every distinct pair"
        )
    verified = {
        "audit_implementation_sha256": file_digest(HERE / "stakes_audit.py"),
        "prompts": len(rows),
        "readers": totals,
        "production": production,
        "terms": motif,
        "unique_requests": len(sessions),
        "requests_by_stage": dict(origins),
        "discarded_writer_attempts": {
            arm: len(rows) for arm, rows in read(ART / "writer-attempts.json").items()
        },
        "discarded_production_reader_attempts": {
            arm: len(list((ART / arm / "production").glob("**/attempts/*.json")))
            for arm in ARMS
        },
        "discarded_final_reader_attempts": len(
            list(directory.glob("**/attempts/*.json"))
        ),
        "final_pair_ballots": pair_count,
        "final_individual_story_ratings": field_marks,
        "ballots_sha256": file_digest(directory / "ballots.tsv"),
    }
    dump(ART / "verification.json", verified)
    plain, judge = (totals[r] for r in READERS)
    adopt = (
        plain["one_sided_p"] < spec["plain_positive_p_below"]
        and judge["new"] - judge["current"] > spec["judge_net_above"]
    )
    release = {
        "schema": 2,
        "adopted": adopt,
        "mode": REPAIR,
        "brief": MODE if adopt else "current",
        "baseline": spec["baseline"],
        "baseline_sha256": spec["baseline_sha256"],
        "recipe_sha256": file_digest(HERE / "recipe.json"),
        "freeze_sha256": file_digest(ART / "freeze.json"),
        "tuning_sha256": file_digest(directory / "tuning.json"),
        "verification_sha256": file_digest(ART / "verification.json"),
    }
    dump(ART / "release.json", release)
    print(
        json.dumps(
            {
                "readers": totals,
                "adopt": adopt,
                "calls": len(sessions),
                "pair_ballots": pair_count,
            },
            indent=2,
        )
    )


def inventory(verify):
    path = ART / "EVIDENCE.sha256"
    files = sorted(
        p
        for p in ART.rglob("*")
        if p.is_file()
        and p != path
        and not any(s.startswith(".pending-") for s in p.parts)
    )
    text = "".join(
        f"{file_digest(p)}  {p.relative_to(ART).as_posix()}\n" for p in files
    )
    if verify:
        if path.read_text(encoding="utf-8") != text:
            raise ValueError("Evidence inventory differs")
    else:
        save_once(path, text.encode("utf-8"))
    print(f"{len(files)} evidence files {'verified' if verify else 'sealed'}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "action", choices=("capture-attempts", "count", "seal", "verify")
    )
    args = parser.parse_args()
    if args.action == "capture-attempts":
        capture_writer_attempts()
    elif args.action == "count":
        audit()
    else:
        inventory(args.action == "verify")
