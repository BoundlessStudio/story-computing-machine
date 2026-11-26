#!/usr/bin/env python3
"""Check that a story's plan is complete, short and adds up.

    python3 tools/check_plan.py stories/<name>

Reads bible/premise.md, bible/world.md, bible/characters.md,
bible/settings.md and outline.md, in the forms set out in
pipeline/2-plan.md. Prints one line per problem and ends with a RESULT
line. Exits 1 if anything fails.

Besides completeness and word budgets it checks the things that can be
counted about tension: that scenes end in failure or at a price, that the
point of no return, the setback and the climax are each there once, in
order and late enough, that everything planted is paid off, that the last
scene brings in nobody new, and that the cast fits the length. It also
checks what can be counted about size and weight: that the premise states
both stakes and a scale with a figure in it, names the scene in which the
story widens, does not risk the same thing twice, and is not mostly talk.

This checks form and arithmetic only. Whether the plan is any good is the
plan checker's and the plan reader's job.
"""
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import storyfiles as sf  # noqa: E402

# A rule is one thing, said in one plain sentence. The first plan here had three rules of forty
# words, each of them two or three rules joined by full stops, and twelve facts; a reader of the
# finished story could not say how its world worked (notes/test-run-1.md).
RULES_MAX, RULE_WORDS = 3, 25
FACTS_MAX, FACT_WORDS = 8, 30
TOLD_PER_SCENE = 4
CHARACTER_WORDS, SETTING_WORDS, SCENE_CARD_WORDS = 200, 130, 320
# Measured on the first run (notes/test-run-1.md): a plan of 23 steps and 1,990 words was
# written at 3,854 words, 168 a step, and its four scenes ran at 148 to 207 words a step.
WORDS_PER_STEP, WORDS_PER_STEP_LOW = 170, 120
WORDS_PER_PERSON_OR_PLACE = 500   # Kowal: (people + places) x 750 x threads / 1.5
PREMISE_WORDS = 200

CHARACTER_FIELDS = ["is", "wants", "fears", "knows", "does not know", "talks", "never says",
                    "looks", "sample lines"]
SETTING_FIELDS = ["is", "looks", "sounds", "smells and feels", "matters because"]
SCENE_FIELDS = ["where and when", "who is there", "told from", "opens on", "wants", "what happens",
                "said aloud", "holds back", "plants", "pays off", "at risk", "outcome", "turn",
                "changes", "ends on", "weight", "words"]
PLANT = re.compile(r"\(P(\d+)\)")
OUTCOME = re.compile(r"^\W*(yes|no)\W+(and|but)\b", re.I)
TURNS = ("no return", "setback", "climax")
# Rules of thumb, not measurements: stories planned by a model put the
# major setback and the climax too early (Tian et al. 2024).
SETBACK_FROM, CLIMAX_FROM = 0.40, 0.55
MIDDLE_HARD_SHARE = 0.60          # share of middle scenes ending "yes, but" or "no, and"


def outcome_of(value):
    m = OUTCOME.match(value or "")
    return "%s, %s" % (m.group(1).lower(), m.group(2).lower()) if m else None


def turn_of(value):
    v = (value or "").strip().lower()
    for t in TURNS:
        if t in v:
            return t
    if v.strip(" .-") in ("none", "nothing", "no", ""):
        return "none" if v.strip() else None
    return None


def default_names():
    f = Path(__file__).resolve().parent / "defaults.txt"
    if not f.is_file():
        return set()
    return {l.strip().lower() for l in f.read_text(encoding="utf-8").splitlines()
            if l.strip() and not l.startswith("#")}


class Report:
    def __init__(self):
        self.fails, self.warns = [], []

    def fail(self, msg):
        self.fails.append(msg)
        print("FAIL  " + msg)

    def warn(self, msg):
        self.warns.append(msg)
        print("WARN  " + msg)


def empty(value):
    return value is None or not value.strip() or value.strip().startswith("<")


