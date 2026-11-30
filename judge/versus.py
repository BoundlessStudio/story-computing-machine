#!/usr/bin/env python3
"""Set stories of ours beside the people's winning stories on the same prompts.

    python3 judge/versus.py prompts <run> --from tune-1 [--n 40] [--skip 0] [--per 4] [--model fable] [--brief <file>]
    python3 judge/versus.py retell  <run> [--per 10]
    python3 judge/versus.py deal    <run> [--solo-per 12] [--pair-per 8]
    python3 judge/versus.py score   <run>
    python3 judge/versus.py between <name> <run-a> <run-b> [--judge judge/judge-0.md] [--per 5]
    python3 judge/versus.py between-score <name>
    python3 judge/versus.py edit    <run> --with judge/fault-nojokes.md --name nojokes [--per 4]
    python3 judge/versus.py pick    <new-run> <between-run> [<between-run> ...]
    python3 judge/versus.py challenge <new-run> <between-run> [--keep-settled] [--champion <run>]
    python3 judge/versus.py alone   <name> <run> [<run> ...] --judge judge/reader-notes.md [--per 10] [--edited-of <run>]
    python3 judge/versus.py repair  <run> --notes <alone-run> [<alone-run> ...] --with judge/repair-lost.md --name fixed [--per 4]
    python3 judge/versus.py alone-score <name>

`prompts` takes the first --n contests of a run already drawn by
contests.py and writes hand-offs for writers: each is given a few prompts
and nothing else, and writes one story to each under
tmp/writer/<run>/stories/<pair>.md. Run them on the writer model. --brief
names a file whose text is added to what the writer is told, which is how
one way of writing is set against another.

`deal` then builds the two tests judge/README.md allows for a story of
ours against a person's:

  solo   every story of ours and every winning story as it was posted,
         one at a time, mixed, never both from one prompt to one reader
         (judge/reader-solo.md);
  pairs  ours against the winning story after our writer has rewritten it
         (tmp/judge/<from>/treated/restyle/), in an order set by dice
         (judge/judge.md).

`retell` writes hand-offs for plain retellings of our stories
(judge/retell.md), to tmp/writer/<run>/retold/. Once they exist, `deal`
also builds the test that polish cannot move:

  retold  our story's retelling against the retelling of the people's
          winning story, and against the retelling of their losing story
          (tmp/judge/<from>/treated/retell/), in an order set by dice
          (judge/judge-6.md);

and, to show how far the plain judge is carried by our writer's
sentences, ours against the winning story exactly as it was posted
(judge/judge-0.md). That last one is a measure of the lean, not a verdict.

`score` reports the marks side by side and how the pairs went.

`between` is the instrument for comparing two ways of writing. It pairs
run-a's story with run-b's on every prompt both wrote to and deals the
pairs twice, to different readers, with the order turned round
(between-1-NN and between-2-NN). `between-score` reports the raw choices
and the wins that stand. A win needs both readers to choose the same
story at fairly or sure confidence. A reader asked about ease of following
must name that story or report a tie on that question.

`edit` writes hand-offs for an editor to make a changed copy of every
story in a run, as a new run named <run>-<name> that `between` can set
against the original. It is for planting a known fault (a copy with the
jokes taken out, a copy with no reason to care) and seeing whether the
judge's answers find it.

`pick` makes a new run out of several runs on the same prompts: on each
prompt it takes the story with the most eligible readings in a complete
round robin. A seeded draw resolves tied counts for a provisional pick.
Only a story winning every eligible opportunity settles. It is how the judge is used to choose
among several stories written to one prompt. Whether the choosing helped
is then a question for new readers: set the picked run against a run
that took no part in the choosing.

`challenge` is the step after `pick`: a between-run sets the story picked
so far (run a) against one more story written to the same prompt (run b),
and the new run keeps the picked story unless the new one earned both
readings. A prompt is settled once one story has won every reading of
its latest contest (all four in a pick of three, or both against a
newcomer, whichever side won them); with --keep-settled a story that was
already settled keeps its place whatever this contest says, which is the
rule for the writer: stop writing for a prompt once it has settled.
--champion names the run whose settled stories are kept when it is not
the between-run's own run a.

`alone` has the stories of one or more of our runs read one at a time,
mixed together under names that do not say which run a story is from,
and never two stories on one prompt to the same reader. `alone-score`
gives each run's average for every number the reader was asked for.
--edited-of <run>[,<run>] keeps only the prompts those runs' editors
were given, so a repaired story and the story as written can be read by
fresh readers.

`repair` writes hand-offs for an editor (judge/repair-lost.md) to mend
only the places where the counting reader lost the thread and the places
where a checker (judge/check-figures.md) found the story disagreeing with
itself: each story is given with those notes, taken from the named
alone-runs. Stories with no note are copied as they are, so the new run
<run>-<name> is whole.
Everything lives under tmp/writer/<run>/; the key is tmp/writer-held/<run>.json.
"""
import json
import os
import random
import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import contests as C

ROOT = C.ROOT
ANSWERS = C.arg(sys.argv, "--answers", "answers")      # score another set of readings of the same hand-offs


def paths(run):
    return ROOT / "tmp" / "writer" / run, ROOT / "tmp" / "writer-held" / (run + ".json")


def run_info(run):
    return json.loads(paths(run)[1].read_text(encoding="utf-8"))


def prompt_slots(info):
    """Map stable dataset prompt IDs to the local filenames of a writer run."""
    key = C.read_key(info["from"])["pairs"]
    slots = {key[p]["prompt id"]: p for p in info["pairs"]}
    if len(slots) != len(info["pairs"]):
        sys.exit("Duplicate source prompt in writer run " + str(info.get("run", info["from"])))
    return slots


def needs_follow(info):
    if "requires follow" in info:
        return info["requires follow"]
    return "`CMP " in (ROOT / info["judge"]).read_text(encoding="utf-8")


def eligible_reading(choice, confidence, follow, requires_follow):
    return confidence in ("sure", "fairly") and (not requires_follow or follow in (choice, "same"))


def credited_readings(readings, traits, requires_follow):
    return [choice if eligible_reading(choice, confidence, detail.get("follow"), requires_follow) else None
            for (choice, confidence), detail in zip(readings, traits or ({}, {}))]


