#!/usr/bin/env python3
"""Say where one story stands and what comes next.

    python3 tools/status.py stories/<name>

Reads the folder and nothing else: which files exist, and what
progress.md records as finished. Run it before each step and whenever a
story is picked back up. The stages are the ones in CLAUDE.md.
"""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import storyfiles as sf  # noqa: E402

PLAN_FILES = ["bible/premise.md", "bible/world.md", "bible/characters.md",
              "bible/settings.md", "outline.md"]


def have(folder, rel):
    return (folder / rel).is_file()


def line(done, text):
    print("  [%s] %s" % ("x" if done else " ", text))


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    folder = Path(argv[1])
    if not folder.is_dir():
        print("No such folder: %s" % folder)
        return 2
    p = sf.progress(folder)
    nxt = []

    def step(done, text, todo):
        line(done, text)
        if not done and not nxt:
            nxt.append(todo)

    print(folder.name)
    step(have(folder, "prompt.md"), "0  request saved (prompt.md)",
         "Stage 0: save the user's words in prompt.md.")
    step(have(folder, "obvious.md"), "1  the obvious story listed (obvious.md)",
         "Stage 1: start a guesser.")
    step(have(folder, "draw.md"), "1  shapes drawn for the takes (draw.md)",
         "Stage 1: run tools/draw.py.")
    step(have(folder, "takes.md"), "1  takes written (takes.md)",
         "Stage 1: start a take writer.")
    step("take" in p, "1  take chosen%s" % (": " + p["take"] if "take" in p else ""),
         "Stage 1: start two choosers on the takes and record their choice in progress.md.")
    plan_there = all(have(folder, f) for f in PLAN_FILES)
    step(plan_there, "2  plan written (bible/, outline.md)",
         "Stage 2: start a planner. Missing: %s"
         % ", ".join(f for f in PLAN_FILES if not have(folder, f)))
    if plan_there and "plan" not in p:
        check = Path(__file__).resolve().parent / "check_plan.py"
        out = subprocess.run([sys.executable, str(check), str(folder)],
                             capture_output=True, text=True).stdout.strip().splitlines()
        print("       check_plan.py: %s" % (out[-1] if out else "no output"))
    step("plan" in p, "2  plan passed its checks%s" % (": " + p["plan"] if "plan" in p else ""),
         "Stage 2: check the plan (check_plan.py, plan checker, plan reader), "
         "then record the result in progress.md.")
    voices = all(have(folder, "voice/%s.md" % v) for v in "abc")
    step(voices, "3  three voices written (voice/)", "Stage 3: start a voice writer.")
    step(have(folder, "voice.md") and "voice" in p,
         "3  voice chosen%s" % (": " + p["voice"] if "voice" in p else ""),
         "Stage 3: start two choosers on the three openings, copy the chosen one to voice.md "
         "and record the choice.")

    cards = sf.scene_cards(sf.read(folder / "outline.md") or "")
    files = sf.scene_files(folder)
    written = 0
    for n, name, f, _body in cards:
        weight = (f.get("weight") or "").strip().lower()
        there = n in files
        accepted = ("scene %02d" % n) in p
        if there:
            written += sf.words(sf.scene_text(files[n]))
        label = "4  scene %02d %s(%s, %s words)" % (n, (name + " ") if name else "", weight or "?",
                                                     f.get("words", "?"))
        stale = there and (folder / "outline.md").stat().st_mtime > files[n].stat().st_mtime
        if there and accepted:
            line(True, label + ": " + p["scene %02d" % n])
            if stale:
                print("       note: outline.md is newer than this scene's file. If its card "
                      "changed since, check the scene against the card again.")
        elif there:
            step(False, label + ": written, not yet accepted",
                 "Stage 4: check scene %02d, then record the result in progress.md." % n)
        else:
            how = {"heavy": "two writers, the second from a read (the full table read at the "
                            "climax, the short read elsewhere), then a blind choice",
                   "full": "two writers, then a blind choice"}.get(weight, "one scene writer")
            step(False, label, "Stage 4: run tools/scene_pack.py for scene %02d, then write it (%s)."
                 % (n, how))
    if cards:
        print("       %d words written" % written)

    story = folder / "story.md"
    fresh = story.is_file() and all(story.stat().st_mtime >= f.stat().st_mtime
                                    for f in files.values())
    all_scenes = bool(cards) and all(("scene %02d" % n) in p for n, *_ in cards)
    step(all_scenes and fresh, "5  story assembled (story.md)",
         "Stage 5: run tools/assemble.py to write story.md.")
    step("follow" in p, "5  can it be followed%s" % ((": " + p["follow"]) if "follow" in p else ""),
         "Stage 5: start a reader who stops (the read-stops role). If its line is not clear, "
         "make a clarity pass: editor-clear, one reviser, a revision checker, a new reader who stops.")
    step("read" in p, "5  read as a whole%s"
         % ((": %s round(s)" % p["read rounds"]) if "read rounds" in p else ""),
         "Stage 5: cold, prompt and shelf readers, a cutter and a summariser; then "
         "tools/needle.py, tools/compare_plan.py and tools/pace.py; then the editor, one "
         "reviser, tools/changed.py and a revision checker; then a blind choice between the "
         "story before and after.")
    step("line" in p, "5  line read",
         "Stage 5, the last pass: line reader, the editor, one reviser, tools/changed.py, a "
         "revision checker, then a blind choice.")
    step("references" in p, "6  cards brought into line with the page",
         "Stage 6: start a reference checker, then a new planner to bring the bible into line.")
    print("NEXT  " + (nxt[0] if nxt else "Nothing. Report to the user."))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