def check_premise(folder, r):
    text = sf.read(folder / "bible" / "premise.md")
    if text is None:
        r.fail("bible/premise.md is missing")
        return None
    if not sf.title(text):
        r.fail("premise.md has no '# Title' line")
    f = sf.fields(text)
    for name in ["take", "length", "told by", "whose story", "opens with", "closes with",
                 "shape", "starts", "ends", "gets it", "stake for them", "stake for everyone",
                 "scale", "widens in", "choice", "cost", "other way", "underneath",
                 "in plain words", "first page"]:
        if empty(f.get(name)):
            r.fail("premise.md: '%s' is missing or empty" % name.capitalize())
    length = sf.as_int(f.get("length"))
    if length is None or length <= 0:
        r.fail("premise.md: Length must be a number of words. It is the aim, not a limit")
    para = sf.words(sf.prose(text))
    if para == 0:
        r.fail("premise.md has no paragraph telling the story")
    elif para > PREMISE_WORDS:
        r.fail("premise.md: the paragraph is %d words; %d at most" % (para, PREMISE_WORDS))
    threads = sf.as_int(f.get("threads")) or 1
    if threads not in (1, 2):
        r.fail("premise.md: Threads is %d; a short story opens one trouble, or two at most" % threads)
    shape = re.findall(r"\b(rise|fall)\b", (f.get("shape") or "").lower())
    if not empty(f.get("shape")) and not 1 <= len(shape) <= 4:
        r.fail("premise.md: Shape must be one to four of the words 'rise' and 'fall', in order, "
               "such as 'fall, rise, fall'")
    for a, b in zip(shape, shape[1:]):
        if a == b:
            r.fail("premise.md: Shape has '%s' twice running; a rise is followed by a fall" % a)
            break
    gets = (f.get("gets it") or "").strip().lower()
    won = True if gets.startswith("yes") else False if gets.startswith("no") else None
    if not empty(f.get("gets it")) and won is None:
        r.fail("premise.md: 'Gets it' must begin with yes or no: does the central person get "
               "what they wanted?")
    if won is True and shape and shape[-1] == "rise":
        r.warn("premise.md: they get what they wanted and end better off. That is the ending "
               "every story planned by a model reaches for. Make sure the Cost is real and stays")
    scale = f.get("scale") or ""
    if not empty(scale) and not re.search(
            r"\d|\b(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|dozen|score|"
            r"hundred|thousand|million|billion|half|every|all|last|first|only|whole)\b", scale, re.I):
        r.warn("premise.md: Scale gives no number. Say how many, how long or how far: size is "
               "felt through figures a reader can picture")
    choice = f.get("choice") or ""
    if not empty(choice) and not re.search(r"\bor\b", choice, re.I):
        r.warn("premise.md: Choice names one thing. A choice is between two: say both, and what "
               "each one costs")
    widens = sf.as_int(f.get("widens in"))
    return length, threads, (shape, won, widens)


def check_world(folder, r, scene_numbers, who_by_scene):
    text = sf.read(folder / "bible" / "world.md")
    if text is None:
        r.fail("bible/world.md is missing")
        return
    secs = {h.lower(): b for h, b in sf.sections(text)}
    for need in ["rules", "facts", "the reader must be told"]:
        if need not in secs:
            r.fail("world.md has no '## %s' heading" % need.capitalize())
    rules = [i for i in sf.items(secs.get("rules", "")) if not empty(i)]
    if len(rules) > RULES_MAX:
        r.fail("world.md: %d rules; %d at most. Simplify the idea." % (len(rules), RULES_MAX))
    for i in rules:
        if sf.words(i) > RULE_WORDS:
            r.fail("world.md: a rule runs to %d words (%d at most): %s..." % (sf.words(i), RULE_WORDS, i[:50]))
    facts = [i for i in sf.items(secs.get("facts", "")) if not empty(i)]
    if len(facts) > FACTS_MAX:
        r.fail("world.md: %d facts; %d at most" % (len(facts), FACTS_MAX))
    for i in facts:
        if sf.words(i) > FACT_WORDS:
            r.fail("world.md: a fact runs to %d words (%d at most): %s..." % (sf.words(i), FACT_WORDS, i[:50]))
    per_scene = {}
    for i in sf.items(secs.get("the reader must be told", "")):
        if empty(i):
            continue
        m = re.match(r"(?i)scene\s+(\d+)\s*,\s*(.+?):\s*(.+)", i, re.S)
        if not m:
            r.fail("world.md: cannot read this line under 'The reader must be told' "
                   "(want 'Scene 2, <who> to <whom>: <what>'): %s" % i[:60])
            continue
        n, who = int(m.group(1)), m.group(2)
        per_scene[n] = per_scene.get(n, 0) + 1
        if scene_numbers and n not in scene_numbers:
            r.fail("world.md: something is to be told in scene %d, and the outline has no scene %d" % (n, n))
        speaker = re.split(r"(?i)\s+to\s+", who)[0]
        if n in who_by_scene and not sf.matches(speaker, who_by_scene[n]):
            r.warn("world.md: scene %d is told something by '%s', who is not listed in that scene" % (n, speaker.strip()))
    for n, count in sorted(per_scene.items()):
        if count > TOLD_PER_SCENE:
            r.fail("world.md: scene %d has %d things the reader must be told; %d at most. If a scene "
                   "has to explain that much, the idea has too many parts" % (n, count, TOLD_PER_SCENE))
    told = sum(per_scene.values())
    if len(rules) and told < len(rules):
        r.fail("world.md: %d rules and only %d lines under 'The reader must be told'. Every rule is "
               "told to the reader in plain words, in a scene no later than the first one that "
               "depends on it. A rule the reader has to work out is a rule the reader does not have"
               % (len(rules), told))
    if scene_numbers and len(rules) and min(scene_numbers) not in per_scene:
        r.fail("world.md: nothing is told in scene %d. The first scene tells the reader what is "
               "strange here and what is at stake, in plain words; a reader who is still asking "
               "what is going on at the end of it stops reading" % min(scene_numbers))


