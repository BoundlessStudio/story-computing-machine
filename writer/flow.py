"""The Writer recipe and the two revision changes under test."""

import json
from collections import Counter
from itertools import combinations

import top1
from engine import (
    HERE,
    READER_SYSTEM,
    ROOT,
    WRITER_SYSTEM,
    call,
    digest,
    draft,
    dump,
    parallel,
    story,
)

MODES = ("current", "causal-repair", "payoff")
REVISIONS = {
    "current": ROOT / "judge" / "repair-lost.md",
    "causal-repair": HERE / "causal-repair.md",
    "payoff": HERE / "payoff.md",
}


def pair_ballots(fields, directory, provider, jobs, live):
    settings = top1.config(directory, provider) if live else top1.read(directory / "reader-settings.json")
    tasks = []
    for pid, data in fields.items():
        for slot, sides in enumerate(combinations(sorted(data["stories"]), 2)):
            sides = sorted(sides, key=lambda c: digest(f"writer-selection\n{pid}\n{slot}\n{c}"))
            for order, shown in enumerate((sides, sides[::-1]), start=1):
                tasks.append({"arm": "plain", "pid": pid, "slot": slot, "order": order, "sides": shown})
    folder = directory / "ballots"
    if live:
        schedule = dict(enumerate(top1.batches(tasks, fields), start=1))

        def ballot(index):
            group = schedule[index]
            message = top1.request_text(settings["readers"]["plain"], group, fields)
            top1.collect(folder / f"batch-{index:04d}.json", group, message, settings)

        parallel("Selection ballots", jobs, list(schedule), ballot)
    return top1.votes_from_files(folder, tasks, settings, fields, set())


def initial_picks(rosters, votes):
    wins = {p: Counter(dict.fromkeys(stories, 0)) for p, stories in rosters.items()}
    for (_, pid, _, _), row in votes.items():
        if row["eligible"]:
            wins[pid][row["candidate"]] += 1
    result = {}
    for pid, tally in wins.items():
        winner = min(tally, key=lambda d: (-tally[d], digest(f"writer-tie\n{pid}\n{d}")))
        result[pid] = {
            "draft": winner,
            "settled": tally[winner] == 2 * (len(tally) - 1),
            "votes": dict(tally),
        }
    return result


def judge_challenge(before, challenger, first, reverse):
    if first["candidate"] not in (before, challenger) or reverse["candidate"] not in (before, challenger):
        raise ValueError("A ballot named a draft outside the challenge")
    if first["eligible"] and reverse["eligible"] and first["candidate"] == reverse["candidate"]:
        return first["candidate"], True
    return before, False


def select(prompts, directory, cache, recipe, models, jobs, live=True):
    first = recipe["initial_drafts"]
    final = recipe["max_drafts"]
    if not 2 <= first <= final:
        raise ValueError("Draft limits must start at two or more")
    generated = draft(prompts, range(1, first + 1), cache, models, jobs, live)
    fields = {p: {"prompt": prompts[p], "stories": slate} for p, slate in generated.items()}
    provider = recipe["reader_provider"]
    votes = pair_ballots(fields, directory / "initial", provider, jobs, live)
    initial = initial_picks(generated, votes)
    chosen = {p: {"draft": r["draft"], "settled": r["settled"]} for p, r in initial.items()}
    challenges = {}
    for d in range(first + 1, final + 1):
        pending = {p: prompts[p] for p, r in chosen.items() if not r["settled"]}
        if not pending:
            break
        new = draft(pending, [d], cache, models, jobs, live)
        for p, candidate in new.items():
            generated[p].update(candidate)
        name = f"d{d}"
        fields = {
            p: {"prompt": prompt, "stories": {n: generated[p][n] for n in (chosen[p]["draft"], name)}}
            for p, prompt in pending.items()
        }
        votes = pair_ballots(fields, directory / f"challenge-{d}", provider, jobs, live)
        rows = {}
        for p in pending:
            before = chosen[p]["draft"]
            draft_name, settled = judge_challenge(before, name, *(votes["plain", p, 0, i] for i in (1, 2)))
            chosen[p] = {"draft": draft_name, "settled": settled}
            rows[p] = {"incumbent": before, "challenger": name, **chosen[p]}
        challenges[name] = rows
    results = {p: generated[p][r["draft"]] for p, r in chosen.items()}
    dump(
        directory / "selection.json",
        {
            "initial": initial,
            "challenges": challenges,
            "selected": {p: {**r, "sha256": digest(results[p])} for p, r in chosen.items()},
            "rosters": {p: {d: digest(s) for d, s in slate.items()} for p, slate in generated.items()},
        },
    )
    return results


