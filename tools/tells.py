#!/usr/bin/env python3
"""Count the habits that make prose read as machine-written or unedited.

    python3 tools/tells.py <file.md> [<file.md> ...]
    python3 tools/tells.py <file.md> --lines      also print the sentences found

Works on a scene or a whole story. It runs the kinds of report that
manuscript analysers sell (AutoCrit, ProWritingAid, Marlowe) together with
counts of the habits particular to prose written by a model:

  stock phrases (from tools/tells.txt), dashes, "not this but that", lists
  of three, comparisons, filtered perception, adverb speech tags, negative
  and time-clause openers, narrated thought, short closing lines,
  paragraphs of one size, sentences of one length, repeated openers,
  repeated phrases, an ending that sums up;

  how much is spoken aloud, the longest stretch with no speech, words
  repeated close together, sentences starting with a pronoun, speech tags
  other than "said", -ly adverbs, passive constructions, vague words, glue
  words, and which of the five senses the prose uses.

A count over its limit is marked LOOK. The limits come from
tools/norms.json when it is there: that file holds what the same counts
come to in published fiction, and tools/calibrate.py rebuilds it from any
books you point it at. A count with no entry there falls back on a rule
of thumb. For scale: a 2,000-word sample of published fiction trips one or
two of these counts on average, and fewer than one sample in fifteen trips
five. So one or two LOOKs mean nothing, and five mean the scene is leaning
on its habits.

One count can also be too low, and is then marked LOW: adverbs ending in
-ly. Published fiction has one about every ninety words, and fewer than one
sample in a hundred has under two per 1,000. Prose with every one filed off
is further from published fiction than prose with too many. The share of words spoken
aloud is printed and never marked: in published adventure and fantasy it
runs from almost none to four-fifths.

This is a way to find the pages to reread. It is not a score, and prose
should not be written to its numbers: a story can pass every count and
be dead, or trip three and be alive.
"""
import json
import re
import statistics
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import storyfiles as sf  # noqa: E402

SENT = re.compile(r"(?<=[.!?])[\"'”’)\]]*\s+")
STOP = set("a an the and or but of to in on at by for with from into over under as is was were be been "
           "it he she they we i you his her their my your its that this had has have not no so then "
           "there what when who him them me us do did said".split())
GLUE = STOP | set("am are being these those having here whom which where why how does done if than too "
                  "very just also only up out off down about after before again any all some such both "
                  "each few more most other own same can will would could should may might must shall "
                  "our one".split())