def check_cards(path, label, needed, limit, r, least=1):
    text = sf.read(path)
    if text is None:
        r.fail("%s is missing" % label)
        return []
    names = []
    for head, body in sf.sections(text):
        names.append(head)
        f = sf.fields(body)
        for name in needed:
            if empty(f.get(name)):
                r.fail("%s: %s has no '%s'" % (label, head, name.capitalize()))
        if "sample lines" in needed:
            lines = [l for l in f.get("sample lines", "").splitlines() if l.strip().startswith("-")]
            if len(lines) < 3:
                r.fail("%s: %s has %d sample lines; three at least" % (label, head, len(lines)))
        n = sf.words(body)
        if n > limit:
            r.fail("%s: the card for %s is %d words; %d at most" % (label, head, n, limit))
    if len(names) < least:
        r.fail("%s has no cards" % label)
    return names


def check_outline(folder, r, length, characters, settings, shape, won=None):
    text = sf.read(folder / "outline.md")
    if text is None:
        r.fail("outline.md is missing")
        return set(), {}
    cards = sf.scene_cards(text)
    planted, paid = {}, {}
    if not 1 <= len(cards) <= 14:
        r.fail("outline.md has %d scenes; a short story has 1 to 14" % len(cards))
    numbers = [c[0] for c in cards]
    if numbers != list(range(1, len(cards) + 1)):
        r.fail("outline.md: scenes are numbered %s; number them 1, 2, 3 in order" % numbers)
    who_by_scene, budget, weights, outcomes, turns, wants = {}, {}, {}, {}, {}, {}
    for n, name, f, body in cards:
        tag = "outline.md scene %d" % n
        wants[n] = f.get("wants", "")
        if not empty(f.get("outcome")):
            outcomes[n] = outcome_of(f.get("outcome"))
            if outcomes[n] is None:
                r.fail("%s: Outcome is '%s'; it must be 'yes, but', 'no, and', 'no, but' or 'yes, and'"
                       % (tag, f.get("outcome").strip()[:40]))
        if not empty(f.get("turn")):
            turns[n] = turn_of(f.get("turn"))
            if turns[n] is None:
                r.fail("%s: Turn is '%s'; it must be none, no return, setback or climax"
                       % (tag, f.get("turn").strip()[:40]))
        for field in SCENE_FIELDS:
            if empty(f.get(field)):
                r.fail("%s has no '%s'" % (tag, field.capitalize()))
        steps = [l for l in f.get("what happens", "").splitlines() if re.match(r"\s*\d+[.)]\s+\S", l)]
        most = 10 if len(cards) == 1 else 6
        if not 2 <= len(steps) <= most:
            r.fail("%s: 'What happens' has %d numbered step%s; two to %d"
                   % (tag, len(steps), "" if len(steps) == 1 else "s", most))
        weight = (f.get("weight") or "").strip().lower().split()[0:1]
        weight = weight[0].strip(".,") if weight else ""
        if weight not in ("light", "full", "heavy"):
            r.fail("%s: Weight is '%s'; it must be light, full or heavy" % (tag, f.get("weight", "")))
        weights[n] = weight
        w = sf.as_int(f.get("words"))
        if w is None or w <= 0:
            r.fail("%s: Words must be a number: the room the scene needs" % tag)
            w = 0
        budget[n] = w
        size = sf.words(body)
        if size > SCENE_CARD_WORDS:
            r.fail("%s: the card is %d words; %d at most" % (tag, size, SCENE_CARD_WORDS))
        for pid in PLANT.findall(f.get("plants", "")):
            if pid in planted:
                r.fail("%s plants (P%s), which scene %d already planted" % (tag, pid, planted[pid]))
            planted.setdefault(pid, n)
        for pid in PLANT.findall(f.get("pays off", "")):
            paid.setdefault(pid, []).append(n)
        who = sf.names_in(f.get("who is there", ""))
        who_by_scene[n] = who
        for person in who:
            if characters and not sf.matches(person, characters):
                r.fail("%s: '%s' is in the scene and has no character card" % (tag, person))
        if settings and not any(sf.matches(s, [f.get("where and when", "")]) for s in settings):
            r.warn("%s: 'Where and when' names no place that has a setting card" % tag)
        told = f.get("told from", "")
        if characters and told.strip() and not any(sf.matches(c, [told]) for c in characters):
            r.warn("%s: 'Told from' names nobody who has a character card" % tag)

    total = sum(budget.values())
    if length and total:
        if abs(total - length) > 0.15 * length:
            r.warn("outline.md: the scenes add up to %d words and premise.md says %d. Neither is a "
                   "limit, but the plan should agree with itself" % (total, length))
    # Steps against words. A plan may be any length. What it may not do is say a length its own
    # steps cannot be played in: every later stage is sized by that figure, and on the first run
    # a plan that said 1,990 words held 23 steps and was written at 3,854.
    all_steps = 0
    for n, _name, f, _body in cards:
        k = len([l for l in f.get("what happens", "").splitlines() if re.match(r"\s*\d+[.)]\s+\S", l)])
        all_steps += k
        if k and budget.get(n) and budget[n] / float(k) < WORDS_PER_STEP_LOW:
            r.fail("outline.md scene %d: %d steps in %d words is %d words a step, and no scene of the "
                   "first run was written under 148. Its writer will take about %d words whatever "
                   "the card says. Give the card the words its steps need, or cut steps"
                   % (n, k, budget[n], budget[n] // k, k * WORDS_PER_STEP))
    if length and all_steps * WORDS_PER_STEP_LOW > length:
        r.fail("outline.md: %d steps in all cannot be played in the %d words premise.md says. At "
               "the least a step has taken (%d words) that is %d, and at what steps took on the "
               "first run (%d) it is about %d. Say the length this plan will run to, or cut steps. "
               "Neither is wrong. A Length the steps cannot be played in is wrong, because "
               "everything after the plan is sized by it"
               % (all_steps, length, WORDS_PER_STEP_LOW, all_steps * WORDS_PER_STEP_LOW,
                  WORDS_PER_STEP, all_steps * WORDS_PER_STEP))
    elif length and all_steps * WORDS_PER_STEP > 1.25 * length:
        r.warn("outline.md: %d steps in all. At about %d words a step that is a story of about %d "
               "words, and premise.md says %d"
               % (all_steps, WORDS_PER_STEP, all_steps * WORDS_PER_STEP, length))
    # The length beside the aim, for whoever reads this output. Never a failure.
    try:
        import json
        norms = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                            "prompt_norms.json"), encoding="utf-8"))
        w = norms.get("words", {})
        if length and w.get("p75") and length > w["p75"]:
            print("NOTE  premise.md says %d words. Stories readers of prompts rank first run %d to %d, "
                  "and nine in ten are under %d. This is not a fault; tell the user the length and "
                  "what the planner said a reader would lose at the aim"
                  % (length, w.get("p50", 0), w["p75"], w.get("p90", 0)))
    except (OSError, ValueError):
        pass
    light = [n for n in numbers if weights.get(n) == "light"]
    if light and total and len(numbers) > 1:
        longest = max(budget, key=lambda n: budget[n])
        if longest in light:
            r.warn("outline.md: scene %d is light and is the longest scene. A light scene carries "
                   "the story from one place to the next" % longest)
    heavy = [n for n in numbers if weights.get(n) == "heavy"]
    if not 1 <= len(heavy) <= 3:
        r.fail("outline.md: %d scenes are heavy; mark one to three" % len(heavy))
    if heavy and total:
        longest = max(budget, key=lambda n: budget[n])
        if weights.get(longest) != "heavy":
            r.fail("outline.md: the longest scene is scene %d, and it is not heavy; "
                   "the scenes the story stands on get the most words" % longest)
        last = max(heavy)
        end_of_last = sum(budget[n] for n in numbers if n <= last)
        if end_of_last < 0.66 * total:
            r.fail("outline.md: the last heavy scene (scene %d) is over by %d%% of the way through; "
                   "the largest thing in the story belongs in its last third"
                   % (last, round(100 * end_of_last / total)))
        after = total - end_of_last
        if after > 0.20 * total:
            r.warn("outline.md: %d words (%d%%) come after the last heavy scene; "
                   "after its largest scene a story ends quickly" % (after, round(100 * after / total)))
    if not planted and len(numbers) > 1:
        r.fail("outline.md: nothing is planted. Mark at least one thing set up early and used later, "
               "as (P1) under Plants and again under Pays off")
    for pid, n in sorted(planted.items(), key=lambda kv: int(kv[0])):
        later = [m for m in paid.get(pid, []) if m > n]
        if not later:
            r.fail("outline.md: (P%s) is planted in scene %d and never paid off in a later scene" % (pid, n))
    for pid, where in sorted(paid.items(), key=lambda kv: int(kv[0])):
        if pid not in planted:
            r.fail("outline.md: scene %d pays off (P%s), which no scene plants" % (where[0], pid))
        elif min(where) <= planted[pid]:
            r.fail("outline.md: (P%s) is paid off in scene %d, before or in the scene that plants it"
                   % (pid, min(where)))
    if heavy and paid:
        last = max(heavy)
        if not any(m >= last for ms in paid.values() for m in ms):
            r.warn("outline.md: nothing planted earlier is paid off in the last heavy scene or after it; "
                   "the largest moment usually turns on something the reader was shown")
    check_tension(r, numbers, budget, weights, outcomes, turns, shape, won)
    check_talk(r, cards, turns)
    check_cast(r, numbers, who_by_scene, wants, characters)
    return set(numbers), who_by_scene


