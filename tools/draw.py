#!/usr/bin/env python3
"""Draw a shape and a starting point for takes 2 to 5.

    python3 tools/draw.py stories/<name>
    python3 tools/draw.py stories/<name> --again     draw afresh

Writes draw.md in the story folder. Take 1 is the straight story and has
no draw. Each of the other four gets a shape (the rises and falls in the
fortunes of the person whose story it is), whether that person gets what
they wanted, and a point where the story starts. At least two of the four
are mixed endings: they win and are worse for it, or lose and are better.

Why a script and not the take writer: writers built alike, left to choose,
choose alike. More than half the stories a model plans go wrong and then
come right, and almost none end on a fall. So the plain "fall, rise" is
left out of the draw, and at least two of the four shapes end on a fall.
The choice is made by dice, and the seed is recorded.
"""
import json
import random
import sys
from pathlib import Path

SHAPES = [
    (["fall"], "it goes wrong and stays wrong"),
    (["rise", "fall"], "it goes well, and then it is lost"),
    (["fall", "rise", "fall"], "it goes wrong, seems mended, and is lost for good"),
    (["rise", "fall", "rise"], "it goes well, is nearly lost, and is won back at a price"),
    (["rise"], "it gets better step by step, and the price is what gets left behind"),
    (["fall", "rise", "fall", "rise"], "twice it goes wrong, and twice they climb out, changed"),
]
# Whether they get what they wanted is drawn separately from how they end up.
# Winning and being worse for it, and losing and being better for it, are the
# two endings a model seldom chooses and readers remember.
GETS = ["They get what they wanted", "They do not get what they wanted"]
STARTS = [
    "before the trouble, on an ordinary day",
    "at the moment the trouble arrives",
    "after the worst has already happened",
]


def length_aim():
    """The length to aim for when the user gave none, from the stories readers rank first."""
    path = Path(__file__).resolve().parent / "prompt_norms.json"
    try:
        norms = json.loads(path.read_text(encoding="utf-8"))
        w = norms["words"]
    except (OSError, ValueError, KeyError):
        return ("If the user gave a length, use theirs. If not, write the number of words the idea "
                "needs. (tools/prompt_norms.json is missing, so there is no figure to aim for.)")
    low, high = int(round(w["p50"], -2)), int(round(w["p75"], -2))
    return ("If the user gave a length, use theirs. If not, aim for about %d to %d words. The stories "
            "readers of prompts rank first run to %d words at the median, three in four are under %d, "
            "and one in ten runs past %d (measured on %d prompts). This is an aim and not a limit: "
            "a story that needs more room takes it, and nothing fails a plan or a scene for being long. "
            "What a step costs is measured too: a thing that happens on the page, played out with "
            "people talking, takes about 170 words, so the aim is four or five things happening in "
            "all. A plan that says a length its steps cannot be played in does fail, for that."
            % (low, high, w["p50"], w["p75"], w["p90"], norms.get("prompts", 0)))


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    flags = [a for a in argv[1:] if a.startswith("--")]
    if len(args) != 1 or any(f not in ("--again",) and not f.startswith("--seed=") for f in flags):
        print(__doc__)
        return 2
    folder = Path(args[0])
    if not folder.is_dir():
        print("No such folder: %s" % folder)
        return 2
    out = folder / "draw.md"
    if out.is_file() and "--again" not in flags:
        print("%s is already there. Use --again to draw afresh." % out)
        return 1
    seed = None
    for f in flags:
        if f.startswith("--seed="):
            seed = int(f.split("=", 1)[1])
    if seed is None:
        seed = random.SystemRandom().randrange(1, 10 ** 6)
    rng = random.Random(seed)
    while True:
        shapes = rng.sample(SHAPES, 4)
        if sum(1 for s, _ in shapes if s[-1] == "fall") >= 2:
            break
    def mixed(pair):
        (shape, _plain), got = pair
        return (shape[-1] == "fall") == (got == GETS[0])
    while True:
        gets = [rng.choice(GETS) for _ in shapes]
        if sum(1 for pair in zip(shapes, gets) if mixed(pair)) >= 2:
            break
    starts = STARTS[:]
    rng.shuffle(starts)
    starts.append(rng.choice(STARTS))
    rng.shuffle(starts)
    lines = ["# Draw", "",
             "Drawn by tools/draw.py with seed %d. Take 1 is the straight story and has no draw. "
             "Build each of the others on its line." % seed, ""]
    for i, ((shape, plain), start, got) in enumerate(zip(shapes, starts, gets), start=2):
        lines.append("- Take %d: shape: %s (%s). %s. Starts: %s."
                     % (i, ", ".join(shape), plain, got, start))
    lines += ["", "## Length", "", length_aim()]
    out.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines[4:]))
    print("WROTE %s" % out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