PATTERNS = [
    ("not this but that", 1.5, [
        r"\bnot (?:just |only |merely |simply |so much )?[^.?!;—]{1,60}?,? but\b",
        r"\b(?:was|were|is|are|did)n[’']t [^.?!]{1,80}[.?!][\"”’']? (?:It|He|She|They|This|That) (?:was|were|is|are)\b",
        r"\b[Ii]t (?:was|is)n[’']t [^.?!;]{1,80}[;,—] it (?:was|is)\b",
    ]),
    ("lists of three", 3.0, [
        r"\b[\w’'-]+, (?!(?:which|who|whom|that|and|but|so|he|she|they|it|i|we|you|when|where|as)\b)"
        r"(?:[\w’'-]+ ){0,2}[\w’'-]+,? and [\w’'-]+"]),
    ("comparisons (like a, as if, the way)", 8.0, [
        r"\blike (?:a|an|the|some)\b", r"\bas (?:if|though)\b", r"\bthe way (?:a|an|the|some)\b"]),
    ("filtered perception (felt, seemed, noticed)", 6.0, [
        r"\b(?:felt|seemed|realized|realised|noticed|watched as|could (?:see|hear|feel|smell))\b"]),
    ("adverb speech tags (said softly)", 1.0, [
        r"\b(?:said|asked|replied|whispered|answered|murmured|added) \w+ly\b"]),
    ("sentences opening on a negative", 2.0, [
        r"(?:^|(?<=[.!?] ))(?:He|She|They|I|It|We) (?:did not|didn[’']t|could not|couldn[’']t|"
        r"was not|wasn[’']t|would not|wouldn[’']t)\b"]),
    ("sentences opening on a time clause (As, When)", 5.0, [
        r"(?:^|(?<=[.!?] ))(?:As|When|While|After|Before|Once|By the time) [^.?!,]{3,70},"]),
    ("narrated thought (thought about, wondered)", 2.0, [
        r"\b(?:thought about|thought of how|wondered (?:if|whether|what|how|why)|"
        r"knew (?:that|then|now)|understood (?:that|then|now)|reali[sz]ed that|told (?:him|her)self)\b"]),
    ("passive constructions (was taken)", 9.0, [
        r"\b(?:was|were|is|are|been|being|be) (?:\w+ly )?(?!(?:tired|pleased|excited|interested|"
        r"surprised|worried|scared|frightened|married|supposed|used|gone|done)\b)\w{3,}(?:ed|en)\b"]),
    ("vague words (something, somehow, very)", 10.0, [
        r"\b(?:something|somehow|somewhat|anything|everything|things?|stuff|very|really|quite|rather|"
        r"a bit|kind of|sort of|almost|nearly|slightly|suddenly|seemed to|began to|started to)\b"]),
]
NOT_ADVERBS = set("only early family belly fly reply ugly holy lily july supply silly lonely likely lovely "
                  "daily jelly bully ally rally italy apply imply rely folly jolly hilly chilly curly oily "
                  "friendly elderly lively homely costly deadly tally sally molly billy emily kelly holly "
                  "dolly polly wally butterfly assembly anomaly monopoly multiply comply ghostly".split())
TAG_VERBS = ("said asked replied answered whispered muttered murmured snapped growled hissed shouted called "
             "cried breathed sighed added continued agreed insisted demanded exclaimed remarked observed "
             "admitted offered suggested stated declared laughed grinned smiled echoed repeated urged "
             "warned promised wondered mused croaked rasped barked drawled purred sneered").split()
TAG = re.compile(r"[”\"]\s*,?\s*(?:(?:he|she|they|i|we|it|the \w+|[A-Z][\w’'-]*)\s+)?(%s)\b"
                 % "|".join(TAG_VERBS))
SENSES = [
    ("sight", r"\b(?:saw|see|seen|look\w*|watch\w*|glanc\w*|gleam\w*|glint\w*|shadow\w*|dark\w*|bright\w*|"
              r"light\w*|shone|glow\w*|flicker\w*|dim\w*|pale|red|blue|green|gr[ae]y|black|white|yellow|"
              r"gold\w*|silver\w*)\b"),
    ("sound", r"\b(?:heard|hear\w*|sound\w*|nois\w*|quiet\w*|silen\w*|loud\w*|whisper\w*|shout\w*|creak\w*|"
              r"hum\w*|rang|ring\w*|echo\w*|thud\w*|crack\w*|hiss\w*|rattl\w*|murmur\w*|roar\w*|click\w*|"
              r"voice\w*)\b"),
    ("touch", r"\b(?:touch\w*|cold|warm\w*|hot|cool|rough|smooth|wet|damp|dry|soft|sharp|sting\w*|stung|"
              r"ach\w+|itch\w*|grip\w*|press\w*|skin|slick|sticky|numb\w*|shiver\w*|burn\w*|sweat\w*|"
              r"blister\w*|callus\w*|bruis\w*)\b"),
    ("smell", r"\b(?:smell\w*|smelt|scent\w*|stink\w*|stank|stunk|reek\w*|odou?rs?|stench|whiff\w*|"
              r"sniff\w*|musty|acrid|perfume\w*)\b"),
    ("taste", r"\b(?:tast\w+|bitter\w*|sweet\w*|sour\w*|salt\w*|tongue\w*|swallow\w*|flavou?r\w*|"
              r"chew\w*|mouthful\w*|sip\w*)\b"),
]
# Words an ending reaches for when it explains itself instead of stopping.
REFLECT = re.compile(
    r"\b(?:understood|reali[sz]ed|knew|for the first time|would never|had changed|"
    r"maybe that was|perhaps that was|was enough|in the end|what mattered|the truth|"
    r"learned|somehow|finally)\b", re.I)

