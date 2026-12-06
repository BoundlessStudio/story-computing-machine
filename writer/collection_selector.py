"""Choose from the existing finalists in the context of recently selected stories."""
import json
from itertools import combinations

from engine import READER_SYSTEM, call, digest, dump, parallel, read, story
from flow import pair_ballots

MODE = "collection-selection"
WINDOW = 20
CARD = """Read this complete story against its writing prompt. Describe the specific invented narrative, including how any apparent joke or mystery actually develops. In "given" describe what the author explicitly asked for. In "predicament" identify the added situation that drives the story. In "action" name the decisive act and how it works. In "outcome" give the ending, who benefits or pays, and its emotional effect. In "experience" describe what takes up the reader's attention through the middle and climax. Be specific enough to compare this story with another after renaming the props. In "failure" state a material contradiction, departure from the requested experience, or serious break in narrative sense only if supported by the manuscript. Accept reasonable implications and inventions. Use an empty string when there is no material failure. Return one JSON object containing exactly those six string fields."""
COMPARE = """You are reading for someone who has just finished the stories on the shelf. Judge every option separately against each shelf story, using the original prompts and the accounts of what happens. Which invented conflicts, decisive actions or emotional payoffs would make the reader feel that they are being told the same story again?

Use "close" when the specific added predicament and the decisive response or ending would still be recognizably the same after renaming people, technology, and scenery. Use "familiar" when the main narrative takes a substantially similar unrequested route through several concrete beats even though the final act differs. Notice characters, relationships, the kind of experience that takes over from the prompt and the actual mechanism of resolution. A subject, genre, setting, emotion, stylistic tic, or the single word "rescue" is insufficient. Give each overlap a concrete reason naming both stories' invented beats. Exclude overlaps dictated by the current prompt; where the prompt requires a rescue, compare the particular trouble and solution the writer added. Judge every option by the same standard. Return a JSON object keyed by every option label. Its value is a list of objects with "shelf", "level" and "reason". Give one entry per relevant shelf label, and an empty list for none."""


def prompt_key(prompt):
    return digest(" ".join(prompt.split()))


def parse_card(raw):
    row = json.loads(raw)
    required = {"given", "predicament", "action", "outcome", "experience", "failure"}
    if (not isinstance(row, dict) or set(row) != required
            or any(not isinstance(v, str) or (k != "failure" and not v.strip()) for k, v in row.items())):
        raise ValueError("Invalid manuscript description")
    return row


def describe(prompt, manuscript, cache, reader, live):
    message = f"{CARD}\n\nWriting prompt\n{prompt}\n\nComplete story\n{manuscript}"
    return call(cache / "cards" / (digest(message) + ".json"), reader, message, READER_SYSTEM, parse_card, live)


def load_rosters(prompts, winners, selection, cache):
    """Replace the elected draft with its exact final text, preserving every rival."""
    record = read(selection / "selection.json")
    fields, incumbents = {}, {}
    for pid, prompt in prompts.items():
        old = record["selected"][pid]
        drafts = {}
        for label, expected in record["rosters"][pid].items():
            if not (label.startswith("d") and label[1:].isdigit()):
                raise ValueError("Invalid finalist")
            raw = story(read(cache / "generation" / f"{pid}-draft-{label[1:]}.json")["raw"])
            if digest(raw) != expected:
                raise ValueError(f"Finalist differs from its ballot for {pid} {label}")
            drafts[label] = raw
        if digest(drafts[old["draft"]]) != old["sha256"]:
            raise ValueError("Selected draft differs from its ballot")
        drafts[old["draft"]] = winners[pid]
        fields[pid] = {"prompt": prompt, "stories": drafts}
        incumbents[pid] = old["draft"]
    return fields, incumbents