def check_tension(r, numbers, budget, weights, outcomes, turns, shape, won=None):
    """Try and fail, the three turns, and where they fall."""
    total = sum(budget.values())
    if not numbers or not total or len(outcomes) < len(numbers):
        return

    def starts_at(n):
        return sum(budget[m] for m in numbers if m < n) / float(total)

    failed = [n for n in numbers if (outcomes.get(n) or "").startswith("no")]
    if not failed and len(numbers) >= 3:
        r.fail("outline.md: nobody fails at anything. At least one scene must end 'no, and' or "
               "'no, but', or there is nothing to wait for")
    middle = numbers[1:-1]
    if middle:
        hard = [n for n in middle if outcomes.get(n) in ("yes, but", "no, and")]
        if len(hard) < MIDDLE_HARD_SHARE * len(middle):
            r.warn("outline.md: %d of the %d middle scenes end 'yes, but' or 'no, and'; most should, "
                   "so that each scene leaves things harder than it found them" % (len(hard), len(middle)))
    easy = [n for n in numbers if outcomes.get(n) == "yes, and"]
    if len(easy) > 1 or any(starts_at(n) < 0.66 for n in easy):
        r.warn("outline.md: 'yes, and' (it works and things improve) is used in scene%s %s; keep it for "
               "one scene in the last third" % ("" if len(easy) == 1 else "s",
                                                 ", ".join(str(n) for n in easy)))
    where = {}
    short = len(numbers) <= 3      # too few scenes for three turns in three scenes
    for t in TURNS:
        at = [n for n in numbers if turns.get(n) == t]
        if len(at) == 1:
            where[t] = at[0]
        elif len(at) > 1 or not short or t == "climax":
            r.fail("outline.md: %d scenes have 'Turn: %s'; exactly one must%s"
                   % (len(at), t, "" if not short or t == "climax" else " at most"))
    if short and "climax" in where:
        order = [where[t] for t in TURNS if t in where]
        if order != sorted(set(order)) or len(order) != len(set(order)):
            r.fail("outline.md: the turns that are marked must come in the order no return, setback, "
                   "climax, each in a scene of its own")
        if weights.get(where["climax"]) != "heavy":
            r.fail("outline.md: scene %d is the climax and is not heavy" % where["climax"])
    if len(where) == 3 and not short:
        if not where["no return"] < where["setback"] < where["climax"]:
            r.fail("outline.md: the turns come in the order scene %d no return, scene %d setback, "
                   "scene %d climax; they must come in that order in three different scenes"
                   % (where["no return"], where["setback"], where["climax"]))
        if not (outcomes.get(where["setback"]) or "").startswith("no"):
            r.fail("outline.md: scene %d is the setback and its Outcome is '%s'; a setback is a "
                   "failure ('no, and' or 'no, but')" % (where["setback"], outcomes.get(where["setback"])))
        if weights.get(where["climax"]) != "heavy":
            r.fail("outline.md: scene %d is the climax and is not heavy" % where["climax"])
        if starts_at(where["setback"]) < SETBACK_FROM:
            r.warn("outline.md: the setback (scene %d) starts %d%% of the way through; it usually "
                   "belongs past the middle, so that the worst comes late"
                   % (where["setback"], round(100 * starts_at(where["setback"]))))
        if starts_at(where["climax"]) < CLIMAX_FROM:
            r.warn("outline.md: the climax (scene %d) starts %d%% of the way through; that is early"
                   % (where["climax"], round(100 * starts_at(where["climax"]))))
        got = (outcomes.get(where["climax"]) or "").startswith("yes")
        if won is not None and got != won:
            r.warn("outline.md: premise.md says the central person %s what they wanted, and the "
                   "climax (scene %d) has the Outcome '%s'"
                   % ("gets" if won else "does not get", where["climax"], outcomes.get(where["climax"])))
        before = [n for n in failed if n < where["climax"]]
        if len(numbers) >= 5 and len(before) < 2:
            r.warn("outline.md: only %d scene%s before the climax end%s in failure; two tries that fail "
                   "make the third one matter" % (len(before), "" if len(before) == 1 else "s",
                                                   "s" if len(before) == 1 else ""))
    last = numbers[-1]
    if shape and outcomes.get(last):
        if shape[-1] == "fall" and outcomes[last] == "yes, and":
            r.warn("outline.md: premise.md says the story ends on a fall, and the last scene's "
                   "Outcome is 'yes, and'")
        if shape[-1] == "rise" and outcomes[last] == "no, and":
            r.warn("outline.md: premise.md says the story ends on a rise, and the last scene's "
                   "Outcome is 'no, and'")


