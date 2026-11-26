#!/usr/bin/env python3
"""Profile how the people in a story talk.

Usage: python3 tools/dialogue_profile.py path/to/story.md [more.md ...] [--passages]

It counts speaking turns (one per paragraph that contains quoted speech) and reports
the habits that make dialogue hard to follow: very short turns, long runs of short
turns passed back and forth, replies that echo the line before, lines cut off with a
dash. The numbers say where to look. They are not targets: padding a line to pass a
count makes the dialogue worse.
"""
import re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import storyfiles as sf  # noqa: E402

WORD = re.compile(r"[A-Za-z0-9’']+")
STOP = set("a an the and or but of to in on at for with it is was be are i you he she we they that this not no yes".split())

def turns_of(text):
    """Return a list of (paragraph_index, [quoted stretches]) for paragraphs with speech."""
    paras = [p.strip() for p in re.split(r'\n\s*\n', text) if p.strip() and not p.lstrip().startswith('#')]
    out = []
    for i, p in enumerate(paras):
        qs = [q.strip() for q in sf.speech(p)]
        # keep stretches that look like speech: they end in punctuation or run past three words
        qs = [q for q in qs if re.search(r'[.,?!—…\-]$', q) or len(WORD.findall(q)) > 3]
        if qs:
            out.append((i, qs))
    return paras, out

def profile(path, passages=False):
    text = open(path, encoding='utf-8').read()
    paras, turns = turns_of(text)
    total = len(WORD.findall(text))
    lens = [sum(len(WORD.findall(q)) for q in qs) for _, qs in turns]
    n = len(lens)
    if n == 0:
        print(f"{path}: no speech found"); return None
    spoken = sum(lens)
    s = sorted(lens)
    pct = lambda k: round(100 * k / n)
    le3 = sum(1 for x in lens if x <= 3); le5 = sum(1 for x in lens if x <= 5)
    ge25 = sum(1 for x in lens if x >= 25); ge40 = sum(1 for x in lens if x >= 40)
    # volleys: consecutive speaking paragraphs, each of 6 words or fewer
    runs, cur = [], []
    for k, (i, qs) in enumerate(turns):
        adjacent = bool(cur) and i == turns[k - 1][0] + 1
        if lens[k] <= 6 and (adjacent or not cur):
            cur.append(k)
        else:
            if len(cur) >= 4: runs.append(cur)
            cur = [k] if lens[k] <= 6 else []
    if len(cur) >= 4: runs.append(cur)
    in_volley = sum(len(r) for r in runs)
    # echoes: a short reply that repeats two or more words in a row from the line before
    echoes = []
    for k in range(1, n):
        if turns[k][0] != turns[k - 1][0] + 1 or lens[k] > 8: continue
        a = [w.lower() for w in WORD.findall(' '.join(turns[k - 1][1]))]
        b = [w.lower() for w in WORD.findall(' '.join(turns[k][1]))]
        big_a = {(a[j], a[j + 1]) for j in range(len(a) - 1)}
        if any((b[j], b[j + 1]) in big_a and not (b[j] in STOP and b[j + 1] in STOP) for j in range(len(b) - 1)):
            echoes.append(k)
    cut_off = sum(1 for _, qs in turns if any(re.search(r'[—\-]$', q) for q in qs))
    q_on_q = sum(1 for k in range(1, n) if turns[k][0] == turns[k - 1][0] + 1
                 and turns[k][1][-1].endswith('?') and turns[k - 1][1][-1].endswith('?'))
    name = '/'.join(path.split('/')[-3:])
    print(f"{name}")
    print(f"  words {total}; spoken {spoken} ({round(100*spoken/total)}%); speaking turns {n}; median turn {s[n//2]} words; longest {s[-1]}")
    print(f"  turns of 3 words or fewer {pct(le3)}%; 5 or fewer {pct(le5)}%; 25 or more {pct(ge25)}%; 40 or more {ge40}")
    print(f"  runs of 4+ short turns in a row: {len(runs)} (longest {max((len(r) for r in runs), default=0)}); turns inside such runs {pct(in_volley)}%")
    print(f"  echo replies {len(echoes)}; lines cut off with a dash {cut_off}; a question answered with a question {q_on_q}")
    # Measured on 370 samples of published fiction and 5,000 top-voted stories written to prompts.
    print("  for scale, published fiction: half the samples have a median turn of 11 to 18 words, "
          "and 8% to 25% of turns of 5 words or fewer. Top-voted prompt stories: 7 to 14 words, "
          "and 17% to 40%")
    clipped = n >= 8 and s[n // 2] <= 8 and pct(le5) >= 36
    if clipped:
        print(f"  NOTE  clipped talk: the median turn is {s[n//2]} words and {pct(le5)}% of turns are 5 words "
              "or fewer. About one published sample in thirty is like this, and about one top-voted "
              "prompt story in four. It is not a fault by itself. It is where talk that a listener "
              "cannot follow hides, so check each short turn")
    print("  DIALOGUE clipped=%s" % ("yes" if clipped else "no"))
    if passages:
        for r in sorted(runs, key=len, reverse=True)[:3]:
            print("  --- a run of short turns ---")
            for k in r:
                print("    " + ' / '.join(turns[k][1]))
        for k in echoes[:5]:
            print("  --- echo ---")
            print("    " + ' / '.join(turns[k - 1][1])[:120]); print("    " + ' / '.join(turns[k][1]))
    return dict(turns=n, le3=pct(le3), le5=pct(le5), ge25=pct(ge25), volley=pct(in_volley), echoes=len(echoes))

if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if not args:
        print(__doc__); sys.exit(1)
    for a in args:
        profile(a, passages='--passages' in sys.argv)
