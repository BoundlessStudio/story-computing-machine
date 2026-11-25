#!/usr/bin/env python3
"""Set a blind summary of the finished story beside the plan it was built from.

    python3 tools/compare_plan.py stories/<name> <the summariser's report>

The summariser (pipeline/5-read-back.md) reads the finished story and
nothing else, and says what it found there: whose story it is, where the
point of no return, the worst moment and the settling scene fall, whether
the central person got what they wanted, what was lost, and what the story
is about underneath. This sets those answers beside the plan.

Where the two agree, the story the plan described is the story on the
page. Where they differ, a reader is not getting what was planned, and the
editor needs to know which scene to look at. One answer is checked
differently: if the summariser can quote a line in which the story says
outright what it is about, the story has explained itself, which the plan
forbids.

Manuscript analysers sell this as a report: the outline is rebuilt from
the manuscript and the author compares it with what they meant to write.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import storyfiles as sf  # noqa: E402

LABELS = ["LOGLINE", "CENTRE", "WANTS", "NO RETURN", "WORST", "SETTLED", "GETS IT", "ENDS", "LOST",
          "OTHER WAY", "ABOUT", "STATED"]
LINE = re.compile(r"^\W*(%s)\W*:\s*(.*)$" % "|".join(LABELS), re.I)


def main(argv):
    if len(argv) != 3:
        print(__doc__)
        return 2
    folder, report = Path(argv[1]), Path(argv[2])
    premise = sf.read(folder / "bible" / "premise.md")
    outline = sf.read(folder / "outline.md")
    if premise is None or outline is None or not report.is_file():
        print("Needs bible/premise.md, outline.md and the report file.")
        return 2
    said = {}
    for line in report.read_text(encoding="utf-8").splitlines():
        m = LINE.match(line.strip().strip("`*"))
        if m:
            said[m.group(1).upper()] = m.group(2).strip().strip("`")
    missing = [l for l in LABELS if l not in said]
    if missing:
        print("note: the report has no line for: %s" % ", ".join(missing))
    pf = sf.fields(premise)
    cards = sf.scene_cards(outline)
    numbers = [n for n, _nm, _f, _b in cards]
    turn = {}
    for n, _nm, f, _b in cards:
        v = (f.get("turn") or "").lower()
        for t in ("no return", "setback", "climax"):
            if t in v:
                turn[t] = n
    differ = 0

    def num(label):
        m = re.search(r"\d+", said.get(label, ""))
        return int(m.group(0)) if m else None

    print("Turns (scene numbers; the story's sections are its scenes in order)")
    for label, key in (("NO RETURN", "no return"), ("WORST", "setback"), ("SETTLED", "climax")):
        got, planned = num(label), turn.get(key)
        section = numbers.index(planned) + 1 if planned in numbers else None
        same = got is not None and got == section
        differ += not same
        print("  %-10s planned: scene %s   found: section %s   %s"
              % (label, planned, got if got is not None else "?", "same" if same else "DIFFERENT"))

    planned = (pf.get("gets it") or "").strip().lower()[:3].strip()
    found = (said.get("GETS IT") or "").strip().lower()
    same = bool(planned) and found.startswith(planned[:2])
    differ += not same
    print("  %-10s planned: %s   found: %s   %s" % ("GETS IT", planned or "?", found or "?",
                                                     "same" if same else "DIFFERENT"))
    shape = re.findall(r"\b(rise|fall)\b", (pf.get("shape") or "").lower())
    planned = {"rise": "better", "fall": "worse"}.get(shape[-1] if shape else "", "?")
    found = (said.get("ENDS") or "").lower()
    same = planned in found and not ("better" in found and "worse" in found)
    differ += not same
    print("  %-10s planned: %s off   found: %s   %s" % ("ENDS", planned, found or "?",
                                                         "same" if same else "DIFFERENT"))
    whose = pf.get("whose story", "")
    same = bool(said.get("CENTRE")) and (sf.matches(whose, [said["CENTRE"]])
                                          or sf.matches(said["CENTRE"], [whose]))
    differ += not same
    print("  %-10s planned: %s   found: %s   %s" % ("CENTRE", whose.strip(), said.get("CENTRE", "?"),
                                                     "same" if same else "DIFFERENT"))

    print("\nFor the editor to judge, side by side")
    for label, key in (("LOST", "cost"), ("OTHER WAY", "other way"), ("ABOUT", "underneath")):
        print("  %s" % label)
        print("    planned: %s" % (pf.get(key) or "?").strip())
        print("    found:   %s" % said.get(label, "?"))
    print("  LOGLINE as a reader would give it\n    %s" % said.get("LOGLINE", "?"))

    stated = (said.get("STATED") or "").strip()
    out_loud = bool(stated) and not re.match(r"\W*(nowhere|none|no|n/a)\b", stated, re.I)
    if out_loud:
        print("\nSTATED OUTRIGHT. The story says what it is about in so many words:\n    %s" % stated)
    else:
        print("\nThe summariser found no line that states what the story is about.")
    print("BACK differ=%d stated=%s" % (differ, "yes" if out_loud else "no"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