# Rule-of-thumb limits, used when tools/norms.json has no entry for a count.
# ("max", x): LOOK above x.  ("min", x): LOOK below x.  None: no limit unless calibrated.
DEFAULTS = {
    "stock phrases": ("max", 2.0),
    "dashes": ("max", 6.0),
    "paragraphs ending on a short line": ("max", 25.0),
    "longest run of same-sized paragraphs": ("max", 6),
    "sentence length": ("min", 0.5),
    "commonest sentence opener": ("max", 22.0),
    "last hundred words: words of summing-up": ("max", 1),
    "words spoken aloud": None,
    "longest stretch without speech": None,
    "words repeated close together": ("max", 14.0),
    "sentences starting with a pronoun": ("max", 36.0),
    "speech tags other than said and asked": ("max", 40.0),
    "adverbs ending in -ly": ("max", 14.0),
    "glue words (the, of, was)": ("max", 50.0),
    "touch, smell and taste": ("min", 1),
}
for _label, _limit, _p in PATTERNS:
    DEFAULTS[_label] = ("max", _limit)
# Counts that depend on how long the piece is are never taken from norms.json.
FIXED = {"longest run of same-sized paragraphs", "last hundred words: words of summing-up",
         "longest stretch without speech", "touch, smell and taste", "words spoken aloud"}
# A count that can also be too low. Prose with every adverb filed off is
# further from published fiction than prose stuffed with them. The figure is
# the fewest per 1,000 words that 49 in 50 published samples reach, used when
# norms.json does not carry one. Other counts were tried and have no floor:
# published samples with no simile, no passive or no loose word are common.
FLOORS = {"adverbs ending in -ly": 3.4}


def body(path):
    text = Path(path).read_text(encoding="utf-8")
    lines = [re.sub(r"^\[\d+\]\s+", "", l) for l in text.splitlines()
             if not l.startswith("#") and l.strip() != "* * *"]
    return "\n".join(lines)


def paragraphs(text):
    return [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]


def sentences(par):
    return [s.strip() for s in SENT.split(par.replace("\n", " ")) if s.strip()]


def phrases():
    f = Path(__file__).resolve().parent / "tells.txt"
    if not f.is_file():
        return []
    return [l.strip().lower() for l in f.read_text(encoding="utf-8").splitlines()
            if l.strip() and not l.startswith("#")]


def norms():
    f = Path(__file__).resolve().parent / "norms.json"
    if not f.is_file():
        return {}
    try:
        return json.loads(f.read_text(encoding="utf-8"))
    except ValueError:
        return {}


def limit_for(label, table):
    """(direction, limit or (low, high), where it came from)."""
    default = DEFAULTS.get(label)
    entry = (table.get("measures") or {}).get(label) if label not in FIXED else None
    if entry and entry.get("n", 0) >= 3 and entry.get("sd", 0) > 0:
        mean, sd = entry["mean"], entry["sd"]
        if default is None:
            return "range", (mean - 2 * sd, mean + 2 * sd), "norms"
        if default[0] == "max":
            return "max", mean + 1.5 * sd, "norms"
        return "min", mean - 1.5 * sd, "norms"
    if default is None:
        return None, None, None
    return default[0], default[1], "rule of thumb"


def floor_for(label, table):
    """The fewest per 1,000 words that published fiction almost always has, or None."""
    if label not in FLOORS:
        return None
    entry = (table.get("measures") or {}).get(label) or {}
    return entry.get("low") or FLOORS[label]


def scrubbed(row, n, table):
    """True when a piece long enough to judge has fewer than published fiction almost ever does."""
    low = floor_for(row["label"], table)
    return bool(low and row.get("ok", True) and row["value"] < low and n * low / 1000.0 >= 3)


