#!/usr/bin/env python3
"""Say exactly what a revision changed, and whether it took out anything readers had marked up.

    python3 tools/changed.py stories/<name> <before> <after>
    python3 tools/changed.py stories/<name> <before> <after> --tally <scripts-N.txt> <copy>

<before> and <after> are the numbers of two copies that tools/assemble.py
kept under tmp/runs/<name>/assembled-N. The script sets the two side by
side scene by scene and prints every paragraph that was taken out, put in
or reworded, with its number in each copy, and marks the ones that hold
speech.

With --tally it also reads the list that tools/needle.py printed under
"Marked up by two or more readers. Leave these alone", takes those
paragraphs from the copy the tally was counted on (<copy>, a number), and
says which of them stood in the earlier story and do not stand, word for
word, in the later one.

This is for the revision checker, who is handed the output so that it
reads what changed and not the whole story four times. It is also the
guard for a fault of the first run: the last pass cut nine lines that
readers had marked up, and nothing noticed, because the editor who cut
them had never been shown the tally. A person still decides what to do
about a line this prints. The script only makes sure someone sees it.

The last line is
CHANGED scenes=<numbers> paragraphs=<n> spoken=<n> lost=<n>
"""
import difflib
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import storyfiles as sf  # noqa: E402


def paragraphs(path):
    return [x.strip() for x in re.split(r"\n\s*\n", sf.scene_text(path)) if x.strip()]


def copy(run, number):
    """[(scene number, [paragraphs])] and {paragraph: story-wide number} for one kept copy."""
    folder = run / ("assembled-%s" % number)
    if not (folder / "scenes").is_dir():
        return None, None
    scenes, where, k = [], {}, 0
    for p in sorted((folder / "scenes").glob("[0-9][0-9].md")):
        pars = paragraphs(p)
        scenes.append((int(p.stem), pars))
        for par in pars:
            k += 1
            where.setdefault(par, k)
    return scenes, where


def spoken(par):
    return bool(sf.speech(par))


def short(par, n=26):
    w = par.split()
    return " ".join(w[:n]) + (" ..." if len(w) > n else "")


def marked_up(path):
    """Paragraph numbers under needle's 'Leave these alone' heading."""
    text = Path(path).read_text(encoding="utf-8")
    out, on = [], False
    for line in text.splitlines():
        if "Marked up by two or more" in line:
            on = True
            continue
        if on:
            if not line.strip() or line.startswith("#") or (line.strip() and not line.startswith(" ")):
                if out:
                    break
                if line.startswith("#"):
                    break
                continue
            out += [int(n) for n in re.findall(r"\[(\d+)\]", line)]
    return out


def main(argv):
    args = list(argv[1:])
    tally = None
    if "--tally" in args:
        i = args.index("--tally")
        tally = (args[i + 1], args[i + 2])
        del args[i:i + 3]
    if len(args) != 3:
        print(__doc__)
        return 2
    story = Path(args[0])
    run = story.resolve().parent.parent / "tmp" / "runs" / story.name
    before, bwhere = copy(run, args[1])
    after, awhere = copy(run, args[2])
    if before is None or after is None:
        print("No kept copy assembled-%s or assembled-%s under %s" % (args[1], args[2], run))
        return 2
    after_by = dict(after)
    changed_scenes, n_changed, n_spoken = [], 0, 0
    print("# What changed between copy %s and copy %s\n" % (args[1], args[2]))
    for n, old in before:
        new = after_by.get(n, [])
        if old == new:
            continue
        changed_scenes.append(n)
        ow, nw = sum(len(p.split()) for p in old), sum(len(p.split()) for p in new)
        print("## Scene %d  (%d words before, %d after)\n" % (n, ow, nw))
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(a=old, b=new, autojunk=False).get_opcodes():
            if tag == "equal":
                continue
            olds, news = old[i1:i2], new[j1:j2]
            # pair reworded paragraphs by likeness, and report the rest as taken out or put in
            used = set()
            for o in olds:
                best, score = None, 0.0
                for k, c in enumerate(news):
                    if k in used:
                        continue
                    s = difflib.SequenceMatcher(a=o, b=c, autojunk=False).ratio()
                    if s > score:
                        best, score = k, s
                talk = " (speech)" if spoken(o) else ""
                if best is not None and score >= 0.45:
                    used.add(best)
                    c = news[best]
                    talk = " (speech)" if (spoken(o) or spoken(c)) else ""
                    print("REWORDED%s\n  before [%d]: %s\n  after  [%d]: %s\n"
                          % (talk, bwhere[o], o, awhere[c], c))
                else:
                    print("TAKEN OUT%s\n  before [%d]: %s\n" % (talk, bwhere[o], o))
                n_changed += 1
                n_spoken += 1 if talk else 0
            for k, c in enumerate(news):
                if k not in used:
                    talk = " (speech)" if spoken(c) else ""
                    print("PUT IN%s\n  after  [%d]: %s\n" % (talk, awhere[c], c))
                    n_changed += 1
                    n_spoken += 1 if talk else 0
    lost = 0
    if tally:
        counted, cwhere = copy(run, tally[1])
        if counted is None:
            print("No kept copy assembled-%s for the tally" % tally[1])
            return 2
        by_number = {v: k for k, v in cwhere.items()}
        numbers = marked_up(tally[0])
        after_all = set(awhere)
        before_all = set(bwhere)
        print("## Paragraphs readers marked up (%s, counted on copy %s)\n" % (Path(tally[0]).name, tally[1]))
        for num in numbers:
            par = by_number.get(num)
            if par is None:
                continue
            if par in before_all and par not in after_all:
                lost += 1
                close = difflib.get_close_matches(par, list(after_all), n=1, cutoff=0.45)
                print("LOST  marked up by readers, stood in copy %s, and is %s in copy %s\n  was: %s\n%s"
                      % (args[1], "reworded" if close else "gone", args[2], par,
                         ("  now: %s\n" % close[0]) if close else ""))
        if not lost:
            print("None of the %d marked-up paragraphs that stood in copy %s was changed.\n"
                  % (len([n for n in numbers if by_number.get(n) in before_all]), args[1]))
    print("CHANGED scenes=%s paragraphs=%d spoken=%d lost=%d"
          % (",".join(str(n) for n in changed_scenes) or "none", n_changed, n_spoken, lost))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
