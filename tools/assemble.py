#!/usr/bin/env python3
"""Join a story's scenes into story.md, or check their lengths.

    python3 tools/assemble.py stories/<name>            write story.md
    python3 tools/assemble.py stories/<name> --check    only print the lengths
    python3 tools/assemble.py stories/<name> --partial  write it anyway
    python3 tools/assemble.py stories/<name> --restore 2
                                 put back the scenes of kept copy 2, then write

Prints each scene's length against the budget on its card. A scene more
than a fifth over or under its budget is flagged. story.md is written
only when every scene in the outline has a file and progress.md records
each one as accepted. --partial writes it regardless, for a look at work
in progress.

With story.md it writes two working files under tmp/runs/<name>/:
story-numbered.md, the same story with a number in front of every
paragraph, for the readers; and story-map.tsv, which says which scene each
numbered paragraph belongs to, for tools/needle.py. It also keeps a numbered copy
of the story and its scenes (tmp/runs/<name>/assembled-1, -2, ...) each
time it writes, so that a revision a reader did not prefer can be undone
with --restore.
"""
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import storyfiles as sf  # noqa: E402

BREAK = "\n\n* * *\n\n"
SLACK = 0.20


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    flags = {a for a in argv[1:] if a.startswith("--")}
    restore = None
    if "--restore" in flags:
        if len(args) != 2 or not args[1].isdigit():
            print(__doc__)
            return 2
        restore = int(args.pop())
    if len(args) != 1 or flags - {"--check", "--partial", "--restore"}:
        print(__doc__)
        return 2
    folder = Path(args[0])
    if not folder.is_dir():
        print("No such folder: %s" % folder)
        return 2
    run = Path("tmp") / "runs" / folder.resolve().name
    if restore is not None:
        kept = run / ("assembled-%d" % restore)
        if not (kept / "scenes").is_dir():
            print("No kept copy %s" % kept)
            return 1
        (folder / "scenes").mkdir(exist_ok=True)
        for src in sorted((kept / "scenes").glob("[0-9][0-9].md")):
            shutil.copyfile(src, folder / "scenes" / src.name)
        print("RESTORED the scenes of %s" % kept)

    budget, weight = {}, {}
    outline = sf.read(folder / "outline.md")
    if outline:
        for n, _name, f, _body in sf.scene_cards(outline):
            budget[n] = sf.as_int(f.get("words")) or 0
            weight[n] = (f.get("weight") or "").strip().lower()
    files = sf.scene_files(folder)
    numbers = sorted(set(budget) | set(files))
    if not numbers:
        print("No scenes and no outline in %s" % folder)
        return 1

    missing, off, total, parts, kept = [], [], 0, [], []
    print("scene  words  budget  ")
    for n in numbers:
        if n not in files:
            missing.append(n)
            print("  %02d      -   %5s  missing" % (n, budget.get(n, "-")))
            continue
        text = sf.scene_text(files[n])
        count = sf.words(text)
        total += count
        parts.append(text)
        kept.append(n)
        note = ""
        b = budget.get(n)
        if b:
            if count > b * (1 + SLACK):
                note = "over by %d%%" % round(100 * (count - b) / b)
            elif count < b * (1 - SLACK):
                note = "under by %d%%" % round(100 * (b - count) / b)
            if note:
                off.append(n)
        elif n not in budget:
            note = "no card in the outline"
        print("  %02d  %5d   %5s  %s %s" % (n, count, b if b else "-", weight.get(n, ""), note))

    length = None
    premise = sf.read(folder / "bible" / "premise.md")
    if premise:
        length = sf.as_int(sf.fields(premise).get("length"))
    print("total  %d words%s" % (total, (" of %d planned" % length) if length else ""))
    if off:
        print("LENGTH scenes outside their budget: %s" % ", ".join("%02d" % n for n in off))
    if missing:
        print("MISSING scenes: %s" % ", ".join("%02d" % n for n in missing))

    if "--check" in flags:
        return 0
    done = sf.progress(folder)
    unaccepted = [n for n in numbers if n in files and ("scene %02d" % n) not in done]
    if unaccepted:
        print("NOT ACCEPTED scenes with no line in progress.md: %s"
              % ", ".join("%02d" % n for n in unaccepted))
    if (missing or unaccepted) and "--partial" not in flags:
        print("story.md not written: every scene must be written and recorded as accepted first. "
              "Use --partial to write it anyway.")
        return 1
    name = (sf.title(premise) if premise else None) or folder.name.replace("-", " ").title()
    story = "# %s\n\n%s\n" % (name, BREAK.join(parts))
    (folder / "story.md").write_text(story, encoding="utf-8", newline="\n")
    print("WROTE %s (%d words)" % (folder / "story.md", sf.words(story) - sf.words(name)))
    run.mkdir(parents=True, exist_ok=True)
    if restore is None:
        k = 1
        while (run / ("assembled-%d" % k)).exists():
            k += 1
        keep = run / ("assembled-%d" % k)
        (keep / "scenes").mkdir(parents=True)
        for n in kept:
            shutil.copyfile(files[n], keep / "scenes" / files[n].name)
        shutil.copyfile(folder / "story.md", keep / "story.md")
        print("KEPT a copy in %s" % keep)
    numbered, rows, k = ["# %s" % name, ""], [], 0
    # The same paragraphs cut into parts for the reader who stops: the opening page (about the
    # first 250 words), the rest of the first scene, then a part for each later scene. That
    # reader answers for each part before opening the next, so it must not be handed the whole.
    pieces, opening_words = [[]], 0
    for n, text in zip(kept, parts):
        if rows:
            numbered += ["* * *", ""]
            pieces.append([])
        for par in [x.strip() for x in re.split(r"\n\s*\n", text) if x.strip()]:
            k += 1
            numbered += ["[%d] %s" % (k, par), ""]
            rows.append("%d\t%d\t%s" % (k, n, " ".join(par.split()[:7])))
            pieces[-1].append("[%d] %s" % (k, par))
            if len(pieces) == 1 and opening_words < 250:
                opening_words += len(par.split())
                if opening_words >= 250:
                    pieces.append([])
    pieces = [x for x in pieces if x]
    part_dir = run / "parts"
    if part_dir.exists():
        shutil.rmtree(part_dir)
    part_dir.mkdir(parents=True)
    for i, piece in enumerate(pieces):
        head = ("# %s\n\n" % name) if i == 0 else ""
        (part_dir / ("part-%02d.md" % i)).write_text(head + "\n\n".join(piece) + "\n",
                                                     encoding="utf-8", newline="\n")
    (run / "story-numbered.md").write_text("\n".join(numbered), encoding="utf-8", newline="\n")
    (run / "story-map.tsv").write_text("\n".join(rows) + "\n", encoding="utf-8", newline="\n")
    print("WROTE %s (%d numbered paragraphs)" % (run / "story-numbered.md", k))
    print("WROTE %s (%d parts, for the reader who stops)" % (part_dir, len(pieces)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
