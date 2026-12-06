"""Plan distinct causal plots before independently writing and comparing full stories."""
import json

from brief_writer import MODE as BASE_BRIEF, REPAIR, writing_brief
from engine import HERE, OPENING, WRITER_SYSTEM, call, digest, dump, parallel, story
from flow import initial_picks, inspect, judge_challenge, pair_ballots, revise
from prompt_review import MODE as PROMPT_GROUNDING, review_draft

MODE = "distinct-stories"
EDITED = "grounded-stories"
PLAN_SYSTEM = "You are a fiction editor. Work only with the writing prompt and instructions supplied here."


def parse_plans(raw, prompt, count):
    plans = json.loads(raw)
    if not isinstance(plans, list) or len(plans) != count:
        raise ValueError(f"Expected {count} story plans")
    source = " ".join(prompt.split())
    seen = set()
    for plan in plans:
        if not isinstance(plan, dict) or set(plan) != {"anchor", "plot"}:
            raise ValueError("Every plan needs an anchor and plot")
        if any(not isinstance(v, str) or not v.strip() for v in plan.values()):
            raise ValueError("Empty anchor or plot")
        if " ".join(plan["anchor"].split()) not in source:
            raise ValueError("A story plan quotes an anchor outside the prompt")
        plot = " ".join(plan["plot"].casefold().split())
        if plot in seen:
            raise ValueError("Duplicate story plan")
        seen.add(plot)
    return plans


def write_planned(prompts, directory, cache, recipe, models, jobs, live=True):
    first, limit = recipe["initial_drafts"], recipe["max_drafts"]
    if not 2 <= first <= limit:
        raise ValueError("Draft limits must start at two or more")
    planner = (HERE / "distinct-plans.md").read_text(encoding="utf-8").strip().format(count=limit)
    brief = writing_brief(BASE_BRIEF)

    def plan(pid):
        prompt = prompts[pid]
        return call(cache / "plans" / f"{pid}.json", models["writer"],
                    f"{planner}\n\nWriting prompt\n{prompt}\n", PLAN_SYSTEM,
                    lambda raw: parse_plans(raw, prompt, limit), live)

    plans = parallel("Story plans", jobs, list(prompts), plan)
    checked = recipe.get("brief") == PROMPT_GROUNDING
    if checked or recipe.get("brief") == EDITED:
        instructions = (HERE / "grounded-stories.md").read_text(encoding="utf-8").strip().format(count=limit)

        def edit(pid):
            prompt = prompts[pid]
            proposals = json.dumps(plans[pid], ensure_ascii=False, indent=2)
            message = f"{instructions}\n\nOriginal writing prompt\n{prompt}\n\nProposed stories\n{proposals}\n"
            return call(cache / "edited-plans" / f"{pid}.json", models["writer"],
                        message, PLAN_SYSTEM, lambda raw: parse_plans(raw, prompt, limit), live)

        plans = parallel("Edited story plans", jobs, list(prompts), edit)
    slates = {pid: {} for pid in prompts}

    def generate(key):
        pid, number = key
        path = plans[pid][number - 1]
        message = (
            f"{OPENING}\n\n{brief}\n\nWriting prompt\n{prompts[pid]}\n\n"
            f"Your direction for this draft, drawing on “{path['anchor']}”:\n{path['plot']}\n\n"
            "Tell this story in your own voice. Work out its scenes freely. Preserve the author's "
            "whole prompt and let the particular facts of this story earn the turn and the ending.\n"
        )
        key = f"{pid}-draft-{number}"
        source = cache / ("first-prose" if checked else "generation") / f"{key}.json"
        text = call(source, models["writer"], message, WRITER_SYSTEM, story, live)
        if checked:
            return review_draft(cache, key, prompts[pid], models, source, text, live)
        return text

    def round_of_drafts(keys, opponents, folder):
        fields = {pid: {"prompt": prompts[pid], "stories": dict(prior)}
                  for pid, prior in opponents.items()}
        for (pid, number), draft in parallel("Drafts", jobs, keys, generate).items():
            name = f"d{number}"
            fields[pid]["stories"][name] = slates[pid][name] = draft
        return pair_ballots(fields, directory / "selection" / folder, recipe["reader_provider"], jobs, live)

    keys = [(pid, n) for pid in prompts for n in range(1, first + 1)]
    votes = round_of_drafts(keys, slates, "initial")
    initial = initial_picks(slates, votes)
    chosen = {pid: {k: row[k] for k in ("draft", "settled")} for pid, row in initial.items()}
    challenges = {}
    for n in range(first + 1, limit + 1):
        pending = {pid: r["draft"] for pid, r in chosen.items() if not r["settled"]}
        if not pending:
            break
        new = f"d{n}"
        votes = round_of_drafts([(pid, n) for pid in pending],
                                {pid: {old: slates[pid][old]} for pid, old in pending.items()},
                                f"challenge-{n}")
        challenges[new] = {}
        for pid, old in pending.items():
            winner, settled = judge_challenge(old, new, *(votes["plain", pid, 0, i] for i in (1, 2)))
            chosen[pid] = {"draft": winner, "settled": settled}
            challenges[new][pid] = {"incumbent": old, "challenger": new, **chosen[pid]}

    selected = {pid: slates[pid][row["draft"]] for pid, row in chosen.items()}
    dump(directory / "selection" / "selection.json", {
        "initial": initial, "challenges": challenges,
        "selected": {p: {**r, "sha256": digest(selected[p])} for p, r in chosen.items()},
        "rosters": {p: {d: digest(s) for d, s in roster.items()} for p, roster in slates.items()},
    })
    notes = inspect(prompts, selected, directory / "observations", models, jobs, live)
    return revise(REPAIR, prompts, selected, notes, cache / "revisions" / REPAIR, models, jobs, live)

