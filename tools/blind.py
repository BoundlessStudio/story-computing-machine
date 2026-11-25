#!/usr/bin/env python3
"""Make a blind pair out of two versions of the same thing.

    python3 tools/blind.py <first file> <second file> --out <folder>

Copies the two files into <folder> as one.md and two.md in an order chosen
by dice, with any heading lines taken off, and writes which is which to
<folder>/key.txt. Hand a chooser one.md and two.md and nothing else. Open
key.txt only after the chooser has answered.

A chooser who knows which version is newer, or which one came from the
longer process, leans toward it. This takes the knowledge away.
"""
import random
import sys
from pathlib import Path


def clean(path):
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    while lines and (not lines[0].strip() or lines[0].startswith("#")):
        lines.pop(0)
    return "\n".join(lines).strip() + "\n"


def main(argv):
    if "--out" not in argv:
        print(__doc__)
        return 2
    i = argv.index("--out")
    files = [a for j, a in enumerate(argv[1:], start=1) if j not in (i, i + 1)]
    if len(files) != 2 or i + 1 >= len(argv):
        print(__doc__)
        return 2
    for f in files:
        if not Path(f).is_file():
            print("No such file: %s" % f)
            return 2
    out = Path(argv[i + 1])
    out.mkdir(parents=True, exist_ok=True)
    order = files[:]
    random.SystemRandom().shuffle(order)
    for name, src in zip(("one", "two"), order):
        (out / (name + ".md")).write_text(clean(src), encoding="utf-8", newline="\n")
    (out / "key.txt").write_text("one = %s\ntwo = %s\n" % tuple(order), encoding="utf-8", newline="\n")
    print("WROTE %s and %s" % (out / "one.md", out / "two.md"))
    print("The key is in %s. Do not open it, or show it, until the chooser has answered." % (out / "key.txt"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