def measure(text):
    """Every count for one piece of prose, as a list of rows.

    A row is a dict: label, value (the number a limit is set against),
    shown (how to print it), hits (sentences found, for --lines), note.
    """
    flat = re.sub(r"\s+", " ", text)
    n = sf.words(text)
    rows = []
    if n == 0:
        return n, rows
    per = lambda c: 1000.0 * c / n          # noqa: E731

    def add(label, value, shown, hits=None, note="", ok=True, few=False):
        rows.append({"label": label, "value": value, "shown": shown, "hits": hits or [],
                     "note": note, "ok": ok, "few": few})

    def rate(label, count, hits=None, note=""):
        # one occurrence in a short scene is a large rate and means nothing
        add(label, per(count), "%3d  (%.1f per 1,000)" % (count, per(count)), hits, note,
            few=count < 2)

    stock = Counter()
    low = flat.lower().replace("’", "'")
    for ph in phrases():
        c = len(re.findall(r"(?<![a-z])" + re.escape(ph) + r"(?![a-z])", low))
        if c:
            stock[ph] = c
    rate("stock phrases", sum(stock.values()),
         note="; ".join("%s x%d" % kv for kv in stock.most_common(8)))
    rate("dashes", flat.count("—") + flat.count(" -- "))
    for label, _limit, pats in PATTERNS:
        hits = []
        for pat in pats:
            flags = re.I if label in ("lists of three", "vague words (something, somehow, very)") else 0
            hits += [m.group(0) for m in re.finditer(pat, flat, flags)]
        rate(label, len(hits), hits)

    pars = paragraphs(text)
    counts = [len(sentences(p)) for p in pars]
    long_pars = [p for p, c in zip(pars, counts) if c >= 3]
    closers = [p for p in long_pars if sf.words(sentences(p)[-1]) <= 6]
    if long_pars:
        share = 100.0 * len(closers) / len(long_pars)
        add("paragraphs ending on a short line", share,
            "%3d  (%.0f%% of %d longer paragraphs)" % (len(closers), share, len(long_pars)),
            [sentences(p)[-1] for p in closers], ok=len(long_pars) >= 6)
    run = best = 0
    prev = None
    for c in counts:
        if c >= 3 and prev is not None and abs(c - prev) <= 1:
            run += 1
        else:
            run = 1 if c >= 3 else 0
        best = max(best, run)
        prev = c if c >= 3 else None
    add("longest run of same-sized paragraphs", best, "%3d" % best)

    sents = [s for p in pars for s in sentences(p)]
    lens = [sf.words(s) for s in sents if sf.words(s)]
    if len(lens) >= 8:
        mean, dev = statistics.mean(lens), statistics.pstdev(lens)
        cv = dev / mean if mean else 0
        add("sentence length", cv, "mean %.0f words, spread %.2f" % (mean, cv))
        first = [re.sub(r"^[\"“'‘]+", "", s).split()[0].strip(",.").lower()
                 for s in sents if re.sub(r"^[\"“'‘]+", "", s).split()]
        word, c = Counter(first).most_common(1)[0]
        share = 100.0 * c / len(first)
        add("commonest sentence opener", share, "'%s' opens %.0f%% of sentences" % (word, share))
        pron = sum(1 for w in first if w in ("he", "she", "they", "i", "it", "we", "you"))
        share = 100.0 * pron / len(first)
        add("sentences starting with a pronoun", share, "%3d  (%.0f%% of sentences)" % (pron, share))

    spoken = sum(sf.words(q) for p in pars for q in sf.speech(p))
    share = 100.0 * spoken / n
    add("words spoken aloud", share, "%3d  (%.0f%% of the words)" % (spoken, share))
    stretch = best = 0
    for p in pars:
        if sf.speech(p):
            stretch = 0
        else:
            stretch += sf.words(p)
            best = max(best, stretch)
    add("longest stretch without speech", best, "%3d words" % best, ok=spoken > 0)
    tags = [m.group(1) for m in TAG.finditer(text)]
    if tags:
        fancy = [t for t in tags if t not in ("said", "asked")]
        share = 100.0 * len(fancy) / len(tags)
        add("speech tags other than said and asked", share,
            "%3d of %d tags  (%.0f%%)" % (len(fancy), len(tags), share), fancy, ok=len(tags) >= 5)

    raw = sf.WORD.findall(flat)
    toks = [w.lower() for w in raw]
    names = {w.lower() for i, w in enumerate(raw) if w[:1].isupper() and i and raw[i - 1][-1:] not in ".!?"}
    echoes, last = [], {}
    for i, w in enumerate(toks):
        if len(w) >= 5 and w not in GLUE and w not in names:
            if w in last and i - last[w] <= 30:
                echoes.append(w)
            last[w] = i
    rate("words repeated close together", len(echoes),
         note=", ".join("%s x%d" % kv for kv in Counter(echoes).most_common(8)))
    adverbs = [w for w in toks if len(w) > 4 and w.endswith("ly") and w not in NOT_ADVERBS]
    rate("adverbs ending in -ly", len(adverbs),
         note=", ".join("%s x%d" % kv for kv in Counter(adverbs).most_common(6) if kv[1] > 1))
    glue = 100.0 * sum(1 for w in toks if w in GLUE) / max(1, len(toks))
    add("glue words (the, of, was)", glue, "%.0f%% of the words" % glue)

    sense = [(name, len(re.findall(pat, low))) for name, pat in SENSES]
    close = sum(c for name, c in sense if name in ("touch", "smell", "taste"))
    add("touch, smell and taste", close,
        "%3d  (%s)" % (close, ", ".join("%s %d" % sc for sc in sense)), ok=n >= 300)

    grams = Counter(" ".join(toks[i:i + 4]) for i in range(len(toks) - 3)
                    if not all(w in STOP for w in toks[i:i + 4]))
    repeats = [(g, c) for g, c in grams.most_common(40) if c >= 3][:8]
    tail = " ".join(flat.split()[-110:])
    musing = sorted(set(m.group(0).lower() for m in REFLECT.finditer(tail)))
    count = len(REFLECT.findall(tail))
    add("last hundred words: words of summing-up", count, "%3d" % count,
        note=", ".join(musing))
    if repeats:
        rows.append({"label": None, "shown": "phrases used three times or more: "
                     + "; ".join("%s x%d" % gc for gc in repeats)})
    return n, rows