SPEECH = re.compile(r"\b(?:say|says|said|tell|tells|told|ask|asks|asked|explain\w*|argu\w+|admit\w*|"
                    r"confess\w*|agree\w*|answer\w*|repl(?:y|ies|ied)|talk\w*|speak\w*|spoke|"
                    r"promis\w+|warn\w*|beg|begs|begged|demand\w*|insist\w*|persuad\w+|convinc\w+)\b",
                    re.I)


def check_talk(r, cards, turns):
    """A plan in which most of what happens is people talking, and what is at risk never changes."""
    steps, spoken, risks = 0, 0, {}
    for n, _name, f, _body in cards:
        mine = [l for l in (f.get("what happens") or "").splitlines() if re.match(r"\s*\d+[.)]\s+\S", l)]
        steps += len(mine)
        spoken += sum(1 for l in mine if SPEECH.search(l))
        if turns.get(n) == "climax" and mine and SPEECH.search(mine[-1]):
            r.warn("outline.md scene %d: the climax ends on something said. What settles a story is "
                   "something done; let the last step be an act" % n)
        risk = " ".join(sf.WORD.findall((f.get("at risk") or "").lower()))
        if risk:
            risks.setdefault(risk, []).append(n)
    if steps >= 6 and spoken > 0.6 * steps:
        r.warn("outline.md: %d of the %d steps in this plan are someone saying something. That can "
               "be right, but danger and cost are usually shown by what is done" % (spoken, steps))
    for risk, where in risks.items():
        if len(where) > 1:
            r.warn("outline.md: scenes %s have the same 'At risk'. What can be lost should grow "
                   "from scene to scene" % ", ".join(str(n) for n in where))


