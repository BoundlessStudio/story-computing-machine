#!/usr/bin/env python3
"""Put together what one scene's writer is allowed to know.

    python3 tools/scene_pack.py stories/<name> <scene number>
    python3 tools/scene_pack.py stories/<name> <scene number> --out <file>

Writes one file (by default tmp/runs/<name>/scene-NN-pack.md) holding:
the story in a paragraph, the rules and facts, what has been established
so far, the cards for the people and the place in this scene and no
others, this scene's card in full, and the next scene's card.

It leaves the rest of the outline out on purpose. A writer who can see
every card ahead hurries toward the ending, and a writer handed every
character card uses them all. The same pack goes to the scene's checker.
It leaves out the premise's 'Told by' line, because the voice was chosen
after the premise was written and voice.md is what the scenes match. And
it leaves out the premise's 'Underneath' line: a writer told what the
story means will have someone say it.

Once scenes are accepted, the pack lists how each of them opened and ended
and the habits a script has counted in two or more of them, so that this
scene does not open or end the same way or lean on the same crutch.

The pack is ordered by pull: background first, this scene's card last,
and under the card a note of six lines repeating what must not be missed
(seven in the scene where the story widens).
Interactive-fiction products work the same way, putting standing memory at
the top of what the model reads and the author's note a few lines from
the end, because what is read last steers hardest.

    python3 tools/scene_pack.py stories/<name> <scene number> --player "<name>"

writes a player's sheet instead (scene-NN-player-<name>.md): one person's
own card, what they know and do not know, what has happened to them, what
they want now, and how the scene starts. It holds nobody else's card and
not how the scene comes out. It is for a table read, where each person in
a scene is played by someone who knows only their own side.
"""
import contextlib
import io
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import storyfiles as sf  # noqa: E402


def section(text, heading):
    for head, body in sf.sections(text or ""):
        if head.strip().lower() == heading.lower():
            return body.strip()
    return ""


def told_lines(world):
    """[(scene number, text)] from 'The reader must be told'."""
    out = []
    for item in sf.items(section(world, "The reader must be told")):
        m = re.match(r"(?i)scene\s+(\d+)\s*,\s*(.+)", item, re.S)
        if m:
            out.append((int(m.group(1)), m.group(2).strip()))
    return out


def last_sentence(text, limit=32):
    flat = " ".join(text.split())
    parts = [s for s in re.split(r"(?<=[.!?])[\"'”’)]*\s+", flat) if s.strip()]
    words = (parts[-1] if parts else flat).split()
    return " ".join(words[-limit:])


PLAIN = {
    "not this but that": "sentences built as 'not this, but that'",
    "comparisons (like a, as if, the way)": "comparisons with 'like' and 'as if'",
    "filtered perception (felt, seemed, noticed)": "saying that someone felt, saw or noticed a thing, in place of the thing",
    "adverb speech tags (said softly)": "speech tags with an adverb, such as 'said softly'",
    "sentences opening on a negative": "sentences that open with what someone did not do",
    "sentences opening on a time clause (As, When)": "sentences that open with 'As' or 'When'",
    "narrated thought (thought about, wondered)": "telling the reader that someone thought or wondered",
    "paragraphs ending on a short line": "paragraphs that end on a short line for effect",
    "longest run of same-sized paragraphs": "paragraphs all of one size",
    "sentence length": "sentences all of one length",
    "commonest sentence opener": "one word opening too many sentences",
    "last hundred words: words of summing-up": "endings that sum up what just happened",
    "words repeated close together": "the same word used twice within a few lines",
    "sentences starting with a pronoun": "sentences that start with he, she, they or I",
    "speech tags other than said and asked": "speech tags other than 'said' and 'asked'",
    "adverbs ending in -ly": "adverbs ending in -ly",
    "passive constructions (was taken)": "passive constructions such as 'was taken'",
    "vague words (something, somehow, very)": "vague words such as 'something', 'somehow' and 'very'",
    "touch, smell and taste": "scenes made only of what is seen and heard: nothing touched, smelled or tasted",
}
# Counts that describe a scene without being a habit to carry a warning about.
NOT_HABITS = {"words spoken aloud", "longest stretch without speech", "glue words (the, of, was)"}


def opening_kind(text):
    first = text.strip().split("\n", 1)[0].strip()
    if first[:1] in "\"“'‘":
        return "someone speaking"
    if re.match(r"(?:By|At|In|On|When|After|Before|That|The next|Later|It was|There (?:was|were)|"
                r"\w+ (?:days?|hours?|weeks?|years?|nights?) (?:later|after))\b", first):
        return "the time or the place"
    return "something happening"


SCRUBBED = {
    "adverbs ending in -ly": "almost no adverbs. Published fiction has one about every ninety words",
}


