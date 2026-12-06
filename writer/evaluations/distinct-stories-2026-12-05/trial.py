"""Acquire or replay the full Writers, controls, and blind same-prompt readings."""
import argparse
import sys
from pathlib import Path

ART = Path(__file__).resolve().parent
sys.path.insert(0, str(ART.parents[1]))
from brief_writer import MODE, write_with_brief
from engine import OPENING, WRITER_SYSTEM, call, dump, model_settings, parallel, read, story
from paired_reader import input_keys, pair, read_pairs
from write import released_recipes

WORK = ART.parents[2] / "tmp" / ART.name
PROMPTS = read(ART / "prompts.json")


def generate(arm, jobs, live):
    recipe = next(r for r in released_recipes() if r.get("brief") == MODE)
    directory = WORK / arm
    settings = directory / "models.json"
    models = read(settings) if settings.exists() else model_settings(recipe)
    dump(settings, models)
    if arm == "plain":
        def single(pid):
            message = f"{OPENING}\n\nWriting prompt\n{PROMPTS[pid]}\n"
            return call(directory / "work" / "generation" / f"{pid}.json",
                        models["writer"], message, WRITER_SYSTEM, story, live)
        result = parallel("Plain drafts", jobs, list(PROMPTS), single)
    elif arm == "released":
        result = write_with_brief(PROMPTS, directory / "readings", directory / "work",
                                  recipe, models, MODE, jobs, live)
    else:
        from planned_writer import write_planned
        result = write_planned(PROMPTS, directory / "readings", directory / "work",
                               recipe, models, jobs, live)
    dump(directory / "finished.json", result)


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
    parser.add_argument("stage", choices=("released", "plain", "candidate", "versus-released", "versus-plain"))
    parser.add_argument("--jobs", type=int, default=8)
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    if args.stage.startswith("versus-"):
        compare(args.stage.removeprefix("versus-"), args.jobs, not args.replay)
    else:
        generate(args.stage, args.jobs, not args.replay)