def check_cast(r, numbers, who_by_scene, wants, characters):
    """Nobody arrives at the end, and nobody is there only for the plot."""
    if not numbers:
        return
    last = numbers[-1]
    earlier = [p for n in numbers[:-1] for p in who_by_scene.get(n, [])]
    for person in who_by_scene.get(last, []):
        if len(numbers) > 1 and not sf.matches(person, earlier):
            r.fail("outline.md: the last scene brings in '%s', who has not been in the story. "
                   "An ending is made from what is already there" % person)
    for card in characters or []:
        seen = [n for n in numbers if sf.matches(card, who_by_scene.get(n, []))]
        if not seen:
            r.warn("characters.md: %s has a card and is in no scene" % card)
        elif len(seen) == 1 and len(numbers) >= 4:
            r.warn("characters.md: %s is in scene %d only. Is this person there for the story, "
                   "or only to make one thing happen?" % (card, seen[0]))
    for n in numbers:
        who = who_by_scene.get(n, [])
        if len(who) >= 2:
            text = (wants.get(n) or "").lower()
            named = [p for p in who if re.sub(r"^the ", "", p.lower()).strip() in text]
            if len(named) < 2:
                r.warn("outline.md scene %d: 'Wants' should say, by name, what each person there "
                       "wants from the others" % n)


