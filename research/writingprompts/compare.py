#!/usr/bin/env python3
"""What the top story does that lower-ranked stories on the same prompt do not.

    python3 research/writingprompts/compare.py [shelf/writingprompts/table.jsonl.gz] [--all]
    python3 research/writingprompts/compare.py --norms

With --norms it also writes tools/prompt_norms.json: how long the stories
readers rank first run, how long their paragraphs are, and how they are
told. The pipeline takes its default length and its paragraph checks from
that file, so that they are what the data says and not anyone's guess.

Reads the table research/writingprompts/build.py makes. Votes on Reddit
are not a clean measure of quality: a story posted in the first hour is
seen by far more people than one posted later, and a writer with a
following starts ahead. So the comparison here is the hard one. For each
prompt it takes the top story and sets it only against stories that were
posted BEFORE it and still got less than half its votes. The top story
won those contests from behind.

For every measure it prints what the top stories and the others come to,
and then the difference between the top story and the stories it beat
from behind, three ways:

    late       all such contests
    length     only earlier stories within a quarter of the top story's
               length, so that length itself is held still
    unknown    the same, leaving out any story that ends by pointing at
               its writer's own subreddit, so that a following is too

Each difference comes with its distance from zero in standard errors. A
measure is listed when the late difference is at least three standard
errors from zero (--all lists every measure), and starred when it still
is with length held still.
"""
import gzip
import json
import math
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SKIP = {"rank", "score", "minutes after first", "plug", "edit"}


def load(path):
    opener = gzip.open if str(path).endswith(".gz") else open
    with opener(path, "rt", encoding="utf-8") as fh:
        return [json.loads(l) for l in fh if l.strip()]


def beaten_from_behind(entry, by_length=False, unknown=False):
    top = entry["stories"][0]
    if unknown and top["plug"]:
        return top, []
    out = [s for s in entry["stories"][1:]
           if s["minutes after first"] < top["minutes after first"] and s["score"] * 2 <= top["score"]
           and not (unknown and s["plug"])]
    if by_length:
        out = [s for s in out if 0.75 * top["words"] <= s["words"] <= 1.25 * top["words"]]
    return top, out


def difference(table, key, **how):
    """(mean of top minus the stories it beat, standard errors from zero, prompts)."""
    d = []
    for entry in table:
        top, others = beaten_from_behind(entry, **how)
        others = [s[key] for s in others if key in s]
        if others and key in top:
            d.append(top[key] - statistics.mean(others))
    if len(d) < 30:
        return None
    mean, sd = statistics.mean(d), statistics.pstdev(d)
    return mean, (mean / (sd / math.sqrt(len(d))) if sd else 0.0), len(d)


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    path = Path(args[0]) if args else ROOT / "shelf" / "writingprompts" / "table.jsonl.gz"
    if not path.is_file():
        print("No table at %s. Run research/writingprompts/build.py first." % path)
        return 2
    table = load(path)
    keys = sorted({k for e in table for s in e["stories"] for k in s} - SKIP)
    tops = [e["stories"][0] for e in table]
    rest = [s for e in table for s in e["stories"][1:]]
    late = sum(1 for e in table if beaten_from_behind(e)[1])
    q = lambda v, p: sorted(v)[int(p * (len(v) - 1))]
    w = [t["words"] for t in tops]
    print("%d prompts, %d stories. In %d prompts the top story was posted after a story it then beat two to one."
          % (len(table), len(tops) + len(rest), late))
    print("top stories: %d words at the median (middle half %d to %d); the others %d"
          % (q(w, .5), q(w, .25), q(w, .75), statistics.median(s["words"] for s in rest)))
    print("posted a median of %.0f minutes after the first response; the others %.0f"
          % (statistics.median(t["minutes after first"] for t in tops),
             statistics.median(s["minutes after first"] for s in rest)))
    print("end by pointing at the writer's own subreddit: top %.0f%%, others %.0f%%"
          % (100.0 * statistics.mean(t["plug"] for t in tops), 100.0 * statistics.mean(s["plug"] for s in rest)))
    for flag, label in ((1, "says"), (0, "does not say")):
        tp = [e["stories"][0] for e in table if e["addresses you"] == flag]
        if tp:
            print("when the prompt %s 'you' (%d prompts), top stories are told as I %.0f%%, as you %.0f%%, otherwise %.0f%%"
                  % (label, len(tp), 100 * statistics.mean(t["first person"] for t in tp),
                     100 * statistics.mean(t["second person"] for t in tp),
                     100 * (1 - statistics.mean(t["first person"] + t["second person"] for t in tp))))
    if "--norms" in argv:
        def spread(key):
            v = sorted(t[key] for t in tops if key in t)
            return {"p10": q(v, .10), "p25": q(v, .25), "p50": q(v, .50), "p75": q(v, .75), "p90": q(v, .90)}
        you = [e["stories"][0] for e in table if e["addresses you"]]
        other = [e["stories"][0] for e in table if not e["addresses you"]]
        norms = {"source": "the top-voted story for each of %d prompts from r/WritingPrompts, 2012 to 2022 "
                           "(euclaise/WritingPrompts_preferences)" % len(table),
                 "prompts": len(table),
                 "words": spread("words"), "paragraph words": spread("paragraph words"),
                 "first paragraph words": spread("first paragraph words"),
                 "last paragraph words": spread("last paragraph words"), "spoken %": spread("spoken %"),
                 "told as I when the prompt says you %": round(100 * statistics.mean(t["first person"] for t in you)),
                 "told as you when the prompt says you %": round(100 * statistics.mean(t["second person"] for t in you)),
                 "told as I otherwise %": round(100 * statistics.mean(t["first person"] for t in other))}
        out = ROOT / "tools" / "prompt_norms.json"
        out.write_text(json.dumps(norms, indent=1) + "\n", encoding="utf-8", newline="\n")
        print("WROTE %s" % out)
    print()
    print("%-30s %8s %8s   %-18s %-18s %-18s" % ("measure", "top", "others", "late", "length", "unknown"))
    rows = []
    for k in keys:
        a = difference(table, k)
        if a is None:
            continue
        b = difference(table, k, by_length=True)
        c = difference(table, k, by_length=True, unknown=True)
        tv = [t[k] for t in tops if k in t]
        ov = [s[k] for s in rest if k in s]
        binary = set(tv) | set(ov) <= {0, 1}
        mid = (lambda v: 100.0 * statistics.mean(v)) if binary else statistics.median
        rows.append((abs(a[1]), k, mid(tv), mid(ov), a, b, c, binary))
    for _z, k, tv, ov, a, b, c, binary in sorted(rows, reverse=True):
        if abs(a[1]) < 3 and "--all" not in argv:
            continue
        scale = 100.0 if binary else 1.0
        f = lambda r: "%-18s" % ("-" if r is None else "%+.1f (%+.1f)" % (r[0] * scale, r[1]))
        unit = "%" if binary else " "
        star = "*" if b and abs(b[1]) >= 3 else " "
        print("%-30s %7.1f%s %7.1f%s   %s %s %s %s" % (k, tv, unit, ov, unit, f(a), f(b), f(c), star))
    print()
    print("Differences are top story minus the earlier stories it beat; for yes-or-no measures, in points.")
    print("The figure in brackets is the distance from zero in standard errors. * holds with length held still.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
