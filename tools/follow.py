#!/usr/bin/env python3
"""Is a story harder to follow than stories readers voted first?

    python3 tools/follow.py stories/<name> <stopping reader's report> [--words N]
    python3 tools/follow.py --norms

The reader who stops (pipeline/5-read-stops.md) ends its report with a line
of counts: what it had to piece together, what it was never told, what it
was told late, where it read twice, and what the first page left out. A
count means nothing alone. This sets it beside the same reader's counts on
stories that hundreds of people followed and voted to the top of their
prompt on r/WritingPrompts, kept in tools/follow_norms.json.

The first gate was a guess (opening clear, late and never 0, pieced 3 or
fewer). Tried on six top-voted stories it failed five of them, so it was
measuring the reader's strictness and not the stories. The rule now: a
story is NOT CLEAR when it asks more of its reader than every one of those
stories did, on any count.

The counts are compared as totals, not per 1,000 words. That was tried and
it was wrong. Three stories of ours have a verdict from outside this
script:

    "What the Town Owed Her", 3,869 words: pieced 18, late 4, twice 27. The
        user could not follow it.
    "The One Who Stays", 3,895 words: pieced 8, late 4, twice 24. Five
        judges out of five preferred a 1,098-word story on the same prompt,
        and each said this one's rules were hard to follow.
    That 1,098-word story: pieced 5, late 0, twice 2.

Per 1,000 words all three sit inside the range of the top-voted stories.
As totals the first two are outside it and the third is inside. A reader's
patience is spent over the whole story and is not renewed every thousand
words. So a story much longer than the ones it is set beside (they ran 518
to 1,193 words) will usually be marked, and that is the finding, not a
flaw in the comparison. The rates are still printed, for information.

Three stories is not many, and one reader's counts move by a few from run
to run. Add a line to tools/follow_norms.json for every top-voted story the
stopping reader is tried on (research/writingprompts/bench.py parts) and
the limits firm up. --norms prints the stories they come from.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NORMS = Path(__file__).resolve().parent / "follow_norms.json"
LINE = re.compile(r"STOPS parts=(\d+) pieced=(\d+) never=(\d+) late=(\d+) twice=(\d+) opening=(.*)")
RATES = ("pieced", "late", "twice")


def missing(opening):
    """How many things the first page left out: 0 for clear."""
    o = opening.strip().lower()
    if o.startswith("clear"):
        return 0
    if o.startswith("unclear"):
        return 9
    things = [t for t in re.split(r"[,;]| and ", o.split(":", 1)[-1]) if t.strip()]
    return max(1, len(things))


def read_line(text):
    found = LINE.findall(text)
    if not found:
        return None
    parts, pieced, never, late, twice, opening = found[-1]
    return {"parts": int(parts), "pieced": int(pieced), "never": int(never), "late": int(late),
            "twice": int(twice), "opening": opening.strip(), "opening missing": missing(opening)}


def limits(stories):
    """The most any of the top-voted stories asked of its reader, as totals."""
    out = {m: max(s[m] for s in stories) for m in RATES + ("never", "opening missing")}
    return out


def main(argv):
    if not NORMS.is_file():
        print("No %s: there is nothing to compare with." % NORMS.name)
        return 2
    norms = json.loads(NORMS.read_text(encoding="utf-8"))
    stories = norms["stories"]
    lim = limits(stories)
    if "--norms" in argv:
        print(norms["source"])
        for s in stories:
            print("  %5d words  pieced=%d never=%d late=%d twice=%d opening missing=%d"
                  % (s["words"], s["pieced"], s["never"], s["late"], s["twice"], s["opening missing"]))
        print("limits: pieced %d, late %d, twice %d, never %d; the first page may leave out %d thing"
              % (lim["pieced"], lim["late"], lim["twice"], lim["never"], lim["opening missing"]))
        return 0
    if len(argv) < 3:
        print(__doc__)
        return 2
    folder, report = Path(argv[1]), Path(argv[2])
    got = read_line(report.read_text(encoding="utf-8"))
    if not got:
        print("No STOPS line in %s." % report)
        return 2
    if "--words" in argv:
        words = int(argv[argv.index("--words") + 1])
    else:
        story = folder / "story.md"
        words = len(re.findall(r"[A-Za-z][A-Za-z'’]*", story.read_text(encoding="utf-8"))) if story.is_file() else 0
    if not words:
        print("No story.md in %s: give its length with --words N." % folder)
        return 2
    worse = []
    lengths = sorted(s["words"] for s in stories)
    print("%s, %d words, read in %d parts, beside %d stories readers voted first (%d to %d words):"
          % (folder.name, words, got["parts"], len(stories), lengths[0], lengths[-1]))
    for m in RATES:
        rate = 1000.0 * got[m] / words
        low, high = min(s[m] for s in stories), lim[m]
        rates = [1000.0 * s[m] / s["words"] for s in stories]
        mark = ""
        if got[m] > high:
            worse.append(m)
            mark = "  MORE than any of them"
        print("  %-7s %3d (theirs ran %d to %d)%s   [%.1f per 1,000 words; theirs %.1f to %.1f]"
              % (m, got[m], low, high, mark, rate, min(rates), max(rates)))
    mark = ""
    if got["never"] > lim["never"]:
        worse.append("never")
        mark = "  MORE than any of them"
    print("  %-7s %3d (theirs ran 0 to %d)%s" % ("never", got["never"], lim["never"], mark))
    mark = ""
    if got["opening missing"] > lim["opening missing"]:
        worse.append("opening")
        mark = "  MORE than any of them"
    print("  opening %s (theirs left out %d thing at most)%s" % (got["opening"], lim["opening missing"], mark))
    if worse:
        print("FOLLOW not clear: %s" % ", ".join(worse))
    else:
        print("FOLLOW clear")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
