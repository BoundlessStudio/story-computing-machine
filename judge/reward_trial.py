"""Select a two-draft reward challenger on development voters and evaluate its frozen predictions."""

import argparse
import math
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from statistics import median

import numpy as np
from field_reader import replay_evidence
from rank_data import ART, DB, HERE, WORK, draw
from rank_eval import interval, paired, summarize
from rank_policy import order_check
from reward_reader import MODELS
from scipy.optimize import minimize_scalar
from scipy.special import expit
from top1 import read
from top1_sample import dump, normalized
from writer_judge import file_digest

OUT = ART / "reward-trial"
FINAL_SHARDS = {
    4: "2c50b4b3f6a5c02d660f5a70d5006332ddc00f5eb21f8e4d92bde3856647969b",
    5: "de59f74dce7477beaec55936b31a88537b93c5cbb4b483cfc6879a6862ce5e3b",
    6: "1a32a1c6934ebcaa3019643a08fb57563ee0a9be282d3222def3c572a49e9f4c",
}
SETS = (
    ("literary",),
    ("general",),
    ("literary", "general"),
    ("literary", "reader"),
    ("general", "reader"),
    ("literary", "general", "reader"),
)


def scale_fitted(margins):
    x = np.asarray(margins, dtype=float)
    if not x.size:
        raise ValueError("No decisive calibration rows")
    return float(
        minimize_scalar(
            lambda s: float(np.logaddexp(0.0, -s * x).sum()),
            bounds=(0.0, 20.0),
            method="bounded",
        ).x
    )


def controls():
    scales = {}
    for k in MODELS:
        study = read(OUT / "study-controls" / (k + ".json"))["scores"]
        differences = [
            abs(rows[a]["score"] - rows[b]["score"]) for rows in study.values() for a, b in [sorted(rows)]
        ]
        scales[k] = max(median(differences), 1e-6)
    return scales


def ballots(split, normalization, components):
    records = read(ART / split / "predictions.json")
    manifest = read(ART / split / "manifest.json")["prompts"]
    key = {r["prompt_id"]: r for r in manifest}
    if len(records) != len(key) or {r["prompt_id"] for r in records} != key.keys():
        raise ValueError("The incumbent replay must cover the full evaluation population")
    history = replay_evidence({p: r["candidate_sha256"] for p, r in key.items()}, ART / "astra" / split)
    raw = {k: read(OUT / split / (k + ".json")) for k in components if k in MODELS}
    for name, data in raw.items():
        if data["checkpoint"] != MODELS[name][1] or data["scores"].keys() != key.keys():
            raise ValueError("Scalar scores do not cover the blinded population at the pinned revision")
    rows = []
    for r in records:
        p = r["prompt_id"]
        source = key[p]
        a, b = sorted(source["candidate_sha256"])
        margins = {}
        for k, data in raw.items():
            scores = data["scores"][p]
            if (
                scores.keys() != source["candidate_sha256"].keys()
                or data["prompt_sha256"][p] != source["prompt_sha256"]
                or any(
                    scores[c]["story_sha256"] != source["candidate_sha256"][c]
                    or not math.isfinite(scores[c]["score"])
                    for c in (a, b)
                )
            ):
                raise ValueError("Reward score differs from the blinded inputs")
            margins[k] = (scores[a]["score"] - scores[b]["score"]) / normalization[k]
        prob = r["predictions"]["learned"]["reddit_probabilities"]
        margins["reader"] = math.log(max(prob[a], 1e-15) / max(prob[b], 1e-15))
        follows = {
            a: order_check(history[p], a, b)[0],
            b: order_check(history[p], b, a)[0],
        }
        original = r["predictions"]["selected"]
        rows.append(
            {
                "pid": p,
                "sides": [a, b],
                "margins": margins,
                "preferred": r["preferred"],
                "follows": follows,
                "old": original,
                "plain": r["predictions"]["plain"],
            }
        )
    return rows


