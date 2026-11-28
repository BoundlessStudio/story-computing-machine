"""Replay raw ballots and score the frozen Judge, its ablations and both incumbent readers."""

import argparse
from contextlib import redirect_stdout
import io
import math
from statistics import mean

import numpy as np

import top1
from field_reader import replay_evidence
from rank_data import ART, HERE, WORK
from rank_model import local_scores, local_vectors, vectors
from rank_pairs import check_inputs, legacy
from rank_policy import apply_incumbent, verdict
from top1 import ARMS, read, wilson
from top1_sample import dump
from writer_judge import file_digest, load_release


def interval(hits):
    n = len(hits)
    k = sum(hits)
    return {"correct": k, "n": n, "rate": k / n if n else None, "wilson95": list(wilson(k, n)) if n else None}


def paired(records, a, b):
    cases = [
        (r["predictions"][a]["choice"] == r["preferred"], r["predictions"][b]["choice"] == r["preferred"])
        for r in records
        if r["preferred"] is not None
    ]
    if not cases:
        return {"n": 0}
    both, left, right, neither = [
        cases.count(x) for x in ((True, True), (True, False), (False, True), (False, False))
    ]
    diff = left + right
    p = min(1.0, 2 * sum(math.comb(diff, i) for i in range(min(left, right) + 1)) / 2**diff)
    delta = np.array([int(x) - int(y) for x, y in cases])
    rng = np.random.default_rng(2048)
    samples = delta[rng.integers(0, len(delta), (6000, len(delta)))].mean(axis=1)
    return {
        "n": len(cases),
        "both": both,
        "first_only": left,
        "second_only": right,
        "neither": neither,
        "delta": float(delta.mean()),
        "bootstrap95": np.quantile(samples, [0.025, 0.975]).tolist(),
        "exact_mcnemar_p": p,
    }


def summarize(records, name):
    decisive = [r for r in records if r["preferred"] is not None]
    ties = [r for r in records if r["preferred"] is None]
    choices = [(r["predictions"][name], r["preferred"]) for r in decisive]
    accepted = [pred["recommended"] == gold for pred, gold in choices if pred["recommended"] is not None]
    ranks = [pred["order"].index(gold) + 1 for pred, gold in choices if "order" in pred]
    order_stable = [r["predictions"][name]["stable"] for r in records if "stable" in r["predictions"][name]]

    def mean_field(key):
        values = [r["predictions"][name][key] for r in decisive if r["predictions"][name].get(key) is not None]
        return mean(values) if values else None

    return {
        "forced": interval([pred["choice"] == gold for pred, gold in choices]),
        "accepted_decisive": interval(accepted),
        "coverage": len(accepted) / len(decisive) if decisive else None,
        "human_ties": len(ties),
        "abstained_on_ties": sum(r["predictions"][name]["recommended"] is None for r in ties),
        "mrr": mean(1 / r for r in ranks) if ranks else None,
        "gold_in_first_two": sum(x <= 2 for x in ranks) if ranks else None,
        "both_orders_same": interval(order_stable) if order_stable else None,
        "within_field_concordance": mean_field("concordance"),
        "near_or_later_concordance": mean_field("near_or_later"),
    }


def concordance(ranking, rows):
    places = {c: i for i, c in enumerate(ranking)}
    comparisons = [(a, b) for a in rows for b in rows if a["votes"] > b["votes"]]

    def agree(pairs):
        return mean(places[a["id"]] < places[b["id"]] for a, b in pairs) if pairs else None

    return {
        "concordance": agree(comparisons),
        "near_or_later": agree([(a, b) for a, b in comparisons if a["created_utc"] >= b["created_utc"] - 3600]),
    }


