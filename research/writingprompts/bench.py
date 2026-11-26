#!/usr/bin/env python3
"""Judge the pipeline against the stories readers of r/WritingPrompts voted up.

    python3 research/writingprompts/bench.py draw  <set> [--pairs 30] [--prompts 6] [--seed 1]
    python3 research/writingprompts/bench.py pair  <set> <prompt id> <story file> --as <name>
                                                   [--against top|<another story file>] [--against-as <name>]
    python3 research/writingprompts/bench.py batch <set> [--per 6] [--judges 1] [--only p37,p38]
    python3 research/writingprompts/bench.py parts <set> <prompt id> [<story file> --as <name>]
    python3 research/writingprompts/bench.py writer <set> <prompt id>
    python3 research/writingprompts/bench.py score <set>

The collection (research/writingprompts/build.py) holds prompts, every
story written to each, its votes and when it was posted. That makes two
tests possible that need no one to read a story the machine has made.

1. ARE THE JUDGES ANY GOOD?  `draw` picks prompts at random and, for each,
   sets the top-voted story against a story of about the same length that
   was posted BEFORE it and got a quarter of its votes or fewer. The top
   story won that contest from behind, so the votes are not just a head
   start. The pair is written out unlabelled, in an order chosen by dice.
   The pipeline's own chooser reads each pair and says which story it
   would rather have read. `score` counts how often it chose the one the
   readers chose. A judge that cannot do this cannot be trusted to say
   whether one of the machine's stories is good.

2. ARE THE STORIES ANY GOOD?  `draw` also picks prompts to write to. A
   story made from one of them (by the pipeline, or by one writer in one
   pass, which is the floor the pipeline has to beat) is set with `pair`
   against the top-voted story for the same prompt, or against another of
   ours. The pairs go into the same pile under the same kind of number, so
   a judge cannot tell a test of the judges from a test of a story.

`batch` deals the pairs nobody has judged yet into hand-offs, a few pairs
to a judge; --judges 5 --only <pairs> puts five judges on the pairs that
matter, one pair to a judge when they share a prompt. `parts` cuts a story into the parts the stopping reader is
handed (pipeline/5-read-stops.md), so that reader can be tried on stories
that hundreds of people followed and voted for. `writer` prints the
hand-off for the floor: one writer, one pass, the prompt and taste.md.

Everything is written under tmp/, which Git ignores. tmp/bench/<set>/ is
what judges and writers are pointed into: the pairs, the prompts, the
hand-offs and the answers. tmp/bench-held/<set>/ is what they are not:
key.json, which says which story is which, and the top-voted story for
each prompt we write to. The stories in the collection are other people's
writing: they are read by judges and by nobody else. Never copy one into
stories/ and never hand one to a writer.

Needs the table and the collection part it was built from:
shelf/writingprompts/table.jsonl.gz and shelf/writingprompts/raw/. Pass
--data <folder> if they are somewhere else.
"""
import gzip
import json
import math
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "tools"))

# A prompt the pipeline should not be handed in a test: other people's
# characters and worlds, real people, and what a test should not be about.
SKIP_PROMPT = re.compile(
    r"\b(?:sex|sexual|porn|rape|nsfw|naked|orgasm|suicid|hitler|trump|obama|biden|clinton|putin|elon|"
    r"batman|superman|joker|marvel|avengers|spider-?man|star wars|jedi|sith|harry potter|hogwarts|voldemort|"
    r"pok[eé]mon|pikachu|mario|zelda|skyrim|minecraft|doctor who|tardis|lord of the rings|gandalf|frodo|"
    r"game of thrones|westeros|star trek|disney|shrek|simpsons|rick and morty|dragon ?ball|naruto|"
    r"god of war|halo|warhammer|scp|reddit|subreddit|upvote|karma)\b", re.I)
TOP_WORDS = (400, 1500)       # the top story's length, for a pair that tests the judges
WRITE_WORDS = (500, 1200)     # and for a prompt the machine writes to: near the length it aims for
MARGIN = 4                    # the top story got at least this many times the other's votes
NEAR = 0.25                   # and the other is within this share of its length


