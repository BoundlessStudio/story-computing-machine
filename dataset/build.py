#!/usr/bin/env python3
"""Build the dataset of prompts: each prompt, the stories written to it, and their votes.

    python3 dataset/build.py [--shards 0] [--out dataset] [--min-post 100] [--no-text] [--no-mood]

Reddit does not allow automated reading, so this does not touch it. It
reads a published research collection made from r/WritingPrompts
(euclaise/WritingPrompts_preferences on Hugging Face, MIT licence): each
prompt with every response, its score and the time it was posted. The
collection is in five parts of about 270 MB; --shards says which to use.
The part is fetched into raw/ under --out the first time.

For every [WP] prompt that drew a real crowd it keeps the responses that
are stories, ranks them by votes, and measures each one with the counts in
tells.py (beside this file), plus a few that only make sense here: how
soon a story reaches the words of its prompt, whose eyes it is told
through, how it opens and how it ends.

It writes, under --out (this folder unless you say otherwise):

    index.tsv        one line per prompt, to open in a spreadsheet: its id,
                     its score, how many stories it drew, the votes and
                     length of the top story, and the prompt.
    table.jsonl.gz   one line per prompt: the prompt, and for each story
                     its rank, votes, minutes after the first response,
                     and its measures. No story text.
    prompts/<id>/    one folder per prompt (left out with --no-text):
        prompt.md        the prompt
        story-01.md      the story readers ranked first
        story-02.md ...  the others, in order of votes
        votes.tsv        each story's rank, votes, minutes after the first
                         response, and length

A prompt is kept when it scored --min-post or more, drew at least three
responses that are stories, and its top story has 20 votes or more and no
tie for first. A response counts as a story at 150 words or more, unless
it is a moderator's note, a removed post or verse. Thanks-for-the-gold
edits and plugs for the writer's own page are cut off the end.

The stories are other people's writing, posted on Reddit by their authors.

Needs Python 3.11 and pyarrow. Mood measures use the NLTK VADER lexicon.
"""
from contextlib import contextmanager
from fractions import Fraction
import gzip
import hashlib
import html
import io
import json
import math
import re
import shutil
import statistics
import sys
import tempfile
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import storyfiles as sf  # noqa: E402
import tells  # noqa: E402

SOURCE = "https://huggingface.co/api/datasets/euclaise/WritingPrompts_preferences/parquet/default/train/%d.parquet"
REVISION = "44c826904b0852a6e3bc6b06c294122d230e92ff"
SHARD_SHA256 = (
    "d17cd265d4c9ddd0f7ae91a4955a42ccffd14704bce79413798596734d1fdb54",
    "68dc8df091c6deada66c9e199912a7b995f9ce59f4a4e7181aefdc35ee293cd9",
    "a350610b0dad34e98f5ba3a1306b753cdb8395d7f0b61a2faee29c5eb74cea2a",
    "ff6db4e250937aa7e4bad147aa533d527a3aedf9c0594f522adc3cf9fd8f2cef",
    "8a80e44e02bfb9e63ec847331e30ebc5183077d94dffd45fbc4fc18b15affb3c",
)
WORD = re.compile(r"[A-Za-z][A-Za-z'’]*")
STOP = set("""a an the and or but if of to in on at for with by from as is are was were be been being it its this that
these those i you he she we they me him her us them my your his their our not no yes do does did have has had will
would can could should may might must there here when where what who whom which why how all any some one two up out
so than then too very just into over after before about your you're i'm it's don't can't every each only even ever
never always still also more most much many such own same other another now new gets get got goes go going make makes
made take takes took find finds found become becomes became turns turn out day days year years time people person
world one's someone something everyone everything anyone anything""".split())
SENT = re.compile(r"(?<=[.!?…])[\"”’')\]]*\s+")
PLUG = re.compile(r"(?<![A-Za-z0-9])/?r/[A-Za-z0-9_]{3,}|patreon|subreddit|subscrib|more (?:stories|of my)|"
                  r"my (?:other|profile|sub)\b", re.I)