def read_evidence(split, source):
    directory = ART / split
    out = ART / "astra" / split
    manifest = read(directory / "manifest.json")
    records = manifest["prompts"]
    if not records:
        raise ValueError("No eligible evaluation prompts")
    field_settings = read(out / "field-settings.json")
    baseline_settings = read(out / "reader-settings.json")
    from reader_backend import CODEX_MODEL

    if any(s.get("provider") != "astra" or s["model"] != CODEX_MODEL for s in (field_settings, baseline_settings)):
        raise ValueError("Mismatched reader tracks")
    if field_settings["reader"] != (HERE / "field-reader.md").read_text(encoding="utf-8") or baseline_settings[
        "readers"
    ] != {a: (HERE / f).read_text(encoding="utf-8") for a, f in ARMS.items()}:
        raise ValueError("Archived reader instructions differ from the frozen comparison")
    is_field = "candidates" in records[0]
    payload = read(WORK / split / "payloads.json") if source else None
    if is_field:
        keys = {r["prompt_id"]: {c["id"]: c["sha256"] for c in r["candidates"]} for r in records}
        if payload is not None:
            top1.check_payload(manifest, payload)
        with redirect_stdout(io.StringIO()):
            raw = top1.evaluate(
                out,
                WORK / split / "payloads.json" if source else None,
                False,
                1,
                manifest_path=directory / "manifest.json",
            )
        baselines = {
            r["prompt_id"]: {
                a: {"choice": r[a]["champion"], "recommended": r[a]["champion"] if r[a]["confirmed"] else None}
                for a in ARMS
            }
            for r in raw["per_prompt"]
        }
    else:
        keys = {r["prompt_id"]: r["candidate_sha256"] for r in records}
        if payload is not None:
            check_inputs(records, payload)
        skeleton = {p: {"stories": dict.fromkeys(cs)} for p, cs in keys.items()}
        raw = legacy(out, payload or skeleton, False, 1, "astra", verify_text=source)
        baselines = {
            p: {
                a: {
                    "choice": s["choice"],
                    "recommended": s["choice"] if s["accepted"] else None,
                    "reverse": s["reverse"],
                    "stable": s["choice"] == s["reverse"],
                }
                for a, s in arms.items()
            }
            for p, arms in raw.items()
        }
    history = replay_evidence(keys, out, payload)
    if payload is not None:
        text, semantic = local_scores(split, payload)
    else:
        text, semantic = (read(directory / f"{k}-scores.json") for k in ("text", "semantic"))
    for p, cs in keys.items():
        if set(text[p]) != set(cs) or set(semantic[p]) != set(cs):
            raise ValueError(f"Text scores do not match the archived candidate IDs for {p}")
    return records, keys, history, baselines, local_vectors(text, semantic), vectors(history, text, semantic)


def score_split(split, source=False):
    spec = load_release(ART / "frozen.json")
    records, keys, history, baselines, local, full = read_evidence(split, source)
    observations = []
    for r in records:
        p = r["prompt_id"]
        hashes = keys[p]
        field = "candidates" in r
        gold = min(r["candidates"], key=lambda c: c["rank"])["id"] if field else r["preferred"]
        context = "field" if field else "pair"
        predictions = {}
        for mode, features, h in (("local", local, None), ("reader", full, history[p])):
            config = spec[mode][context]
            result = verdict(
                {c: features[p][c] for c in sorted(hashes)}, hashes, h, config["model"], config["calibration"]
            )
            if context == "pair" and h:
                choices = [min(h, key=lambda c: h[c][0]["orders"][i]["rank"]) for i in range(2)]
                result["reader_choices"] = choices
                result["stable"] = choices[0] == choices[1]
            predictions["learned" if mode == "reader" else mode] = result
        predictions.update(baselines[p])
        selected = dict(predictions["learned"])
        if arm := spec["reader"][context].get("incumbent"):
            baseline = baselines[p][arm]
            apply_incumbent(selected, baseline["choice"], baseline["recommended"] is not None)
        predictions["selected"] = selected
        if field:
            for name in ("local", "learned", "selected"):
                predictions[name].update(concordance(predictions[name]["order"], r["candidates"]))
        strata = []
        if field:
            candidates = sorted(r["candidates"], key=lambda c: c["rank"])
            winner = candidates[0]
            first = min(c["created_utc"] for c in candidates)
            strata = [
                "3–5 stories" if len(hashes) <= 5 else "6–10 stories" if len(hashes) <= 10 else "11+ stories",
                "winner arrived earliest" if winner["created_utc"] == first else "winner arrived later",
                "lead at least twofold"
                if winner["votes"] >= 2 * max(1, candidates[1]["votes"])
                else "lead below twofold",
            ]
        observations.append(
            {
                "prompt_id": p,
                "candidates": len(hashes),
                "preferred": gold,
                "source_label": r.get("label"),
                "strata": strata,
                "predictions": predictions,
            }
        )
    names = ("selected", "learned", "local", *ARMS)
    summary = {
        "population": split,
        "prompts": len(records),
        "freeze_sha256": file_digest(ART / "frozen.json"),
        "chance_rate": mean(1 / r["candidates"] for r in observations if r["preferred"] is not None),
        "readers": {a: summarize(observations, a) for a in names},
        "paired": {f"selected_vs_{a}": paired(observations, "selected", a) for a in ("local", *ARMS)},
    }
    summary["strata"] = {
        label: {
            a: interval(
                [r["predictions"][a]["choice"] == r["preferred"] for r in observations if label in r["strata"]]
            )
            for a in ("selected", "judge", "plain")
        }
        for label in sorted({v for r in observations for v in r["strata"]})
    }
    accepted = [r for r in observations if r["predictions"]["selected"]["recommended"] is not None]
    summary["accepted_paired"] = {arm: paired(accepted, "selected", arm) for arm in ARMS}
    dump(ART / split / "predictions.json", observations)
    dump(ART / split / "metrics.json", summary)
    print(
        split,
        {
            a: (
                v["forced"]["correct"],
                v["forced"]["n"],
                v["accepted_decisive"]["correct"],
                v["accepted_decisive"]["n"],
            )
            for a, v in summary["readers"].items()
        },
        flush=True,
    )
    return summary