def arg(argv, name, default=None):
    if name in argv and argv.index(name) + 1 < len(argv):
        return argv[argv.index(name) + 1]
    return default


def data_folder(argv):
    return Path(arg(argv, "--data", str(ROOT / "shelf" / "writingprompts")))


def load_table(folder):
    path = folder / "table.jsonl.gz"
    if not path.is_file():
        sys.exit("No table at %s. Run research/writingprompts/build.py first, or pass --data." % path)
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        return [json.loads(l) for l in fh if l.strip()]


def clean_enough(story):
    return not (story["plug"] or story["edit"] or story["stops by talking to the room"])


def rivals(entry):
    """Stories posted before the top one, about its length, that got a quarter of its votes or fewer."""
    top = entry["stories"][0]
    return [s for s in entry["stories"][1:]
            if s["minutes after first"] < top["minutes after first"] and s["score"] * MARGIN <= top["score"]
            and (1 - NEAR) * top["words"] <= s["words"] <= (1 + NEAR) * top["words"] and clean_enough(s)]


def texts_for(folder, wanted):
    """{(prompt id, rank): paragraphs} read back out of the collection, chosen exactly as build.py chose them."""
    import pyarrow.parquet as pq
    import build
    by_shard = {}
    for pid, rank in wanted:
        shard, row = re.match(r"s(\d+)-(\d+)$", pid).groups()
        by_shard.setdefault(int(shard), {}).setdefault(int(row), []).append(rank)
    out = {}
    for shard, rows in by_shard.items():
        path = folder / "raw" / ("prefs-%d.parquet" % shard)
        if not path.is_file():
            sys.exit("The collection part %s is not there. build.py fetches it." % path)
        row = -1
        for batch in pq.ParquetFile(path).iter_batches(batch_size=500, columns=["comment_texts", "comment_scores"]):
            n = batch.num_rows
            if not any(row < r <= row + n for r in rows):
                row += n
                continue
            d = batch.to_pydict()
            for texts, scores in zip(d["comment_texts"], d["comment_scores"]):
                row += 1
                if row not in rows:
                    continue
                found = []
                for text, score in zip(texts, scores):
                    pars = build.clean(text)[0]
                    if pars and build.is_story(text, pars):
                        found.append((score, pars))
                found.sort(key=lambda x: -x[0])
                for rank in rows[row]:
                    out[("s%d-%06d" % (shard, row), rank)] = found[rank - 1][1]
    return out


def bench_folder(name):
    return ROOT / "tmp" / "bench" / name


def held_folder(folder):
    """Where the key and the readers' stories are kept: outside the folder any judge or writer is pointed into."""
    return folder.parent.parent / "bench-held" / folder.name


def read_key(folder):
    path = held_folder(folder) / "key.json"
    if not path.is_file():
        sys.exit("No %s. Run `draw` first." % path)
    return json.loads(path.read_text(encoding="utf-8"))


def write_key(folder, key):
    held_folder(folder).mkdir(parents=True, exist_ok=True)
    (held_folder(folder) / "key.json").write_text(json.dumps(key, indent=1, ensure_ascii=False) + "\n",
                                                  encoding="utf-8", newline="\n")


def write_pair(folder, number, prompt, first, second):
    body = ["# Pair p%02d" % number, "",
            "Two stories written to the same prompt, by different people. You are not told who, or how.", "",
            "## The prompt", "", "> [WP] " + prompt, "", "## Story one", "", first.strip(), "",
            "## Story two", "", second.strip(), ""]
    (folder / "pairs").mkdir(parents=True, exist_ok=True)
    (folder / "pairs" / ("p%02d.md" % number)).write_text("\n".join(body), encoding="utf-8", newline="\n")


def story_text(path):
    """A story file's prose, without its title line."""
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    while lines and (not lines[0].strip() or lines[0].startswith("#")):
        lines.pop(0)
    return "\n".join(lines).strip()


