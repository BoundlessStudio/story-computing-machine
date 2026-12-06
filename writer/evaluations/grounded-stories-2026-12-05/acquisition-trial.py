"""Run one matched group, assemble a collection or compare finished manuscripts."""
import argparse
import sys
from pathlib import Path

ART = Path(__file__).resolve().parent
sys.path.insert(0, str(ART.parents[1]))
from brief_writer import MODE, write_with_brief
from engine import OPENING, WRITER_SYSTEM, call, dump, model_settings, parallel, read, story
from paired_reader import input_keys, pair, read_pairs
from planned_writer import EDITED
from write import released_recipes

WORK = ART.parents[2] / "tmp" / ART.name
GROUPS = read(ART / "prompts.json")
GROUP_FOR = {pid: group for group, rows in GROUPS.items() for pid in rows}
PROMPTS = {pid: prompt for rows in GROUPS.values() for pid, prompt in rows.items()}


def generate_group(arm, group, jobs, live):
    recipe = next(r for r in released_recipes() if r.get("brief") == MODE)
    source = WORK / arm / group
    settings = source / "models.json"
    models = read(settings) if settings.exists() else model_settings(recipe)
    dump(settings, models)
    dump(WORK / arm / "models.json", models)
    prompts = GROUPS[group]
    if arm == "plain":
        def single(pid):
            message = f"{OPENING}\n\nWriting prompt\n{prompts[pid]}\n"
            return call(source / "work/generation" / f"{pid}.json", models["writer"],
                        message, WRITER_SYSTEM, story, live)
        result = parallel("Plain drafts", jobs, list(prompts), single)
    else:
        brief = EDITED if arm == "candidate" else MODE
        result = write_with_brief(prompts, source / "readings", source / "work",
                                  {**recipe, "brief": brief}, models, brief, jobs, live)
    dump(source / "finished.json", result)


def assemble(arm):
    rows = {}
    for group, prompts in GROUPS.items():
        stories = read(WORK / arm / group / "finished.json")
        if set(stories) != set(prompts) or set(stories) & set(rows):
            raise ValueError("Incomplete or duplicate group")
        rows.update(stories)
    dump(WORK / arm / "finished.json", rows)


def generate(arm, jobs, live):
    for group in GROUPS:
        generate_group(arm, group, jobs, live)
    assemble(arm)


def compare(control, jobs, live):
    versions = {arm: read(WORK / arm / "finished.json") for arm in (control, "candidate")}
    folder = WORK / ("versus-" + control)
    payload, key = {}, {}
    for pid, prompt in PROMPTS.items():
        payload[pid], key[pid] = pair(prompt, {arm: rows[pid] for arm, rows in versions.items()})
    dump(folder / "key.json", key)
    read_pairs(folder, input_keys(payload), payload, arms=("plain", "judge"), live=live, workers=jobs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("released", "candidate", "plain", "versus-plain", "versus-released"))
    parser.add_argument("--group", choices=GROUPS)
    parser.add_argument("--jobs", type=int, default=8)
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    if args.stage.startswith("versus-"):
        compare(args.stage.removeprefix("versus-"), args.jobs, not args.replay)
    elif args.group:
        generate_group(args.stage, args.group, args.jobs, not args.replay)
    else:
        generate(args.stage, args.jobs, not args.replay)
