#!/usr/bin/env python3
"""Set the limits in tools/tells.py from books you choose.

    python3 tools/calibrate.py <folder or files> [--source "what these are"]
    python3 tools/calibrate.py --show               print the norms in use

Manuscript analysers do not judge a draft against a rule. They compare it
with published books: how much of the text is speech, how often a word is
repeated, how many adverbs. This does the same with books of your own
choosing. Give it plain-text files (.txt or .md) of fiction you admire, in
a folder such as shelf/, which Git ignores. It cuts each file into pieces
of about 2,000 words, runs every count in tools/tells.py over each piece,
and writes the average and the spread of each count to tools/norms.json.
From then on tools/tells.py marks LOOK when a scene falls outside what
those books do.

Only numbers go into norms.json. No text from the books is kept.
"""
import json
import re
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tells  # noqa: E402

PIECE = 2000
OUT = Path(__file__).resolve().parent / "norms.json"


def pieces(text):
    pars = [p for p in re.split(r"\n\s*\n", text) if p.strip()]
    out, cur, size = [], [], 0
    for p in pars:
        cur.append(p)
        size += len(p.split())
        if size >= PIECE:
            out.append("\n\n".join(cur))
            cur, size = [], 0
    if size >= PIECE / 2 or not out:
        out.append("\n\n".join(cur))
    return [o for o in out if len(o.split()) >= 300]


def show():
    table = tells.norms()
    if not table.get("measures"):
        print("No norms.json. tools/tells.py is using its rules of thumb.")
        return 0
    print("%s\n%d pieces, %d words" % (table.get("source", ""), table.get("samples", 0),
                                         table.get("words", 0)))
    print("  %-46s %9s %8s %12s" % ("count", "average", "spread", "LOOK when"))
    for label, e in table["measures"].items():
        direction, limit, where = tells.limit_for(label, table)
        if direction is None:
            when = "printed, never marked"
        elif where != "norms":
            when = "(length-bound: rule of thumb)"
        elif direction == "range":
            when = "outside %.1f to %.1f" % limit
        else:
            when = ("over %.1f" if direction == "max" else "under %.2f") % limit
        if label in tells.FLOORS:
            when += ", LOW under %.1f" % tells.floor_for(label, table)
        print("  %-46s %9.2f %8.2f   %s" % (label, e["mean"], e["sd"], when))
    return 0


def main(argv):
    if "--show" in argv:
        return show()
    source, args, i = None, [], 1
    while i < len(argv):
        if argv[i] == "--source" and i + 1 < len(argv):
            source = argv[i + 1]
            i += 2
            continue
        args.append(argv[i])
        i += 1
    if not args:
        print(__doc__)
        return 2
    files = []
    for a in args:
        p = Path(a)
        if p.is_dir():
            files += sorted(f for f in p.rglob("*") if f.suffix.lower() in (".txt", ".md"))
        elif p.is_file():
            files.append(p)
        else:
            print("No such file or folder: %s" % a)
            return 2
    values, samples, words = {}, 0, 0
    for f in files:
        for piece in pieces(tells.body(f)):
            n, rows = tells.measure(piece)
            samples += 1
            words += n
            for r in rows:
                if r.get("label") and r.get("ok", True):
                    values.setdefault(r["label"], []).append(float(r["value"]))
    if samples < 3:
        print("Only %d usable pieces of 300 words or more in %d files. Three at least are needed."
              % (samples, len(files)))
        return 1
    measures = {}
    for label, vals in values.items():
        if len(vals) >= 3:
            ordered = sorted(vals)
            measures[label] = {"mean": round(statistics.mean(vals), 3),
                               "sd": round(statistics.pstdev(vals), 3), "n": len(vals),
                               "low": round(ordered[int(round(0.02 * (len(ordered) - 1)))], 3)}
    table = {"source": source or ("%d files given to tools/calibrate.py" % len(files)),
             "samples": samples, "words": words, "measures": measures}
    OUT.write_text(json.dumps(table, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("WROTE %s from %d files" % (OUT, len(files)))
    return show()


if __name__ == "__main__":
    sys.exit(main(sys.argv))