def words(text):
    return len(re.findall(r"[A-Za-z][A-Za-z'’]*", text))


def draw(argv):
    name = argv[2]
    n_pairs, n_prompts, seed = int(arg(argv, "--pairs", 30)), int(arg(argv, "--prompts", 6)), int(arg(argv, "--seed", 1))
    data, folder = data_folder(argv), bench_folder(name)
    if (held_folder(folder) / "key.json").is_file():
        sys.exit("%s is already drawn. Use another name: a set that is drawn twice is no longer blind." % folder)
    rng = random.Random(seed)
    table = load_table(data)
    usable = [e for e in table if not SKIP_PROMPT.search(e["prompt"]) and clean_enough(e["stories"][0])
              and e["stories"][0]["score"] >= 100]
    contests = [e for e in usable if TOP_WORDS[0] <= e["stories"][0]["words"] <= TOP_WORDS[1] and rivals(e)]
    rng.shuffle(contests)
    picked = contests[:n_pairs]
    taken = {e["id"] for e in picked}
    to_write = [e for e in usable if e["id"] not in taken
                and WRITE_WORDS[0] <= e["stories"][0]["words"] <= WRITE_WORDS[1]]
    rng.shuffle(to_write)
    to_write = to_write[:n_prompts]
    chosen = {e["id"]: rng.choice(rivals(e)) for e in picked}
    wanted = [(e["id"], 1) for e in picked + to_write] + [(pid, s["rank"]) for pid, s in chosen.items()]
    text = texts_for(data, wanted)
    key = {"set": name, "seed": seed, "drawn from": len(contests), "pairs": {}, "prompts": {}, "judged": {}}
    for number, e in enumerate(picked, 1):
        top, other = e["stories"][0], chosen[e["id"]]
        a, b = "\n\n".join(text[(e["id"], 1)]), "\n\n".join(text[(e["id"], other["rank"])])
        if words(a) != top["words"] or words(b) != other["words"]:
            sys.exit("%s: the text read back does not match the table. Was the table built from this part?" % e["id"])
        top_first = rng.random() < 0.5
        write_pair(folder, number, e["prompt"], a if top_first else b, b if top_first else a)
        key["pairs"]["p%02d" % number] = {
            "kind": "votes", "prompt id": e["id"], "one": "top" if top_first else "beaten",
            "two": "beaten" if top_first else "top", "votes": [top["score"], other["score"]],
            "minutes in": [top["minutes after first"], other["minutes after first"]],
            "words": [top["words"], other["words"]]}
    for e in to_write:
        top = e["stories"][0]
        d = folder / "prompts" / e["id"]
        d.mkdir(parents=True, exist_ok=True)
        (d / "prompt.md").write_text("# Prompt\n\n[WP] %s\n" % e["prompt"], encoding="utf-8", newline="\n")
        held = held_folder(folder) / e["id"]  # the readers' story is kept apart from anything a writer is handed
        held.mkdir(parents=True, exist_ok=True)
        (held / "top.md").write_text("\n\n".join(text[(e["id"], 1)]) + "\n", encoding="utf-8", newline="\n")
        key["prompts"][e["id"]] = {"prompt": e["prompt"], "top votes": top["score"], "top words": top["words"],
                                   "stories": len(e["stories"]), "post score": e["post score"]}
    write_key(folder, key)
    print("WROTE %s: %d pairs to test the judges (from %d contests that qualify), %d prompts to write to"
          % (folder, len(picked), len(contests), len(to_write)))
    for pid, p in key["prompts"].items():
        print("  %s  top story %d words, %d votes  [WP] %s" % (pid, p["top words"], p["top votes"], p["prompt"][:110]))
    return 0