def analyze(rows, parts, temperature=None, threshold=None):
    external = [k for k in parts if k != "reader"]
    margins = {}
    for r in rows:
        pooled = sum(r["margins"][k] for k in external) / len(external)
        margins[r["pid"]] = (pooled + r["margins"]["reader"]) / 2 if "reader" in parts else pooled
    labeled = [r for r in rows if r["preferred"]]

    def signed(r):
        return margins[r["pid"]] * (1 if r["preferred"] == r["sides"][0] else -1)

    if temperature is None:

        def fold(r):
            return int(draw("reward-temperature", r["pid"]), 16) % 5

        cross = {k: scale_fitted([signed(r) for r in labeled if fold(r) != k]) for k in range(5)}
        temps = {r["pid"]: cross[fold(r)] for r in rows}
        final_temp = scale_fitted([signed(r) for r in labeled])
    else:
        temps = {r["pid"]: temperature for r in rows}
        final_temp = temperature
    records = []
    for r in rows:
        p = r["pid"]
        a, b = r["sides"]
        m = margins[p]
        choice = (a if m > 0 else b) if m else min((a, b), key=lambda c: draw("reward-tie", p, c))
        confidence = float(expit(abs(m) * temps[p]))
        records.append(
            {
                "prompt_id": p,
                "preferred": r["preferred"],
                "predictions": {
                    "challenger": {
                        "choice": choice,
                        "margin": m,
                        "confidence": confidence,
                        "follows": r["follows"][choice],
                        "recommended": None,
                    },
                    "original": r["old"],
                    "plain": r["plain"],
                },
            }
        )
    if temperature is None:
        for t in (0.5, 0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95):
            selected = [
                r
                for r in records
                if r["preferred"]
                and r["predictions"]["challenger"]["confidence"] >= t
                and r["predictions"]["challenger"]["follows"]
            ]
            guard = interval([r["predictions"]["challenger"]["choice"] == r["preferred"] for r in selected])
            if guard["n"] >= 15 and guard["wilson95"][0] >= 0.65:
                threshold = t
                break
    for r in records:
        c = r["predictions"]["challenger"]
        if threshold is not None and c["confidence"] >= threshold and c["follows"]:
            c["recommended"] = c["choice"]
    logloss = float(np.mean([np.logaddexp(0.0, -signed(r) * temps[r["pid"]]) for r in labeled]))
    return {
        "parts": list(parts),
        "scale": final_temp,
        "threshold": threshold,
        "logloss": logloss,
        "challenger": summarize(records, "challenger"),
        "original": summarize(records, "original"),
        "paired": {a: paired(records, "challenger", a) for a in ("original", "plain")},
    }, records


def develop():
    normalization = controls()
    rows = ballots("arena", normalization, ("literary", "general", "reader"))
    candidates = {}
    for parts in SETS:
        name = "+".join(parts)
        candidates[name], records = analyze(rows, parts)
        dump(OUT / "development" / (name + ".json"), records)
    label = max(
        candidates,
        key=lambda n: (
            candidates[n]["challenger"]["forced"]["correct"],
            -candidates[n]["logloss"],
            -len(candidates[n]["parts"]),
        ),
    )

    # A selective-only challenger also has to qualify under the registered coverage and precision rules.
    def advances(record):
        new, old = record["challenger"], record["original"]
        x, y = new["accepted_decisive"], old["accepted_decisive"]
        return new["forced"]["correct"] >= old["forced"]["correct"] + 3 or (
            x["n"] >= y["n"] and x["correct"] > y["correct"] and x["wilson95"][0] >= 0.65
        )

    qualified = [n for n in candidates if advances(candidates[n])]
    if qualified:
        label = max(
            qualified,
            key=lambda n: (
                candidates[n]["challenger"]["forced"]["correct"],
                -candidates[n]["logloss"],
                -len(candidates[n]["parts"]),
            ),
        )
    decision = {
        "normalization": normalization,
        "selected": label,
        "advance": bool(qualified),
        "candidates": candidates,
    }
    dump(OUT / "development.json", decision)
    print(
        "Human development",
        [
            (
                n,
                r["challenger"]["forced"]["correct"],
                r["challenger"]["accepted_decisive"]["n"],
            )
            for n, r in candidates.items()
        ],
        "advance",
        decision["advance"],
        label,
        flush=True,
    )
    if qualified:
        selected = candidates[label]
        dump(
            OUT / "frozen.json",
            {
                "selected": label,
                "parts": selected["parts"],
                "scale": selected["scale"],
                "threshold": selected["threshold"],
                "normalization": normalization,
                "development_sha256": file_digest(OUT / "development.json"),
                "protocol_sha256": file_digest(ART / "REWARD-TRIAL.md"),
                "checkpoints": {k: v[1] for k, v in MODELS.items()},
                "runtime_files": {n: file_digest(HERE / n) for n in ("reward_reader.py", "reward_trial.py")},
            },
        )


