#!/usr/bin/env python3
"""Print exactly what one agent of the pipeline is to be handed.

    python3 tools/handoff.py stories/<name> <role> [scene number] [options]
    python3 tools/handoff.py --roles

    --version a|b     which of two scene writers (in a heavy scene, b is the one with the read)
    --check N         which check of a scene or round of the plan this is
    --half A|B        which plan checker (A: tests 1-14, B: tests 15-28)
    --who "<name>"    the person a player plays
    --pair <folder>   the folder tools/blind.py wrote, for a chooser
    --take N          the chosen take, for the planner
    --notes <file>    a report this agent is to act on; give it once for each
                      report (a mender, a reviser, a planner revising, a mend
                      checker)

Every agent but one is started new for its step and handed files. The one
exception is a player during a full table read, who has to be carried turn
by turn. Nobody else is continued: an agent kept on through several steps
reads its whole history again each time, and on the first run a scene
writer on its fourth message cost twice what a new one with the same
files did.

The Agent starts every other agent, and each one is supposed to hold a
fixed set of files and no others. Typed by hand, that list goes wrong: on
the first run of this pipeline three scene writers were started without
the request, and the one who was given it late changed two lines because
of it. This prints the whole message for the agent, with the files in the
order CLAUDE.md gives them and the kind of model to run it on. Give the
agent what it prints and nothing more.

It reads the story folder only to see which files exist. A file that the
role needs and that is not there yet is printed with MISSING in front of
it, so that the hand-off is not made until it is.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WRITER = "the most capable model, at high reasoning effort"
JUDGE = "the next most capable model (never the one that wrote)"
PLAIN = "the most capable model, at its usual effort"

# The slim agent type each role is started as. They are defined in agents/ (and work once the user
# has copied them to .claude/agents/, which a remote agent may not write to) and carry only
# the tools the job needs. A general-purpose agent carries the definition of every tool the
# session has: measured in the session that made the first run, about 77,000 tokens before it
# had read a file, against about 19,000 for a type with two tools. A run starts over a hundred
# agents, so the type is most of what a run costs.
def agent_type(role):
    if role.startswith("player"):
        return "scm-player"
    if role.startswith("planner"):
        return "scm-planner"
    if role in ("takes", "voice", "scene", "scene-mend", "reviser"):
        return "scm-writer"
    return "scm-judge"

# role: (role file, who runs it, what it is told it is, the files in order)
# In the file lists: {S} the story folder, {R} its run folder, {NN} the
# scene number in two digits, {V} a or b, {N} the check or round number,
# {H} the checker's half, {P} the blind pair's folder, {W} the player slug.
REQUEST = ["{S}/prompt.md", "IMAGES", "taste.md"]
BIBLE = ["{S}/bible/premise.md", "{S}/bible/world.md", "{S}/bible/characters.md",
         "{S}/bible/settings.md"]
ROLES = {
    "guesser": ("1-obvious.md", PLAIN, "", ["{S}/prompt.md", "IMAGES"], "{S}/obvious.md"),
    "takes": ("1-takes.md", WRITER, "", ["{S}/prompt.md", "IMAGES", "{S}/obvious.md",
              "{S}/draw.md", "taste.md"], "{S}/takes.md"),
    "choose-take": ("choose.md", JUDGE, "The kind of option you are given is **Takes**.",
                    REQUEST + ["{S}/takes.md"], "{R}/take-choice-{N}.md"),
    "planner": ("2-plan.md", WRITER, "The chosen take is number {T}.",
                REQUEST + ["{S}/obvious.md", "{S}/draw.md", "{S}/takes.md"], "{S}/bible/ and {S}/outline.md"),
    # A new planner for every revision of the plan.
    "planner-revise": ("2-plan.md", WRITER,
                       "The chosen take is number {T}. The bible and the outline are already written, "
                       "by another planner; you are here for \"When the checks report\". The reports "
                       "to act on are the last of your files.",
                       REQUEST + ["{S}/obvious.md", "{S}/draw.md", "{S}/takes.md"] + BIBLE
                       + ["{S}/outline.md", "NOTES"], "{S}/bible/ and {S}/outline.md"),
    "plan-mend": ("2-plan-check.md", JUDGE,
                  "You are the mend checker. The reports that named the faults, and the planner's "
                  "reply, are the last of your files.",
                  REQUEST + ["{S}/obvious.md"] + BIBLE + ["{S}/outline.md", "NOTES"],
                  "{R}/plan-mend-{N}.md"),
    "choose-plan": ("choose.md", JUDGE, "The kind of option you are given is **Two plans**.",
                    REQUEST + ["{P}/one.md", "{P}/two.md"], "{P}/choice.md"),
    "plan-check": ("2-plan-check.md", JUDGE, "You are checker {H}: answer {TESTS}.",
                   REQUEST + ["{S}/obvious.md"] + BIBLE + ["{S}/outline.md"],
                   "{R}/plan-check-{H}-{N}.md"),
    "plan-read": ("2-plan-read.md", JUDGE, "", REQUEST + ["{S}/bible/premise.md", "{S}/outline.md"],
                  "{R}/plan-read-{N}.md"),
    "voice": ("3-voice.md", WRITER, "", ["pipeline/4-scene.md"] + REQUEST + BIBLE + ["{S}/outline.md"],
              "{S}/voice/a.md, {S}/voice/b.md and {S}/voice/c.md"),
    "choose-voice": ("choose.md", JUDGE, "The kind of option you are given is **Voices**.",
                     REQUEST + ["{S}/bible/premise.md", "{S}/voice/a.md", "{S}/voice/b.md",
                                "{S}/voice/c.md"], "{R}/voice-choice-{N}.md"),
    "scene": ("4-scene.md", WRITER, "You are writing scene {n}.",
              REQUEST + ["SCENES_BEFORE", "{S}/voice.md", "{R}/scene-{NN}-pack.md", "READ"],
              "SCENE_OUT"),
    # A new writer for every mend of a scene: after the choice, after the
    # players, after a failed check.
    "scene-mend": ("4-scene.md", WRITER,
                   "Scene {n} is already written, by another writer, and you are here to mend it: "
                   "see \"If the scene is already written\". The reports to act on are the last of "
                   "your files.",
                   REQUEST + ["SCENES_BEFORE", "{S}/voice.md", "{R}/scene-{NN}-pack.md",
                              "{S}/scenes/{NN}.md", "{S}/bible/established.md", "NOTES"],
                   "{S}/scenes/{NN}.md"),
    "scene-check": ("4-scene-check.md", JUDGE, "You are checking scene {n}.",
                    ["{R}/scene-{NN}-pack.md", "{S}/voice.md", "SCENES_BEFORE", "{S}/scenes/{NN}.md",
                     "{R}/scene-{NN}-length.txt", "{R}/scene-{NN}-dialogue.txt",
                     "{R}/scene-{NN}-tells.txt"], "{R}/scene-{NN}-check-{N}.md"),
    "player": ("4-play.md", PLAIN, "", ["{R}/scene-{NN}-player-{W}.md"], ""),
    "player-short": ("4-play.md", PLAIN, "This is a short read.", ["{R}/scene-{NN}-player-{W}.md"], ""),
    "choose-scene": ("choose.md", JUDGE,
                     "The kind of option you are given is **Two versions of a scene**. It is scene {n}.",
                     REQUEST + ["SCENES_BEFORE", "{P}/one.md", "{P}/two.md"], "{P}/choice.md"),
    # The reader who stops is the first reader of a finished story, and reads it in parts.
    "read-stops": ("5-read-stops.md", JUDGE, "", ["PARTS"], "{R}/read-stops-{N}.md"),
    # The editor of a clarity pass holds that one report and nothing from other readers.
    "editor-clear": ("5-edit.md", JUDGE,
                     "This is a clarity pass: the one report you hold is the stopping reader's, and "
                     "every note you write is about what a reader has to be told, where, and in what "
                     "plain words.",
                     REQUEST + BIBLE + ["{S}/outline.md", "ALL_SCENES", "{S}/story.md",
                                        "{R}/story-numbered.md", "{R}/read-stops-{N}.md"],
                     "{R}/edit-clear-{N}.md"),
    "read-cold": ("5-read-cold.md", JUDGE, "", ["{R}/story-numbered.md"], "{R}/read-cold-{N}.md"),
    "read-prompt": ("5-read-prompt.md", JUDGE, "", ["{S}/prompt.md", "IMAGES", "{R}/story-numbered.md"],
                    "{R}/read-prompt-{N}.md"),
    "read-shelf": ("5-read-shelf.md", JUDGE, "", ["taste.md", "{R}/story-numbered.md"],
                   "{R}/read-shelf-{N}.md"),
    "cut": ("5-cut.md", JUDGE, "", ["{R}/story-numbered.md"], "{R}/cut-{N}.md"),
    "read-back": ("5-read-back.md", JUDGE, "", ["{R}/story-numbered.md"], "{R}/read-back-{N}.md"),
    "editor": ("5-edit.md", JUDGE, "",
               REQUEST + BIBLE + ["{S}/outline.md", "ALL_SCENES", "{S}/story.md", "{R}/story-numbered.md",
                                  "{R}/read-cold-{N}.md", "{R}/read-prompt-{N}.md",
                                  "{R}/read-shelf-{N}.md", "{R}/cut-{N}.md", "{R}/read-back-{N}.md",
                                  "LAST_STOPS", "EARLIER_EDITS", "{R}/scripts-{N}.txt"], "{R}/edit-{N}.md"),
    # One reviser for the whole story, new for each set of notes, and one
    # checker of what the revision changed. --check is the label of the round:
    # 1, 2, line, or the same with "b" on the end for the one mend.
    "reviser": ("5-revise.md", WRITER,
                "The report or reports to act on are the last of your files.",
                ["pipeline/4-scene.md"] + REQUEST
                + ["{S}/voice.md", "{S}/outline.md", "{S}/bible/world.md", "{S}/bible/characters.md",
                   "{S}/bible/established.md", "ALL_SCENES", "{R}/story-numbered.md", "NOTES"],
                "{R}/revise-{N}.md"),
    "check-revision": ("5-check-revision.md", JUDGE, "",
                       ["pipeline/4-scene-check.md", "{S}/voice.md", "{S}/outline.md",
                        "{S}/bible/world.md", "{S}/bible/characters.md", "{S}/bible/established.md",
                        "NOTES",
                        "{R}/revise-{N}.md", "ALL_SCENES", "{R}/changed-{N}.txt",
                        "{R}/counts-{N}.txt"], "{R}/check-revision-{N}.md"),
    # After the rounds are over the line reader's list goes through an editor
    # too. That editor holds no reader reports, only the line reader's list and
    # the last chooser's answer; --check is the number of the last story pair.
    "editor-line": ("5-edit.md", JUDGE,
                    "This is the last pass: you are passing on the line reader's list.",
                    REQUEST + BIBLE + ["{S}/outline.md", "ALL_SCENES", "{S}/story.md",
                                       "{R}/story-numbered.md", "{R}/read-line.md",
                                       "{R}/story-pair-{N}/choice.md",
                                       # what held readers: the last round's tally and the
                                       # last editor's Keep list. Without them the first
                                       # last-pass editor cut nine lines readers had marked up.
                                       "LAST_STOPS", "{R}/scripts-{N}.txt", "EARLIER_EDITS"],
                    "{R}/edit-line.md"),
    "choose-story": ("choose.md", JUDGE,
                     "The kind of option you are given is **Two versions of a whole story**.",
                     REQUEST + ["{P}/one.md", "{P}/two.md"], "{P}/choice.md"),
    "read-line": ("5-read-line.md", JUDGE, "", ["{R}/story-numbered.md"], "{R}/read-line.md"),
    "references": ("6-references.md", JUDGE, "",
                   ["{S}/story.md"] + BIBLE + ["{S}/bible/established.md"], "{R}/references-{N}.md"),
    # The planner who brings the cards into line with the finished page. By
    # then the planner who made the plan has usually gone, so this is a new
    # one, and it needs only the cards, the page and the checker's list.
    "planner-references": ("2-plan.md", WRITER,
                           "The story is finished. You are here only for the last step of your role "
                           "file, \"When the story is finished\": the story wins, and you change the "
                           "four files of the bible named there and no other file.",
                           BIBLE + ["{S}/story.md", "{R}/references-{N}.md"],
                           "the four files under {S}/bible/"),
}
# Roles that are optional in the first run of a second round (no cutter or
# summariser) keep their line in the editor's list; a missing one is shown.


def opt(argv, flag, default=None):
    if flag in argv:
        i = argv.index(flag)
        value = argv[i + 1]
        del argv[i:i + 2]
        return value
    return default


def main(argv):
    argv = list(argv[1:])
    if argv == ["--roles"]:
        for name, (role_file, runs_on, _t, _f, _o) in ROLES.items():
            print("%-13s pipeline/%-18s %s" % (name, role_file, runs_on))
        return 0
    version, check = opt(argv, "--version"), opt(argv, "--check", "1")
    half, who, pair, take = opt(argv, "--half", "A"), opt(argv, "--who"), opt(argv, "--pair"), opt(argv, "--take", "?")
    notes = []
    while "--notes" in argv:
        notes.append(opt(argv, "--notes"))
    if len(argv) < 2 or argv[1] not in ROLES:
        print(__doc__)
        return 2
    story = Path(argv[0])
    name = story.name
    role = argv[1]
    number = int(argv[2]) if len(argv) > 2 else 0
    role_file, runs_on, told, files, out = ROLES[role]
    if role in ("scene", "scene-mend", "scene-check", "player", "player-short", "choose-scene") and not number:
        print("This role needs a scene number.")
        return 2
    if role in ("player", "player-short") and not who:
        print('A player needs --who "<name>".')
        return 2
    if role in ("choose-scene", "choose-story", "choose-plan") and not pair:
        print("A chooser of scenes, stories or plans needs --pair <folder>.")
        return 2
    if "NOTES" in files and not notes:
        print("This role acts on one or more reports: give each with --notes <file>.")
        return 2
    slug = "-".join("".join(c if c.isalnum() else " " for c in (who or "").lower()).split())
    fill = {"S": "stories/%s" % name, "R": "tmp/runs/%s" % name, "NN": "%02d" % number,
            "n": number, "V": version or "", "N": check, "H": half, "P": (pair or "").rstrip("/"),
            "W": slug, "T": take,
            "TESTS": "tests 1 to 14" if half == "A" else "tests 15 to 28"}

    heavy = False
    outline = ROOT / "stories" / name / "outline.md"
    if number and outline.is_file():
        import storyfiles as sf
        for num, _name, card, _body in sf.scene_cards(outline.read_text(encoding="utf-8")):
            if num == number:
                heavy = (card.get("weight", "") or "").strip().lower().startswith("heavy")

    def expand(item):
        if item == "IMAGES":
            refs = sorted((ROOT / "stories" / name / "art" / "references").glob("*")) \
                if (ROOT / "stories" / name / "art" / "references").is_dir() else []
            return [str(p.relative_to(ROOT)) for p in refs if p.is_file()]
        if item in ("SCENES_BEFORE", "ALL_SCENES"):
            scenes = sorted((ROOT / "stories" / name / "scenes").glob("[0-9][0-9].md"))
            return [str(p.relative_to(ROOT)) for p in scenes
                    if item == "ALL_SCENES" or int(p.stem) < number]
        if item == "READ":
            # Only a heavy scene has a read. A full scene, and a first scene of any weight, is
            # written twice from the pack alone.
            return ["tmp/runs/%s/scene-%02d-read.md" % (name, number)] if version == "b" and heavy else []
        if item == "PARTS":
            parts_dir = ROOT / "tmp" / "runs" / name / "parts"
            got = sorted(parts_dir.glob("part-[0-9][0-9].md")) if parts_dir.is_dir() else []
            return [str(p.relative_to(ROOT)) for p in got] or ["tmp/runs/%s/parts/part-00.md" % name]
        if item == "LAST_STOPS":
            # the newest report of a reader who stopped, whatever its label
            run_dir = ROOT / "tmp" / "runs" / name
            got = sorted(run_dir.glob("read-stops-*.md"), key=lambda q: q.stat().st_mtime) \
                if run_dir.is_dir() else []
            return [str(got[-1].relative_to(ROOT))] if got else []
        if item == "NOTES":
            out_notes = []
            for n in notes:
                q = Path(n)
                out_notes.append(str(q.resolve().relative_to(ROOT)) if q.is_absolute() or q.exists()
                                 else n)
            return out_notes
        if item == "EARLIER_EDITS":
            # Every later editor sees what the earlier ones asked for and what they said to keep.
            run_dir = ROOT / "tmp" / "runs" / name
            last = int(check) if role == "editor-line" else int(check) - 1
            return ["tmp/runs/%s/edit-%d.md" % (name, k) for k in range(1, last + 1)
                    if (run_dir / ("edit-%d.md" % k)).exists()]
        if role == "editor" and check != "1":
            # A second round has no cutter and no summariser. It does have the
            # answer of the chooser who compared the story before and after the
            # first revision: what the version that lost had is the shortest
            # list there is of things a revision took out and should not have.
            if "/cut-" in item or "/read-back-" in item:
                return []
            if item.endswith("scripts-{N}.txt"):
                prev = "tmp/runs/%s/story-pair-%d/choice.md" % (name, int(check) - 1)
                return ([prev] if (ROOT / prev).exists() else []) + [item.format(**fill)]
        return [item.format(**fill)]

    paths = []
    for item in files:
        paths += expand(item)
    if out == "SCENE_OUT":
        out = ("{R}/scene-{NN}-{V}.md, and its established lines to {R}/scene-{NN}-{V}-established.md"
               if version else "{S}/scenes/{NN}.md")
    out = out.format(**fill)

    lines = ["RUN ON: %s" % runs_on,
             "AGENT TYPE: %s (defined in agents/; if this session does not list it, use a "
             "general-purpose agent and say in your report that the run was made that way)"
             % agent_type(role), "",
             "You have been started by the Agent of the story-computing-machine repository at %s." % ROOT,
             "",
             "Read %s/pipeline/%s first and follow it exactly. It is your whole job.%s"
             % (ROOT, role_file, (" " + told.format(**fill)) if told else "")]
    if role == "scene" and version:
        lines.append("You are one of two writers of this scene, so the two-writer rule in your role "
                     "file applies to you.%s" % (" You are the writer who has the read."
                                                 if version == "b" and heavy else ""))
    if (role == "editor" and check != "1") or role == "editor-line":
        pair_no = int(check) if role == "editor-line" else int(check) - 1
        key = ROOT / "tmp" / "runs" / name / ("story-pair-%d" % pair_no) / "key.txt"
        if key.exists():
            for kl in key.read_text(encoding="utf-8").splitlines():
                label, _, path = kl.partition("=")
                # assembled-N: the lower number is the earlier story
                if path.strip():
                    lines.append("In the chooser's answer, \"%s\" is the story from %s."
                                 % (label.strip(), path.strip().split("/")[-2]))
            lines.append("The lower-numbered of those two folders is the story before the last revision; "
                         "the other is the story as it now stands.")
    lines += ["", "Your files, to be read in this order:", "- the role file above"]
    missing = 0
    for p in paths:
        there = (ROOT / p).exists()
        missing += 0 if there else 1
        lines.append("- %s%s/%s" % ("" if there else "MISSING ", ROOT, p))
    lines.append("")
    if role == "player":
        lines.append('When you have read both files, reply with the single word "ready" and wait. '
                     "I will then tell you how the scene starts and who is in the room, and carry "
                     "the turns.")
    elif role == "read-stops":
        lines.append("Read the parts one at a time, in order. Write your report to %s/%s, adding to "
                     "it after each part and before you open the next, and reply to me with only "
                     "its last line." % (ROOT, out))
    elif role == "player-short":
        lines.append("Answer now, in this reply, with the three lists your role file asks for under "
                     '"If the Agent asks for a short read". There will be no turns.')
    elif role.startswith("choose"):
        lines.append("Do not open key.txt or anything else beside the options. Write your full answer "
                     "to %s/%s and reply to me with only the lines your role file says to end on."
                     % (ROOT, out))
    elif role in ("planner", "planner-revise", "planner-references", "voice", "takes", "guesser",
                  "scene", "scene-mend"):
        lines.append("Write to %s (under %s). Reply to me in two or three lines, as your role file "
                     "says." % (out, ROOT))
    else:
        lines.append("Write your full report to %s/%s and reply to me with only its last line."
                     % (ROOT, out))
    lines += ["", "Open nothing else. Use no skills and start no agents."]
    print("\n".join(lines))
    if missing:
        print("\nHANDOFF %d file(s) missing. Do not start this agent yet." % missing)
        return 1
    print("\nHANDOFF ready")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
