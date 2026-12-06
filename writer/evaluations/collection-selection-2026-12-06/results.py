"""Package the fixed-manuscript comparison and verify every saved reading offline."""
import argparse
import re
import tempfile
from collections import Counter
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

import trial
from book_preference import compare_books
from compare import write_zip
from engine import digest, dump, read
from evidence_inventory import evidence_digest
from manuscript_audit import audit


def book(work, arm):
    folder = work / "audit" / arm / "books"
    results = read(folder / "results.json")
    orders = {}
    for order, row in results.items():
        key = read(folder / f"keys/{order}.json")
        facts = {}
        for category in ("repetitions", "setups"):
            facts[category] = sorted(sorted(key[n] for n in v["stories"]) for v in row[category])
        facts["misses"] = {key[n]: reason for n, reason in row["misses"].items()}
        orders[order] = facts
    for category in ("repetitions", "setups"):
        sets = [set(map(tuple, orders[o][category])) for o in ("forward", "reverse")]
        orders[category + "_both"] = sorted(map(list, sets[0] & sets[1]))
    return orders


def preferences(work, control, final, reference):
    folder = work / ("versus-" + control)
    pairs, key = read(folder / "pairs.json"), read(folder / "key.json")
    if set(pairs) != set(final) or set(key) != set(final):
        raise ValueError("Incomplete matched reading")
    identical = [p for p in final if final[p] == reference[p]]

    def count(reader, pids, trait=None):
        tallies = Counter()
        for p in pids:
            row = pairs[p][reader]
            label = row["traits"][trait] if trait else row["agreed"]
            result = "identical" if p in identical else key[p].get(label, "unresolved")
            tallies[result] += 1
        return {k: tallies[k] for k in ("candidate", control, "unresolved", "identical")}

    groups = {"all": final, "public": [p for p in final if p.startswith("s0-")],
              "direct": [p for p in final if not p.startswith("s0-")]}
    return {"identical": identical,
            "readers": {group: {r: count(r, pids) for r in ("plain", "judge")} for group, pids in groups.items()},
            "traits": {t: count("judge", final, t) for t in next(iter(pairs.values()))["judge"]["traits"]}}


def summarize(work):
    fields, old, _ = trial.inputs(work)
    result = {"prompts": len(fields), "finalists": sum(len(r["stories"]) for r in fields.values()),
              "books": {}, "preferences": {}, "choices": {}}
    current = read(work / "current/finished.json")
    for arm in ("current", "candidate", "cold"):
        result["books"][arm] = book(work, arm)
        if arm == "current":
            continue
        selected, decisions = read(work / arm / "finished.json"), read(work / arm / "decisions.json")
        if set(selected) != set(fields) or set(decisions) != set(fields):
            raise ValueError("Incomplete choices")
        for p, d in decisions.items():
            if (d["previous"] != old[p] or selected[p] != fields[p]["stories"][d["selected"]]
                    or digest(selected[p]) != d["sha256"]):
                raise ValueError("Chosen manuscript is outside the frozen field")
        result["choices"][arm] = {p: {"old": d["previous"], "new": d["selected"]}
                                   for p, d in decisions.items() if selected[p] != current[p]}
    final = read(work / "candidate/finished.json")
    for control in ("current", "plain"):
        result["preferences"][control] = preferences(work, control, final, read(work / control / "finished.json"))
    votes = read(work / "book-preference/results.json")
    result["book_preference"] = {o: read(work / f"book-preference/{o}-key.json").get(v["choice"], "same")
                                 for o, v in votes.items()}
    return result


def reading_copy(work):
    candidate = read(work / "candidate/finished.json")
    current = read(work / "current/finished.json")
    lines = ["# The twenty matched winners", "",
             "Each section starts with the original writing prompt. Identical manuscripts appear once.", ""]
    for p, prompt in trial.PROMPTS.items():
        lines.extend([f"## {p}", "", prompt, ""])
        if current[p] == candidate[p]:
            lines.extend(["### Both selectors", "", current[p], ""])
        else:
            lines.extend(["### Previous selector", "", current[p], "", "### Collection selector", "", candidate[p], ""])
    return "\n".join(lines)