def prompts(argv):
    run, src = argv[2], C.arg(argv, "--from", "tune-1")
    n, per = int(C.arg(argv, "--n", 40)), int(C.arg(argv, "--per", 4))
    work, held = paths(run)
    if held.is_file():
        sys.exit("%s already exists. Use another name." % run)
    key = C.read_key(src)
    rows = {r["id"]: r for r in C.table()}
    skip = int(C.arg(argv, "--skip", 0))             # leave out the first so many, to take prompts no earlier run has seen
    names = [p for p, d in sorted(key["pairs"].items()) if not d.get("void")][skip:skip + n]
    for sub in ("prompts", "stories", "handoffs", "answers"):
        (work / sub).mkdir(parents=True, exist_ok=True)
    for p in names:
        (work / "prompts" / (p + ".md")).write_text("> [WP] %s\n" % rows[key["pairs"][p]["prompt id"]]["prompt"],
                                                    encoding="utf-8", newline="\n")
    hands = [names[i:i + per] for i in range(0, len(names), per)]
    brief = C.arg(argv, "--brief")                   # a file whose text is added to what the plain writer is told
    brief = (ROOT / brief).read_text(encoding="utf-8").strip() if brief else ""
    for i, hand in enumerate(hands, 1):
        lines = ["RUN ON: %s, general-purpose, effort high" % C.arg(argv, "--model", "fable"),
                 "",
                 "Below are %d writing prompts from r/WritingPrompts. They have nothing to do with each other. For "
                 "each one, write the story you would post in reply, for the readers there who clicked on that "
                 "prompt wanting to see what someone would make of it. Finish one before you read the next."
                 % len(hand),
                 ""]
        if brief:
            lines += [brief, ""]
        lines += ["For each prompt, the file to read and the file to write:"]
        lines += ["- read %s, write %s" % (work / "prompts" / (p + ".md"), work / "stories" / (p + ".md")) for p in hand]
        lines += ["",
                  "Write to each output file the story and nothing else: no title, no prompt, no note.",
                  "Reply to me with the single word DONE and nothing else. Open nothing else. Use no skills and "
                  "start no agents."]
        (work / "handoffs" / ("writer-%02d.txt" % i)).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    held.parent.mkdir(parents=True, exist_ok=True)
    held.write_text(json.dumps({"run": run, "from": src, "pairs": names, "brief": C.arg(argv, "--brief", "")}, indent=1) + "\n", encoding="utf-8")
    print("WROTE %d prompts and %d writer hand-offs: %s/handoffs/writer-NN.txt" % (len(names), len(hands), work.relative_to(ROOT)))
    return 0