def too_few(paths):
    """Labels tools/tells.py marks LOW, with how many of the files show each."""
    import tells
    table, seen = tells.norms(), {}
    for path in paths:
        n, rows = tells.measure(tells.body(str(path)))
        for r in rows:
            if r.get("label") in SCRUBBED and tells.scrubbed(r, n, table):
                seen[r["label"]] = seen.get(r["label"], 0) + 1
    return seen


def habits(paths):
    """Habit labels tools/tells.py marks LOOK, with how many of the files show each."""
    import tells
    seen = {}
    for path in paths:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            tells.report(str(path), False)
        for line in buf.getvalue().splitlines():
            if "LOOK" in line:
                label = re.split(r"\s{2,}", line.strip())[0]
                if label not in NOT_HABITS:
                    seen[label] = seen.get(label, 0) + 1
    return seen


def player_sheet(folder, number, who, cards, by_number, people, places):
    name, f, _body = by_number[number]
    card = None
    for head, cbody in sf.sections(people):
        if sf.matches(who, [head]):
            card = (head, cbody.strip())
            break
    if card is None:
        print("No character card matches '%s'" % who)
        return None, None
    me = card[0]
    parts = ["# Player's sheet: %s, scene %d" % (me, number), "",
             "You are %s. This sheet is all you know. You have not seen anyone else's sheet, and "
             "you do not know how this scene comes out." % me, "",
             "## Who you are", "", card[1], ""]
    where = f.get("where and when", "")
    parts += ["## Where you are", "", where, ""]
    for head, pbody in sf.sections(places):
        if sf.matches(head, [where]):
            pf = sf.fields(pbody)
            parts += ["%s. It looks like this: %s It sounds like this: %s"
                      % (head, pf.get("looks", ""), pf.get("sounds", "")), ""]
    parts += ["## Who else is in this scene", "",
              "Not all of them need be in the room when it starts. The Agent will tell you who is "
              "there at the start and when anyone comes in. Speak only to someone you have been "
              "told is there.", ""]
    others = [w for w in sf.names_in(f.get("who is there", "")) if not sf.matches(w, [me])]
    for head, cbody in sf.sections(people):
        if any(sf.matches(o, [head]) for o in others):
            parts.append("- %s. What you can see: %s" % (head, sf.fields(cbody).get("looks", "")))
    if not others:
        parts.append("- nobody")
    parts.append("")
    parts += ["## What has happened to you so far", ""]
    lived = []
    wpath = Path(folder) / "bible" / "world.md"
    heard = told_lines(sf.read(wpath)) if wpath.exists() else []
    for n, nm, ff, _b in cards:
        if n < number and sf.matches(me, sf.names_in(ff.get("who is there", ""))):
            lived.append("- %s: %s It ended on this: %s" % (nm, ff.get("changes", ""), ff.get("ends on", "")))
            # What was said aloud in a scene this person was in is something
            # they heard. Without it a player asks to be told again what the
            # last scene told them, as scene 3's Nadia did in the first run.
            for tn, told in heard:
                if tn == n:
                    lived.append("  You heard this said there: %s" % told)
    parts += lived or ["- this is where you come in"]
    parts.append("")
    # Only this person's part of the card's Wants line. The line names what
    # everyone in the scene wants, and a player who is handed all of it knows
    # what the others are after, which is the one thing a read is run to keep
    # from them. Cards name people by first name ("Gordon wants Win sat down"),
    # so match on the first name before the whole one.
    wants = f.get("wants", "")
    clauses = [c.strip() for c in re.split(r";|\.\s", wants) if c.strip()]
    words = [w for w in re.findall(r"[a-z']+", me.lower()) if w != "the"]
    mine = []
    for key in ([words[0]] if words else []) + [" ".join(words)] + words[1:]:
        mine = [c for c in clauses if re.match(r"\W*(the\s+)?%s\b" % re.escape(key), c.lower())]
        if mine:
            break
    parts += ["## What you want now", "",
              ("; ".join(mine).strip(" .") + ".") if mine else
              "The card for this scene names nothing new. Want what \"Who you are\" says you want.", ""]
    steps = [l.strip() for l in f.get("what happens", "").splitlines() if re.match(r"\s*\d+[.)]\s+\S", l)]
    parts += ["## How it starts", "", re.sub(r"^\d+[.)]\s+", "", steps[0]) if steps else where, ""]
    slug = re.sub(r"[^a-z0-9]+", "-", me.lower()).strip("-")
    return "\n".join(parts).rstrip() + "\n", slug


def card_text(n, name, body):
    return "### Scene %d: %s\n\n%s" % (n, name, body.strip())


