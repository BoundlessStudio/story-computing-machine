"""Write a complete story from a prompt with the active, tested Writer recipe."""

import argparse
import os
import tempfile
from pathlib import Path

from brief_writer import MODE as PREMISE_STAKES
from brief_writer import REPAIR, write_with_brief, writing_brief
from engine import HERE, ROOT, digest, dump, model_settings, read
from evidence_inventory import evidence_digest as file_digest
from flow import MODES, write_versions


def legacy_recipe(evidence, release):
    base = HERE / "recipe.json"
    recipe = read(base)
    if release["recipe_sha256"] != file_digest(base) or release["mode"] not in MODES:
        raise ValueError("Writer recipe differs from the tested release")
    development = evidence.parent / "development" / "decision.json"
    if file_digest(development) != release["development_sha256"]:
        raise ValueError("The Writer's development evidence differs")
    review = read(development)
    settings_path = evidence.parent / "settings.json"
    if file_digest(settings_path) != review["settings_sha256"]:
        raise ValueError("The tested Writer settings differ")
    spec = read(settings_path)
    for name, sha in spec["instructions_sha256"].items():
        if file_digest(ROOT / name) != sha:
            raise ValueError(f"The tested Writer instructions differ at {name}")
    for name in ("engine.py", "flow.py"):
        if file_digest(HERE / name) != review["runtime_sha256"][name]:
            raise ValueError(f"The tested Writer implementation differs at {name}")
    return {**recipe, "mode": release["mode"]}


def released_recipes(pointer=None):
    pointer = pointer or read(HERE / "active.json")
    evidence = HERE / pointer["evaluation"]
    if file_digest(evidence) != pointer["sha256"]:
        raise ValueError("Writer release evidence differs")
    release = read(evidence)
    if "schema" not in release:
        return [legacy_recipe(evidence, release)]
    if (
        release["schema"] != 2
        or not release["adopted"]
        or release["brief"] != PREMISE_STAKES
        or release["mode"] != REPAIR
    ):
        raise ValueError("Unrecognized Writer release")
    previous = HERE / release["baseline"]
    records = {
        previous: release["baseline_sha256"],
        HERE / "recipe.json": release["recipe_sha256"],
        evidence.parent / "freeze.json": release["freeze_sha256"],
        evidence.parent / "verification.json": release["verification_sha256"],
        evidence.parent / "comparison" / "tuning.json": release["tuning_sha256"],
    }
    for path, sha in records.items():
        if file_digest(path) != sha:
            raise ValueError(f"Tested Writer release evidence differs at {path}")
    previous_recipe = legacy_recipe(previous, read(previous))
    spec = read(evidence.parent / "freeze.json")
    for name in ("writer/brief_writer.py", "writer/premise-stakes.md"):
        if file_digest(ROOT / name) != spec["files"][name]:
            raise ValueError(f"The released Writer differs at {name}")
    verified = read(evidence.parent / "verification.json")
    plain, judge = (verified["readers"][r] for r in ("plain", "judge"))
    if (
        previous_recipe != spec["recipe"]
        or previous_recipe["mode"] != REPAIR
        or release["baseline_sha256"] != spec["baseline_sha256"]
        or spec["briefs"][PREMISE_STAKES] != writing_brief(PREMISE_STAKES)
        or verified["prompts"] != spec["size"]
        or plain["one_sided_p"] >= spec["plain_positive_p_below"]
        or judge["new"] - judge["current"] <= spec["judge_net_above"]
    ):
        raise ValueError("The stakes brief lacks the required full-Writer result")
    return [{**previous_recipe, "brief": PREMISE_STAKES}, previous_recipe]


def active_recipe():
    return released_recipes()[0]


def write(prompt, out, jobs):
    if not prompt.strip():
        raise ValueError("A writing prompt is required")
    recipes = released_recipes()
    request = out / "request.json"
    recipe = read(request)["recipe"] if request.is_file() else recipes[0]
    if recipe not in recipes:
        raise ValueError("The existing output belongs to a different Writer recipe")
    model = model_settings(recipe)
    dump(
        request,
        {"prompt_sha256": digest(prompt), "recipe": recipe, "models": model},
    )
    mode = recipe["mode"]
    source = out / "story.md"
    inputs = ({"prompt": prompt}, out / "readings", out / "work", recipe, model)
    if recipe.get("brief") == PREMISE_STAKES:
        stories = write_with_brief(*inputs, PREMISE_STAKES, jobs)
    else:
        stories = write_versions(*inputs, [mode], jobs)[mode]
    text = stories["prompt"].rstrip() + "\n"
    if not source.is_file():
        with tempfile.TemporaryDirectory(dir=out) as pending:
            path = Path(pending) / source.name
            path.write_bytes(text.encode("utf-8"))
            try:
                os.link(path, source)
            except FileExistsError:
                pass
    if source.read_text(encoding="utf-8") != text:
        raise ValueError("The output path already contains another story")
    return source


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prompt", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--jobs", type=int, default=6)
    args = parser.parse_args()
    print(write(args.prompt.read_text(encoding="utf-8").strip(), args.out, args.jobs))
