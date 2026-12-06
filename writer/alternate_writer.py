"""Build independent finalists around one freely written story."""
from itertools import combinations

from engine import OPENING, READER_SYSTEM, WRITER_SYSTEM, call, digest, dump, parallel, story
from flow import initial_picks, inspect, judge_challenge, pair_ballots, revise
from premise_writer import MODE as PREMISE, REPAIR, write_with_brief as write_premise, writing_brief
from prompt_review import review_draft

MODE = "independent-stories"
DESCRIBE = """In two or three concise sentences describe what this author invented beyond the supplied prompt. Name the specific backstory or predicament, the decisive act, and the ending. Distinguish these inventions from anything the original prompt requires. Return the description alone."""
DIRECTION = """Other writers have already taken the routes below on this prompt. Give the reader a different story worth choosing. Keep what the original author specified, including the tone, sequence and form. Discover the conflict, people and outcome for yourself in what the prompt leaves open. If an earlier writer supplied an incident, an emotional bargain, or a solution, leave that ground to their story. Write your own full scenes in whatever voice brings this one alive."""


def write_alternatives(prompts, directory, cache, recipe, models, jobs, live=True):
    first, limit = recipe["initial_drafts"], recipe["max_drafts"]
    if not 2 <= first <= limit:
        raise ValueError("At least two finalists are required")
    anchor = write_premise(prompts, directory / "anchor", cache / "anchor", recipe, models, PREMISE, jobs, live)
    brief = writing_brief(PREMISE)
    slates = {pid: {} for pid in prompts}
    descriptions = {pid: {} for pid in prompts}

    def generate(pid, number):
        prompt = prompts[pid]
        key = f"{pid}-draft-{number}"
        source = cache / "first-prose" / f"{key}.json"
        if number == 1:
            text = anchor[pid]
            dump(source, {"raw": text, "source": "anchor", "sha256": digest(text)})
        else:
            for label, manuscript in slates[pid].items():
                if label in descriptions[pid]:
                    continue
                message = f"{DESCRIBE}\n\nWriting prompt\n{prompt}\n\nComplete story\n{manuscript}\n"
                descriptions[pid][label] = call(cache / "plot-notes" / f"{pid}-{label}.json", models["reader"],
                                                 message, READER_SYSTEM, story, live)
            routes = "\n".join(f"- {note}" for note in descriptions[pid].values())
            message = (f"{OPENING}\n\n{brief}\n\n{DIRECTION}\n\nGround already covered\n{routes}\n\n"
                       f"Original writing prompt\n{prompt}\n")
            text = call(source, models["writer"], message, WRITER_SYSTEM, story, live)
        slates[pid][f"d{number}"] = review_draft(cache, key, prompt, models, source, text, live)

    def first_slate(pid):
        for number in range(1, first + 1):
            generate(pid, number)

    parallel("Independent draft slates", jobs, list(prompts), first_slate)
    selection = directory / "selection"
    fields = {p: {"prompt": prompts[p], "stories": drafts} for p, drafts in slates.items()}
    ballots = pair_ballots(fields, selection / "initial", recipe["reader_provider"], jobs, live)
    initial = initial_picks(slates, ballots)
    chosen = {}
    for pid, row in initial.items():
        pairs = list(combinations(sorted(slates[pid]), 2))
        incumbent = "d1"
        for n in range(2, first + 1):
            challenger = f"d{n}"
            slot = pairs.index(tuple(sorted((incumbent, challenger))))
            incumbent, _ = judge_challenge(incumbent, challenger, *(ballots["plain", pid, slot, i] for i in (1, 2)))
        chosen[pid] = {"draft": incumbent, "settled": row["settled"] and row["draft"] == incumbent}
    challenges = {}
    for n in range(first + 1, limit + 1):
        pending = {p: r["draft"] for p, r in chosen.items() if not r["settled"]}
        if not pending:
            break
        parallel("Independent challengers", jobs, list(pending), lambda pid: generate(pid, n))
        challenger = f"d{n}"
        fields = {p: {"prompt": prompts[p], "stories": {k: slates[p][k] for k in (old, challenger)}}
                  for p, old in pending.items()}
        ballots = pair_ballots(fields, selection / f"challenge-{n}", recipe["reader_provider"], jobs, live)
        challenges[challenger] = {}
        for pid, old in pending.items():
            winner, settled = judge_challenge(old, challenger, *(ballots["plain", pid, 0, i] for i in (1, 2)))
            chosen[pid] = {"draft": winner, "settled": settled}
            challenges[challenger][pid] = {"incumbent": old, **chosen[pid]}
    selected = {pid: slates[pid][r["draft"]] for pid, r in chosen.items()}
    dump(selection / "selection.json", {
        "initial": initial, "challenges": challenges,
        "selected": {p: {**r, "sha256": digest(selected[p])} for p, r in chosen.items()},
        "rosters": {p: {k: digest(t) for k, t in slate.items()} for p, slate in slates.items()},
    })
    # The untouched anchor already went through the released Writer's final reading and repair.
    changed = {p: text for p, text in selected.items() if text != anchor[p]}
    if changed:
        changed_prompts = {p: prompts[p] for p in changed}
        notes = inspect(changed_prompts, changed, directory / "observations", models, jobs, live)
        selected.update(revise(REPAIR, changed_prompts, changed, notes, cache / "revisions" / REPAIR, models, jobs, live))
    return selected
