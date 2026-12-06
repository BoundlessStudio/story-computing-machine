"""Run the released causal-repair Writer with a configurable brief at every draft."""

from engine import HERE, OPENING, WRITER_SYSTEM, call, digest, dump, parallel, story
from flow import initial_picks, inspect, judge_challenge, pair_ballots, revise

MODE = "premise-stakes"
REPAIR = "causal-repair"
BASE_SENTENCE = "He wants it to be about something big, with real danger and something that costs, and not a household errand."


def writing_brief(arm):
    base = (HERE / "brief.md").read_text(encoding="utf-8").strip()
    if arm == "current":
        return base
    if arm != MODE or base.count(BASE_SENTENCE) != 1:
        raise ValueError("Unrecognized Writer brief or source sentence")
    sentence = (HERE / "premise-stakes.md").read_text(encoding="utf-8").strip()
    return base.replace(BASE_SENTENCE, sentence)


def write_with_brief(prompts, directory, cache, recipe, models, arm, jobs, live=True):
    brief = writing_brief(arm)
    initial_count, limit = recipe["initial_drafts"], recipe["max_drafts"]
    if not 2 <= initial_count <= limit:
        raise ValueError("Draft limits must start at two or more")
    slates = {p: {} for p in prompts}
    selection = directory / "selection"

    def generate(key):
        p, number = key
        message = f"{OPENING}\n\n{brief}\n\nWriting prompt\n{prompts[p]}\n"
        return call(
            cache / "generation" / f"{p}-draft-{number}.json",
            models["writer"],
            message,
            WRITER_SYSTEM,
            story,
            live,
        )

    def read_round(keys, prior, folder):
        sides = {p: dict(choices) for p, choices in prior.items()}
        for (p, number), text in parallel("Drafts", jobs, list(keys), generate).items():
            name = f"d{number}"
            slates[p][name] = text
            sides.setdefault(p, {})[name] = text
        fields = {
            p: {"prompt": prompts[p], "stories": rows} for p, rows in sides.items()
        }
        return pair_ballots(
            fields, selection / folder, recipe["reader_provider"], jobs, live
        )

    keys = ((p, d) for p in prompts for d in range(1, initial_count + 1))
    votes = read_round(keys, {}, "initial")
    initial = initial_picks(slates, votes)
    winners = {
        p: {"draft": r["draft"], "settled": r["settled"]} for p, r in initial.items()
    }
    challenges = {}
    for d in range(initial_count + 1, limit + 1):
        pending = [p for p, r in winners.items() if not r["settled"]]
        if not pending:
            break
        prior = {
            p: {winners[p]["draft"]: slates[p][winners[p]["draft"]]} for p in pending
        }
        votes = read_round(((p, d) for p in pending), prior, f"challenge-{d}")
        challenger = f"d{d}"
        rows = {}
        for p in pending:
            incumbent = winners[p]["draft"]
            name, settled = judge_challenge(
                incumbent, challenger, *(votes["plain", p, 0, i] for i in (1, 2))
            )
            winners[p] = {"draft": name, "settled": settled}
            rows[p] = {"incumbent": incumbent, "challenger": challenger, **winners[p]}
        challenges[challenger] = rows

    selected = {p: slates[p][r["draft"]] for p, r in winners.items()}
    dump(
        selection / "selection.json",
        {
            "initial": initial,
            "challenges": challenges,
            "selected": {
                p: {**r, "sha256": digest(selected[p])} for p, r in winners.items()
            },
            "rosters": {
                p: {d: digest(s) for d, s in rows.items()} for p, rows in slates.items()
            },
        },
    )
    notes = inspect(prompts, selected, directory / "observations", models, jobs, live)
    return revise(
        REPAIR,
        prompts,
        selected,
        notes,
        cache / "revisions" / REPAIR,
        models,
        jobs,
        live,
    )
