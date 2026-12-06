"""Package the trial or reproduce its readings offline in an empty directory."""
import argparse
import tempfile
from collections import Counter
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

import read_together
import trial
from compare import write_zip
from engine import dump, read
from evidence_inventory import evidence_digest
from write import save_text

ART = trial.ART
ARMS = ("candidate", "released", "plain")


def tally(keys, values):
    counts = Counter(values)
    return {k: counts.get(k, 0) for k in keys}


def summarize(work):
    result = {"preferences": {}, "slates": {}, "collections": {}}
    for control in ("released", "plain"):
        folder = work / ("versus-" + control)
        results, key = read(folder / "pairs.json"), read(folder / "key.json")
        assert set(results) == set(key) == set(trial.PROMPTS)
        candidate_text = read(work / "candidate" / "finished.json")
        control_text = read(work / control / "finished.json")
        identical = {p for p in results if candidate_text[p] == control_text[p]}

        def preference(pid, label):
            return "unresolved" if pid in identical else key[pid].get(label, "unresolved")

        labels = ("candidate", control, "unresolved")
        groups = {"all": list(results), "public": [p for p in results if p.startswith("s0-")],
                  "direct": [p for p in results if not p.startswith("s0-")]}
        groups.update(getattr(trial, "GROUPS", {}))
        stats = {}
        for group, pids in groups.items():
            stats[group] = {
                reader: tally(labels, (preference(p, results[p][reader]["agreed"]) for p in pids))
                for reader in ("plain", "judge")
            }
        stats["traits"] = {
            name: tally(labels, (preference(p, results[p]["judge"]["traits"][name]) for p in results))
            for name in next(iter(results.values()))["judge"]["traits"]
        }
        if identical:
            stats["identical_manuscripts"] = sorted(identical)
        result["preferences"][control] = stats

    for arm in ARMS[:2]:
        folder = work / "audit" / arm
        slates = read(folder / "slates/results.json")
        assert set(slates) == set(trial.PROMPTS)
        result["slates"][arm] = {
            "initial_drafts": 3 * len(slates),
            "possible_pairs": 3 * len(slates),
            "repeated_pairs": sum(len(v["repetitions"]) for v in slates.values()),
            "slates_with_repetitions": [p for p, v in slates.items() if v["repetitions"]],
            "prompt_misses": sum(len(v["misses"]) for v in slates.values()),
        }
        if all("setups" in row for row in slates.values()):
            counts = result["slates"][arm]
            counts["shared_setup_pairs"] = sum(len(row["setups"]) for row in slates.values())
            counts["by_prompt"] = {pid: {key: len(row[key]) for key in ("repetitions", "setups", "misses")}
                                   for pid, row in slates.items()}
        books = read(folder / "books/results.json")
        sets = []
        result["collections"][arm] = {}
        for order in ("forward", "reverse"):
            row = books[order]
            key = read(folder / f"books/keys/{order}.json")
            pairs = sorted(sorted(key[name] for name in r["stories"]) for r in row["repetitions"])
            sets.append(set(map(tuple, pairs)))
            result["collections"][arm][order] = {"repeated_pairs": pairs,
                                                "prompt_misses": sorted(key[n] for n in row["misses"])}
            if "setups" in row:
                result["collections"][arm][order]["shared_setup_pairs"] = sorted(
                    sorted(key[name] for name in r["stories"]) for r in row["setups"])
        result["collections"][arm]["pairs_in_both_orders"] = sorted(map(list, sets[0] & sets[1]))
    return result


def reading_copy(work):
    stories = {arm: read(work / arm / "finished.json") for arm in ARMS[:2]}
    lines = ["# The matched winners", "",
             "Each entry gives the full prompt and the two manuscripts that survived their own "
             "Writer’s selection and repair. The independent readers received anonymous copies.", ""]
    for pid, prompt in trial.PROMPTS.items():
        lines.extend([f"## {pid}", "", prompt, ""])
        for arm, heading in (("released", "Previous Writer"), ("candidate", "Writer with distinct plots")):
            lines.extend([f"### {heading}", "", stories[arm][pid], ""])
    return "\n".join(lines)


def replay(folder):
    trial.WORK = read_together.WORK = folder
    if hasattr(trial, "study"):
        trial.study.work = folder
    with ZipFile(ART / "readings.zip") as bundle:
        for name in bundle.namelist():
            path = PurePosixPath(name)
            if (path.is_absolute() or ".." in path.parts or ":" in name or "\\" in name
                    or len(path.parts) < 2 or path.suffix != ".json"):
                raise ValueError(f"Invalid evidence file {name}")
            dest = folder.joinpath(*path.parts)
            dest.parent.mkdir(parents=True, exist_ok=True)
            with dest.open("xb") as f:
                f.write(bundle.read(name))
    for arm in ARMS:
        trial.generate(arm, 3, False)
    for control in ("plain", "released"):
        trial.compare(control, 2, False)
    for arm in ARMS[:2]:
        for kind in ("slates", "books"):
            read_together.audit(arm, kind, 2, False)
    if read(ART / "results.json") != summarize(folder):
        raise ValueError("The saved results differ from offline replay")
    if (ART / "WINNERS.md").read_text(encoding="utf-8") != reading_copy(folder):
        raise ValueError("The reading copy differs from the selected manuscripts")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    freeze = read(ART / "freeze.json")
    for name, expected in freeze["files"].items():
        historical = ART / ("acquisition-" + Path(name).name)
        source = historical if historical.is_file() else ART.parents[2] / name
        if evidence_digest(source) != expected:
            raise ValueError(f"Frozen input changed at {name}")
    if args.replay:
        with tempfile.TemporaryDirectory() as folder:
            replay(Path(folder))
        print("Replayed all three Writers/controls, both comparisons and the anonymous manuscript readings.")
    else:
        result = summarize(trial.WORK)
        dump(ART / "results.json", result)
        save_text(ART / "WINNERS.md", reading_copy(trial.WORK))
        entries = {p.relative_to(trial.WORK).as_posix(): p.read_bytes()
                   for sub in (*ARMS, "audit", "versus-plain", "versus-released")
                   for p in (trial.WORK / sub).rglob("*.json")
                   if "attempts" not in p.parts or hasattr(trial, "study")}
        write_zip(ART / "readings.zip", entries)