def pair(argv):
    name, pid, ours = argv[2], argv[3], Path(argv[4])
    label, against = arg(argv, "--as"), arg(argv, "--against", "top")
    if not label:
        sys.exit("Say what this story is with --as <name>, for example --as pipeline or --as one-writer.")
    folder = bench_folder(name)
    key = read_key(folder)
    if pid not in key["prompts"]:
        sys.exit("%s is not one of this set's prompts: %s" % (pid, ", ".join(key["prompts"])))
    if against == "top":
        other_label, other = "top", story_text(held_folder(folder) / pid / "top.md")
    else:
        other_label, other = arg(argv, "--against-as"), story_text(against)
        if not other_label:
            sys.exit("Say what the other story is with --against-as <name>.")
    mine = story_text(ours)
    number = len(key["pairs"]) + 1
    rng = random.Random("%s %s %s %s %d" % (key["seed"], pid, label, other_label, number))
    mine_first = rng.random() < 0.5
    write_pair(folder, number, key["prompts"][pid]["prompt"], mine if mine_first else other,
               other if mine_first else mine)
    key["pairs"]["p%02d" % number] = {
        "kind": "ours", "prompt id": pid, "one": label if mine_first else other_label,
        "two": other_label if mine_first else label, "words": [words(mine), words(other)],
        "files": [str(ours), against]}
    write_key(folder, key)
    print("WROTE %s/pairs/p%02d.md: %s (%d words) against %s (%d words)"
          % (folder, number, label, words(mine), other_label, words(other)))
    return 0


def batch(argv):
    name, per, judges = argv[2], int(arg(argv, "--per", 6)), int(arg(argv, "--judges", 1))
    folder = bench_folder(name)
    key = read_key(folder)
    only = set((arg(argv, "--only") or "").replace(",", " ").split())
    unknown = only - set(key["pairs"])
    if unknown:
        sys.exit("No such pair: %s" % ", ".join(sorted(unknown)))
    todo = []
    for p in sorted(key["pairs"]):
        if only and p not in only:
            continue
        todo += [p] * max(0, judges - len(key["judged"].get(p, [])))
    if not todo:
        print("Every pair has been dealt to %d judge(s)." % judges)
        return 0
    rng = random.Random("%s batch %d" % (key["seed"], sum(len(v) for v in key["judged"].values())))
    rng.shuffle(todo)
    (folder / "handoffs").mkdir(exist_ok=True)
    (folder / "answers").mkdir(exist_ok=True)
    start = len(list((folder / "handoffs").glob("judge-*.txt")))
    hands, left = [], list(todo)
    while left:
        hand = []
        for p in list(left):                     # no judge is dealt the same pair, or the same prompt, twice
            if len(hand) < per and all(key["pairs"][p]["prompt id"] != key["pairs"][q]["prompt id"] for q in hand):
                hand.append(p)
                left.remove(p)
        hands.append(hand)
    for i, hand in enumerate(hands, start + 1):
        who = "judge-%02d" % i
        lines = ["RUN ON: the next most capable model (never the one that wrote)",
                 "AGENT TYPE: scm-judge (defined in agents/; if this session does not list it, use a "
                 "general-purpose agent)",
                 "",
                 "You have been started by the Agent of the story-computing-machine repository at %s." % ROOT,
                 "",
                 "Read %s/pipeline/choose.md first and follow it exactly. It is your whole job. The kind of "
                 "option you are given is **Two stories written to the same prompt**, and you are given %d such "
                 "pairs. Each pair is a separate choice with its own prompt: finish one before you open the "
                 "next, and do not compare stories across pairs." % (ROOT, len(hand)),
                 "",
                 "Your files, to be read in this order:",
                 "- the role file above",
                 "- %s/taste.md" % ROOT]
        lines += ["- %s/pairs/%s.md" % (folder, p) for p in hand]
        lines += ["",
                  "Write your report to %s/answers/%s.md, with a section for each pair. End the report, and "
                  "your reply to me, with one line for each pair and nothing after them, in this form "
                  "(this replaces the ORDER line in your role file):" % (folder, who),
                  ""]
        lines += ["PAIR %s <one or two>" % p for p in hand]
        lines += ["", "Open nothing else. Use no skills and start no agents."]
        (folder / "handoffs" / (who + ".txt")).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
        for p in hand:
            key["judged"].setdefault(p, []).append(who)
        print("WROTE %s/handoffs/%s.txt (%s)" % (folder.relative_to(ROOT), who, " ".join(hand)))
    write_key(folder, key)
    return 0


