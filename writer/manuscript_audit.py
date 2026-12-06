"""Read anonymous full draft slates and complete collections. Save the key separately."""
import json

from engine import READER_SYSTEM, call, digest, dump, parallel, read, story

SLATE = """Read these three complete stories written for the same prompt. For each, describe the invented predicament, the decisive action and the actual outcome. Which pairs could be retellings of the same underlying plot after characters and props are renamed? Count a pair only when its invented conflict and decisive action substantially coincide. A shared event or ending explicitly required by the prompt is insufficient. Which drafts materially lose a requirement, the promised form, or the distinctive experience? Give concrete reasons for each judgment. Preserve close distinctions. Return JSON with three fields: "turns" maps every supplied label to a short description, "repetitions" lists objects with "stories" (two distinct labels) and "reason", and "misses" maps only the affected labels to explanations. Use an empty list or object for none."""

COLLECTION = """Read the following collection of complete stories together. Each has its original prompt. For every story describe its invented conflict, decisive action and ending in a specific sentence. Compare those descriptions across the collection. Identify all pairs that use substantially the same invented predicament and decisive action, including when their props and genres differ. Name the choices and acknowledge meaningful differences. Shared elements required by both prompts do not qualify. Separately describe any recurring narrative habits (including displaced genres, voices or emotional endings) even when they fall short of a repeated plot. Identify material failures to deliver a prompt with reasons. Return JSON with "turns" (every label mapped to a sentence), "repetitions" (list of objects with "stories", a pair of distinct labels, and "reason"), "misses" (affected labels mapped to explanations) and "habits" (list of observations naming examples with their labels). Use empty lists or objects where appropriate."""


SETUPS = """Also list pairs that use substantially the same specific unrequested setup or backstory as a major part of the story, even when the decisive actions and outcomes differ. Look across the whole piece, including the cause of prior events. Count close variations on the same added emergency, relationship or solution. Exclude prompt requirements, incidental props and broad subjects. Report these under a fourth field named "setups", using the same pair-and-reason format as "repetitions"."""


def parse(raw, labels, collection, check_setups=False):
    row = json.loads(raw)
    expected = {"turns", "repetitions", "misses"} | ({"habits"} if collection else set())
    if check_setups:
        expected.add("setups")
    if not isinstance(row, dict) or set(row) != expected:
        raise ValueError("Reading fields differ")
    for name in ("turns", "misses"):
        group = row[name]
        if not isinstance(group, dict) or not set(group) <= labels:
            raise ValueError("Reading labels differ")
        if not all(isinstance(v, str) and v.strip() for v in group.values()):
            raise ValueError("Missing reasoning")
    if set(row["turns"]) != labels or not isinstance(row["repetitions"], list):
        raise ValueError("Incomplete reading")
    groups = ["repetitions", "setups"] if check_setups else ["repetitions"]
    for group in groups:
        if not isinstance(row[group], list):
            raise ValueError("Invalid pair list")
        validate_pairs(row[group], labels)
    if collection and (not isinstance(row["habits"], list)
                       or any(not isinstance(v, str) or not v.strip() for v in row["habits"])):
        raise ValueError("Invalid habits")
    return row


def validate_pairs(items, labels):
    pairs = set()
    for item in items:
        if not isinstance(item, dict) or set(item) != {"stories", "reason"}:
            raise ValueError("Invalid repetition judgment")
        names = item["stories"]
        if (not isinstance(names, list) or len(names) != 2 or len(set(names)) != 2
                or not set(names) <= labels or not isinstance(item["reason"], str) or not item["reason"].strip()):
            raise ValueError("Invalid pair")
        pair = tuple(sorted(names))
        if pair in pairs:
            raise ValueError("Duplicate pair")
        pairs.add(pair)


def audit(prompts, work, arm, kind, jobs, live, group_for=None, check_setups=False):
    directory = work / arm
    review = work / "audit" / arm / kind
    reader = read(directory / "models.json")["reader"]
    items = {}
    if kind == "slates":
        for pid, prompt in prompts.items():
            source = directory / group_for[pid] if group_for else directory
            drafts = {f"d{n}": story(read(source / "work/generation" / f"{pid}-draft-{n}.json")["raw"])
                      for n in (1, 2, 3)}
            items[pid] = {key: (prompt, value) for key, value in drafts.items()}
    else:
        winners = read(directory / "finished.json")
        if set(winners) != set(prompts):
            raise ValueError("Incomplete winner collection")
        items = {order: {p: (prompts[p], s) for p, s in winners.items()} for order in ("forward", "reverse")}

    def reading(unit):
        records = items[unit]
        ids = sorted(records, key=lambda key: digest("anonymous\n" + records[key][1]))
        key = {f"S{i:02d}": ident for i, ident in enumerate(ids, 1)}
        dump(review / "keys" / f"{unit}.json", key)
        order = list(key)
        if kind == "books":
            order.sort(key=lambda label: digest("book order\n" + records[key[label]][0]))
            if unit == "reverse":
                order.reverse()
        header = COLLECTION if kind == "books" else SLATE
        if check_setups:
            header += "\n" + SETUPS
        if kind == "slates":
            header += "\n\nWriting prompt\n" + prompts[unit]
        texts = [header]
        for label in order:
            prompt, manuscript = records[key[label]]
            if kind == "books":
                texts.append(f"{label}\nWriting prompt\n{prompt}\n\nComplete story\n{manuscript}")
            else:
                texts.append(f"Complete story {label}\n{manuscript}")
        return call(review / "raw" / f"{unit}.json", reader, "\n\n".join(texts), READER_SYSTEM,
                    lambda raw: parse(raw, set(key), kind == "books", check_setups), live)

    results = parallel("Anonymous manuscript readings", jobs, list(items), reading)
    dump(review / "results.json", results)



