#!/usr/bin/env python3
"""Show how fast each scene of a story moves.

    python3 tools/pace.py stories/<name>

For every scene file it prints the words, the share spoken aloud, the
average sentence length, the longest stretch with no speech, and which of
the plan's three turns the scene is. Manuscript analysers draw this as a
pacing graph: fast passages are short sentences and talk, slow ones are
long sentences and stretches of telling.

It marks three things about pace. A story whose scenes all move at one
pace: published novels vary it. A climax that is the slowest scene in the
story. And a climax that is the talkiest scene. It marks three about
paragraphs, set against five thousand stories that readers of writing
prompts ranked first: an opening paragraph, an average paragraph or a
closing paragraph longer than three in four of those. It also prints how much of the whole
story is spoken aloud, for information: published books differ too much
on that for any limit to mean something.
"""
import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import storyfiles as sf  # noqa: E402
import tells  # noqa: E402


FALLBACK = {"prompts": 5122, "paragraph words": {"p25": 24, "p75": 47},
            "first paragraph words": {"p25": 13, "p75": 63}, "last paragraph words": {"p25": 7, "p75": 34}}


def prompt_norms():
    """What the stories readers of prompts rank first do, from tools/prompt_norms.json."""
    try:
        return json.loads((Path(__file__).resolve().parent / "prompt_norms.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return FALLBACK


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    folder = Path(argv[1])
    files = sf.scene_files(folder)
    if not files:
        print("No scenes in %s" % folder)
        return 1
    turn = {}
    outline = sf.read(folder / "outline.md")
    if outline:
        for n, _nm, f, _b in sf.scene_cards(outline):
            v = (f.get("turn") or "").lower()
            turn[n] = next((t for t in ("no return", "setback", "climax") if t in v), "")
    rows = []
    for n in sorted(files):
        text = sf.scene_text(files[n])
        words, measured = tells.measure(text)
        got = {r["label"]: r["value"] for r in measured if r.get("label")}
        sents = [s for p in tells.paragraphs(text) for s in tells.sentences(p)]
        lens = [sf.words(s) for s in sents if sf.words(s)]
        rows.append((n, words, got.get("words spoken aloud", 0.0),
                     statistics.mean(lens) if lens else 0.0,
                     got.get("longest stretch without speech", 0), turn.get(n, "")))
    print("  scene  words  spoken  sentence  longest quiet  turn")
    for n, words, spoken, mean, quiet, t in rows:
        print("  %5d  %5d  %5.0f%%  %8.1f  %13d  %s" % (n, words, spoken, mean, quiet, t))
    flags = 0
    means = [r[3] for r in rows if r[3]]
    if len(means) >= 3:
        spread = statistics.pstdev(means) / statistics.mean(means)
        if spread < 0.08:
            flags += 1
            print("LOOK  every scene moves at one pace: average sentence length varies by only "
                  "%.0f%% from scene to scene" % (100 * spread))
        slowest = max(rows, key=lambda r: r[3])
        if slowest[5] == "climax":
            flags += 1
            print("LOOK  the climax (scene %d) has the longest sentences in the story. The scene "
                  "that settles it usually moves fastest" % slowest[0])
        talkiest = max(rows, key=lambda r: r[2])
        if talkiest[5] == "climax" and talkiest[2] > 40:
            flags += 1
            print("LOOK  the climax (scene %d) is the talkiest scene in the story (%.0f%% spoken). "
                  "Check that something is decided or done in it, and not explained"
                  % (talkiest[0], talkiest[2]))
    # Paragraphs: how the story opens, runs and ends, beside the stories readers of prompts rank first.
    pars = [tells.paragraphs(sf.scene_text(files[n])) for n in sorted(files)]
    flat = [p for ps in pars for p in ps]
    if flat:
        first, last = sf.words(pars[0][0]), sf.words(pars[-1][-1])
        mean = sum(sf.words(p) for p in flat) / float(len(flat))
        whole = bool(outline) and len(files) >= len(sf.scene_cards(outline))
        print("  paragraphs: %.0f words on average; the first is %d words%s"
              % (mean, first, ("; the last is %d" % last) if whole else ""))
        pn = prompt_norms()
        a, f, l = pn["paragraph words"], pn["first paragraph words"], pn["last paragraph words"]
        print("  for scale, the stories readers of prompts rank first: %d to %d on average, a first "
              "paragraph of %d to %d words and a last of %d to %d (the middle half of %d)"
              % (a["p25"], a["p75"], f["p25"], f["p75"], l["p25"], l["p75"], pn.get("prompts", 0)))
        if first > f["p75"]:
            flags += 1
            print("LOOK  the story opens on a paragraph of %d words. Three top stories in four open on "
                  "a shorter one, and the stories they beat opened on longer ones. Get to the first "
                  "thing that happens" % first)
        if mean > a["p75"]:
            flags += 1
            print("LOOK  paragraphs run to %.0f words on average. Three top stories in four run "
                  "shorter, and shorter paragraphs are the steadiest difference between the stories "
                  "readers rank first and the ones they beat" % mean)
        if whole and last > l["p75"]:
            flags += 1
            print("LOOK  the story ends on a paragraph of %d words. Three top stories in four end on "
                  "a shorter one, and four in ten on a line of twelve words or fewer. Stop on the "
                  "payoff" % last)
    total = sum(r[1] for r in rows)
    if total:
        spoken = sum(r[1] * r[2] / 100.0 for r in rows) / total * 100
        print("  whole story: %.0f%% spoken. For scale and not as a limit: general fiction of 1961 "
              "and top-voted prompt stories average a fifth, older adventure and fantasy a third, and "
              "single books run from almost none to four-fifths" % spoken)
    print("PACE flagged=%d" % flags)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