def parts(argv):
    name, pid = argv[2], argv[3]
    folder = bench_folder(name)
    key = read_key(folder)
    source = Path(argv[4]) if len(argv) > 4 and not argv[4].startswith("--") else held_folder(folder) / pid / "top.md"
    label = arg(argv, "--as", "top" if source.name == "top.md" else source.stem)
    pars = [p for p in story_text(source).split("\n\n") if p.strip()]
    cut, cur, count, target = [], [], 0, 250
    for p in pars:
        cur.append(p)
        count += words(p)
        if count >= target:
            cut.append(cur)
            cur, count, target = [], 0, 400
    if cur:
        if cut and count < 150:
            cut[-1] += cur
        else:
            cut.append(cur)
    out = held_folder(folder) / pid / ("parts-" + label)
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("part-*.md"):
        old.unlink()
    k = 0
    for i, chunk in enumerate(cut):              # numbered as tools/assemble.py numbers the pipeline's own parts
        numbered = []
        for par in chunk:
            k += 1
            numbered.append("[%d] %s" % (k, par))
        (out / ("part-%02d.md" % i)).write_text("\n\n".join(numbered) + "\n", encoding="utf-8", newline="\n")
    (folder / "handoffs").mkdir(exist_ok=True)
    (folder / "answers").mkdir(exist_ok=True)
    report = folder / "answers" / ("stops-%s-%s.md" % (pid, label))
    lines = ["RUN ON: the next most capable model (never the one that wrote)",
             "AGENT TYPE: scm-judge (defined in agents/; if this session does not list it, use a general-purpose "
             "agent)",
             "",
             "You have been started by the Agent of the story-computing-machine repository at %s." % ROOT,
             "",
             "Read %s/pipeline/5-read-stops.md first and follow it exactly. It is your whole job." % ROOT,
             "",
             "Your files, to be read in this order:",
             "- the role file above"]
    lines += ["- %s" % f for f in sorted(out.glob("part-*.md"))]
    lines += ["",
              "Read the parts one at a time, in order. Write your report to %s, adding to it after each part "
              "and before you open the next, and reply to me with only its last line." % report,
              "",
              "Open nothing else. Use no skills and start no agents."]
    hand = folder / "handoffs" / ("stops-%s-%s.txt" % (pid, label))
    hand.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("WROTE %s: %d parts, %d words; hand-off %s" % (out.relative_to(ROOT), len(cut),
                                                        sum(words(p) for p in pars), hand.relative_to(ROOT)))
    return 0


def writer(argv):
    """The hand-off for the floor: one writer, one pass, the prompt and taste.md and nothing else."""
    import draw as draw_tool
    name, pid = argv[2], argv[3]
    folder = bench_folder(name)
    key = read_key(folder)
    if pid not in key["prompts"]:
        sys.exit("%s is not one of this set's prompts: %s" % (pid, ", ".join(key["prompts"])))
    d = folder / "prompts" / pid
    aim = draw_tool.length_aim().split(" What a step costs")[0]
    lines = ["RUN ON: the most capable model, at high reasoning effort",
             "AGENT TYPE: scm-writer (defined in agents/; if this session does not list it, use a general-purpose "
             "agent)",
             "",
             "You have been started by the Agent of the story-computing-machine repository at %s." % ROOT,
             "",
             "You are writing one short story, in one pass, from one prompt, for one reader. `prompt.md` is the "
             "prompt. `taste.md` is the record of what that reader likes. Nobody will plan it for you, check it "
             "or revise it: what you write is what is read.",
             "",
             "Your files, to be read in this order:",
             "- %s" % (d / "prompt.md"),
             "- %s/taste.md" % ROOT,
             "",
             "On length: " + aim.replace("If the user gave a length, use theirs. If not, aim", "Aim").replace(
                 "nothing fails a plan or a scene for being long", "nobody will count against it for being long"),
             "",
             "Write the story to %s: a `# Title` line, then the prose. Reply to me with its title and its "
             "length in words, and nothing else." % (d / "one-writer.md"),
             "",
             "Open nothing else. Use no skills and start no agents."]
    (folder / "handoffs").mkdir(exist_ok=True)
    hand = folder / "handoffs" / ("writer-%s.txt" % pid)
    hand.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("WROTE %s" % hand.relative_to(ROOT))
    return 0


