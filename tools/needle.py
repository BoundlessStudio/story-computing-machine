#!/usr/bin/env python3
"""Add up where readers' attention dropped, paragraph by paragraph.

    python3 tools/needle.py stories/<name> <report> <report> [<report> ...]

Each reader works from tmp/runs/<name>/story-numbered.md, which
tools/assemble.py writes with a number in front of every paragraph, and
ends their report with lines such as

    DROPPED: 12, 13, 27-29
    ROSE: 4, 19
    CUT: 8, 12, 30
    STOPPED: 14        (or "none": where they would have put it down for good)

This reads those lines from every report and prints, scene by scene, the
paragraphs that two or more readers marked. One reader's mark is an
opinion. The same paragraph marked by readers who never saw each other's
work is a finding, and the editor starts there.
"""
import re
import sys
from collections import defaultdict
from pathlib import Path

LINE = re.compile(r"^\W*(DROPPED|ROSE|CUT|STOPPED)\W*:\s*(.*)$", re.I)
# A list of paragraphs is numbers, ranges, commas and brackets, or "none".
# Anything with a sentence in it is somebody's answer in words and is not
# counted. On this pipeline's first run the readers' role files had a line
# labelled CUT ("the section you would cut, and why"), the same label as the
# cutter's list, and this script read "Section 1 ... from 53 to 72" as
# twenty-one paragraphs marked down. The readers' label is now SHORTEN.
LIST = re.compile(r"^(?:none|[\d\s,;\[\]\-–.]|to|and)+$", re.I)


def numbers(text):
    out = set()
    for a, b in re.findall(r"(\d+)\s*(?:-|–|to)\s*(\d+)", text):
        if int(a) <= int(b) <= int(a) + 40:
            out.update(range(int(a), int(b) + 1))
    text = re.sub(r"(\d+)\s*(?:-|–|to)\s*(\d+)", " ", text)
    out.update(int(x) for x in re.findall(r"\d+", text))
    return out


def main(argv):
    if len(argv) < 4:
        print(__doc__)
        return 2
    folder = Path(argv[1])
    run = Path("tmp") / "runs" / folder.resolve().name
    scene_of, first_words = {}, {}
    m = run / "story-map.tsv"
    if not m.is_file():
        print("No %s. Run tools/assemble.py first." % m)
        return 1
    for row in m.read_text(encoding="utf-8").splitlines():
        par, scene, opening = (row.split("\t") + ["", ""])[:3]
        if par.isdigit():
            scene_of[int(par)] = int(scene)
            first_words[int(par)] = opening
    marks = {"DROPPED": defaultdict(set), "ROSE": defaultdict(set), "CUT": defaultdict(set)}
    readers, stopped, asked, skipped = 0, [], 0, []
    for f in argv[2:]:
        p = Path(f)
        if not p.is_file():
            print("No such file: %s" % f)
            return 2
        got = False
        for line in p.read_text(encoding="utf-8").splitlines():
            hit = LINE.match(line.strip().strip("`*"))
            if hit and hit.group(1).upper() == "STOPPED":
                got = True
                asked += 1
                where = sorted(n for n in numbers(hit.group(2)) if n in scene_of)
                if where:
                    stopped.append((where[0], p.name))
                continue
            if hit and not LIST.match(hit.group(2).strip().strip("`*")):
                skipped.append((p.name, hit.group(1).upper()))
                continue
            if hit:
                got = True
                for n in numbers(hit.group(2)):
                    if n in scene_of:
                        marks[hit.group(1).upper()][n].add(p.name)
        readers += got
        if not got:
            print("note: %s has no DROPPED, ROSE or CUT line" % f)
    for name, label in skipped:
        print("note: %s has a %s line that is not a list of paragraphs; not counted" % (name, label))
    low = defaultdict(set)
    for kind in ("DROPPED", "CUT"):
        for n, who in marks[kind].items():
            low[n] |= who
    print("%d reports read" % readers)
    agreed = sorted(n for n, who in low.items() if len(who) >= 2)
    by_scene = defaultdict(list)
    for n in agreed:
        by_scene[scene_of[n]].append(n)
    print("\nMarked down by two or more readers (attention dropped, or marked to cut):")
    if not agreed:
        print("  none")
    for scene in sorted(by_scene):
        print("  scene %02d" % scene)
        for n in by_scene[scene]:
            print("    [%d] %d readers  %s..." % (n, len(low[n]), first_words.get(n, "")))
    per_scene = defaultdict(int)
    for n in low:
        per_scene[scene_of[n]] += len(low[n])
    size = defaultdict(int)
    for n, s in scene_of.items():
        size[s] += 1
    print("\nMarks against each scene, for its size:")
    for scene in sorted(size):
        print("  scene %02d  %2d marks over %2d paragraphs" % (scene, per_scene.get(scene, 0), size[scene]))
    high = sorted(n for n, who in marks["ROSE"].items() if len(who) >= 2)
    print("\nMarked up by two or more readers. Leave these alone:")
    print("  " + (", ".join("[%d]" % n for n in high) if high else "none"))
    if asked:
        print("\nWould have put the story down: %d of %d readers%s"
              % (len(stopped), asked,
                 "".join("\n  at [%d], in scene %02d (%s)" % (n, scene_of[n], who)
                         for n, who in sorted(stopped))))
    print("NEEDLE agreed=%d rose=%d stopped=%d" % (len(agreed), len(high), len(stopped)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
