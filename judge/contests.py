#!/usr/bin/env python3
"""Test a story judge against the readers' votes.

    python3 judge/contests.py split
    python3 judge/contests.py count
    python3 judge/contests.py draw  <run> [--split tuning] [--n 60] [--seed 1] [--level] [--votes] [--apart-from <run>,<run>]
    python3 judge/contests.py batch <run> --judge judge/judge-0.md [--per 6] [--name <label>] [--flip] [--model opus] [--anchors 3] [--examples study-1:3]
    python3 judge/contests.py score <run>
    python3 judge/contests.py panel <run> <label> <label> [<label> ...]
    python3 judge/contests.py three <run> [--name judge-7]
    python3 judge/contests.py weigh <run> <label> [--to <run> <label>]... [--l2 1] [--save judge/weights.json]
    python3 judge/contests.py misses <run> <label> [<label> ...]
    python3 judge/contests.py subset <new run> <run> --missed-by <label>,<label> [--or-split] [--votes]
    python3 judge/contests.py treat <run> --with judge/polish-copyedit.md --name copyedit [--per 8]
    python3 judge/contests.py variant <new run> <run> --kind copyedit --who <loser, winner or both>
    python3 judge/contests.py solo <run> --judge judge/reader-solo.md [--per 12] [--name <label>] [--kind restyle]
    python3 judge/contests.py solo-score <run> [<label>] [--weights judge/weights-2.json]

A CONTEST is two stories written to the same prompt where the readers'
verdict is as clean as this dataset allows:

  - the winner has at least twice the loser's votes, and 20 or more;
  - the winner was posted AFTER the loser, so it won from behind and a
    head start cannot be the reason;
  - neither ends by pointing at its writer's own page, carries a
    thanks-for-the-votes edit, or stops to talk to the room.

Each contest is also marked `level` when the two stories are within a
quarter of each other in size. On level contests a judge cannot score by
picking the bigger story, so that is the figure to trust.

The prompts are split three ways, once, in dataset/splits.tsv (`split`
writes that file and will not write it twice):

  study    to learn from: read with the votes showing, fit weights on
  tuning   to compare one version of a judge with another
  sealed   to say, once, how good the finished judge is. Do not draw from
           it until then, and never look at its results while a judge is
           still being changed.

`draw` picks contests at random from a split, one to a prompt (only level
ones with --level), and writes each as a pair with no votes showing, in an
order set by dice. With --votes, which is allowed only on the study split,
each story is headed with its votes: that is for readers who are learning
what winners have, never for a judge being tested. `batch`
deals the pairs to judges, a few to each, with the judge's instructions
named in --judge; run it again with another --judge to put a second
version of the judge on the same pairs. With --flip the judges are handed
the same pairs with the two stories in the other order, which shows how
much a judge favours whichever story it reads first; their answers are
turned back round before they are scored. `score` says how often each
version chose the story the readers chose. `panel` pools several sets of
answers on the same pairs: each judge's choice counts 3 if it said sure, 2
if fairly and 1 if a toss, and the pair goes to the side with more. A judge may end its lines
`PAIR p001 one sure` (or `fairly`, or `toss`), and `score` then also
splits its record by how sure it said it was.

A judge that is asked questions about each story answers them on lines
like `ANS p001 one follow=yes heart=somewhat laugh=no`. `weigh` takes one
run of such answers, counts for each question how often the readers'
choice had more of it, fits a weight to each question so that the weighted
answers pick the readers' choice as often as they can, says how well that
does on pairs left out of the fitting, and with --to tries the same
weights on other runs. Fit on the study split and try on tuning. `misses`
lists the pairs a judge got wrong, and with several labels the pairs all
of them got wrong.

`subset` makes a new run out of the pairs of an old one that the judges
named all got wrong (with --or-split, also the pairs they disagreed on).
With --votes, on the study split only, the votes are shown: that is how
readers are put to studying the contests a judge keeps getting wrong.

With --anchors the judge is shown, before each pair, up to that many other
replies to the same prompt with the votes each got (never the pair's own
votes): what the readers of that prompt went for. With --examples
<run>:<n> each judge first reads n contests from a study run drawn with
the votes showing. Both give the judge evidence and no rule.

`treat` and `variant` test whether a judge is swayed by polish. `treat`
deals every story of a run, one to a file and with nothing to say which
won, to editors who follow the instructions named in --with (a copy-edit,
or a rewrite of the sentences that keeps what happens). `variant` then
makes a new run of the same pairs in the same order with the loser's
story, the winner's, or both swapped for the edited one. A judge that
turns to the loser once the loser has been polished is judging polish.
The edited stories are other people's stories with our changes on them:
they stay under tmp/, are never committed and never used in our writing.

`solo` deals the stories of a run one at a time, each with its prompt and
nothing to say which story it was up against, never both stories of a pair
to the same reader. The reader answers the questions about each story and
gives it a mark out of ten on a line like `ONE p001-two follow=yes ...
glad=7`. `solo-score` then asks whether stories marked alone come out in
the order the readers voted: by the mark out of ten, and by the weighted
questions. That is the test of a judge for a story that has no rival. With --kind
the readers are given the stories as an editor left them (see `treat`),
which shows how much of a mark is owed to polish.

`draw` leaves out a contest whose two stories are the same text posted
twice, and with --apart-from leaves out every prompt already used in the
runs named, so that contests studied with the votes showing are never the
ones a judge is then fitted or tried on.

Working files go under tmp/judge/<run>/ (pairs, hand-offs, answers), which
is what a judge is pointed into, and tmp/judge-held/<run>/key.json, which
says which story won and which no judge is ever given.
"""
import gzip
import io
import os
import hashlib
import json
import math
import random
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = Path(os.environ["JUDGE_DATA"]) if os.environ.get("JUDGE_DATA") else ROOT / "dataset"   # another build of the dataset, for a fresh test
MARGIN, FLOOR, LEVEL = 2, 20, 0.25
SPLITS = (("study", 70), ("tuning", 15), ("sealed", 15))


def arg(argv, name, default=None):
    return argv[argv.index(name) + 1] if name in argv and argv.index(name) + 1 < len(argv) else default