def check_names(folder, r, characters, settings):
    """Names a model reaches for by default (tools/defaults.txt)."""
    common = default_names()
    if not common:
        return
    asked = (sf.read(folder / "prompt.md") or "").lower()
    for label, names in (("characters.md", characters), ("settings.md", settings)):
        for name in names or []:
            for word in sf.WORD.findall(name.lower()):
                if word in common and word not in asked:
                    r.warn("%s: '%s' is a name stories written by a model use far too often, and "
                           "the request does not ask for it. Choose another" % (label, word.capitalize()))


def check_scope(r, length, threads, characters, settings):
    """Kowal's rule of thumb for how much room a cast and its places need."""
    if not length or not characters or not settings:
        return
    needed = (len(characters) + len(settings)) * WORDS_PER_PERSON_OR_PLACE * threads
    if length < 0.4 * needed:
        r.warn("scope: %d people and %d places with %d thread%s usually need about %d words, and this "
               "story has %d. Cut or merge a person or a place, or the scenes will be thin"
               % (len(characters), len(settings), threads, "" if threads == 1 else "s", needed, length))
    if len(characters) > 5:
        r.warn("scope: %d people have cards; past four or five it is rarely a short story"
               % len(characters))


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    folder = Path(argv[1])
    if not folder.is_dir():
        print("No such folder: %s" % folder)
        return 2
    if "references" in sf.progress(folder):
        # After stage 6 the cards describe the finished page for whoever draws it: they are
        # longer than a planning card, they include people who only stand on a stair, and the
        # premise still gives the length the plan set out with. None of that is a fault.
        print("RESULT pass (the story is finished and its cards describe the page; "
              "the plan is not checked again)")
        return 0
    r = Report()
    premise = check_premise(folder, r)
    length, threads, (shape, won, widens) = premise if premise else (None, 1, ([], None, None))
    characters = check_cards(folder / "bible" / "characters.md", "characters.md",
                             CHARACTER_FIELDS, CHARACTER_WORDS, r)
    settings = check_cards(folder / "bible" / "settings.md", "settings.md",
                           SETTING_FIELDS, SETTING_WORDS, r)
    check_scope(r, length, threads, characters, settings)
    check_names(folder, r, characters, settings)
    scene_numbers, who_by_scene = check_outline(folder, r, length, characters, settings, shape, won)
    if premise and scene_numbers:
        if widens is None or widens not in scene_numbers:
            r.fail("premise.md: 'Widens in' must begin with the number of the scene in which the "
                   "reader learns the story is larger than it looked")
        elif widens == min(scene_numbers) and len(scene_numbers) > 1:
            r.warn("premise.md: the story widens in its first scene. The size lands harder once "
                   "the reader has taken it for something smaller")
    check_world(folder, r, scene_numbers, who_by_scene)
    if r.fails:
        print("RESULT fail (%d to fix, %d to look at)" % (len(r.fails), len(r.warns)))
        return 1
    print("RESULT pass (%d to look at)" % len(r.warns))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