def prepare(fields, folder, recipe, models, jobs, live):
    keys = [(pid, label) for pid, row in fields.items() for label in row["stories"]]
    cards = parallel("Reading finalists", jobs, keys,
                     lambda k: describe(fields[k[0]]["prompt"], fields[k[0]]["stories"][k[1]],
                                        folder, models["reader"], live))
    votes = pair_ballots(fields, folder / "quality", recipe["reader_provider"], jobs, live)
    return cards, votes


def parse_overlaps(raw, options, shelf):
    row = json.loads(raw)
    if not isinstance(row, dict) or set(row) != set(options):
        raise ValueError("Missing option in collection reading")
    for items in row.values():
        if not isinstance(items, list):
            raise ValueError("Invalid overlap list")
        seen = set()
        for item in items:
            if (not isinstance(item, dict) or set(item) != {"shelf", "level", "reason"}
                    or not isinstance(item["shelf"], str) or item["shelf"] not in shelf or item["shelf"] in seen
                    or item["level"] not in ("close", "familiar")
                    or not isinstance(item["reason"], str) or not item["reason"].strip()):
                raise ValueError("Invalid cross-story comparison")
            seen.add(item["shelf"])
    return row


def overlaps(prompt, cards, history, folder, reader, live):
    order = sorted(cards, key=lambda label: digest(json.dumps(cards[label], sort_keys=True)))
    aliases = {f"M{i:02d}": label for i, label in enumerate(order, 1)}
    shelf = {f"H{i:02d}": row for i, row in enumerate(history, 1)}
    if not shelf:
        return {label: [] for label in cards}
    payload = {"shelf": {k: {"prompt": r["prompt"], "story": r["card"]} for k, r in shelf.items()},
               "current_prompt": prompt, "options": {a: cards[k] for a, k in aliases.items()}}
    message = COMPARE + "\n\n" + json.dumps(payload, ensure_ascii=False)
    raw = call(folder / "overlaps" / (digest(message) + ".json"), reader, message, READER_SYSTEM,
               lambda raw: parse_overlaps(raw, aliases, shelf), live)
    return {aliases[a]: [{**item, "shelf": shelf[item["shelf"]]["key"]} for item in items]
            for a, items in raw.items()}


def choose(pid, cards, matches, votes, incumbent):
    # Protect prompt fidelity, then compare how much ground the options repeat.
    def repetition(label):
        hits = matches[label]
        close = sum(h["level"] == "close" for h in hits)
        return bool(cards[label]["failure"].strip()), 3 * close + len(hits) - close

    best = min(map(repetition, cards))
    eligible = [k for k in cards if repetition(k) == best]
    if incumbent in eligible:
        return incumbent
    wins = {k: 0 for k in eligible}
    for slot, (a, b) in enumerate(combinations(sorted(cards), 2)):
        if a not in wins or b not in wins:
            continue
        for order in (1, 2):
            vote = votes["plain", pid, slot, order]
            if vote["eligible"]:
                wins[vote["candidate"]] += 1
    return min(eligible, key=lambda k: (-wins[k], digest(pid + "\n" + k)))


def select(fields, incumbents, cards, votes, history, folder, models, live, picker=choose):
    shelf = list(history)
    selected, entries, decisions = {}, [], {}
    for pid, row in fields.items():
        prompt = row["prompt"]
        key = prompt_key(prompt)
        available = [entry for entry in shelf if entry["key"] != key][-WINDOW:]
        options = {label: cards[pid, label] for label in row["stories"]}
        matches = overlaps(prompt, options, available, folder, models["reader"], live)
        label = picker(pid, options, matches, votes, incumbents[pid])
        selected[pid] = row["stories"][label]
        entry = {"key": key, "prompt": prompt, "sha256": digest(selected[pid]), "card": options[label]}
        shelf = available + [entry]
        entries.append(entry)
        decisions[pid] = {"previous": incumbents[pid], "selected": label, "sha256": entry["sha256"],
                          "shelf": [r["key"] for r in available], "overlaps": matches,
                          "failures": {k: v["failure"] for k, v in options.items() if v["failure"]}}
    dump(folder / "decisions.json", decisions)
    return selected, entries