def table():
    source = DATA / "table.jsonl.gz"
    if not source.exists() and DATA == ROOT / "dataset" and not os.environ.get("JUDGE_DATA"):
        # The text folders can outlive a removed local index. Read the tracked index in place.
        try:
            blob = subprocess.check_output(["git", "show", "HEAD:dataset/table.jsonl.gz"], cwd=ROOT, stderr=subprocess.DEVNULL)
        except (FileNotFoundError, subprocess.CalledProcessError):
            raise FileNotFoundError(f"Missing {source}. Build the dataset or set JUDGE_DATA to an existing build.") from None
        source = io.BytesIO(blob)
    with gzip.open(source, "rt", encoding="utf-8") as fh:
        return [json.loads(l) for l in fh if l.strip()]


_SPLIT = {}


def split_of(pid):
    """Which split a prompt is in, from dataset/splits.tsv."""
    if not _SPLIT:
        path = DATA / "splits.tsv"
        if not path.is_file():
            sys.exit("No dataset/splits.tsv. Run `python3 judge/contests.py split` once.")
        for l in path.read_text(encoding="utf-8").splitlines()[1:]:
            a, b = l.split("\t")
            _SPLIT[a] = b
    return _SPLIT[pid]


def split(_argv):
    """Write dataset/splits.tsv, once. A prompt's split comes from its id, so rebuilding the table cannot move it."""
    path = DATA / "splits.tsv"
    if path.is_file():
        sys.exit("dataset/splits.tsv is already there. It is never rewritten: a sealed set that moves is not sealed.")
    lines = ["id\tsplit"]
    for r in table():
        n = int(hashlib.sha256(("split 2026-11-26 " + r["id"]).encode()).hexdigest(), 16) % 100
        for name, share in SPLITS:
            if n < share:
                break
            n -= share
        lines.append("%s\t%s" % (r["id"], name))
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("WROTE dataset/splits.tsv: %d prompts" % (len(lines) - 1))
    return 0


def clean(s):
    return not (s["plug"] or s["edit"] or s["stops by talking to the room"])


def contests(rows, any_order=False):
    """Every fair contest in the dataset: (prompt id, winner's rank, loser's rank, facts).

    any_order drops the rule that the winner was posted after the loser. Such a pair is no test of a judge (the
    earlier story had the readers first); it is only for setting a story of ours beside a prompt's top story."""
    out = []
    for r in rows:
        for a in r["stories"]:
            if a["score"] < FLOOR or not clean(a):
                continue
            for b in r["stories"]:
                if b["rank"] <= a["rank"] or not clean(b) or b["score"] * MARGIN > a["score"]:
                    continue
                if not any_order and not a["minutes after first"] > b["minutes after first"]:
                    continue
                out.append({"prompt id": r["id"], "winner": a["rank"], "loser": b["rank"],
                            "votes": [a["score"], b["score"]],
                            "times": round(a["score"] / max(1, b["score"]), 1),
                            "words": [a["words"], b["words"]],
                            "level": abs(a["words"] - b["words"]) <= LEVEL * max(a["words"], b["words"])})
    return out


def story(pid, rank):
    return (DATA / "prompts" / pid / ("story-%02d.md" % rank)).read_text(encoding="utf-8").strip()


def same_text(pid, a, b):
    """True when two stories are one text posted twice: most of the runs of three words in one are in the other."""
    def threes(text):
        w = re.sub(r"\W+", " ", text.lower()).split()
        return set(zip(w, w[1:], w[2:]))
    x, y = threes(story(pid, a)), threes(story(pid, b))
    return len(x & y) > 0.5 * max(1, min(len(x), len(y)))


def folders(run):
    return ROOT / "tmp" / "judge" / run, ROOT / "tmp" / "judge-held" / run


def read_key(run):
    path = folders(run)[1] / "key.json"
    if not path.is_file():
        sys.exit("No %s. Run `draw` first." % path)
    return json.loads(path.read_text(encoding="utf-8"))


def write_key(run, key):
    held = folders(run)[1]
    held.mkdir(parents=True, exist_ok=True)
    (held / "key.json").write_text(json.dumps(key, indent=1, ensure_ascii=False) + "\n", encoding="utf-8",
                                   newline="\n")


def count(_argv):
    rows = table()
    by = {name: [] for name, _ in SPLITS}
    prompts = {name: 0 for name, _ in SPLITS}
    for r in rows:
        prompts[split_of(r["id"])] += 1
    for c in contests(rows):
        by[split_of(c["prompt id"])].append(c)
    print("%-8s %8s %10s %18s %8s %16s" % ("split", "prompts", "contests", "prompts with one", "level", "level, 4x or more"))
    for name, _ in SPLITS:
        cs = by[name]
        print("%-8s %8d %10d %18d %8d %16d" % (name, prompts[name], len(cs), len({c["prompt id"] for c in cs}),
                                             sum(c["level"] for c in cs),
                                             sum(1 for c in cs if c["level"] and c["times"] >= 4)))
    return 0


def write_pair(work, name, prompt, c, first_wins, votes):
    w, l = story(c["prompt id"], c["winner"]), story(c["prompt id"], c["loser"])
    heads = ["## Story one", "## Story two"]
    if votes:
        won, lost = "%d votes: the readers' choice" % c["votes"][0], "%d votes" % c["votes"][1]
        heads = [heads[0] + " (%s)" % (won if first_wins else lost), heads[1] + " (%s)" % (lost if first_wins else won)]
    body = ["# Pair %s" % name, "", "Two stories written to the same prompt.",
            "", "## The prompt", "", "> [WP] " + prompt, "", heads[0], "",
            w if first_wins else l, "", heads[1], "", l if first_wins else w, ""]
    (work / "pairs" / (name + ".md")).write_text("\n".join(body), encoding="utf-8", newline="\n")


def subset(argv):
    run, old = argv[2], argv[3]
    labels = [l for l in (arg(argv, "--missed-by", "") or "").split(",") if l]
    votes = "--votes" in argv
    src = read_key(old)
    if votes and src["split"] != "study":
        sys.exit("Votes are shown only on the study split.")
    work, held = folders(run)
    if (held / "key.json").is_file():
        sys.exit("%s is already drawn. Use another name." % run)
    sets = [answers(old, src, l) for l in labels]
    rows = {r["id"]: r for r in table()}
    (work / "pairs").mkdir(parents=True, exist_ok=True)
    key = {"run": run, "split": src["split"], "from": old, "missed by": labels, "votes shown": votes, "pairs": {},
           "dealt": {}}
    for p, d in sorted(src["pairs"].items()):
        if d.get("void") or not all(p in s for s in sets):
            continue
        wrong = [s[p][0] != d["readers_chose"] for s in sets]
        if all(wrong) or ("--or-split" in argv and any(wrong)):
            c = {k: v for k, v in d.items() if k != "readers_chose"}
            write_pair(work, p, rows[d["prompt id"]]["prompt"], c, d["readers_chose"] == "one", votes)
            key["pairs"][p] = dict(d, judges="all wrong" if all(wrong) else "split")
    write_key(run, key)
    print("TOOK %d pairs from %s into %s (%d the judges all got wrong)"
          % (len(key["pairs"]), old, work.relative_to(ROOT), sum(d["judges"] == "all wrong" for d in key["pairs"].values())))
    return 0