def frozen_trial():
    spec = read(OUT / "frozen.json")
    for name, sha in spec["runtime_files"].items():
        if file_digest(HERE / name) != sha:
            raise ValueError("Reward model implementation differs from the freeze")
    if (
        spec["development_sha256"] != file_digest(OUT / "development.json")
        or spec["protocol_sha256"] != file_digest(ART / "REWARD-TRIAL.md")
        or spec["checkpoints"] != {k: v[1] for k, v in MODELS.items()}
    ):
        raise ValueError("Reward model trial evidence differs from the freeze")
    return spec


def evaluate(split):
    spec = frozen_trial()
    parts = spec["parts"]
    rows = ballots(split, spec["normalization"], parts)
    result, records = analyze(rows, parts, spec["scale"], spec["threshold"])
    result["frozen_sha256"] = file_digest(OUT / "frozen.json")
    dump(OUT / split / "predictions.json", records)
    dump(OUT / split / "metrics.json", result)
    print(
        split,
        result["challenger"]["forced"],
        result["challenger"]["accepted_decisive"],
        flush=True,
    )


def prepare_final():
    if not (OUT / "development.json").exists() or not (ART / "prompt-reader" / "screen.json").exists():
        raise ValueError("Complete both development screens before opening the final cohort")
    if not (OUT / "frozen.json").exists() and not read(ART / "prompt-reader" / "screen.json")["eligible"]:
        raise ValueError("No qualified challenger")
    if (OUT / "frozen.json").exists():
        frozen_trial()
    from rank_arena import REV, ROOT
    from rank_replication import eligible_rows, fetch

    with sqlite3.connect(DB) as con:
        titles = {r[0] for r in con.execute("SELECT title_key FROM source_titles")}
        stories = {r[0] for r in con.execute("SELECT DISTINCT sha FROM fingerprints")}
    sessions = set()
    for previous in ("arena", "arena-replication"):
        titles.update(normalized(d["prompt"]) for d in read(WORK / previous / "payloads.json").values())
        for r in read(ART / previous / "manifest.json")["prompts"]:
            sessions.add(r["session_sha256"])
            stories.update(r["candidate_sha256"].values())
    with ThreadPoolExecutor(3) as pool:
        sources = list(pool.map(lambda s: fetch(s, FINAL_SHARDS[s]), FINAL_SHARDS))
    eligible = [row for s, path in zip(FINAL_SHARDS, sources, strict=True) for row in eligible_rows(s, path)]
    counts = {True: 0, False: 0}
    rows, data = [], {}
    for _, title, r, d in sorted(eligible, key=lambda x: x[0]):
        decisive = r["preferred"] is not None
        hashes = set(r["candidate_sha256"].values())
        if (
            title in titles
            or r["session_sha256"] in sessions
            or stories & hashes
            or counts[decisive] >= (120 if decisive else 40)
        ):
            continue
        titles.add(title)
        sessions.add(r["session_sha256"])
        stories.update(hashes)
        rows.append(r)
        data[r["prompt_id"]] = d
        counts[decisive] += 1
    dump(
        ART / "arena-final" / "manifest.json",
        {
            "source": ROOT,
            "revision": REV,
            "shard_sha256": FINAL_SHARDS,
            "prompts": rows,
        },
    )
    dump(WORK / "arena-final" / "payloads.json", data)
    print("Unused human votes", counts, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("develop", "evaluate", "prepare-final"))
    parser.add_argument("--split", default="arena-final")
    args = parser.parse_args()
    if args.action == "develop":
        develop()
    elif args.action == "prepare-final":
        prepare_final()
    else:
        evaluate(args.split)
