"""Write a complete story from a prompt with the active, tested Writer recipe."""

import argparse
import errno
import os
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path

from brief_writer import MODE as PREMISE_STAKES
from brief_writer import REPAIR, write_with_brief, writing_brief
from engine import HERE, ROOT, digest, dump, model_settings, read
from evidence_inventory import evidence_digest as file_digest
from flow import MODES, write_versions

RUNS = HERE / "runs"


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


def save_text(path, text):
    if not path.is_file():
        with tempfile.TemporaryDirectory(dir=path.parent) as pending:
            temp = Path(pending) / path.name
            temp.write_bytes(text.encode("utf-8"))
            try:
                os.link(temp, path)
            except FileExistsError:
                pass
    if path.read_text(encoding="utf-8") != text:
        raise ValueError(f"The output path already contains another {path.stem}: {path}")
    return path


def write(prompt, out, jobs):
    if not prompt.strip():
        raise ValueError("A writing prompt is required")
    recipes = released_recipes()
    request = out / "request.json"
    saved = read(request) if request.is_file() else None
    recipe = recipes[0] if saved is None else saved["recipe"]
    if recipe not in recipes:
        raise ValueError("The existing output belongs to a different Writer recipe")
    source = out / "story.md"
    live = saved is None or not source.is_file()
    model = model_settings(recipe) if live else saved["models"]
    dump(
        request,
        {"prompt_sha256": digest(prompt), "recipe": recipe, "models": model},
    )
    mode = recipe["mode"]
    inputs = ({"prompt": prompt}, out / "readings", out / "work", recipe, model)
    if recipe.get("brief") == PREMISE_STAKES:
        stories = write_with_brief(*inputs, PREMISE_STAKES, jobs, live=live)
    else:
        stories = write_versions(*inputs, [mode], jobs, live=live)[mode]
    return save_text(source, stories["prompt"].rstrip() + "\n")


@contextmanager
def run_lock(out):
    out.mkdir(parents=True, exist_ok=True)
    # Keep the file in place. Closing it releases the OS lock, even after a crash.
    with (out / ".writer.lock").open("a+b") as lock:
        try:
            if os.name == "nt":
                import msvcrt

                lock.seek(0)
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl

                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            if exc.errno in (errno.EACCES, errno.EAGAIN, errno.EDEADLK):
                raise RuntimeError(f"The Writer is already running in {out}") from exc
            raise
        yield


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    inputs = parser.add_mutually_exclusive_group(required=True)
    inputs.add_argument("message", nargs="?", help="a message starting with [WP], or - to read one from stdin")
    inputs.add_argument("--prompt", type=Path, metavar="FILE", help="read the writing prompt from a UTF-8 file")
    parser.add_argument("--out", type=Path, help="run directory (default: writer/runs/<prompt hash>)")
    parser.add_argument("--jobs", type=int, default=6)
    args = parser.parse_args(argv)
    if args.jobs < 1:
        parser.error("--jobs must be at least one")
    try:
        if args.prompt is not None:
            prompt = args.prompt.read_text(encoding="utf-8").strip()
        else:
            message = sys.stdin.read() if args.message == "-" else args.message
            message = message.strip().replace("\r\n", "\n").replace("\r", "\n")
            if not message.startswith("[WP]"):
                parser.error("start the message with [WP] followed by your writing prompt")
            prompt = message[len("[WP]"):].strip()
        if not prompt:
            parser.error("a writing prompt is required")
        out = args.out or RUNS / digest(prompt)[:16]
        with run_lock(out):
            if args.out is None:
                save_text(out / "prompt.md", prompt + "\n")
            result = write(prompt, out, args.jobs)
    except (OSError, RuntimeError, ValueError) as exc:
        parser.exit(1, f"{parser.prog}: {exc}\n")
    print(result)


if __name__ == "__main__":
    main()