def treat(argv):
    run, per = argv[2], int(arg(argv, "--per", 8))
    how, kind = arg(argv, "--with"), arg(argv, "--name")
    if not how or not (ROOT / how).is_file() or not kind:
        sys.exit("Name the editor's instructions with --with <file> and the treatment with --name <word>.")
    work, _ = folders(run)
    key = read_key(run)
    rows = {r["id"]: r for r in table()}
    src, out = work / "stories", work / "treated" / kind
    src.mkdir(exist_ok=True)
    out.mkdir(parents=True, exist_ok=True)
    (work / "handoffs").mkdir(exist_ok=True)
    names = []
    of, who = arg(argv, "--of"), arg(argv, "--who", "both")     # --of: treat the copies an earlier treatment made
    if of:
        src = work / "stories" / of
        src.mkdir(exist_ok=True)
    for p, d in sorted(key["pairs"].items()):
        if d.get("void"):
            continue
        for side in ("one", "two"):
            won = side == d["readers_chose"]
            if who != "both" and (who == "winner") != won:
                continue
            name = "%s-%s" % (p, side)
            if of:
                f = work / "treated" / of / (name + ".md")
                if not f.is_file() or not f.read_text(encoding="utf-8").strip():
                    continue
                body = f.read_text(encoding="utf-8").strip()
            else:
                body = story(d["prompt id"], d["winner"] if won else d["loser"])
            (src / (name + ".md")).write_text("The prompt this story was written to:\n\n> [WP] %s\n\nThe story:\n\n%s\n"
                                              % (rows[d["prompt id"]]["prompt"], body),
                                              encoding="utf-8", newline="\n")
            names.append(name)
    random.Random("%s %s" % (run, kind)).shuffle(names)
    hands = [names[i:i + per] for i in range(0, len(names), per)]
    for i, hand in enumerate(hands, 1):
        lines = ["You have been started by the Agent of the story-computing-machine repository at %s." % ROOT,
                 "",
                 "Read %s first and follow it exactly. It is your whole job. You are given %d stories. Each is a "
                 "separate piece of work: finish one before you open the next." % (ROOT / how, len(hand)),
                 "",
                 "For each story, the file to read and the file to write:"]
        lines += ["- read %s, write %s" % (src / (n + ".md"), out / (n + ".md")) for n in hand]
        lines += ["",
                  "Write to each output file the story's text and nothing else: no prompt, no heading, no note.",
                  "Reply to me with the single word DONE and nothing else. Open nothing else. Use no skills and "
                  "start no agents."]
        (work / "handoffs" / ("%s-%02d.txt" % (kind, i))).write_text("\n".join(lines) + "\n", encoding="utf-8",
                                                                    newline="\n")
    print("DEALT %d stories to %d editors as %s: %s/handoffs/%s-NN.txt" % (len(names), len(hands), kind,
                                                                        work.relative_to(ROOT), kind))
    return 0