def checksum(verify=False):
    path = ART / "EVIDENCE.sha256"
    files = sorted(
        f
        for f in ART.rglob("*")
        if f.is_file()
        and not any(part.startswith(".pending") for part in f.parts)
        and f.suffix in (".json", ".md", ".npz")
        and f.name != "REPORT.md"
        and not ("personal" in f.parts and f.name.startswith("human-"))
    )
    value = "".join(f"{file_digest(f)}  {f.relative_to(ART).as_posix()}\n" for f in files)
    if path.exists() or verify:
        if path.read_text(encoding="utf-8") != value:
            raise ValueError("The evidence inventory or its checksums differ")
    else:
        path.write_text(value, encoding="utf-8", newline="\n")
    print("Verified files" if verify else "Sealed files", len(files))


def opus_partial():
    """Describe only prompts whose complete bracket can be reconstructed after the provider stopped."""
    directory = ART / "tune"
    payload = read(WORK / "tune" / "payloads.json")
    settings = read(directory / "reader-settings.json")
    manifest = read(directory / "manifest.json")
    votes = {}
    schedule = {}
    counts = {}
    seen = set()
    for folder in sorted((directory / "ballots").glob("round-*")):
        rnd = int(folder.name.split("-")[-1])
        tasks = [t for f in sorted(folder.glob("batch-*.json")) for t in read(f)["tasks"]]
        schedule[rnd] = {top1.task_key(t): t for t in tasks}
        votes[rnd] = top1.votes_from_files(folder, tasks, settings, payload, seen)
        counts[rnd] = {"batches": len(list(folder.glob("batch-*.json"))), "ballots": len(tasks)}
    completed = {a: {} for a in ARMS}
    for field in manifest["prompts"]:
        pid = field["prompt_id"]
        gold = min(field["candidates"], key=lambda c: c["rank"])["id"]
        for arm in ARMS:
            state = {arm: {pid: [(c, True) for c in field["bracket"]]}}
            rnd = 1
            while tasks := top1.matches(state, rnd):
                if any(top1.task_key(t) not in votes.get(rnd, {}) for t in tasks):
                    break
                if any(schedule[rnd][top1.task_key(t)] != t for t in tasks):
                    raise ValueError("Partial bracket assignments disagree")
                state, _ = top1.advance(state, tasks, votes[rnd])
                rnd += 1
            else:
                ((champion, confirmed),) = state[arm][pid]
                completed[arm][pid] = {"choice": champion, "correct": champion == gold, "confirmed": confirmed}
    scores = {a: interval([r["correct"] for r in cases.values()]) for a, cases in completed.items()}
    dump(
        ART / "opus-development.json",
        {
            "scope": "Partial development only, with a nonrandom completion order.",
            "planned_prompts": len(manifest["prompts"]),
            "model": settings["model"],
            "round_counts": counts,
            "scores": scores,
            "complete_cases": completed,
        },
    )
    print("Opus complete development brackets", {a: (v["correct"], v["n"]) for a, v in scores.items()})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("population", help="confirm, confirm/top-two, confirm/matched, arena, seal, or verify")
    parser.add_argument(
        "--source", action="store_true", help="Also verify every request digest against the source text"
    )
    args = parser.parse_args()
    if args.population in ("seal", "verify"):
        checksum(args.population == "verify")
    elif args.population == "partial-opus":
        opus_partial()
    else:
        score_split(args.population, args.source)