# A story that stops by talking to the room has not ended.
META = re.compile(r"part (?:2|two|ii)\b|to be continued|let me know (?:if|what)|feedback|criticism|"
                  r"(?:my|a) first (?:time|post|prompt|story|attempt)|thanks for reading|hope you (?:all )?(?:like|enjoy)|"
                  r"if (?:you|anyone) (?:enjoyed|liked) (?:this|that|it)|on mobile|(?:continue|write more) (?:this|if|later)|"
                  r"-+\s*the end\s*-+", re.I)
EDIT = re.compile(r"^\W*(?:edit|eta|update)\b", re.I)
POST_EDIT = re.compile(r"^\W*(?:edit|eta|update)(?:\s*(?:#?\d+|again))?[\s*_]*(?:[:.!–—-]|$)", re.I)
BREAK = re.compile(r"^\s*(?:[*\-_~#=•]\s*){2,}$|^\s*&nbsp;\s*$|^\s*(?:\\\*\s*){2,}$")
NOT_STORY = re.compile(r"welcome to the prompt|off-topic discussion|^\s*\[(?:removed|deleted)\]|this submission has been removed|"
                       r"i am a bot|reply here for non-story|responses? (?:must|should) be", re.I)
PRESENT = re.compile(r"\b(?:is|are|am|has|says?|asks?|looks?|walks?|turns?|feels?|knows?|stands?|sits?|comes?|goes)\b", re.I)
PAST = re.compile(r"\b(?:was|were|had|said|asked|looked|walked|turned|felt|knew|stood|sat|came|went)\b", re.I)


def fetch(shard, folder):
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / ("prefs-%d.parquet" % shard)

    def verify(candidate):
        with candidate.open("rb") as source:
            if hashlib.file_digest(source, "sha256").hexdigest() != SHARD_SHA256[shard]:
                raise ValueError(f"WritingPrompts shard {shard} differs from the pinned revision")

    if path.exists():
        verify(path)
    else:
        print(f"Fetching WritingPrompts shard {shard}", flush=True)
        url = (
            "https://huggingface.co/datasets/euclaise/WritingPrompts_preferences/resolve/"
            f"{REVISION}/default/train/{shard:04d}.parquet"
        )
        with tempfile.TemporaryDirectory(dir=folder) as temp:
            pending = Path(temp) / path.name
            with urllib.request.urlopen(url, timeout=180) as source, pending.open("wb") as output:
                shutil.copyfileobj(source, output)
            verify(pending)
            pending.replace(path)
    return path


@contextmanager
def table_output(path):
    with path.open("wb") as file, gzip.GzipFile(filename="", mode="wb", fileobj=file, mtime=0) as compressed:
        with io.TextIOWrapper(compressed, encoding="utf-8", newline="\n") as text:
            yield text


def vader_for_build():
    from nltk.sentiment.vader import SentimentIntensityAnalyzer

    class CompoundScorer(SentimentIntensityAnalyzer):
        def score_valence(self, sentiments, text):
            # Stable summation keeps punctuation emphasis consistent around zero.
            # Only the compound score is used by the dataset.
            score = super().score_valence([math.fsum(sentiments)], text)
            return {"compound": score["compound"]}

    return CompoundScorer()


def prompt_body(raw):
    """Return original pre-edit instructions and an account of removed reader feedback."""
    text = html.unescape(raw or "").replace("\u200b", "").replace("\r", "").strip()
    if text.casefold() in ("[removed]", "[deleted]"):
        return "", ["removal marker"]
    lines, omitted = [], []
    for line in text.splitlines():
        if POST_EDIT.match(line):
            omitted.append("marked edit and following text")
            break
        if re.match(r"^\W*(?:thanks? (?:you |everyone |all )?for|thank you (?:all |everyone )?for|"
                    r"wow[,! ].*?(?:front page|blew up|upvotes|responses))", line, re.I):
            omitted.append("author thanks or reaction")
            continue
        lines.append(line.rstrip())
    return "\n".join(lines).strip(), omitted