def wilson(k, n, z=1.96):
    if not n:
        return 0.0, 0.0
    p = k / n
    centre, spread = p + z * z / (2 * n), z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (centre - spread) / (1 + z * z / n), (centre + spread) / (1 + z * z / n)


def by_chance(k, n):
    """How often a coin would do at least this well."""
    return sum(math.comb(n, i) for i in range(k, n + 1)) / 2 ** n


def score(argv):
    folder = bench_folder(argv[2])
    key = read_key(folder)
    picks = {}
    for path in sorted((folder / "answers").glob("judge-*.md")):
        for m in re.finditer(r"^PAIR (p\d+) (one|two)\s*$", path.read_text(encoding="utf-8"), re.M):
            picks.setdefault(m.group(1), {})[path.stem] = m.group(2)
    missing = [(p, who) for p, judges in key["judged"].items() for who in judges if who not in picks.get(p, {})]
    for p, who in missing:
        print("NOT ANSWERED  %s by %s" % (p, who))
    votes = [(p, pick) for p, d in sorted(key["pairs"].items()) if d["kind"] == "votes"
             for pick in picks.get(p, {}).values()]
    if votes:
        right = sum(1 for p, pick in votes if key["pairs"][p][pick] == "top")
        n = len(votes)
        lo, hi = wilson(right, n)
        first = sum(1 for _, pick in votes if pick == "one")
        chance = by_chance(right, n)
        coin = "about one time in %s" % format(round(1 / chance), ",") if chance < 0.5 else "more often than not"
        print("JUDGES AGAINST THE VOTES  chose the story readers voted up in %d of %d pairs (%d%%; with this "
              "many pairs the true rate is between %d%% and %d%%; a coin does this well %s). "
              "Chose story one %d times of %d." % (right, n, round(100 * right / n), round(100 * lo),
                                                  round(100 * hi), coin, first, n))
        wrong = ["%s (%d votes against %d)" % (p, *key["pairs"][p]["votes"]) for p, pick in votes
                 if key["pairs"][p][pick] != "top"]
        if wrong:
            print("  chose the beaten story in: " + ", ".join(wrong))
    tallies = {}
    for p, d in sorted(key["pairs"].items()):
        if d["kind"] != "ours":
            continue
        sides = tuple(sorted([d["one"], d["two"]]))
        for who, pick in sorted(picks.get(p, {}).items()):
            tallies.setdefault(sides, []).append((d["prompt id"], p, who, d[pick]))
    for sides, rows in sorted(tallies.items()):
        counts = {s: sum(1 for r in rows if r[3] == s) for s in sides}
        print("%s AGAINST %s  %s" % (sides[0].upper(), sides[1].upper(),
                                     ", ".join("%s chosen %d" % (s, c) for s, c in counts.items())))
        for pid, p, who, got in rows:
            print("  %s %s %s: %s" % (pid, p, who, got))
    if not votes and not tallies:
        print("No answers yet in %s/answers/." % folder.relative_to(ROOT))
    print("SCORE pairs=%d answered=%d unanswered=%d" % (len(key["pairs"]), sum(len(v) for v in picks.values()),
                                                         len(missing)))
    return 0


def main(argv):
    commands = {"draw": draw, "pair": pair, "batch": batch, "parts": parts, "writer": writer, "score": score}
    if len(argv) < 3 or argv[1] not in commands:
        print(__doc__)
        return 2
    return commands[argv[1]](argv)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