def observations(raw, aliases, kind):
    text = raw.strip()
    if text.startswith("```json\n") and text.endswith("\n```"):
        text = text[8:-4]
    rows = json.loads(text)
    if not isinstance(rows, dict) or rows.keys() != aliases.keys():
        raise ValueError("Reading IDs differ from the request")
    keys = {"lost", "drift", "laugh", "care"} if kind == "reader" else {"clash"}
    expected = keys | {"glad"} if kind == "reader" else keys
    for r in rows.values():
        if (
            not isinstance(r, dict)
            or r.keys() != expected
            or any(
                not isinstance(r[k], list) or any(not isinstance(v, str) or not v.strip() for v in r[k])
                for k in keys
            )
            or (kind == "reader" and (type(r["glad"]) is not int or not 1 <= r["glad"] <= 10))
        ):
            raise ValueError("Invalid observation list or glad rating")
    return {p: rows[a] for a, p in aliases.items()}


def observation_batches(prompts, stories, kind, number):
    rows = sorted(prompts, key=lambda p: digest(f"writer-observations\n{kind}\n{number}\n{p}"))
    groups, group, words = [], [], 0
    for p in rows:
        size = len(prompts[p].split()) + len(stories[p].split())
        if group and (len(group) == 4 or words + size > top1.WORD_LIMIT):
            groups.append(group)
            group, words = [], 0
        group.append(p)
        words += size
    if group:
        groups.append(group)
    return groups


def inspect(prompts, stories, directory, models, jobs, live):
    instructions = {
        "reader": (ROOT / "judge" / "reader-notes.md")
        .read_text(encoding="utf-8")
        .split("## What to write")[0],
        "checker": (ROOT / "judge" / "check-figures.md")
        .read_text(encoding="utf-8")
        .split("## What to write")[0],
    }
    formats = {
        "reader": 'For each story use a record like {"lost":[],"drift":[],"laugh":[],"care":[],"glad":5}. '
        "Write one concise observation per item and use an empty list for zero. Give glad as an integer from 1 to 10.",
        "checker": 'For each story use a record like {"clash":[]}. Put each confirmed contradiction in its own '
        "string with short quotations that locate both parts. Use an empty list when all the facts fit.",
    }
    batches = {
        (kind, number, index): group
        for kind in instructions
        for number in (1, 2)
        for index, group in enumerate(observation_batches(prompts, stories, kind, number), start=1)
    }

    def review(key):
        kind, number, index = key
        aliases = {f"s{i:03d}": p for i, p in enumerate(batches[key], start=1)}
        text = [
            instructions[kind].strip(),
            "Return a JSON object keyed by the supplied story IDs. " + formats[kind],
        ]
        for a, p in aliases.items():
            text.append(f"Story {a}\n\nWriting prompt\n{prompts[p]}\n\nComplete story\n{stories[p]}")
        return call(
            directory / f"{kind}-{number}-{index:03d}.json",
            models["reader"],
            "\n\n".join(text) + "\n",
            READER_SYSTEM,
            lambda raw: observations(raw, aliases, kind),
            live,
        )

    notes = {p: {"reader": [], "checker": []} for p in prompts}
    for (kind, _, _), rows in parallel("Observations", jobs, list(batches), review).items():
        for p, r in rows.items():
            notes[p][kind].append(r)
    dump(directory / "observations.json", notes)
    return notes


def revise(mode, prompts, stories, notes, directory, models, jobs, live=True):
    rules = REVISIONS[mode].read_text(encoding="utf-8").strip()

    def edit(p):
        source = stories[p]
        message = [rules, f"Writing prompt\n{prompts[p]}", f"Complete story\n{source}"]
        if mode != "payoff":
            lost = [line for r in notes[p]["reader"] for line in r["lost"]]
            clash = [line for r in notes[p]["checker"] for line in r["clash"]]
            if not lost and not clash:
                return source
            for heading, rows in (
                ("Where readers lost the thread", lost),
                ("Facts checkers found in conflict", clash),
            ):
                if rows:
                    message.append(heading + "\n" + "\n".join(f"- {line}" for line in rows))
        message.append("Return the complete story alone, with no title, prompt, or note.")
        return call(
            directory / f"{p}.json", models["writer"], "\n\n".join(message) + "\n", WRITER_SYSTEM, story, live
        )

    return parallel(mode, jobs, list(prompts), edit)


def write_versions(prompts, directory, cache, recipe, models, modes, jobs, live=True):
    selected = select(prompts, directory / "selection", cache / "generation", recipe, models, jobs, live)
    notes = inspect(prompts, selected, directory / "observations", models, jobs, live)
    outputs = {}
    for mode in MODES:
        if mode in modes or (mode == "current" and "payoff" in modes):
            source = outputs["current"] if mode == "payoff" else selected
            outputs[mode] = revise(
                mode, prompts, source, notes, cache / "revisions" / mode, models, jobs, live
            )
    return {mode: outputs[mode] for mode in modes}
