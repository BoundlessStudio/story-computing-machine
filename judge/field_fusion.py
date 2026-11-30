"""Combine the trained full-field ranking and two independently read elimination brackets."""

import argparse
from collections import Counter
from statistics import mean

import top1
from rank_data import ART, HERE, draw
from rank_eval import interval, paired
from rank_model import load_features, ordered
from top1 import read
from top1_sample import dump
from writer_judge import file_digest, load_release

OUT = ART / "field-fusion"
WEIGHTS = (0.0, 0.25, 0.5, 0.75, 1.0)


def percentile(values):
    return {
        c: sum(1 if other < v else 0.5 if other == v else 0 for k, other in values.items() if k != c)
        / (len(values) - 1)
        for c, v in values.items()
    }


def bracket_rounds(manifest, directory):
    state = top1.initial_state(manifest)
    scores = {arm: {p: {} for p in fields} for arm, fields in state.items()}
    last = Counter()
    ids = set()
    rnd = 1
    cfg = read(directory / "reader-settings.json")
    while tasks := top1.matches(state, rnd):
        votes = top1.votes_from_files(directory / "ballots" / f"round-{rnd}", tasks, cfg, request_ids=ids)
        for t in tasks:
            if t["order"] != 1:
                continue
            arm, p = t["arm"], t["pid"]
            winner = votes[top1.task_key(t)]["candidate"]
            loser = next(c for c in t["sides"] if c != winner)
            scores[arm][p][loser] = rnd
            last[arm, p] = rnd
        state, _ = top1.advance(state, tasks, votes)
        rnd += 1
    for arm, fields in state.items():
        for p, winners in fields.items():
            ((c, _),) = winners
            scores[arm][p][c] = last[arm, p] + 1
    return scores


def evaluate(split):
    spec = load_release(ART / "frozen.json")
    manifest = read(ART / split / "manifest.json")
    features = load_features(split)
    ranks = bracket_rounds(manifest, ART / "astra" / split)
    cases = []
    for r in manifest["prompts"]:
        p = r["prompt_id"]
        hashes = {c["id"]: c["sha256"] for c in r["candidates"]}
        gold = min(r["candidates"], key=lambda c: c["rank"])["id"]
        learned, scores = ordered(features[p], spec["reader"]["field"]["model"], hashes)
        field = percentile(scores)
        brackets = {a: percentile(ranks[a][p]) for a in top1.ARMS}
        predictions = {a: {"choice": max(ranks[a][p], key=ranks[a][p].get)} for a in top1.ARMS}
        predictions["trained"] = {"choice": learned[0], "order": learned}
        for w in WEIGHTS:
            combined = {c: (1 - w) * field[c] + w * mean(g[c] for g in brackets.values()) for c in field}
            order = sorted(combined, key=lambda c: (-combined[c], -scores[c], draw("score-tie", hashes[c])))
            predictions[str(w)] = {"choice": order[0], "order": order}
        cases.append({"prompt_id": p, "preferred": gold, "predictions": predictions})

    def metrics(name):
        correct = [r["predictions"][name]["choice"] == r["preferred"] for r in cases]
        return {
            "forced": interval(correct),
            "mrr": mean(1 / (r["predictions"][name]["order"].index(r["preferred"]) + 1) for r in cases)
            if name not in top1.ARMS
            else None,
            "fold_correct": [
                sum(ok for ok, r in zip(correct, cases) if int(draw("fusion-fold", r["prompt_id"]), 16) % 5 == k)
                for k in range(5)
            ],
        }

    all_stats = {n: metrics(n) for n in ("trained", *top1.ARMS, *map(str, WEIGHTS))}
    if split == "tune":
        w = max(WEIGHTS, key=lambda w: (all_stats[str(w)]["forced"]["correct"], all_stats[str(w)]["mrr"], -w))
        best = max(("trained", *top1.ARMS), key=lambda n: all_stats[n]["forced"]["correct"])
        fit = all_stats[str(w)]
        wins = sum(a >= b for a, b in zip(fit["fold_correct"], all_stats[best]["fold_correct"]))
        advance = fit["forced"]["correct"] >= all_stats[best]["forced"]["correct"] + 3 and wins >= 3
        dump(
            OUT / "decision.json",
            {
                "weight": w,
                "standalone": best,
                "advance": advance,
                "folds_at_least_as_good": wins,
                "implementation_sha256": file_digest(HERE / "field_fusion.py"),
                "protocol_sha256": file_digest(ART / "FIELD-FUSION.md"),
            },
        )
    else:
        decision = read(OUT / "decision.json")
        w = decision["weight"]
        best = decision["standalone"]
    chosen = str(w)
    dump(OUT / split / "predictions.json", cases)
    dump(
        OUT / split / "metrics.json",
        {
            "selected": chosen,
            "readers": all_stats,
            "paired": {a: paired(cases, chosen, a) for a in ("trained", *top1.ARMS)},
        },
    )
    print(
        split,
        {n: m["forced"]["correct"] for n, m in all_stats.items()},
        "selected",
        chosen,
        read(OUT / "decision.json")["advance"],
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split")
    evaluate(parser.parse_args().split)