def deal(argv):
    run = argv[2]
    solo_per, pair_per = int(C.arg(argv, "--solo-per", 12)), int(C.arg(argv, "--pair-per", 8))
    work, held = paths(run)
    info = json.loads(held.read_text(encoding="utf-8"))
    src = info["from"]
    key = C.read_key(src)
    rows = {r["id"]: r for r in C.table()}
    rng = random.Random("versus " + run)
    for sub in ("solo", "pairs"):
        (work / sub).mkdir(exist_ok=True)
    names, pairs, missing = [], {}, []
    for p in info["pairs"]:
        d = key["pairs"][p]
        ours = work / "stories" / (p + ".md")
        if not ours.is_file() or not ours.read_text(encoding="utf-8").strip():
            missing.append(p)
            continue
        prompt = rows[d["prompt id"]]["prompt"]
        head = "The prompt this story was written to:\n\n> [WP] %s\n\nThe story:\n\n" % prompt
        mine = ours.read_text(encoding="utf-8").strip()
        theirs = C.story(d["prompt id"], d["winner"])
        (work / "solo" / (p + "-a.md")).write_text(head + mine + "\n", encoding="utf-8", newline="\n")
        (work / "solo" / (p + "-b.md")).write_text(head + theirs + "\n", encoding="utf-8", newline="\n")
        names += [p + "-a", p + "-b"]
        levelled = C.folders(src)[0] / "treated" / "restyle" / ("%s-%s.md" % (p, d["readers_chose"]))
        if levelled.is_file() and levelled.read_text(encoding="utf-8").strip():
            ours_first = rng.random() < 0.5
            one, two = (mine, levelled.read_text(encoding="utf-8").strip())[::1 if ours_first else -1]
            body = ["# Pair %s" % p, "", "Two stories written to the same prompt.",
                    "", "## The prompt", "", "> [WP] " + prompt, "", "## Story one", "", one, "", "## Story two", "", two, ""]
            (work / "pairs" / (p + ".md")).write_text("\n".join(body), encoding="utf-8", newline="\n")
            pairs[p] = "one" if ours_first else "two"
    rng.shuffle(names)
    n_hands = -(-len(names) // solo_per)
    hands = [[] for _ in range(n_hands)]
    for n in names:
        ok = [h for h in hands if len(h) < solo_per and not any(x[:-2] == n[:-2] for x in h)]
        if not ok:                                  # every hand is full or already holds this prompt's other story
            hands.append([])
            ok = [hands[-1]]
        min(ok, key=len).append(n)
    for i, hand in enumerate(hands, 1):
        who = "solo-%02d" % i
        lines = ["RUN ON: opus, general-purpose", "",
                 "Read %s first and follow it exactly. It is your whole job. You are given %d stories, each written "
                 "to a different prompt. Finish one before you open the next."
                 % (ROOT / "judge" / "reader-solo.md", len(hand)),
                 "", "Your files, to be read in this order:", "- the file above"]
        lines += ["- %s" % (work / "solo" / (n + ".md")) for n in hand]
        lines += ["", "Write your report to %s. End the report with one line for each story, and nothing after them, "
                  "beginning:" % (work / "answers" / (who + ".md")), ""]
        lines += ["ONE %s" % n for n in hand]
        lines += ["", "Put everything in the report. Reply to me with the single word DONE and nothing else.",
                  "", "Open nothing else. Use no skills and start no agents."]
        (work / "handoffs" / (who + ".txt")).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    pnames = sorted(pairs)
    rng.shuffle(pnames)
    phands = [pnames[i:i + pair_per] for i in range(0, len(pnames), pair_per)]
    for i, hand in enumerate(phands, 1):
        who = "pair-%02d" % i
        lines = ["RUN ON: opus, general-purpose", "",
                 "Read %s first and follow it exactly. It is your whole job. You are given %d pairs. Each is a "
                 "separate choice with its own prompt: finish one before you open the next, and do not compare "
                 "stories across pairs." % (ROOT / "judge" / "judge.md", len(hand)),
                 "", "Your files, to be read in this order:", "- the file above"]
        lines += ["- %s" % (work / "pairs" / (p + ".md")) for p in hand]
        lines += ["", "Write your report to %s. End the report with the two ANS lines for each pair that the "
                  "instructions describe, then one line of choice for each pair, and nothing after them, in this "
                  "form, where the last word is how sure you are (sure, fairly, or toss):" % (work / "answers" / (who + ".md")), ""]
        lines += ["PAIR %s <one or two> <sure, fairly or toss>" % p for p in hand]
        lines += ["", "Put everything in the report. Reply to me with the single word DONE and nothing else.",
                  "", "Open nothing else. Use no skills and start no agents."]
        (work / "handoffs" / (who + ".txt")).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    info["ours in pair"] = pairs
    held.write_text(json.dumps(info, indent=1) + "\n", encoding="utf-8")
    print("DEALT %d stories to %d solo readers and %d levelled pairs to %d pair judges%s"
          % (len(names), len(hands), len(pairs), len(phands), "" if not missing else "; no story of ours for " + " ".join(missing)))
    deal_more(run, pair_per)
    return 0


def retell(argv):
    run, per = argv[2], int(C.arg(argv, "--per", 10))
    work, held = paths(run)
    info = json.loads(held.read_text(encoding="utf-8"))
    key = C.read_key(info["from"])
    rows = {r["id"]: r for r in C.table()}
    for sub in ("retell-in", "retold"):
        (work / sub).mkdir(exist_ok=True)
    names = []
    for p in info["pairs"]:
        ours = work / "stories" / (p + ".md")
        if not ours.is_file() or not ours.read_text(encoding="utf-8").strip():
            continue
        (work / "retell-in" / (p + ".md")).write_text(
            "The prompt this story was written to:\n\n> [WP] %s\n\nThe story:\n\n%s\n"
            % (rows[key["pairs"][p]["prompt id"]]["prompt"], ours.read_text(encoding="utf-8").strip()),
            encoding="utf-8", newline="\n")
        names.append(p)
    hands = [names[i:i + per] for i in range(0, len(names), per)]
    for i, hand in enumerate(hands, 1):
        lines = ["You have been started by the Agent of the story-computing-machine repository at %s." % ROOT,
                 "",
                 "Read %s first and follow it exactly. It is your whole job. You are given %d stories. Each is a "
                 "separate piece of work: finish one before you open the next." % (ROOT / "judge" / "retell.md", len(hand)),
                 "",
                 "For each story, the file to read and the file to write:"]
        lines += ["- read %s, write %s" % (work / "retell-in" / (n + ".md"), work / "retold" / (n + ".md")) for n in hand]
        lines += ["",
                  "Write to each output file the story's text and nothing else: no prompt, no heading, no note.",
                  "Reply to me with the single word DONE and nothing else. Open nothing else. Use no skills and "
                  "start no agents."]
        (work / "handoffs" / ("retell-%02d.txt" % i)).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("WROTE %d retelling hand-offs for %d stories: %s/handoffs/retell-NN.txt" % (len(hands), len(names), work.relative_to(ROOT)))
    return 0


def deal_more(run, per):
    """The retold pairs (ours against their winner, ours against their loser) and ours against the winner as posted."""
    work, held = paths(run)
    info = json.loads(held.read_text(encoding="utf-8"))
    src = info["from"]
    key = C.read_key(src)
    rows = {r["id"]: r for r in C.table()}
    rng = random.Random("versus more " + run)
    retold_theirs = C.folders(src)[0] / "treated" / "retell"
    made = {"retold": {}, "posted": {}}
    for sub in ("rpairs", "ppairs"):
        (work / sub).mkdir(exist_ok=True)

    def pair_file(folder, name, prompt, mine, theirs):
        ours_first = rng.random() < 0.5
        one, two = (mine, theirs)[::1 if ours_first else -1]
        body = ["# Pair %s" % name, "", "Two stories written to the same prompt.",
                "", "## The prompt", "", "> [WP] " + prompt, "", "## Story one", "", one, "", "## Story two", "", two, ""]
        (work / folder / (name + ".md")).write_text("\n".join(body), encoding="utf-8", newline="\n")
        return "one" if ours_first else "two"

    for n, p in enumerate(info["pairs"], 1):
        d = key["pairs"][p]
        prompt = rows[d["prompt id"]]["prompt"]
        ours = work / "stories" / (p + ".md")
        if not ours.is_file() or not ours.read_text(encoding="utf-8").strip():
            continue
        made["posted"]["q%03d" % n] = [p, pair_file("ppairs", "q%03d" % n, prompt, ours.read_text(encoding="utf-8").strip(),
                                                    C.story(d["prompt id"], d["winner"]))]
        mine = work / "retold" / (p + ".md")
        if not mine.is_file() or not mine.read_text(encoding="utf-8").strip():
            continue
        win_side = d["readers_chose"]
        for tag, side, base in (("w", win_side, 100), ("l", "two" if win_side == "one" else "one", 500)):
            theirs = retold_theirs / ("%s-%s.md" % (p, side))
            if theirs.is_file() and theirs.read_text(encoding="utf-8").strip():
                name = "r%03d" % (base + n)                 # the number does not say which of theirs it is
                made["retold"][name] = [p, tag, pair_file("rpairs", name, prompt, mine.read_text(encoding="utf-8").strip(),
                                                           theirs.read_text(encoding="utf-8").strip())]
    for kind, folder, judge, label in (("retold", "rpairs", "judge-6.md", "rpair"), ("posted", "ppairs", "judge-0.md", "ppair")):
        names = sorted(made[kind])
        rng.shuffle(names)
        hands = [[] for _ in range(-(-len(names) // per))] if names else []
        for nm in names:                            # never the same story of ours twice to one judge
            ok = [h for h in hands if len(h) < per and not any(made[kind][x][0] == made[kind][nm][0] for x in h)]
            min(ok or hands, key=len).append(nm)
        for i, hand in enumerate(hands, 1):
            who = "%s-%02d" % (label, i)
            lines = ["RUN ON: opus, general-purpose", "",
                     "Read %s first and follow it exactly. It is your whole job. You are given %d pairs. Each is a "
                     "separate choice with its own prompt: finish one before you open the next, and do not compare "
                     "stories across pairs." % (ROOT / "judge" / judge, len(hand)),
                     "", "Your files, to be read in this order:", "- the file above"]
            lines += ["- %s" % (work / folder / (nm + ".md")) for nm in hand]
            lines += ["", "Write your report to %s. End the report with one line for each pair and nothing after them, "
                      "in this form, where the last word is how sure you are (sure, fairly, or toss):"
                      % (work / "answers" / (who + ".md")), ""]
            lines += ["PAIR %s <one or two> <sure, fairly or toss>" % nm for nm in hand]
            lines += ["", "Put everything in the report. Reply to me with the single word DONE and nothing else.",
                      "", "Open nothing else. Use no skills and start no agents."]
            (work / "handoffs" / (who + ".txt")).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    info["retold pairs"], info["posted pairs"] = made["retold"], made["posted"]
    held.write_text(json.dumps(info, indent=1) + "\n", encoding="utf-8")
    print("DEALT %d retold pairs (rpair-NN) and %d pairs against the winner as posted (ppair-NN)"
          % (len(made["retold"]), len(made["posted"])))


def score_more(run):
    work, held = paths(run)
    info = json.loads(held.read_text(encoding="utf-8"))

    def picks(label):
        out = {}
        for path in sorted((work / ANSWERS).glob(label + "-[0-9]*.md")):
            for m in re.finditer(r"^PAIR ([qr]\d+) (one|two)(?:[ \t]+(sure|fairly|toss))?[ \t]*$",
                                 path.read_text(encoding="utf-8"), re.M):
                out[m.group(1)] = (m.group(2), m.group(3))
        return out

    got = picks("rpair")
    for tag, what in (("w", "their winning story"), ("l", "their losing story")):
        rows = [(got[n][0] == v[2], got[n][1]) for n, v in info.get("retold pairs", {}).items() if n in got and v[1] == tag]
        if rows:
            print("retold, ours against %s, %d pairs: ours chosen %d times (%.0f%%)"
                  % (what, len(rows), sum(w for w, _ in rows), 100.0 * sum(w for w, _ in rows) / len(rows)))
            for word in ("sure", "fairly", "toss"):
                sub = [w for w, s in rows if s == word]
                if sub:
                    print("  said %-7s ours %d, theirs %d" % (word, sum(sub), len(sub) - sum(sub)))
    got = picks("ppair")
    rows = [(got[n][0] == v[1], got[n][1]) for n, v in info.get("posted pairs", {}).items() if n in got]
    if rows:
        print("as written, ours against their winning story as posted (the plain judge, which leans to polish), "
              "%d pairs: ours chosen %d times (%.0f%%)" % (len(rows), sum(w for w, _ in rows), 100.0 * sum(w for w, _ in rows) / len(rows)))
        for word in ("sure", "fairly", "toss"):
            sub = [w for w, s in rows if s == word]
            if sub:
                print("  said %-7s ours %d, theirs %d" % (word, sum(sub), len(sub) - sum(sub)))


def between(argv):
    name, run_a, run_b = argv[2], argv[3], argv[4]
    judge, per = C.arg(argv, "--judge", "judge/judge-0.md"), int(C.arg(argv, "--per", 5))
    work, held = paths(name)
    if held.is_file():
        sys.exit("%s already exists. Use another name." % name)
    info = run_info(run_a)
    a_slots, b_slots = prompt_slots(info), prompt_slots(run_info(run_b))
    common = a_slots.keys() & b_slots.keys()
    print("  unmatched prompts: %s %d, %s %d" % (run_a, len(a_slots) - len(common), run_b, len(b_slots) - len(common)))
    if not common:
        sys.exit("The two runs have no source prompts in common.")
    rows = {r["id"]: r for r in C.table()}
    rng = random.Random("between " + name)
    for sub in ("pairs-1", "pairs-2", "handoffs", "answers"):
        (work / sub).mkdir(parents=True, exist_ok=True)
    pairs = {}
    for n, (pid, p) in enumerate(a_slots.items(), 1):
        if pid not in common:
            continue
        b_slot = b_slots[pid]
        a, b = paths(run_a)[0] / "stories" / (p + ".md"), paths(run_b)[0] / "stories" / (b_slot + ".md")
        if not (a.is_file() and b.is_file() and a.read_text(encoding="utf-8").strip() and b.read_text(encoding="utf-8").strip()):
            continue
        prompt = rows[pid]["prompt"]
        a_first = rng.random() < 0.5                # in reading 1; reading 2 is the other way round
        pname = "b%03d" % n
        for folder, flip in (("pairs-1", False), ("pairs-2", True)):
            one, two = (a, b) if a_first != flip else (b, a)
            body = ["# Pair %s" % pname, "", "Two stories written to the same prompt.",
                    "", "## The prompt", "", "> [WP] " + prompt, "", "## Story one", "", one.read_text(encoding="utf-8").strip(),
                    "", "## Story two", "", two.read_text(encoding="utf-8").strip(), ""]
            (work / folder / (pname + ".md")).write_text("\n".join(body), encoding="utf-8", newline="\n")
        pairs[pname] = {"prompt": p, "prompt b": b_slot, "prompt id": pid, "a is one in reading 1": a_first}
    template = (ROOT / judge).read_text(encoding="utf-8")
    asks = "`ANS " in template
    for reading in ("1", "2"):
        order = sorted(pairs)
        random.Random("between %s %s" % (name, reading)).shuffle(order)
        for i in range(0, len(order), per):
            hand = order[i:i + per]
            who = "between-%s-%02d" % (reading, i // per + 1)
            lines = ["RUN ON: opus, general-purpose", "",
                     "Read %s first and follow it exactly. It is your whole job. You are given %d pairs. Each is a "
                     "separate choice with its own prompt: finish one before you open the next, and do not compare "
                     "stories across pairs." % (ROOT / judge, len(hand)),
                     "", "Your files, to be read in this order:", "- the file above"]
            lines += ["- %s" % (work / ("pairs-" + reading) / (nm + ".md")) for nm in hand]
            lines += ["", "Write your report to %s. End the report with %sone line of choice for each pair, and nothing "
                      "after them, in this form, where the last word is how sure you are (sure, fairly, or toss):"
                      % (work / "answers" / (who + ".md"),
                         "the two ANS lines for each pair that the instructions describe, then " if asks else ""), ""]
            lines += ["PAIR %s <one or two> <sure, fairly or toss>" % nm for nm in hand]
            lines += ["", "Put everything in the report. Reply to me with the single word DONE and nothing else.",
                      "", "Open nothing else. Use no skills and start no agents."]
            (work / "handoffs" / (who + ".txt")).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    held.write_text(json.dumps({"a": run_a, "b": run_b, "judge": judge, "from": info["from"], "pairs": pairs,
                                "requires follow": "`CMP " in template}, indent=1) + "\n",
                    encoding="utf-8")
    print("DEALT %d pairs of %s against %s, twice: %s/handoffs/between-1-NN.txt and between-2-NN.txt"
          % (len(pairs), run_a, run_b, work.relative_to(ROOT)))
    return 0


def between_read(name):
    """{pair: [reading 1's verdict, reading 2's]}; a verdict is ("a" or "b", how sure)."""
    work, held = paths(name)
    info = run_info(name)
    if any("prompt id" not in p for p in info["pairs"].values()):
        a_slots = {v: k for k, v in prompt_slots(run_info(info["a"])).items()}
        b_slots = {v: k for k, v in prompt_slots(run_info(info["b"])).items()}
        for p in info["pairs"].values():
            if "prompt id" in p:
                continue
            local = p["prompt"]
            other = p.get("prompt b", local)
            if local not in a_slots or a_slots[local] != b_slots.get(other):
                sys.exit("Historical comparison %s has mismatched source prompts at %s. Redeal the comparison." % (name, local))
            p.update({"prompt id": a_slots[local], "prompt b": other})
    out = {}
    for reading, flip in (("1", False), ("2", True)):
        for path in sorted((work / ANSWERS).glob("between-%s-[0-9]*.md" % reading)):
            for m in re.finditer(r"^PAIR (b\d+) (one|two)(?:[ \t]+(sure|fairly|toss))?[ \t]*$",
                                 path.read_text(encoding="utf-8"), re.M):
                if m.group(1) not in info["pairs"]:
                    continue
                a_is_one = info["pairs"][m.group(1)]["a is one in reading 1"] != flip
                chose_a = (m.group(2) == "one") == a_is_one
                ballot = out.setdefault(m.group(1), {})
                if reading in ballot:
                    sys.exit("Duplicate choice for %s reading %s in %s" % (m.group(1), reading, name))
                ballot[reading] = ("a" if chose_a else "b", m.group(3))
    return info, {n: [v["1"], v["2"]] for n, v in out.items() if len(v) == 2}


def save_selection(name, sources, record):
    """Copy the selected slots and publish the manifest only after every story is present."""
    work, held = paths(name)
    if held.exists():
        sys.exit("%s already exists. Use another name." % name)
    texts = {slot: (paths(run)[0] / "stories" / (source + ".md")).read_text(encoding="utf-8")
             for slot, (run, source) in sources.items()}
    if any(not text.strip() for text in texts.values()):
        sys.exit("A selected story is empty.")
    work.mkdir(parents=True, exist_ok=True)
    held.parent.mkdir(parents=True, exist_ok=True)
    record.update({"run": name, "pairs": sorted(sources), "chosen": {p: v[0] for p, v in sources.items()}})
    destination = work / "stories"
    with tempfile.TemporaryDirectory(dir=work) as folder:
        staged = Path(folder) / "stories"
        staged.mkdir()
        for slot, text in texts.items():
            (staged / (slot + ".md")).write_text(text, encoding="utf-8", newline="\n")
        try:
            staged.rename(destination)
        except OSError:
            if not destination.is_dir():
                raise
            # A previous invocation may have published its stories just before it stopped.
            existing = {p.stem: p.read_text(encoding="utf-8") for p in destination.glob("*.md")}
            if existing != texts:
                sys.exit("Different stories already exist for %s. Use another name." % name)
        pending = Path(folder) / "selection.json"
        pending.write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8", newline="\n")
        try:
            os.link(pending, held)
        except FileExistsError:
            sys.exit("%s already exists. Use another name." % name)


def pick(argv):
    """Pick by credited readings, marking unanimity only across a complete field of opponents."""
    new = argv[2]
    names = argv[3:]
    if not names or len(set(names)) != len(names):
        sys.exit("Name each between-run once.")
    wins, opportunities, locations, matches = {}, {}, {}, set()
    canonical, src = {}, None
    participants = set()
    for name in names:
        info, got = between_read(name)
        participants.update((info["a"], info["b"]))
        if set(got) != set(info["pairs"]):
            sys.exit("Unfinished ballot in %s. Finish both readings before picking." % name)
        if src is None:
            src = info["from"]
            canonical = {d["prompt id"]: p for p, d in C.read_key(src)["pairs"].items()}
        _, traits = between_three(name)
        follow = needs_follow(info)
        for pair, readings in got.items():
            row = info["pairs"][pair]
            pid = row["prompt id"]
            if pid not in canonical:
                sys.exit("Prompt %s is outside the destination draw." % pid)
            p = canonical[pid]
            match = (p, tuple(sorted((info["a"], info["b"]))))
            if match in matches or info["a"] == info["b"]:
                sys.exit("Repeated opponent on prompt %s." % pid)
            matches.add(match)
            for side, slot in (("a", row["prompt"]), ("b", row["prompt b"])):
                run = info[side]
                locations[p, run] = slot
                wins.setdefault(p, {}).setdefault(run, 0)
                opportunities[p, run] = opportunities.get((p, run), 0) + 2
            for vote in credited_readings(readings, traits.get(pair), follow):
                if vote:
                    wins[p][info[vote]] += 1
    rng = random.Random("pick " + new)
    sources, settled = {}, {}
    roster = {p: set() for p in wins}
    for run in participants:
        for pid, slot in prompt_slots(run_info(run)).items():
            p = canonical.get(pid)
            story = paths(run)[0] / "stories" / (slot + ".md")
            if p in roster and story.is_file() and story.read_text(encoding="utf-8").strip():
                roster[p].add(run)
    for p, counts in sorted(wins.items()):
        expected = 2 * (len(counts) - 1)
        if set(counts) != roster[p] or any(opportunities[p, r] != expected for r in counts):
            sys.exit("Incomplete round robin on %s. Each candidate needs the same opponents." % p)
        top = max(counts.values())
        run = rng.choice(sorted(r for r, n in counts.items() if n == top))
        sources[p] = (run, locations[p, run])
        settled[p] = top == expected
    if not sources:
        sys.exit("No complete contests to pick from.")
    save_selection(new, sources, {"from": src, "picked from": names, "wins": wins, "settled": settled})
    print("PICKED %d stories as %s; %d unanimous, %d provisional." %
          (len(sources), new, sum(settled.values()), len(sources) - sum(settled.values())))
    return 0


def challenge(argv):
    """Keep the full incumbent field. Only two eligible votes for the same story settle a new match."""
    new, name = argv[2], argv[3]
    info, got = between_read(name)
    champ = C.arg(argv, "--champion", info["a"])
    before = run_info(champ)
    slots = prompt_slots(before)
    was = before.get("settled")
    if was is None:  # Original three-story runs kept only the four-reading win count.
        was = {p: w[before["chosen"][p]] == 4 for p, w in before.get("wins", {}).items()}
    keep = "--keep-settled" in argv
    sources = {p: (champ, p) for p in before["pairs"]}
    settled = {p: bool(was.get(p)) for p in sources}
    record = {p: {"status": "not compared"} for p in sources}
    _, traits = between_three(name)
    follow = needs_follow(info)
    for pair, row in info["pairs"].items():
        pid = row["prompt id"]
        if pid not in slots:
            sys.exit("Comparison prompt %s is absent from the incumbent." % pid)
        p = slots[pid]
        if keep and settled[p]:
            record[p] = {"status": "kept as settled"}
            continue
        if pair not in got:
            record[p] = {"status": "missing ballot"}
            continue
        if champ != info["a"]:
            incumbent = paths(champ)[0] / "stories" / (p + ".md")
            compared = paths(info["a"])[0] / "stories" / (row["prompt"] + ".md")
            if incumbent.read_bytes() != compared.read_bytes():
                sys.exit("%s: the incumbent is not the story judged in %s." % (p, name))
        votes = credited_readings(got[pair], traits.get(pair), follow)
        winner = votes[0] if votes[0] == votes[1] else None
        settled[p] = winner is not None
        record[p] = {"status": "settled" if winner else "inconclusive", "challenger won": votes.count("b"), "of": 2}
        if winner == "b":
            sources[p] = (info["b"], row["prompt b"])
    save_selection(new, sources, {"from": before["from"], "challenge": name, "champion": champ,
                                  "challenger": info["b"], "record": record, "settled": settled})
    print("CHALLENGE %s: %d stories, %d replacements, %d settled, %d missing ballots" %
          (new, len(sources), sum(r != champ for r, _ in sources.values()), sum(settled.values()),
           sum(r["status"] == "missing ballot" for r in record.values())))
    return 0


def edit(argv):
    run, how, kind, per = argv[2], C.arg(argv, "--with"), C.arg(argv, "--name"), int(C.arg(argv, "--per", 4))
    if not how or not (ROOT / how).is_file() or not kind:
        sys.exit("Name the editor's instructions with --with <file> and the copy with --name <word>.")
    work, held = paths(run)
    info = json.loads(held.read_text(encoding="utf-8"))
    new_work, new_held = paths("%s-%s" % (run, kind))
    if new_held.is_file():
        sys.exit("%s-%s already exists. Use another name." % (run, kind))
    key = C.read_key(info["from"])
    rows = {r["id"]: r for r in C.table()}
    for sub in ("edit-in", "handoffs"):
        (work / sub).mkdir(exist_ok=True)
    (new_work / "stories").mkdir(parents=True, exist_ok=True)
    names = []
    for p in info["pairs"]:
        ours = work / "stories" / (p + ".md")
        if not ours.is_file() or not ours.read_text(encoding="utf-8").strip():
            continue
        (work / "edit-in" / (p + ".md")).write_text(
            "The prompt this story was written to:\n\n> [WP] %s\n\nThe story:\n\n%s\n"
            % (rows[key["pairs"][p]["prompt id"]]["prompt"], ours.read_text(encoding="utf-8").strip()),
            encoding="utf-8", newline="\n")
        names.append(p)
    hands = [names[i:i + per] for i in range(0, len(names), per)]
    for i, hand in enumerate(hands, 1):
        lines = ["You have been started by the Agent of the story-computing-machine repository at %s." % ROOT,
                 "",
                 "Read %s first and follow it exactly. It is your whole job. You are given %d stories. Each is a "
                 "separate piece of work: finish one before you open the next." % (ROOT / how, len(hand)),
                 "",
                 "For each story, the file to read and the file to write:"]
        lines += ["- read %s, write %s" % (work / "edit-in" / (n + ".md"), new_work / "stories" / (n + ".md")) for n in hand]
        lines += ["",
                  "Write to each output file the story's text and nothing else: no prompt, no heading, no note.",
                  "Reply to me with the single word DONE and nothing else. Open nothing else. Use no skills and "
                  "start no agents."]
        (work / "handoffs" / ("%s-%02d.txt" % (kind, i))).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    new_held.write_text(json.dumps({"run": "%s-%s" % (run, kind), "from": info["from"], "pairs": names,
                                    "edited from": run, "with": how}, indent=1) + "\n", encoding="utf-8")
    print("WROTE %d hand-offs for %d stories: %s/handoffs/%s-NN.txt; the copies are run %s-%s"
          % (len(hands), len(names), work.relative_to(ROOT), kind, run, kind))
    return 0


def alone(argv):
    name = argv[2]
    runs = [a for a in argv[3:] if not a.startswith("--") and a not in (C.arg(argv, "--judge"), C.arg(argv, "--per"), C.arg(argv, "--edited-of"))]
    only = None                     # --edited-of <run>[,<run>]: only the prompts those runs' editors were given
    for r in C.arg(argv, "--edited-of", "").split(","):
        if r:
            edited = run_info(r)
            source = C.read_key(edited["from"])["pairs"]
            only = (only or set()) | {source[p]["prompt id"] for p in edited["edited"]}
    judge, per = C.arg(argv, "--judge"), int(C.arg(argv, "--per", 10))
    if not runs or not judge or not (ROOT / judge).is_file():
        sys.exit("Name the runs, and the reader's instructions with --judge <file>.")
    work, held = paths(name)
    if held.is_file():
        sys.exit("%s already exists. Use another name." % name)
    rows = {r["id"]: r for r in C.table()}
    rng = random.Random("alone " + name)
    found = []
    for run in runs:
        info = json.loads(paths(run)[1].read_text(encoding="utf-8"))
        key = C.read_key(info["from"])
        for p in info["pairs"]:
            f = paths(run)[0] / "stories" / (p + ".md")
            pid = key["pairs"][p]["prompt id"]
            if only is not None and pid not in only:
                continue
            if f.is_file() and f.read_text(encoding="utf-8").strip():
                found.append((run, p, info["from"], pid, f))
    rng.shuffle(found)
    for sub in ("stories", "handoffs", "answers"):
        (work / sub).mkdir(parents=True, exist_ok=True)
    stories = {}
    hands = [[] for _ in range(-(-len(found) // per))]
    for n, (run, p, frm, pid, f) in enumerate(found, 1):
        sname = "s%03d" % n
        prompt = rows[pid]["prompt"]
        (work / "stories" / (sname + ".md")).write_text(
            "The prompt this story was written to:\n\n> [WP] %s\n\nThe story:\n\n%s\n" % (prompt, f.read_text(encoding="utf-8").strip()),
            encoding="utf-8", newline="\n")
        stories[sname] = {"run": run, "prompt": "%s %s" % (frm, p), "prompt id": pid}
        ok = [h for h in hands if len(h) < per and not any(stories[x]["prompt id"] == pid for x in h)]
        if not ok:
            hands.append([])
            ok = [hands[-1]]
        min(ok, key=len).append(sname)
    hands = [h for h in hands if h]
    for i, hand in enumerate(hands, 1):
        who = "alone-%02d" % i
        lines = ["RUN ON: opus, general-purpose", "",
                 "Read %s first and follow it exactly. It is your whole job. You are given %d stories, each written "
                 "to a different prompt. Finish one before you open the next." % (ROOT / judge, len(hand)),
                 "", "Your files, to be read in this order:", "- the file above"]
        lines += ["- %s" % (work / "stories" / (n + ".md")) for n in hand]
        lines += ["", "Write your report to %s. End the report with one line for each story, and nothing after them, "
                  "beginning:" % (work / "answers" / (who + ".md")), ""]
        lines += ["ONE %s" % n for n in hand]
        lines += ["", "Put everything in the report. Reply to me with the single word DONE and nothing else.",
                  "", "Open nothing else. Use no skills and start no agents."]
        (work / "handoffs" / (who + ".txt")).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    held.write_text(json.dumps({"judge": judge, "runs": runs, "stories": stories}, indent=1) + "\n", encoding="utf-8")
    print("DEALT %d stories of %s to %d readers: %s/handoffs/alone-NN.txt" % (len(stories), ", ".join(runs), len(hands), work.relative_to(ROOT)))
    return 0


def alone_read(name):
    """{story: {"run", "prompt", and every key=value the reader gave: numbers as numbers, yes/somewhat/no as 1, .5, 0}}"""
    work, held = paths(name)
    info = json.loads(held.read_text(encoding="utf-8"))
    out = {}
    for path in sorted((work / ANSWERS).glob("alone-[0-9]*.md")):
        for m in re.finditer(r"^ONE (s\d+)[ \t]+(.+?)[ \t]*$", path.read_text(encoding="utf-8"), re.M):
            if m.group(1) not in info["stories"]:
                continue
            got = dict(info["stories"][m.group(1)])
            for k, v in re.findall(r"([a-z]+)=(yes|somewhat|no|\d+(?:\.\d+)?)\b", m.group(2)):
                got[k] = {"yes": 1.0, "somewhat": 0.5, "no": 0.0}.get(v, None) if v in ("yes", "somewhat", "no") else float(v)
            out[m.group(1)] = got
    return info, out


def alone_places(name, count="lost"):
    """{(run, prompt): [the reader's own line for each place it counted under `count`]}, from the reports of an alone-run."""
    work, held = paths(name)
    info = json.loads(held.read_text(encoding="utf-8"))
    _, totals = alone_read(name)
    found = {s: [] for s in info["stories"]}
    for path in sorted((work / ANSWERS).glob("alone-[0-9]*.md")):
        now = None
        for line in path.read_text(encoding="utf-8").splitlines():
            if re.match(r"\s*`?ONE ", line):
                continue
            head = re.search(r"\b(s\d{3})\b", line)
            if head and head.group(1) in found and re.match(r"\s*(#|\*\*|Story\s+s\d|s\d)", line):
                now = head.group(1)
            m = re.match(r"\s*[-*]?\s*\**%s\**\s*[:\u2014-]\s*(.+)" % count, line, re.I)
            if now and m:
                found[now].append(m.group(1).strip())
    out, off = {}, 0
    for s, lines in found.items():
        v = info["stories"][s]
        off += s in totals and int(totals[s].get(count, 0)) != len(lines)
        out[(v["run"], v["prompt"].split()[-1])] = lines
    if off:
        print("  note: in %s, %d stories have a total for '%s' that is not the number of places listed" % (name, off, count))
    return out


def repair(argv):
    """Hand-offs for an editor to repair only the places readers lost the thread, as listed by alone-runs."""
    run, how, kind, per = argv[2], C.arg(argv, "--with"), C.arg(argv, "--name"), int(C.arg(argv, "--per", 4))
    notes = []
    for a in argv[argv.index("--notes") + 1:] if "--notes" in argv else []:
        if a.startswith("--"):
            break
        notes.append(a)
    if not how or not (ROOT / how).is_file() or not kind or not notes:
        sys.exit("Name the editor's instructions with --with <file>, the copy with --name <word> and the readings with --notes <alone-run> ...")
    work, held = paths(run)
    info = json.loads(held.read_text(encoding="utf-8"))
    new_work, new_held = paths("%s-%s" % (run, kind))
    if new_held.is_file():
        sys.exit("%s-%s already exists. Use another name." % (run, kind))
    key = C.read_key(info["from"])
    rows = {r["id"]: r for r in C.table()}
    places, clashes = {}, {}
    for n in notes:
        kinds = json.loads(paths(n)[1].read_text(encoding="utf-8"))["judge"]
        into, count = (clashes, "clash") if "check" in kinds else (places, "lost")
        for (r, p), lines in alone_places(n, count).items():
            if r == run:
                into.setdefault(p, []).extend(lines)
    for sub in ("edit-in", "handoffs"):
        (work / sub).mkdir(exist_ok=True)
    (new_work / "stories").mkdir(parents=True, exist_ok=True)
    edited = []
    for p in info["pairs"]:
        text = (work / "stories" / (p + ".md")).read_text(encoding="utf-8")
        if not places.get(p) and not clashes.get(p):
            (new_work / "stories" / (p + ".md")).write_text(text, encoding="utf-8", newline="\n")
            continue
        lists = ""
        if places.get(p):
            lists += ("Where readers lost the thread (this list is not part of the story):\n\n%s\n\n"
                      % "\n".join("- " + x for x in places[p]))
        if clashes.get(p):
            lists += ("Where checkers found the story disagreeing with itself (this list is not part of the story):\n\n%s\n\n"
                      % "\n".join("- " + x for x in clashes[p]))
        (work / "edit-in" / (p + ".md")).write_text(
            "The prompt this story was written to:\n\n> [WP] %s\n\nThe story:\n\n%s\n\n%s"
            % (rows[key["pairs"][p]["prompt id"]]["prompt"], text.strip(), lists), encoding="utf-8", newline="\n")
        edited.append(p)
    hands = [edited[i:i + per] for i in range(0, len(edited), per)]
    for i, hand in enumerate(hands, 1):
        lines = ["You have been started by the Agent of the story-computing-machine repository at %s." % ROOT,
                 "",
                 "Read %s first and follow it exactly. It is your whole job. You are given %d stories. Each is a "
                 "separate piece of work: finish one before you open the next." % (ROOT / how, len(hand)),
                 "",
                 "For each story, the file to read and the file to write:"]
        lines += ["- read %s, write %s" % (work / "edit-in" / (n + ".md"), new_work / "stories" / (n + ".md")) for n in hand]
        lines += ["",
                  "Write to each output file the story's text and nothing else: no prompt, no heading, no note, no list.",
                  "Reply to me with the single word DONE and nothing else. Open nothing else. Use no skills and "
                  "start no agents."]
        (work / "handoffs" / ("%s-%02d.txt" % (kind, i))).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    new_held.write_text(json.dumps({"run": "%s-%s" % (run, kind), "from": info["from"], "pairs": info["pairs"],
                                    "edited from": run, "with": how, "notes": notes, "edited": edited,
                                    "places": {p: places.get(p, []) for p in edited},
                                    "clashes": {p: clashes.get(p, []) for p in edited}}, indent=1) + "\n", encoding="utf-8")
    print("WROTE %d hand-offs for the %d stories of %d with a note (a reader lost the thread in %d, a checker found a clash in %d): "
          "%s/handoffs/%s-NN.txt; the run is %s-%s"
          % (len(hands), len(edited), len(info["pairs"]), sum(bool(places.get(p)) for p in edited),
             sum(bool(clashes.get(p)) for p in edited), work.relative_to(ROOT), kind, run, kind))
    return 0


def alone_score(argv):
    name = argv[2]
    info, got = alone_read(name)
    print("%s: %d of %d stories read (%s)" % (name, len(got), len(info["stories"]), info["judge"]))
    fields = []
    for v in got.values():
        fields += [k for k in v if k not in ("run", "prompt", "prompt id") and k not in fields]
    print("  %-22s %5s  %s" % ("run", "read", "  ".join("%7s" % f for f in fields)))
    for run in info["runs"]:
        rows = [v for v in got.values() if v["run"] == run]
        if rows:
            print("  %-22s %5d  %s" % (run, len(rows), "  ".join(
                "%7.2f" % (sum(v[f] for v in rows if f in v) / max(1, sum(f in v for v in rows))) for f in fields)))
    if len(info["runs"]) > 1:
        base = info["runs"][0]
        by = {}
        old_draws = {}
        for v in got.values():
            pid = v.get("prompt id")
            if pid is None:
                draw, slot = v["prompt"].rsplit(" ", 1)
                if draw not in old_draws:
                    old_draws[draw] = C.read_key(draw)["pairs"]
                pid = old_draws[draw][slot]["prompt id"]
            by.setdefault(pid, {})[v["run"]] = v
        for run in info["runs"][1:]:
            both = [(d[base], d[run]) for d in by.values() if base in d and run in d]
            print("  prompt by prompt, %s against %s (%d prompts): higher / lower / level" % (base, run, len(both)))
            print("    " + "   ".join("%s %d/%d/%d" % (f, sum(a[f] > b[f] for a, b in both if f in a and f in b),
                                                         sum(a[f] < b[f] for a, b in both if f in a and f in b),
                                                         sum(a[f] == b[f] for a, b in both if f in a and f in b)) for f in fields))
    return 0


def between_three(name):
    """{pair: [reading 1's three answers, reading 2's]}; an answer is "a", "b" or "same"."""
    work, held = paths(name)
    info = json.loads(held.read_text(encoding="utf-8"))
    out = {}
    for reading, flip in (("1", False), ("2", True)):
        for path in sorted((work / ANSWERS).glob("between-%s-[0-9]*.md" % reading)):
            for m in re.finditer(r"^CMP (b\d+)[ \t]+(.+?)[ \t]*$", path.read_text(encoding="utf-8"), re.M):
                if m.group(1) not in info["pairs"]:
                    continue
                a_is_one = info["pairs"][m.group(1)]["a is one in reading 1"] != flip
                got = {}
                for q, v in re.findall(r"([a-z]+)=(one|two|same)\b", m.group(2)):
                    if q in got:
                        sys.exit("Duplicate %s answer for %s in %s" % (q, m.group(1), name))
                    got[q] = "same" if v == "same" else ("a" if (v == "one") == a_is_one else "b")
                ballots = out.setdefault(m.group(1), {})
                if reading in ballots:
                    sys.exit("Duplicate comparison for %s reading %s in %s" % (m.group(1), reading, name))
                ballots[reading] = got
    return info, {n: [v.get("1", {}), v.get("2", {})] for n, v in out.items()}


def between_score(argv):
    name = argv[2]
    info, got = between_read(name)
    n = len(got)
    if not n:
        sys.exit("No pair of %s has been read twice yet." % name)
    a = sum(v[0][0] == "a" and v[1][0] == "a" for v in got.values())
    b = sum(v[0][0] == "b" and v[1][0] == "b" for v in got.values())
    print("%s against %s, %d of %d prompts read twice (%s)" % (info["a"], info["b"], n, len(info["pairs"]), info["judge"]))
    print("  both readings chose %s: %d" % (info["a"], a))
    print("  both readings chose %s: %d" % (info["b"], b))
    print("  the readings split: %d" % (n - a - b))
    if a + b:
        k, m = max(a, b), a + b                     # how often a split this lopsided comes from two equal writers
        tail = sum(__import__("math").comb(m, i) for i in range(k, m + 1)) / 2.0 ** m
        print("  of the %d they agree on, %s has %d (%.0f%%); two equal writers would split at least this unevenly "
              "%.0f times in 100" % (m, info["a"] if a >= b else info["b"], k, 100.0 * k / m, min(100.0, 200.0 * tail)))
    for word in ("sure", "fairly", "toss"):
        rows = [v for v in got.values() if v[0][1] == word]
        if rows:
            print("  reading 1 said %-7s %2d pairs, reading 2 chose the same story on %d" % (word + ":", len(rows), sum(v[0][0] == v[1][0] for v in rows)))
    _, three = between_three(name)
    follow = needs_follow(info)
    accepted = {"a": 0, "b": 0}
    for pair, readings in got.items():
        votes = credited_readings(readings, three.get(pair), follow)
        if votes[0] and votes[0] == votes[1]:
            accepted[votes[0]] += 1
    print("  wins that stand: %s %d, %s %d; %d inconclusive, %d unread" %
          (info["a"], accepted["a"], info["b"], accepted["b"], n - sum(accepted.values()), len(info["pairs"]) - n))
    three = {pair: v for pair, v in three.items() if pair in got and all(v)}
    if three:
        print("  his questions, %d prompts answered in both readings:" % len(three))
        for q, words in C.QUESTIONS:
            if not any(q in r for v in three.values() for r in v):
                continue
            pairs = [(v[0].get(q), v[1].get(q)) for v in three.values()]
            print("    %-22s both readings named %s: %2d   both named %s: %2d   they disagreed or said same: %2d"
                  % (words, info["a"], sum(x == y == "a" for x, y in pairs), info["b"], sum(x == y == "b" for x, y in pairs),
                     sum(not (x == y and x in ("a", "b")) for x, y in pairs)))
        # On people's contests a choice for the story that was harder to follow is right 41 times in 68, against
        # 309 in 360 for the easier one. Jamie sent back What the Town Owed Her for being hard to follow.
        tiers = [{"a": 0, "b": 0} for _ in range(3)]      # by how many of the two readings found the chosen story the harder to follow
        for pair, v in got.items():
            if v[0][0] != v[1][0] or pair not in three or any("follow" not in r for r in three[pair]):
                continue
            won, lost = v[0][0], ("b" if v[0][0] == "a" else "a")
            tiers[sum(r.get("follow") == lost for r in three[pair])][won] += 1
        print("  chosen by both, though one reading found it the harder to follow (a doubtful win): %s %d, %s %d"
              % (info["a"], tiers[1]["a"], info["b"], tiers[1]["b"]))
        print("  chosen by both, though both readings found it the harder to follow (no win): %s %d, %s %d"
              % (info["a"], tiers[2]["a"], info["b"], tiers[2]["b"]))
    return 0


def score(argv):
    run = argv[2]
    work, held = paths(run)
    info = json.loads(held.read_text(encoding="utf-8"))
    marks = {}
    for path in sorted((work / ANSWERS).glob("solo-[0-9]*.md")):
        for m in re.finditer(r"^ONE (p\d+)-(a|b)[ \t]+(.+?)[ \t]*$", path.read_text(encoding="utf-8"), re.M):
            got = {k: C.VALUE[v] for k, v in re.findall(r"([a-z]+)=(yes|somewhat|no)\b", m.group(3))}
            g = re.search(r"glad=(\d+(?:\.\d+)?)", m.group(3))
            if g:
                got["glad"] = float(g.group(1))
            marks.setdefault(m.group(1), {})[m.group(2)] = got
    both = {p: v for p, v in marks.items() if len(v) == 2 and "glad" in v["a"] and "glad" in v["b"]}
    if both:
        n = len(both)
        ours, theirs = [v["a"]["glad"] for v in both.values()], [v["b"]["glad"] for v in both.values()]
        print("read alone, %d prompts: ours average %.2f, the people's winning stories as posted %.2f"
              % (n, sum(ours) / n, sum(theirs) / n))
        print("  ours marked higher on %d prompts, theirs on %d, level on %d"
              % (sum(a > b for a, b in zip(ours, theirs)), sum(a < b for a, b in zip(ours, theirs)),
                 sum(a == b for a, b in zip(ours, theirs))))
        print("  ours 2 or more above on %d, theirs 2 or more above on %d"
              % (sum(a - b >= 2 for a, b in zip(ours, theirs)), sum(b - a >= 2 for a, b in zip(ours, theirs))))
        for lo, hi in ((1, 2), (3, 4), (5, 6), (7, 10)):
            print("  marked %d to %d: ours %d, theirs %d" % (lo, hi, sum(lo <= x <= hi for x in ours), sum(lo <= x <= hi for x in theirs)))
        for q in ("follow", "heart", "laugh", "hook", "angle", "turn", "ending", "voice", "tone", "builds", "finished"):
            print("  %-9s ours %.2f, theirs %.2f" % (q, sum(v["a"].get(q, .5) for v in both.values()) / n,
                                                  sum(v["b"].get(q, .5) for v in both.values()) / n))
    picks = {}
    for path in sorted((work / ANSWERS).glob("pair-[0-9]*.md")):
        for m in re.finditer(r"^PAIR (p\d+) (one|two)(?:[ \t]+(sure|fairly|toss))?[ \t]*$", path.read_text(encoding="utf-8"), re.M):
            picks[m.group(1)] = (m.group(2), m.group(3))
    side = info.get("ours in pair", {})
    got = [(p, picks[p][0] == side[p], picks[p][1]) for p in picks if p in side]
    if got:
        print("against the winning story rewritten by our writer, %d pairs: ours chosen %d times"
              % (len(got), sum(w for _, w, _ in got)))
        for word in ("sure", "fairly", "toss"):
            rows = [w for _, w, s in got if s == word]
            if rows:
                print("  said %-7s ours %d, theirs %d" % (word, sum(rows), len(rows) - sum(rows)))
    score_more(run)
    return 0


def judge_runs(argv):
    from writer_judge import main
    return main(["compare-runs", *argv[2:]])


if __name__ == "__main__":
    commands = {"prompts": prompts, "retell": retell, "deal": deal, "score": score, "between": between,
                "between-score": between_score, "edit": edit, "pick": pick, "challenge": challenge, "alone": alone, "alone-score": alone_score,
                "repair": repair, "judge-runs": judge_runs}
    if len(sys.argv) < 3 or sys.argv[1] not in commands:
        print(__doc__)
        sys.exit(2)
    sys.exit(commands[sys.argv[1]](sys.argv))