def report(path, show):
    n, rows = measure(body(path))
    if n == 0:
        print("%s: no words" % path)
        return 0
    table = norms()
    flagged = 0
    source = ("  limits from norms.json: %s" % table.get("source", "")) if table.get("measures") else ""
    print("%s  (%d words)%s" % (path, n, source))
    for r in rows:
        if r["label"] is None:
            print("  " + r["shown"])
            continue
        direction, limit, _where = limit_for(r["label"], table)
        look = False
        if r.get("ok", True) and not r.get("few") and direction:
            if direction == "max":
                look = r["value"] > limit
            elif direction == "min":
                look = r["value"] < limit
            else:
                look = not (limit[0] <= r["value"] <= limit[1])
        low = not look and scrubbed(r, n, table)
        flagged += look or low
        print("  %-46s %s%s" % (r["label"], r["shown"], "  LOOK" if look else ("  LOW" if low else "")))
        if low:
            print("      49 in 50 published samples have %.1f or more per 1,000 words. Prose scrubbed "
                  "this clean has lost its teller" % floor_for(r["label"], table))
        if r.get("note") and (look or r["label"] == "stock phrases"):
            print("      " + r["note"])
    if show:
        for r in rows:
            for h in (r.get("hits") or [])[:12]:
                print("    [%s] %s" % (r["label"], h.strip()[:110]))
    print("  TELLS flagged=%d" % flagged)
    return flagged


def main(argv):
    files = [a for a in argv[1:] if not a.startswith("--")]
    if not files:
        print(__doc__)
        return 2
    for f in files:
        if not Path(f).is_file():
            print("No such file: %s" % f)
            return 2
        report(f, "--lines" in argv)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