def solo(argv):
    run, per = argv[2], int(arg(argv, "--per", 12))
    judge = arg(argv, "--judge")
    if not judge or not (ROOT / judge).is_file():
        sys.exit("Name the reader's instructions with --judge <file>.")
    label = arg(argv, "--name", Path(judge).stem)
    work, _ = folders(run)
    key = read_key(run)
    if label in key["dealt"]:
        sys.exit("%s has already been dealt these stories. Give this version another --name." % label)
    rows = {r["id"]: r for r in table()}
    kind = arg(argv, "--kind")
    src = work / ("stories" if not kind else "stories-" + kind)
    src.mkdir(exist_ok=True)
    (work / "handoffs").mkdir(exist_ok=True)
    (work / "answers").mkdir(exist_ok=True)
    names = []
    for p, d in sorted(key["pairs"].items()):
        if d.get("void"):
            continue
        texts = {}
        for side in ("one", "two"):
            rank = d["winner"] if side == d["readers_chose"] else d["loser"]
            if kind:
                f = work / "treated" / kind / ("%s-%s.md" % (p, side))
                if f.is_file() and f.read_text(encoding="utf-8").strip():
                    texts[side] = f.read_text(encoding="utf-8").strip()
            else:
                texts[side] = story(d["prompt id"], rank)
        if len(texts) < 2:
            continue
        for side, text in texts.items():
            name = "%s-%s" % (p, side)
            (src / (name + ".md")).write_text("The prompt this story was written to:\n\n> [WP] %s\n\nThe story:\n\n%s\n"
                                              % (rows[d["prompt id"]]["prompt"], text), encoding="utf-8", newline="\n")
            names.append(name)
    refs = None
    if arg(argv, "--refs"):                      # --refs study-2:p081-two=2,p028-two=5,p019-one=8
        ref_run, picks = arg(argv, "--refs").split(":")
        ref_key = read_key(ref_run)
        if ref_key["split"] != "study":
            sys.exit("--refs takes stories from a study run.")
        body = ["# Three stories that have already been marked", ""]
        for pick in picks.split(","):
            name, mark = pick.split("=")
            q, side = name.split("-")
            d = ref_key["pairs"][q]
            rank = d["winner"] if side == d["readers_chose"] else d["loser"]
            row = rows[d["prompt id"]]
            votes = [x["score"] for x in row["stories"] if x["rank"] == rank][0]
            body += ["## A story marked %s out of ten (it got %d vote%s)" % (mark, votes, "" if votes == 1 else "s"), "",
                     "The prompt it was written to:", "", "> [WP] %s" % row["prompt"], "", "The story:", "",
                     story(d["prompt id"], rank), ""]
        refs = work / ("references-%s.md" % label)
        refs.write_text("\n".join(body), encoding="utf-8", newline="\n")
    rng = random.Random("%s %s" % (run, label))
    rng.shuffle(names)
    n_hands = -(-len(names) // per)
    hands = [[] for _ in range(n_hands)]
    for n in names:                              # never both stories of a pair to one reader
        ok = [h for h in hands if len(h) < per and not any(x.split("-")[0] == n.split("-")[0] for x in h)]
        if not ok:
            hands.append([])
            ok = [hands[-1]]
        min(ok, key=len).append(n)
    for i, hand in enumerate(hands, 1):
        who = "%s-%02d" % (label, i)
        lines = ["RUN ON: %s, general-purpose" % arg(argv, "--model", "opus"),
                 "",
                 "You have been started by the Agent of the story-computing-machine repository at %s." % ROOT,
                 "",
                 "Read %s first and follow it exactly. It is your whole job. You are given %d stories, each written "
                 "to a different prompt. Finish one before you open the next."
                 % (ROOT / judge, len(hand)),
                 "",
                 "Your files, to be read in this order:",
                 "- the file above"]
        if refs:
            lines += ["- %s, the three stories already marked. You write nothing about them." % refs,
                      "- then your stories:"]
        lines += ["- %s" % (src / (n + ".md")) for n in hand]
        lines += ["",
                  "Write your report to %s. End the report with one line for each story, and nothing after them, "
                  "beginning:" % (work / "answers" / (who + ".md")), ""]
        lines += ["ONE %s" % n for n in hand]
        lines += ["", "Put everything in the report. Reply to me with the single word DONE and nothing else.",
                  "", "Open nothing else. Use no skills and start no agents."]
        (work / "handoffs" / (who + ".txt")).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    key["dealt"][label] = {"judge": judge, "hands": len(hands), "solo": True, "model": arg(argv, "--model", "opus")}
    write_key(run, key)
    print("DEALT %d stories to %d readers as %s: %s/handoffs/%s-NN.txt" % (len(names), len(hands), label,
                                                                        work.relative_to(ROOT), label))
    return 0


def solo_marks(run, label):
    """{pair: {"one": {question: mark, "glad": 0..1}, "two": {...}}} from a solo reader's ONE lines."""
    work, _ = folders(run)
    out = {}
    for path in sorted((work / "answers").glob(label + "-[0-9]*.md")):
        for m in re.finditer(r"^ONE (p\d+)-(one|two)[ \t]+(.+?)[ \t]*$", path.read_text(encoding="utf-8"), re.M):
            got = {k: VALUE[v] for k, v in re.findall(r"([a-z]+)=(yes|somewhat|no)\b", m.group(3))}
            for k, v in re.findall(r"\b(lost|drift|laugh|care)=(\d+)\b(?!\.)", m.group(3)):
                got[k] = int(v)
            g = re.search(r"\bglad=(\d+(?:\.\d+)?)(?=\s|$)", m.group(3))
            if not g or not 1 <= float(g.group(1)) <= 10:
                continue
            got["glad"] = float(g.group(1)) / 10.0
            sides = out.setdefault(m.group(1), {})
            if m.group(2) in sides:
                sys.exit("Duplicate solo ballot for %s-%s" % (m.group(1), m.group(2)))
            sides[m.group(2)] = got
    return {p: v for p, v in out.items() if len(v) == 2}


def solo_score(argv):
    run = argv[2]
    key = read_key(run)
    labels = [a for a in argv[3:] if not a.startswith("--") and a in key["dealt"]] or \
             [l for l, d in key["dealt"].items() if d.get("solo")]
    weights = None
    if arg(argv, "--weights"):
        weights = json.loads((ROOT / arg(argv, "--weights")).read_text(encoding="utf-8"))["questions alone"]
    for label in labels:
        got = solo_marks(run, label)
        rows = []
        for p, d in sorted(key["pairs"].items()):
            if d.get("void") or p not in got:
                continue
            w = d["readers_chose"]
            l = "two" if w == "one" else "one"
            rows.append((d, {k: got[p][w][k] - got[p][l][k] for k in got[p][w].keys() & got[p][l].keys()}))
        print("%s, stories read alone: %d pairs" % (label, len(rows)))
        if not rows:
            if Path(key["dealt"][label]["judge"]).stem == "reader-notes":
                expected = sum(not d.get("void") for d in key["pairs"].values())
                print("  mark with counts breaking ties: 0 right, 0 wrong, 0 level, %d missing of %d" % (expected, expected))
            continue
        def show(name, scores):
            right = sum(1.0 if s > 1e-9 else 0.5 if abs(s) <= 1e-9 else 0.0 for s in scores)
            ties = sum(abs(s) <= 1e-9 for s in scores)
            clear = [s for s in scores if abs(s) > 1e-9]
            lo, hi = wilson(right, len(scores))
            print("  %-34s %5.1f of %d  %d%%  (true rate between %d%% and %d%%); %d ties; where it separates the two, right %d of %d"
                  % (name, right, len(scores), round(100 * right / len(scores)), round(100 * lo), round(100 * hi), ties,
                     sum(s > 0 for s in clear), len(clear)))
        show("the mark out of ten", [d.get("glad", 0.0) for _, d in rows])
        if Path(key["dealt"][label]["judge"]).stem == "reader-notes" or any("lost" in d for _, d in rows):
            counts = ("lost", "drift", "laugh", "care")
            ranked = [d["glad"] if abs(d["glad"]) > 1e-9 else d["laugh"] + d["care"] - d["lost"] - d["drift"]
                      for _, d in rows if abs(d["glad"]) > 1e-9 or all(k in d for k in counts)]
            right = sum(s > 1e-9 for s in ranked)
            wrong = sum(s < -1e-9 for s in ranked)
            expected = sum(not d.get("void") for d in key["pairs"].values())
            print("  mark with counts breaking ties: %d right, %d wrong, %d level, %d missing of %d" %
                  (right, wrong, len(ranked) - right - wrong, expected - len(ranked), expected))
        if weights:
            show("the weighted questions", [sum(weights[k] * d.get(k, 0.0) for k in weights) for _, d in rows])
            show("both added together", [sum(weights[k] * d.get(k, 0.0) for k in weights) / 3.0 + 10 * d.get("glad", 0.0)
                                         for _, d in rows])
        for gap in (0.1, 0.2, 0.3):
            far = [d.get("glad", 0.0) for _, d in rows if abs(d.get("glad", 0.0)) >= gap - 1e-9]
            if far:
                print("  marks %d or more apart: right %d of %d (%d%%)" % (round(gap * 10), sum(s > 0 for s in far), len(far),
                                                                          round(100 * sum(s > 0 for s in far) / len(far))))
    return 0


def variant(argv):
    run, old, kind, who = argv[2], argv[3], arg(argv, "--kind"), arg(argv, "--who", "both")
    if who not in ("loser", "winner", "both"):
        sys.exit("--who is loser, winner or both.")
    src = read_key(old)
    work, held = folders(run)
    if (held / "key.json").is_file():
        sys.exit("%s is already drawn. Use another name." % run)
    old_work = folders(old)[0]
    rows = {r["id"]: r for r in table()}
    (work / "pairs").mkdir(parents=True, exist_ok=True)
    key = {"run": run, "split": src["split"], "from": old, "treated": kind, "who": who, "votes shown": False,
           "pairs": {}, "dealt": {}}
    missing = []
    for p, d in sorted(src["pairs"].items()):
        if d.get("void"):
            continue
        text = {}
        for side in ("one", "two"):
            won = side == d["readers_chose"]
            if who == "both" or (who == "winner") == won:
                f = old_work / "treated" / kind / ("%s-%s.md" % (p, side))
                if not f.is_file() or not f.read_text(encoding="utf-8").strip():
                    missing.append(f.name)
                    continue
                text[side] = f.read_text(encoding="utf-8").strip()
            else:
                text[side] = story(d["prompt id"], d["winner"] if won else d["loser"])
        if len(text) < 2:
            continue
        body = ["# Pair %s" % p, "", "Two stories written to the same prompt.",
                "", "## The prompt", "", "> [WP] " + rows[d["prompt id"]]["prompt"], "", "## Story one", "",
                text["one"], "", "## Story two", "", text["two"], ""]
        (work / "pairs" / (p + ".md")).write_text("\n".join(body), encoding="utf-8", newline="\n")
        key["pairs"][p] = dict(d)
    write_key(run, key)
    print("MADE %s: %d pairs from %s with the %s's story %s%s" % (run, len(key["pairs"]), old, who, kind,
          "" if not missing else "; %d edited stories missing, those pairs left out: %s" % (len(missing), " ".join(missing[:8]))))
    return 0


def draw(argv):
    run, split = argv[2], arg(argv, "--split", "tuning")
    n, seed = int(arg(argv, "--n", 60)), int(arg(argv, "--seed", 1))
    votes = "--votes" in argv
    if votes and split != "study":
        sys.exit("Votes are shown only on the study split. A judge tested on pairs it has seen the votes for is not tested.")
    if split == "sealed" and "--unseal" not in argv:
        sys.exit("The sealed split is for the one final test of a finished judge. Add --unseal if this is it.")
    work, held = folders(run)
    if (held / "key.json").is_file():
        sys.exit("%s is already drawn. Use another name: a run drawn twice is no longer blind." % run)
    rows = {r["id"]: r for r in table()}
    rng = random.Random("%s %s %d" % (run, split, seed))
    per_prompt = {}
    for c in contests(rows.values(), any_order="--any-order" in argv):
        if "--level" in argv and not c["level"]:
            continue
        if arg(argv, "--uneven") and max(c["words"]) < float(arg(argv, "--uneven")) * max(1, min(c["words"])):
            continue                            # --uneven 2: only contests where one story is at least twice the other's size
        if arg(argv, "--top") and (c["winner"] != 1 or c["votes"][0] < int(arg(argv, "--top"))):
            continue                            # --top 500: only contests won by the prompt's top story, with that many votes
        if split_of(c["prompt id"]) == split:
            per_prompt.setdefault(c["prompt id"], []).append(c)
    used = set()
    for other in filter(None, (arg(argv, "--apart-from", "") or "").split(",")):
        used |= {d["prompt id"] for d in read_key(other)["pairs"].values()}
    ids = sorted(set(per_prompt) - used)
    rng.shuffle(ids)
    picked = []
    for pid in ids:
        fair = [c for c in per_prompt[pid] if not same_text(pid, c["winner"], c["loser"])]
        if fair and len(picked) < n:
            picked.append(rng.choice(fair))
    (work / "pairs").mkdir(parents=True, exist_ok=True)
    key = {"run": run, "split": split, "seed": seed, "votes shown": votes,
           "apart from": sorted(filter(None, (arg(argv, "--apart-from", "") or "").split(","))), "pairs": {}, "dealt": {}}
    for i, c in enumerate(picked, 1):
        name = "p%03d" % i
        first_wins = rng.random() < 0.5
        write_pair(work, name, rows[c["prompt id"]]["prompt"], c, first_wins, votes)
        key["pairs"][name] = dict(c, readers_chose="one" if first_wins else "two")
    write_key(run, key)
    print("DREW %d contests from the %s split into %s (%d level)" % (len(picked), split, work.relative_to(ROOT),
                                                                  sum(c["level"] for c in picked)))
    return 0


def batch(argv):
    run, per = argv[2], int(arg(argv, "--per", 6))
    judge = arg(argv, "--judge")
    if not judge or not (ROOT / judge).is_file():
        sys.exit("Name the judge's instructions with --judge <file>, for example --judge judge/judge-0.md.")
    flip = "--flip" in argv
    label = arg(argv, "--name", Path(judge).stem + ("-flip" if flip else ""))
    work, _ = folders(run)
    key = read_key(run)
    if label in key["dealt"]:
        sys.exit("%s has already been dealt these pairs. Give this version another --name." % label)
    names = sorted(key["pairs"])
    random.Random("%s %s" % (run, label)).shuffle(names)
    (work / "handoffs").mkdir(exist_ok=True)
    (work / "answers").mkdir(exist_ok=True)
    pairs_dir = work / "pairs"
    if flip:                                    # the same pairs with story one and story two changed over
        pairs_dir = work / "pairs-flipped"
        pairs_dir.mkdir(exist_ok=True)
        for name in names:
            text = (work / "pairs" / (name + ".md")).read_text(encoding="utf-8")
            head, rest = text.split("\n## Story one", 1)
            one, two = rest.split("\n## Story two", 1)
            one, two = one.split("\n", 1)[1], two.split("\n", 1)[1]
            (pairs_dir / (name + ".md")).write_text(head + "\n## Story one\n" + two.rstrip("\n") + "\n\n## Story two\n"
                                                    + one.rstrip("\n") + "\n", encoding="utf-8", newline="\n")
    anchors = int(arg(argv, "--anchors", 0))
    if anchors:                                 # the same pairs with other replies to the prompt, votes showing, in front
        rows = {r["id"]: r for r in table()}
        src_dir = pairs_dir
        pairs_dir = work / ("pairs-anchors" + ("-flipped" if flip else ""))
        pairs_dir.mkdir(exist_ok=True)
        kept = []
        for name in names:
            d = key["pairs"][name]
            if d.get("void"):
                continue
            others = [s for s in rows[d["prompt id"]]["stories"] if s["rank"] not in (d["winner"], d["loser"])
                      and not same_text(d["prompt id"], s["rank"], d["winner"])
                      and not same_text(d["prompt id"], s["rank"], d["loser"])]
            if len(others) < 2:
                continue
            step = (len(others) - 1) / float(max(1, anchors - 1))
            picked = sorted({others[min(len(others) - 1, int(round(i * step)))]["rank"] for i in range(anchors)})
            text = (src_dir / (name + ".md")).read_text(encoding="utf-8")
            head, rest = text.split("\n## Story one", 1)
            block = ["", "## Other replies to this prompt, with the votes each got", ""]
            by_rank = {s["rank"]: s for s in others}
            for r in picked:
                block += ["### A reply that got %d votes" % by_rank[r]["score"], "", story(d["prompt id"], r), ""]
            (pairs_dir / (name + ".md")).write_text(head + "\n".join(block) + "\n## Story one" + rest, encoding="utf-8",
                                                    newline="\n")
            kept.append(name)
        names = kept
    examples = []
    if arg(argv, "--examples"):
        ex_run, ex_n = arg(argv, "--examples").split(":")
        ex_key = read_key(ex_run)
        if not ex_key.get("votes shown") or ex_key["split"] != "study":
            sys.exit("--examples takes a study run drawn with --votes.")
        ex_names = sorted(q for q, d in ex_key["pairs"].items() if not d.get("void"))
        random.Random("examples %s %s" % (run, label)).shuffle(ex_names)
        examples = [folders(ex_run)[0] / "pairs" / (q + ".md") for q in ex_names[:int(ex_n)]]
    hands = [names[i:i + per] for i in range(0, len(names), per)]
    for i, hand in enumerate(hands, 1):
        who = "%s-%02d" % (label, i)
        lines = ["RUN ON: %s, as agent type story-reader if this session lists it (judge/README.md), otherwise "
                 "general-purpose" % arg(argv, "--model", "opus"),
                 "",
                 "You have been started by the Agent of the story-computing-machine repository at %s." % ROOT,
                 "",
                 "Read %s first and follow it exactly. It is your whole job. You are given %d pair%s. Each is a "
                 "separate choice with its own prompt: finish one before you open the next, and do not compare "
                 "stories across pairs." % (ROOT / judge, len(hand), "" if len(hand) == 1 else "s"),
                 "",
                 "Your files, to be read in this order:",
                 "- the file above"]
        if examples:
            lines += ["- then these %d contests, which are finished and have the readers' votes showing over each "
                      "story. They are not yours to judge and you write nothing about them. Read them to see how "
                      "these readers vote:" % len(examples)]
            lines += ["  - %s" % e for e in examples]
            lines += ["- then your pairs:"]
        lines += ["- %s" % (pairs_dir / (p + ".md")) for p in hand]
        if key.get("votes shown"):
            lines += ["",
                      "Write your report to %s. Put everything in it. Reply to me with the single word DONE and "
                      "nothing else." % (work / "answers" / (who + ".md"))]
        else:
            asks = "`ANS " in (ROOT / judge).read_text(encoding="utf-8")
            lines += ["",
                      "Write your report to %s. End the report with %sone line of choice for each pair, and nothing "
                      "after them, in this form, where the last word is how sure you are (sure, fairly, or toss):"
                      % (work / "answers" / (who + ".md"),
                         "the two ANS lines for each pair that the instructions describe, then " if asks else ""),
                      ""]
            lines += ["PAIR %s <one or two> <sure, fairly or toss>" % p for p in hand]
            lines += ["", "Put everything in the report. Reply to me with the single word DONE and nothing else."]
        lines += ["", "Open nothing else. Use no skills and start no agents."]
        (work / "handoffs" / (who + ".txt")).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    key["dealt"][label] = {"judge": judge, "hands": len(hands), "flipped": flip, "model": arg(argv, "--model", "opus")}
    write_key(run, key)
    print("DEALT %d pairs to %d judges as %s: %s/handoffs/%s-NN.txt" % (len(names), len(hands), label,
                                                                      work.relative_to(ROOT), label))
    return 0


def wilson(k, n, z=1.96):
    if not n:
        return 0.0, 0.0
    p = k / n
    centre, spread = p + z * z / (2 * n), z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return max(0.0, (centre - spread) / (1 + z * z / n)), min(1.0, (centre + spread) / (1 + z * z / n))


def line(label, got):
    k, n = sum(got), len(got)
    if not n:
        return "  %-22s none" % label
    lo, hi = wilson(k, n)
    return "  %-22s %3d of %3d  %3d%%  (true rate between %d%% and %d%%)" % (label, k, n, round(100 * k / n),
                                                                          round(100 * lo), round(100 * hi))


def original_side(side, flipped):
    if flipped and side in ("one", "two"):
        return "two" if side == "one" else "one"
    return side


def answers(run, key, label):
    """{pair: (choice, how sure)} for one set of judges, turned back round if they were handed the pairs flipped."""
    work, _ = folders(run)
    flipped = key["dealt"][label].get("flipped")
    out = {}
    for path in sorted((work / "answers").glob(label + "-[0-9]*.md")):
        for m in re.finditer(r"^PAIR (p\d+) (one|two)(?:[ \t]+(sure|fairly|toss))?[ \t]*$",
                             path.read_text(encoding="utf-8"), re.M):
            if m.group(1) in key["pairs"]:
                if m.group(1) in out:
                    sys.exit("Duplicate pair choice for %s in %s" % (m.group(1), label))
                out[m.group(1)] = (original_side(m.group(2), flipped), m.group(3))
    return out


VALUE = {"yes": 1.0, "somewhat": 0.5, "no": 0.0}


def marks(run, key, label):
    """{pair: {"one": {question: 0, 0.5 or 1}, "two": {...}}} from a judge's ANS lines, turned back round if flipped."""
    work, _ = folders(run)
    flipped = key["dealt"][label].get("flipped")
    out = {}
    for path in sorted((work / "answers").glob(label + "-[0-9]*.md")):
        for m in re.finditer(r"^ANS (p\d+) (one|two)[ \t]+(.+?)[ \t]*$", path.read_text(encoding="utf-8"), re.M):
            side = original_side(m.group(2), flipped)
            got = {}
            for k, v in re.findall(r"([a-z]+)=(yes|somewhat|no)\b", m.group(3)):
                got[k] = VALUE[v]
            out.setdefault(m.group(1), {})[side] = got
    return {p: v for p, v in out.items() if len(v) == 2}


def report(label, note, key, picks, sure):
    void = [p for p, d in key["pairs"].items() if d.get("void")]
    picks = {p: v for p, v in picks.items() if p not in void}
    rows = [(d, picks[p] == d["readers_chose"]) for p, d in sorted(key["pairs"].items()) if p in picks]
    print("%s (%s): answered %d of %d pairs%s" % (label, note, len(rows), len(key["pairs"]) - len(void),
                                                 "; %d left out (%s)" % (len(void), key["pairs"][void[0]]["void"])
                                                 if void else ""))
    if not rows:
        return
    print(line("all contests", [ok for _, ok in rows]))
    if any(not d["level"] for d, _ in rows):
        print(line("level contests", [ok for d, ok in rows if d["level"]]))
    print(line("won 2 to 4 times over", [ok for d, ok in rows if d["times"] < 4]))
    print(line("won 4 to 10 times over", [ok for d, ok in rows if 4 <= d["times"] < 10]))
    print(line("won 10 times over", [ok for d, ok in rows if d["times"] >= 10]))
    for word in ("sure", "fairly", "toss", "agreed", "split"):
        got = [picks[p] == d["readers_chose"] for p, d in key["pairs"].items() if p in picks and sure.get(p) == word]
        if got:
            print(line("said " + word if word in ("sure", "fairly", "toss") else word, got))


def score(argv):
    run = argv[2]
    key = read_key(run)
    if not key["dealt"]:
        print("No judge has been dealt these pairs yet.")
        return 0
    for label in sorted(key["dealt"]):
        if key["dealt"][label].get("solo"):
            continue
        got = {p: v for p, v in answers(run, key, label).items() if not key["pairs"][p].get("void")}
        picks, sure = {p: v[0] for p, v in got.items()}, {p: v[1] for p, v in got.items() if v[1]}
        report(label, key["dealt"][label]["judge"], key, picks, sure)
        if got:
            flipped = key["dealt"][label].get("flipped")
            shown_first = sum(1 for p, v in got.items() if (v[0] == "one") != bool(flipped))
            wrong = [p for p, v in got.items() if v[0] != key["pairs"][p]["readers_chose"]]
            wrong_first = sum(1 for p in wrong if (got[p][0] == "one") != bool(flipped))
            print("  chose the story it read first %d times of %d; of its %d misses, %d were for the story it read first"
                  % (shown_first, len(got), len(wrong), wrong_first))
    return 0


WEIGHT = {"sure": 3, "fairly": 2, "toss": 1, None: 2}


def panel(argv):
    run, labels = argv[2], [a for a in argv[3:] if not a.startswith("--")]
    key = read_key(run)
    for l in labels:
        if l not in key["dealt"]:
            sys.exit("No judges called %s on this run: %s" % (l, ", ".join(sorted(key["dealt"]))))
    sets = [answers(run, key, l) for l in labels]
    picks, how = {}, {}
    for p in key["pairs"]:
        votes = [s[p] for s in sets if p in s]
        if len(votes) < len(labels):
            continue
        tally = sum(WEIGHT[v[1]] * (1 if v[0] == "one" else -1) for v in votes)
        if tally == 0:                       # level: go with whoever was surest, then with the first set
            tally = max(votes, key=lambda v: WEIGHT[v[1]])[0] == "one" and 1 or -1
        picks[p] = "one" if tally > 0 else "two"
        how[p] = "agreed" if len({v[0] for v in votes}) == 1 else "split"
    report("panel of " + " + ".join(labels), "weighted by how sure each was", key, picks, how)
    return 0


def differences(run, label):
    """For each pair with answers: (pair, {question: winner's mark less loser's}, the judge's own pick as +1/-1 scaled by how sure)."""
    key = read_key(run)
    if label not in key["dealt"]:
        sys.exit("No judges called %s on %s: %s" % (label, run, ", ".join(sorted(key["dealt"]))))
    got, picks = marks(run, key, label), answers(run, key, label)
    out = []
    for p, d in sorted(key["pairs"].items()):
        if d.get("void") or p not in got:
            continue
        win = d["readers_chose"]
        lose = "two" if win == "one" else "one"
        diff = {k: got[p][win].get(k, 0.5) - got[p][lose].get(k, 0.5) for k in got[p][win]}
        own = 0.0
        if p in picks:
            own = (1 if picks[p][0] == win else -1) * WEIGHT[picks[p][1]] / 3.0
        out.append((p, diff, own))
    return out


def fit(rows, keys, l2):
    """Weights that make the weighted answers favour the readers' choice: logistic, no constant, a pull toward nought."""
    w = {k: 0.0 for k in keys}
    for _ in range(600):
        grad = {k: l2 * w[k] for k in keys}
        for d in rows:
            z = sum(w[k] * d.get(k, 0.0) for k in keys)
            g = -1.0 / (1.0 + math.exp(z))            # each pair counts once as winner-less-loser; the mirror adds nothing new
            for k in keys:
                grad[k] += g * d.get(k, 0.0)
        for k in keys:
            w[k] -= 0.05 * grad[k]
    return w


def right(w, d):
    z = sum(w[k] * d.get(k, 0.0) for k in w)
    return 1.0 if z > 1e-9 else (0.5 if abs(z) <= 1e-9 else 0.0)


def weigh(argv):
    run, label, l2 = argv[2], argv[3], float(arg(argv, "--l2", 1))
    data = differences(run, label)
    if not data:
        sys.exit("No ANS lines found for %s on %s." % (label, run))
    keys = sorted({k for _, d, _ in data for k in d})
    print("%s on %s: %d pairs with answers" % (label, run, len(data)))
    print("  %-10s %28s" % ("question", "readers' choice had more / less / same"))
    for k in keys:
        more = sum(d.get(k, 0) > 0 for _, d, _ in data)
        less = sum(d.get(k, 0) < 0 for _, d, _ in data)
        print("  %-10s %8d %6d %6d" % (k, more, less, len(data) - more - less))

    def tried(name, rows_of):
        rows = [rows_of(d, own) for _, d, own in data]
        ks = sorted({k for r in rows for k in r})
        left_out = 0.0
        for i in range(len(rows)):                 # each pair judged by weights fitted without it
            left_out += right(fit(rows[:i] + rows[i + 1:], ks, l2), rows[i])
        w = fit(rows, ks, l2)
        print("  %-34s %5.1f of %d right when left out of the fitting (%d%%)"
              % (name, left_out, len(rows), round(100 * left_out / len(rows))))
        return w

    w_q = tried("the questions alone", lambda d, own: dict(d))
    w_p = tried("the judge's own choice alone", lambda d, own: {"choice": own})
    w_b = tried("the questions and its own choice", lambda d, own: dict(d, choice=own))
    print("  weights, questions alone:  " + "  ".join("%s %+.2f" % (k, w_q[k]) for k in sorted(w_q, key=lambda k: -w_q[k])))
    print("  weights, with own choice:  " + "  ".join("%s %+.2f" % (k, w_b[k]) for k in sorted(w_b, key=lambda k: -w_b[k])))
    if arg(argv, "--save"):
        (ROOT / arg(argv, "--save")).write_text(json.dumps(
            {"fitted on": "%s %s" % (run, label), "pairs": len(data), "l2": l2, "questions alone": w_q,
             "questions and own choice": w_b}, indent=1) + "\n", encoding="utf-8", newline="\n")
        print("  SAVED %s" % arg(argv, "--save"))
    i = 0
    while "--to" in argv[i:]:
        i = argv.index("--to", i) + 1
        other, olabel = argv[i], argv[i + 1]
        od = differences(other, olabel)
        if not od:
            print("%s on %s: no ANS lines" % (olabel, other))
            continue
        print("%s on %s: %d pairs, weights from %s" % (olabel, other, len(od), run))
        for name, w, rows in (("the questions alone", w_q, [d for _, d, _ in od]),
                              ("the judge's own choice alone", w_p, [{"choice": own} for _, _, own in od]),
                              ("the questions and its own choice", w_b, [dict(d, choice=own) for _, d, own in od])):
            got = sum(right(w, r) for r in rows)
            lo, hi = wilson(got, len(rows))
            print("  %-34s %5.1f of %d  %d%%  (true rate between %d%% and %d%%)"
                  % (name, got, len(rows), round(100 * got / len(rows)), round(100 * lo), round(100 * hi)))
    return 0


def misses(argv):
    run, labels = argv[2], [a for a in argv[3:] if not a.startswith("--")]
    key = read_key(run)
    sets = [answers(run, key, l) for l in labels]
    for p, d in sorted(key["pairs"].items()):
        if d.get("void") or not all(p in s for s in sets):
            continue
        if all(s[p][0] != d["readers_chose"] for s in sets):
            print("%s\t%s\treaders %s (%d to %d)\t%s" % (p, d["prompt id"], d["readers_chose"], d["votes"][0], d["votes"][1],
                                                       " ".join("%s:%s" % (s[p][0], s[p][1] or "-") for s in sets)))
    return 0


QUESTIONS = (("follow", "easier to follow"), ("heart", "more heart"), ("laugh", "more laughs"),
             ("talk", "talk that makes sense"), ("size", "the bigger story"), ("payoff", "the bigger payoff"),
             ("prompt", "more of the prompt"))


def three(argv):
    """How a judge that names which story was easier to follow, had more heart and more laughs (judge-7.md) did."""
    run, label = argv[2], arg(argv, "--name", "judge-7")
    work, _ = folders(run)
    key = read_key(run)
    choice, said = answers(run, key, label), {}
    flipped = key["dealt"][label].get("flipped", False)
    for path in sorted((work / "answers").glob(label + "-[0-9]*.md")):
        text = path.read_text(encoding="utf-8")
        for m in re.finditer(r"^CMP (p\d+)[ \t]+(.+?)[ \t]*$", text, re.M):
            if m.group(1) in said:
                sys.exit("Duplicate comparison for %s in %s" % (m.group(1), label))
            said[m.group(1)] = {q: original_side(side, flipped)
                                for q, side in re.findall(r"([a-z]+)=(one|two|same)\b", m.group(2))}
    pairs = [p for p in choice if not key["pairs"][p].get("void")]
    if not pairs:
        sys.exit("%s has no choices from %s." % (run, label))
    reported = sum(p in said for p in pairs)
    said = {p: said.get(p, {}) for p in pairs}
    readers = lambda p: key["pairs"][p]["readers_chose"]
    show = lambda rows: "%3d of %3d (%.0f%%)" % (sum(choice[p][0] == readers(p) for p in rows), len(rows),
                                                 100.0 * sum(choice[p][0] == readers(p) for p in rows) / max(1, len(rows)))
    print("%s, %s: %d contests, its choice right %s" % (run, label, len(pairs), show(pairs)))
    print("  comparative answers supplied for %d of %d choices" % (reported, len(pairs)))
    for q, words in QUESTIONS:
        named = [p for p in pairs if said[p].get(q) in ("one", "two")]
        if not any(q in said[p] for p in pairs):
            continue
        print("  %-22s names a story in %3d; it is the readers' story in %3d (%.0f%%); it is the story the judge chose in %3d; %d same, %d missing"
              % (words, len(named), sum(said[p][q] == readers(p) for p in named),
                 100.0 * sum(said[p][q] == readers(p) for p in named) / max(1, len(named)),
                 sum(said[p][q] == choice[p][0] for p in named), sum(said[p].get(q) == "same" for p in pairs),
                 sum(q not in said[p] for p in pairs)))
    easier = [p for p in pairs if said[p].get("follow") == choice[p][0]]
    harder = [p for p in pairs if said[p].get("follow") in ("one", "two") and said[p]["follow"] != choice[p][0]]
    print("  it chose the story it found easier to follow: right %s" % show(easier))
    print("  it chose the story it found harder to follow: right %s" % show(harder))
    for word in ("sure", "fairly", "toss"):
        for name, rows in (("easier", easier), ("harder", harder)):
            sub = [p for p in rows if choice[p][1] == word]
            if sub:
                print("    said %-6s and chose the %s one: right %s" % (word, name, show(sub)))
    for n in (3, 2, 1, 0):
        sub = [p for p in pairs if sum(said[p].get(q) == choice[p][0] for q in ("follow", "heart", "laugh")) == n]
        if sub:
            print("  %d of the three answers name the story it chose: right %s" % (n, show(sub)))
    return 0


def main(argv):
    commands = {"split": split, "count": count, "draw": draw, "batch": batch, "score": score, "panel": panel,
                "weigh": weigh, "misses": misses, "subset": subset, "three": three,
                "treat": treat, "variant": variant, "solo": solo, "solo-score": solo_score}
    if len(argv) > 1 and argv[1] in ("subset", "variant") and len(argv) < 4:
        print(__doc__)
        return 2
    if len(argv) < 2 or argv[1] not in commands or (argv[1] not in ("count", "split") and len(argv) < 3):
        print(__doc__)
        return 2
    return commands[argv[1]](argv)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