def clean(text):
    """The story as paragraphs, with thanks-for-the-gold edits and subreddit plugs cut off the end."""
    text = html.unescape(text or "").replace("\r\n", "\n").replace("\r", "\n")
    text = text.replace("&#x200B;", "").replace("​", "")
    pars = [re.sub(r"[ \t]+", " ", p).strip() for p in re.split(r"\n\s*\n", text)]
    pars = [p for p in pars if p]
    plug = edit = meta = False
    while pars and (len(pars[-1].split()) < 70 and (PLUG.search(pars[-1]) or EDIT.match(pars[-1])
                                                     or BREAK.match(pars[-1]) or META.search(pars[-1]))):
        plug = plug or bool(PLUG.search(pars[-1]))
        edit = edit or bool(EDIT.match(pars[-1]))
        meta = meta or bool(META.search(pars[-1]) and not PLUG.search(pars[-1]))
        pars.pop()
    while pars and len(pars[0].split()) < 30 and (META.search(pars[0]) or re.match(r"\W*(?:warning|note|nsfw)\b", pars[0], re.I)):
        pars.pop(0)
    breaks = sum(1 for p in pars if BREAK.match(p))
    pars = [p for p in pars if not BREAK.match(p)]
    return pars, plug, edit, breaks, meta


def is_story(raw, pars):
    if NOT_STORY.search((raw or "")[:400]):
        return False
    n = sum(len(WORD.findall(p)) for p in pars)
    if n < 150:
        return False
    lines = [line for line in (raw or "").split("\n") if line.strip()]
    short = sum(1 for line in lines if len(line.split()) <= 9)
    return not (len(lines) >= 8 and short > 0.7 * len(lines))      # verse


def content(words):
    return [w for w in (x.lower().strip("'’") for x in words) if len(w) > 2 and w not in STOP]


def stem(w):
    for suf in ("ing", "ed", "es", "s", "ly"):
        if w.endswith(suf) and len(w) - len(suf) >= 4:
            return w[:-len(suf)]
    return w


