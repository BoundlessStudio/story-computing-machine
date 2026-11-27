#!/usr/bin/env python3
"""Set stories of ours beside the people's winning stories on the same prompts.

    python3 judge/versus.py prompts <run> --from tune-1 [--n 40] [--per 4]
    python3 judge/versus.py deal    <run> [--solo-per 12] [--pair-per 8]
    python3 judge/versus.py score   <run>

`prompts` takes the first --n contests of a run already drawn by
contests.py and writes hand-offs for writers: each is given a few prompts
and nothing else, and writes one story to each under
tmp/writer/<run>/stories/<pair>.md. Run them on the writer model.

`deal` then builds the two tests judge/README.md allows for a story of
ours against a person's:

  solo   every story of ours and every winning story as it was posted,
         one at a time, mixed, never both from one prompt to one reader
         (judge/reader-solo.md);
  pairs  ours against the winning story after our writer has rewritten it
         (tmp/judge/<from>/treated/restyle/), in an order set by dice
         (judge/judge.md).

`score` reports the marks side by side and how the pairs went.
Everything lives under tmp/writer/<run>/; the key is tmp/writer-held/<run>.json.
"""
import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import contests as C

ROOT = C.ROOT


def paths(run):
    return ROOT / "tmp" / "writer" / run, ROOT / "tmp" / "writer-held" / (run + ".json")


def prompts(argv):
    run, src = argv[2], C.arg(argv, "--from", "tune-1")
    n, per = int(C.arg(argv, "--n", 40)), int(C.arg(argv, "--per", 4))
    work, held = paths(run)
    if held.is_file():
        sys.exit("%s already exists. Use another name." % run)
    key = C.read_key(src)
    rows = {r["id"]: r for r in C.table()}
    names = [p for p, d in sorted(key["pairs"].items()) if not d.get("void")][:n]
    for sub in ("prompts", "stories", "handoffs", "answers"):
        (work / sub).mkdir(parents=True, exist_ok=True)
    for p in names:
        (work / "prompts" / (p + ".md")).write_text("> [WP] %s\n" % rows[key["pairs"][p]["prompt id"]]["prompt"],
                                                    encoding="utf-8", newline="\n")
    hands = [names[i:i + per] for i in range(0, len(names), per)]
    for i, hand in enumerate(hands, 1):
        lines = ["RUN ON: fable, general-purpose, effort high",
                 "",
                 "Below are %d writing prompts from r/WritingPrompts. They have nothing to do with each other. For "
                 "each one, write the story you would post in reply, for the readers there who clicked on that "
                 "prompt wanting to see what someone would make of it. Finish one before you read the next."
                 % len(hand),
                 "",
                 "For each prompt, the file to read and the file to write:"]
        lines += ["- read %s, write %s" % (work / "prompts" / (p + ".md"), work / "stories" / (p + ".md")) for p in hand]
        lines += ["",
                  "Write to each output file the story and nothing else: no title, no prompt, no note.",
                  "Reply to me with the single word DONE and nothing else. Open nothing else. Use no skills and "
                  "start no agents."]
        (work / "handoffs" / ("writer-%02d.txt" % i)).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    held.parent.mkdir(parents=True, exist_ok=True)
    held.write_text(json.dumps({"run": run, "from": src, "pairs": names}, indent=1) + "\n", encoding="utf-8")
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
            body = ["# Pair %s" % p, "", "Two stories written to the same prompt on r/WritingPrompts, by different people.",
                    "", "## The prompt", "", "> [WP] " + prompt, "", "## Story one", "", one, "", "## Story two", "", two, ""]
            (work / "pairs" / (p + ".md")).write_text("\n".join(body), encoding="utf-8", newline="\n")
            pairs[p] = "one" if ours_first else "two"
    rng.shuffle(names)
    n_hands = -(-len(names) // solo_per)
    hands = [[] for _ in range(n_hands)]
    for n in names:
        ok = [h for h in hands if len(h) < solo_per and not any(x[:-2] == n[:-2] for x in h)]
        min(ok, key=len).append(n)
    for i, hand in enumerate(hands, 1):
        who = "solo-%02d" % i
        lines = ["RUN ON: opus, general-purpose", "",
                 "Read %s first and follow it exactly. It is your whole job. You are given %d stories, each written "
                 "by a different person to a different prompt. Finish one before you open the next."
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
    return 0


def score(argv):
    run = argv[2]
    work, held = paths(run)
    info = json.loads(held.read_text(encoding="utf-8"))
    marks = {}
    for path in sorted((work / "answers").glob("solo-[0-9]*.md")):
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
    for path in sorted((work / "answers").glob("pair-[0-9]*.md")):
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
    return 0


if __name__ == "__main__":
    commands = {"prompts": prompts, "deal": deal, "score": score}
    if len(sys.argv) < 3 or sys.argv[1] not in commands:
        print(__doc__)
        sys.exit(2)
    sys.exit(commands[sys.argv[1]](sys.argv))