def main(argv):
    args, out_path, player, i = [], None, None, 1
    while i < len(argv):
        a = argv[i]
        if a in ("--out", "--player"):
            if i + 1 >= len(argv):
                print(__doc__)
                return 2
            if a == "--out":
                out_path = Path(argv[i + 1])
            else:
                player = argv[i + 1]
            i += 2
            continue
        args.append(a)
        i += 1
    if len(args) != 2 or not args[1].isdigit():
        print(__doc__)
        return 2
    folder, number = Path(args[0]), int(args[1])
    outline = sf.read(folder / "outline.md")
    premise = sf.read(folder / "bible" / "premise.md")
    world = sf.read(folder / "bible" / "world.md")
    people = sf.read(folder / "bible" / "characters.md")
    places = sf.read(folder / "bible" / "settings.md")
    for label, text in [("outline.md", outline), ("bible/premise.md", premise),
                        ("bible/world.md", world), ("bible/characters.md", people),
                        ("bible/settings.md", places)]:
        if text is None:
            print("Cannot build the pack: %s is missing" % label)
            return 1
    cards = sf.scene_cards(outline)
    by_number = {n: (name, f, body) for n, name, f, body in cards}
    if number not in by_number:
        print("The outline has no scene %d" % number)
        return 1
    name, f, body = by_number[number]
    total = len(cards)

    if player is not None:
        text, slug = player_sheet(folder, number, player, cards, by_number, people, places)
        if text is None:
            return 1
        if out_path is None:
            out_path = (Path("tmp") / "runs" / folder.resolve().name
                        / ("scene-%02d-player-%s.md" % (number, slug)))
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(text, encoding="utf-8", newline="\n")
        print("WROTE %s (%d words)" % (out_path, sf.words(text)))
        return 0

    # The pack is ordered by pull. A writer of this kind is steered hardest by
    # what it read last, so background goes at the top and this scene's own
    # card, with a short note under it, goes at the very end.
    parts = ["# Pack for scene %d of %d: %s" % (number, total, name), ""]
    parts += ["This file is everything from the plan that the writer and the checker of this scene "
              "work from. The rest of the outline is left out on purpose. It runs from background "
              "at the top to the card for this scene at the bottom.", ""]

    shown = "\n".join(l for l in premise.strip().splitlines()
                      if not l.lower().startswith(("- underneath:", "- told by:")))
    parts += ["## The story", "", shown, ""]

    widens_line = (sf.fields(premise).get("widens in") or "").strip()
    widens = sf.as_int(widens_line)
    parts += ["## Where this scene sits", ""]
    for n, nm, ff, _b in cards:
        here = "  <- this scene" if n == number else ""
        wide = ", where the story turns out to be larger than it looked" if n == widens else ""
        parts.append("%d. %s (%s%s)%s" % (n, nm, (ff.get("weight") or "").strip(), wide, here))
    parts.append("")

    told = told_lines(world)
    here = [t for n, t in told if n == number]
    before = [t for n, t in told if n < number]
    after = [t for n, t in told if n > number]
    parts += ["## Rules and facts", ""]
    rules, facts = section(world, "Rules"), section(world, "Facts")
    parts += ["**Rules**", "", rules or "- none", "", "**Facts**", "", facts or "- none", ""]
    parts += ["**The reader is told this later. Leave it alone**", ""]
    parts += ["- " + t for t in after] or ["- nothing"]
    parts += ["", "**The reader has already been told this. A clause that reminds them is welcome; "
              "do not explain it at length again**", ""]
    parts += ["- " + t for t in before] or ["- nothing yet"]
    parts.append("")

    if number + 1 in by_number:
        nname, _nf, nbody = by_number[number + 1]
        parts += ["## The scene after this one, so that you know where to hand over. Do not write it",
                  "", card_text(number + 1, nname, nbody), ""]
    else:
        parts += ["## This is the last scene", "",
                  "Nothing follows it. The story ends on this card's 'Ends on'.", ""]

    established = sf.read(folder / "bible" / "established.md")
    parts += ["## Established in the writing so far", "",
              (established.strip() if established and established.strip() else "- nothing yet"), ""]

    plant = re.compile(r"\((P\d+)\)\s*([^;(]*)")
    planted, paid_in = [], {}
    for n, _nm, ff, _b in cards:
        for pid, _what in plant.findall(ff.get("pays off", "")):
            paid_in.setdefault(pid, n)
    for n, _nm, ff, _b in cards:
        if n < number:
            for pid, what in plant.findall(ff.get("plants", "")):
                planted.append("- (%s) planted in scene %d: %s" % (pid, n, what.strip(" .")))
    parts += ["## Planted in earlier scenes", ""]
    parts += planted or ["- nothing yet"]
    parts.append("")

    files = sf.scene_files(folder)
    done = sf.progress(folder)
    earlier = [n for n in sorted(files) if n < number and ("scene %02d" % n) in done]
    if earlier:
        parts += ["## How the scenes so far opened and ended", "",
                  "Open and end this scene on a different kind of moment from these.", ""]
        for n in earlier:
            text = sf.scene_text(files[n])
            parts.append("- Scene %d opened on %s and ended: ...%s"
                         % (n, opening_kind(text), last_sentence(text)))
        parts.append("")
        seen = habits([files[n] for n in earlier])
        need = 2 if len(earlier) >= 2 else 1
        leaning = sorted(label for label, c in seen.items() if c >= need)
        if leaning:
            parts += ["## Habits the scenes so far lean on", "",
                      "Counted by a script in the scenes already accepted, against what published "
                      "fiction does. Do not swap a habit for its nearest neighbour: write the "
                      "sentence the moment needs.", ""]
            parts += ["- " + PLAIN.get(label, label) for label in leaning]
            parts.append("")
        thin = sorted(label for label, c in too_few([files[n] for n in earlier]).items() if c >= need)
        if thin:
            parts += ["## What the scenes so far have too little of", "",
                      "Counted the same way. Prose with these filed off is further from published "
                      "fiction than prose with too many, and it has no teller in it. Use the one a "
                      "person telling this story aloud would use.", ""]
            parts += ["- " + SCRUBBED[label] for label in thin]
            parts.append("")

    parts += ["## The place", ""]
    where = f.get("where and when", "")
    placed = False
    for head, pbody in sf.sections(places):
        if sf.matches(head, [where]):
            parts += ["### " + head, "", pbody.strip(), ""]
            placed = True
    if not placed:
        parts += ["- no setting card matches 'Where and when' on the scene card", ""]

    parts += ["## The people in this scene", ""]
    wanted = sf.names_in(f.get("who is there", ""))
    found = False
    for head, cbody in sf.sections(people):
        if any(sf.matches(w, [head]) for w in wanted):
            parts += ["### " + head, "", cbody.strip(), ""]
            found = True
    if not found:
        parts += ["- no card matches the names on the scene card", ""]
    background = re.findall(r"\(([^)]*)\)", f.get("who is there", ""))
    if background:
        parts += ["In the background, without cards: %s" % "; ".join(background), ""]

    mine = plant.findall(f.get("plants", ""))
    if mine:
        parts += ["## What this scene plants is used later", ""]
        for pid, what in mine:
            later = ("scene %d" % paid_in[pid]) if pid in paid_in else "a later scene"
            parts.append("- (%s) %s: paid off in %s. Show it plainly and do not point at it."
                         % (pid, what.strip(" ."), later))
        parts.append("")

    parts += ["## The card for this scene", "", card_text(number, name, body), ""]

    def short(key):
        return " ".join((f.get(key) or "").split()).strip(" .") or "nothing"
    parts += ["## Before you write", "",
              "- Write scene %d and nothing after it, in about %s words." % (number, short("words")),
              "- Told from: %s." % short("told from"),
              "- It opens on: %s." % short("opens on"),
              "- The reader has only the page. Tell them this in your scene, each in one plain "
              "sentence a stranger would follow, before the scene leans on it: %s."
              % ("; ".join(here) if here else "nothing new"),
              "- Held back, however natural it would be to let it out: %s." % short("holds back"),
              "- It stops on: %s. Nothing comes after that." % short("ends on")]
    if number == min(by_number):
        first_page = " ".join((sf.fields(premise).get("first page") or "").split()).strip(" .")
        parts.append("- This is the first scene, and its first page decides whether anyone reads the "
                     "second. By the end of the first 250 words the reader can say who is here, where, "
                     "what is strange and what the central person wants%s. If an \"I\" tells the "
                     "story, the reader knows who that is by then."
                     % ((": " + first_page) if first_page else ""))
    if number == widens:
        what = re.sub(r"^\s*\d+\s*[,.:;-]*\s*", "", widens_line).rstrip(".")
        parts.append("- This is the scene in which the story turns out to be larger than it looked: %s. "
                     "Give that a few sentences in which the telling pulls back to show the size, and go "
                     "out and come back through something the person the scene is told from can see, "
                     "hear or remember." % (what or "see the premise"))
    parts.append("")

    if out_path is None:
        out_path = Path("tmp") / "runs" / folder.resolve().name / ("scene-%02d-pack.md" % number)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    text = "\n".join(parts).rstrip() + "\n"
    out_path.write_text(text, encoding="utf-8", newline="\n")
    print("WROTE %s (%d words)" % (out_path, sf.words(text)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