def measures(pars, prompt_stems, vader):
    text = "\n\n".join(pars)
    words = WORD.findall(text)
    n = len(words)
    m = {"words": n, "paragraphs": len(pars), "paragraph words": round(n / max(1, len(pars)), 1)}
    # speech
    spoken, turns, narration = 0, [], []
    for p in pars:
        qs = sf.speech(p)
        w = sum(len(WORD.findall(q)) for q in qs)
        spoken += w
        if qs and (w > 3 or re.search(r"[.,?!—…\-]$", qs[-1].strip())):
            turns.append(w)
        rest = p
        for q in qs:
            rest = rest.replace(q, " ")
        narration.append(rest)
    m["spoken %"] = round(100.0 * spoken / n, 1)
    m["turns"] = len(turns)
    if len(turns) >= 6:
        m["median turn"] = statistics.median(turns)
        m["short turns %"] = round(100.0 * sum(1 for t in turns if t <= 5) / len(turns), 1)
    # whose eyes, and when
    narr = " ".join(narration)
    nw = max(1, len(WORD.findall(narr)))
    first = len(re.findall(r"\b(?:I|me|my|mine|myself|we|us|our)\b", narr)) * 1000.0 / nw
    second = len(re.findall(r"\b(?:you|your|yours|yourself)\b", narr, re.I)) * 1000.0 / nw
    m["first person"] = 1 if first >= 15 and first >= second else 0
    m["second person"] = 1 if second >= 15 and second > first else 0
    pres, past = len(PRESENT.findall(narr)), len(PAST.findall(narr))
    m["present tense"] = 1 if pres > 1.3 * past else 0
    # how it opens
    sents = [s for s in SENT.split(pars[0]) if s.strip()]
    m["opens on speech"] = 1 if re.match(r"\s*[\"“]", pars[0]) else 0
    m["first sentence words"] = len(WORD.findall(sents[0])) if sents else 0
    m["first paragraph words"] = len(WORD.findall(pars[0]))
    # how it ends
    last = [s for s in SENT.split(pars[-1]) if s.strip()]
    m["last paragraph words"] = len(WORD.findall(pars[-1]))
    m["last sentence words"] = len(WORD.findall(last[-1])) if last else 0
    m["ends on speech"] = 1 if re.search(r"[\"”]\s*$", pars[-1]) else 0
    m["one-line ending"] = 1 if len(WORD.findall(pars[-1])) <= 12 else 0
    # the prompt's own words: how many come back, and how soon
    stems = [stem(w) for w in content(words)]
    low = [stem(w.lower().strip("'’")) for w in words]
    if prompt_stems:
        seen = set(stems) & prompt_stems
        m["prompt words used %"] = round(100.0 * len(seen) / len(prompt_stems), 1)
        early = set(low[:100]) & prompt_stems
        m["prompt words in first 100 %"] = round(100.0 * len(early) / len(prompt_stems), 1)
        hits = [i for i, w in enumerate(low) if w in prompt_stems]
        if len(hits) >= 4:
            m["halfway to the prompt %"] = round(100.0 * hits[len(hits) // 2] / max(1, n), 1)
            m["last prompt word at %"] = round(100.0 * hits[-1] / max(1, n), 1)
    # the counts in tells.py
    _n, rows = tells.measure(text)
    keep = {"adverbs ending in -ly": "adverbs", "glue words (the, of, was)": "glue %",
            "comparisons (like a, as if, the way)": "comparisons", "not this but that": "not this but that",
            "lists of three": "lists of three", "filtered perception (felt, seemed, noticed)": "filtered perception",
            "vague words (something, somehow, very)": "vague words", "sentence length": "sentence spread",
            "sentences starting with a pronoun": "pronoun openers %", "words repeated close together": "close repeats",
            "narrated thought (thought about, wondered)": "narrated thought", "dashes": "dashes",
            "paragraphs ending on a short line": "short last lines %", "touch, smell and taste": "touch smell taste"}
    for r in rows:
        if r.get("label") in keep and r.get("ok", True):
            v = float(r["value"])
            if keep[r["label"]] == "touch smell taste":
                v = v * 1000.0 / max(1, n)
            m[keep[r["label"]]] = round(v, 2)
    all_sents = [s for p in pars for s in SENT.split(p) if s.strip()]
    lens = [len(WORD.findall(s)) for s in all_sents if WORD.search(s)]
    if lens:
        m["sentence words"] = round(statistics.mean(lens), 1)
    m["questions per 1,000"] = round(text.count("?") * 1000.0 / n, 1)
    m["exclamations per 1,000"] = round(text.count("!") * 1000.0 / n, 1)
    m["italics per 1,000"] = round(len(re.findall(r"(?<![*\w])\*[^*\n]{1,80}\*(?![*\w])", text)) * 1000.0 / n, 1)
    # how it feels at the start, in the middle and at the end
    if vader and len(all_sents) >= 12:
        k = max(3, len(all_sents) // 5)

        def score(sentences):
            # VADER reports four decimal places. Keep those units exact across Python versions.
            total = sum(round(vader.polarity_scores(s)["compound"] * 10000) for s in sentences)
            return Fraction(total, 10000 * len(sentences))

        a, b, c = score(all_sents[:k]), score(all_sents[k:-k] or all_sents), score(all_sents[-k:])
        m["mood at start"], m["mood in middle"], m["mood at end"] = (float(round(s, 3)) for s in (a, b, c))
        m["ends lower than it starts"] = int(c - a < Fraction(-1, 20))
        m["dips in the middle"] = int(b - min(a, c) < Fraction(-3, 100))
    return m


def main(argv):
    shards, out, min_post, keep_text = [0], HERE, 100, "--no-text" not in argv
    i = 1
    while i < len(argv):
        if argv[i] == "--shards" and i + 1 < len(argv):
            shards = [int(x) for x in argv[i + 1].split(",")]
            i += 1
        elif argv[i] == "--out" and i + 1 < len(argv):
            out = Path(argv[i + 1])
            i += 1
        elif argv[i] == "--min-post" and i + 1 < len(argv):
            min_post = int(argv[i + 1])
            i += 1
        i += 1
    try:
        import pyarrow.parquet as pq
    except ImportError:
        print("This needs pyarrow: pip install pyarrow")
        return 2
    if any(not 0 <= shard < len(SHARD_SHA256) for shard in shards):
        raise ValueError("WritingPrompts shard numbers range from 0 to 4")
    vader = None
    if "--no-mood" not in argv:
        try:
            vader = vader_for_build()
        except (ImportError, LookupError):
            print("Install NLTK and vader_lexicon to reproduce the table. See dataset/README.md.", file=sys.stderr)
            return 2
    sources = [fetch(shard, out / "raw") for shard in shards]
    out.mkdir(parents=True, exist_ok=True)
    if keep_text:
        (out / "prompts").mkdir(exist_ok=True)
    kept = stories = 0
    with table_output(out / "table.jsonl.gz") as fh, \
            open(out / "index.tsv", "w", encoding="utf-8", newline="\n") as index:
        index.write("id\tprompt score\tstories\ttop story votes\trunner-up votes\ttop story words\tprompt\n")
        for shard, source in zip(shards, sources, strict=True):
            pf = pq.ParquetFile(source)
            row = -1
            for batch in pf.iter_batches(batch_size=500):
                d = batch.to_pydict()
                for title, body, pscore, texts, scores, times in zip(d["post_title"], d["post_text"], d["post_scores"], d["comment_texts"],
                                                               d["comment_scores"], d["comment_times"]):
                    row += 1
                    if (pscore or 0) < min_post or not texts or len(texts) < 3:
                        continue
                    if not re.match(r"\s*\[\s*WP\s*\]", title or "", re.I):
                        continue
                    prompt = re.sub(r"^\s*\[\s*WP\s*\]\s*", "", html.unescape(title), flags=re.I).strip()
                    heading = prompt
                    original_body, _ = prompt_body(body)
                    if original_body:
                        prompt += "\n\n" + original_body
                    pstems = {stem(w) for w in content(WORD.findall(prompt))}
                    t0 = min(int(t) for t in times if t)
                    found = []
                    for text, score, when in zip(texts, scores, times):
                        pars, plug, edit, breaks, meta = clean(text)
                        if not pars or not is_story(text, pars):
                            continue
                        found.append((score, int(when), pars, plug, edit, breaks, meta))
                    if len(found) < 3:
                        continue
                    found.sort(key=lambda x: -x[0])
                    if found[0][0] < 20 or found[0][0] == found[1][0]:
                        continue
                    pid = "s%d-%06d" % (shard, row)
                    entry = {"id": pid, "prompt": prompt, "post score": pscore, "responses": len(texts),
                             "addresses you": 1 if re.search(r"\byou(?:r|'re|’re)?\b", prompt, re.I) else 0,
                             "stories": []}
                    for rank, (score, when, pars, plug, edit, breaks, meta) in enumerate(found, 1):
                        m = measures(pars, pstems, vader)
                        m.update({"rank": rank, "score": score, "minutes after first": round((when - t0) / 60.0, 1),
                                  "plug": int(plug), "edit": int(edit), "breaks": breaks,
                                  "stops by talking to the room": int(meta)})
                        entry["stories"].append(m)
                    if keep_text:
                        folder = out / "prompts" / pid
                        folder.mkdir(exist_ok=True)
                        (folder / "prompt.md").write_text("# Prompt\n\n[WP] %s\n" % prompt, encoding="utf-8",
                                                          newline="\n")
                        votes = ["file\trank\tvotes\tminutes after first\twords"]
                        for rank, (score, when, pars, _plug, _edit, _breaks, _meta) in enumerate(found, 1):
                            name = "story-%02d.md" % rank
                            (folder / name).write_text("\n\n".join(pars) + "\n", encoding="utf-8", newline="\n")
                            votes.append("%s\t%d\t%d\t%s\t%d" % (name, rank, score, round((when - t0) / 60.0, 1),
                                                                 entry["stories"][rank - 1]["words"]))
                        (folder / "votes.tsv").write_text("\n".join(votes) + "\n", encoding="utf-8", newline="\n")
                    fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
                    index.write("%s\t%d\t%d\t%d\t%d\t%d\t%s\n" % (pid, pscore, len(found), found[0][0], found[1][0],
                                                                 entry["stories"][0]["words"],
                                                                 re.sub(r"\s+", " ", heading)))
                    kept += 1
                    stories += len(found)
    print("WROTE %s and index.tsv: %d prompts, %d stories" % (out / "table.jsonl.gz", kept, stories))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
