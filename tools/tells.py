#!/usr/bin/env python3
"""Count the habits that make prose read as machine-written.

    python3 tools/tells.py <file.md> [<file.md> ...]
    python3 tools/tells.py <file.md> --lines      also print the sentences found

Works on a scene or a whole story. It counts stock phrases (from
tools/tells.txt), dashes, "not this but that", lists of three, comparisons,
filtered perception, adverb speech tags, time-clause openers, narrated
thought, short closing lines, paragraphs of one size, sentences of one
length, repeated openers, repeated phrases, and whether the last hundred
words sum the piece up. Anything over its rule-of-thumb limit is marked
LOOK.

This is a way to find the pages to reread. It is not a score, and prose
should not be written to its numbers: a story can pass every count and
be dead, or trip three and be alive.
"""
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
]
# Words an ending reaches for when it explains itself instead of stopping.
REFLECT = re.compile(
    r"\b(?:understood|reali[sz]ed|knew|for the first time|would never|had changed|"
    r"maybe that was|perhaps that was|was enough|in the end|what mattered|the truth|"
    r"learned|somehow|finally)\b", re.I)


def body(path):
    text = Path(path).read_text(encoding="utf-8")
    lines = [l for l in text.splitlines() if not l.startswith("#") and l.strip() != "* * *"]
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


def report(path, show):
    text = body(path)
    flat = re.sub(r"\s+", " ", text)
    n = sf.words(text)
    if n == 0:
        print("%s: no words" % path)
        return 0
    per = lambda c: 1000.0 * c / n          # noqa: E731
    flagged = 0
    print("%s  (%d words)" % (path, n))

    def row(label, count, limit, unit="per 1,000"):
        nonlocal flagged
        rate = per(count)
        look = rate > limit
        flagged += look
        print("  %-46s %3d  (%.1f %s)%s" % (label, count, rate, unit, "  LOOK" if look else ""))

    stock = Counter()
    low = flat.lower().replace("’", "'")
    for ph in phrases():
        c = len(re.findall(r"(?<![a-z])" + re.escape(ph) + r"(?![a-z])", low))
        if c:
            stock[ph] = c
    total = sum(stock.values())
    look = per(total) > 2.0
    flagged += look
    print("  %-46s %3d  (%.1f per 1,000)%s" % ("stock phrases", total, per(total), "  LOOK" if look else ""))
    if stock:
        print("      " + "; ".join("%s x%d" % kv for kv in stock.most_common(8)))

    dashes = flat.count("—") + flat.count(" -- ")
    row("dashes", dashes, 6.0)

    found = {}
    for label, limit, pats in PATTERNS:
        hits = []
        for pat in pats:
            hits += [m.group(0) for m in re.finditer(pat, flat, re.I if label == 'lists of three' else 0)]
        found[label] = hits
        row(label, len(hits), limit)

    pars = paragraphs(text)
    counts = [len(sentences(p)) for p in pars]
    long_pars = [p for p, c in zip(pars, counts) if c >= 3]
    closers = [p for p in long_pars if sf.words(sentences(p)[-1]) <= 6]
    if long_pars:
        share = 100.0 * len(closers) / len(long_pars)
        look = share > 25 and len(long_pars) >= 6
        flagged += look
        print("  %-46s %3d  (%.0f%% of %d longer paragraphs)%s"
              % ("paragraphs ending on a short line", len(closers), share, len(long_pars),
                 "  LOOK" if look else ""))
    run = best = 0
    prev = None
    for c in counts:
        if c >= 3 and prev is not None and abs(c - prev) <= 1:
            run += 1
        else:
            run = 1 if c >= 3 else 0
        best = max(best, run)
        prev = c if c >= 3 else None
    look = best >= 4
    flagged += look
    print("  %-46s %3d%s" % ("longest run of same-sized paragraphs", best, "  LOOK" if look else ""))

    sents = [s for p in pars for s in sentences(p)]
    lens = [sf.words(s) for s in sents if sf.words(s)]
    if len(lens) >= 8:
        mean, dev = statistics.mean(lens), statistics.pstdev(lens)
        cv = dev / mean if mean else 0
        look = cv < 0.5
        flagged += look
        print("  %-46s mean %.0f words, spread %.2f%s"
              % ("sentence length", mean, cv, "  LOOK (all one length)" if look else ""))
        firsts = Counter(re.sub(r"^[\"“'‘]", "", s).split()[0].strip(",.").lower()
                         for s in sents if s.split())
        word, c = firsts.most_common(1)[0]
        share = 100.0 * c / len(sents)
        look = share > 22
        flagged += look
        print("  %-46s '%s' opens %.0f%% of sentences%s"
              % ("commonest sentence opener", word, share, "  LOOK" if look else ""))

    toks = [w.lower() for w in sf.WORD.findall(flat)]
    grams = Counter(" ".join(toks[i:i + 4]) for i in range(len(toks) - 3)
                    if not all(w in STOP for w in toks[i:i + 4]))
    repeats = [(g, c) for g, c in grams.most_common(40) if c >= 3][:8]
    if repeats:
        print("  phrases used three times or more: " + "; ".join("%s x%d" % gc for gc in repeats))

    tail = " ".join(flat.split()[-110:])
    musing = [m.group(0).lower() for m in REFLECT.finditer(tail)]
    look = len(musing) >= 2
    flagged += look
    print("  %-46s %3d%s%s" % ("last hundred words: words of summing-up", len(musing),
                                "  LOOK" if look else "",
                                ("  (" + ", ".join(sorted(set(musing))) + ")") if musing else ""))

    if show:
        for label, hits in found.items():
            for h in hits[:12]:
                print("    [%s] %s" % (label, h.strip()[:110]))
        for p in closers[:12]:
            print("    [short closing line] %s" % sentences(p)[-1][:110])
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