def editorial_reading(work, alternate_history="Empty-history run"):
    names = {pid: title for title, pid in re.findall(r"\[([^\]\n]+)\]\(WINNERS.md#([^()]+)\)",
             (trial.PRIOR / "READINGS.md").read_text(encoding="utf8")) if pid in trial.PROMPTS}
    live = read(work / "candidate/decisions.json")
    notes = {}
    for arm in ("current", "candidate", "cold"):
        folder = work / "audit" / arm / "books"
        readings = read(folder / "results.json")
        notes[arm] = {}
        for order, row in readings.items():
            key = read(folder / f"keys/{order}.json")

            def decode(text):
                return re.sub(r"\bS\d+\b", lambda m: names[key[m[0]]] if m[0] in key else m[0], text)

            notes[arm][order] = {
                "turns": {key[k]: v for k, v in row["turns"].items()},
                "misses": {key[k]: decode(v) for k, v in row["misses"].items()},
                "pairs": {tuple(sorted(key[k] for k in item["stories"])): decode(item["reason"])
                          for item in row["repetitions"]},
                "habits": [decode(v) for v in row["habits"]],
            }
    out = ["# Reading the selected stories together", "",
           "These observations come from anonymous readings of the complete books. The plot descriptions in "
           "the table come from the forward presentation. The links open the corresponding manuscripts.", "",
           "| Prompt | Previous winner | New winner |", "|---|---|---|"]
    for pid in trial.PROMPTS:
        old = notes["current"]["forward"]["turns"][pid].replace("|", "\\|")
        new = notes["candidate"]["forward"]["turns"][pid].replace("|", "\\|")
        identical = live[pid]["previous"] == live[pid]["selected"]
        out.append(f"| [{names[pid]}](WINNERS.md#{pid}) | {old} | {'Same manuscript.' if identical else new} |")
    for arm, title in (("candidate", "New selector"), ("current", "Previous selector"), ("cold", alternate_history)):
        front, back = (notes[arm][o] for o in ("forward", "reverse"))
        pairs = sorted(front["pairs"].keys() & back["pairs"].keys())
        out += ["", f"## {title}", "", f"Both reading orders identified {len(pairs)} of the same plot pairs.", ""]
        for pair in pairs:
            a, b = pair
            out.append(f"- **{names[a]} and {names[b]}** — {front['pairs'][pair]}")
        out += ["", "### Other recurring habits", ""] + ["- " + h for h in front["habits"]]
        misses = front["misses"].keys() | back["misses"].keys()
        out += ["", "### Departures from the prompt", ""]
        if not misses:
            out.append("Neither reading flagged a manuscript.")
        for pid in sorted(misses):
            out.append(f"- **{names[pid]}** — " + front["misses"].get(pid, back["misses"].get(pid)))
    out += ["", "## Preference between the complete books", ""]
    for order, row in read(work / "book-preference/results.json").items():
        key = read(work / f"book-preference/{order}-key.json")
        labels = ", ".join(f"{k} = {v}" for k, v in key.items())
        out.extend([f"**{order.capitalize()} presentation** ({labels})", "", row["reason"], ""])
    return "\n".join(out)


def check_inputs():
    freeze = read(trial.ART / "freeze.json")
    files = {**freeze["files"], **read(trial.ART / "reader-freeze.json")}
    for name, sha in files.items():
        archived = trial.ART / ("acquisition-" + Path(name).name)
        if evidence_digest(archived if archived.is_file() else trial.ROOT / name) != sha:
            raise ValueError(f"Frozen file differs at {name}")
    pointer = freeze["baseline"]
    if evidence_digest(trial.ROOT / "writer" / pointer["evaluation"]) != pointer["sha256"]:
        raise ValueError("Baseline release differs")


def replay(work):
    with ZipFile(trial.ART / "readings.zip") as z:
        for entry in z.namelist():
            path = PurePosixPath(entry)
            if path.is_absolute() or ".." in path.parts or "\\" in entry or ":" in entry or path.suffix != ".json":
                raise ValueError("Invalid evidence path")
            dest = work.joinpath(*path.parts)
            dest.parent.mkdir(parents=True, exist_ok=True)
            with dest.open("xb") as f:
                f.write(z.read(entry))
    for stage in ("seed", "candidate", "cold"):
        trial.generate(stage, work, 4, False)
    if read(work / "seed.json") != read(trial.ART / "starter-shelf.json"):
        raise ValueError("The production starter shelf differs from the reading")
    for arm in ("current", "candidate", "cold"):
        audit(trial.PROMPTS, work, arm, "books", 2, False, check_setups=True)
    for control in ("current", "plain"):
        trial.compare(control, work, 2, False)
    compare_books(work, False)
    if (summarize(work) != read(trial.ART / "results.json")
            or reading_copy(work) != (trial.ART / "WINNERS.md").read_text(encoding="utf8")
            or editorial_reading(work) != (trial.ART / "READINGS.md").read_text(encoding="utf8")):
        raise ValueError("Replayed winners or readings differ")


if __name__ == "__main__":
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--replay", action="store_true")
    check_inputs()
    if args.parse_args().replay:
        with tempfile.TemporaryDirectory() as tmp:
            replay(Path(tmp))
        print("Replayed selections with both histories, individual ballots, and all complete-book readings.")
    else:
        work, art = trial.WORK, trial.ART
        dump(art / "results.json", summarize(work))
        from write import save_text
        save_text(art / "WINNERS.md", reading_copy(work))
        save_text(art / "READINGS.md", editorial_reading(work))
        sections = ("seed", "shared", "current", "candidate", "cold", "plain", "audit",
                    "versus-current", "versus-plain", "book-preference")
        entries = {p.relative_to(work).as_posix(): p.read_bytes() for section in sections
                   for p in (work / section).rglob("*.json")}
        entries["seed.json"] = (work / "seed.json").read_bytes()
        write_zip(art / "readings.zip", entries)
