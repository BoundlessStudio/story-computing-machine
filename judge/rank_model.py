"""Fit field and pair preference models on study prompts; evaluate named candidates on separate prompts."""

import argparse

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

from field_reader import TRAITS
from rank_data import ART, WORK, draw
from rank_text import score_text
from top1 import read
from top1_sample import dump

FEATURES = (
    "raw",
    "adjusted",
    "field_rank",
    "first_rank",
    "last_rank",
    "appeal",
    *TRAITS,
    "order_gap",
    "semantic",
    "semantic-adjusted",
)
SIMPLE_MAP = {
    "text-raw": "raw",
    "text-adjusted": "adjusted",
    "reader-rank": "field_rank",
    "reader-appeal": "appeal",
    "semantic": "semantic",
    "semantic-adjusted": "semantic-adjusted",
}
SIMPLE = tuple(SIMPLE_MAP)
FITTED = ("top", "joint", "equal-exposure", "local-top", "local-joint", "local-equal-exposure")
LOCAL_FEATURES = ("raw", "adjusted", "semantic", "semantic-adjusted")


def vectors(history, text, semantic):
    result = {}
    for pid, stories in history.items():
        marks = {}
        base = {c: (len(stages), stages[-1]["borda"], stages[-1]["appeal"]) for c, stages in stories.items()}
        for c, stages in stories.items():
            # Average tied places; candidate identities cannot break a tie in a learned feature.
            rank = sum(1.0 if v < base[c] else 0.5 for other, v in base.items() if other != c) / (len(base) - 1)
            marks[c] = [
                text[pid][c]["raw"],
                text[pid][c]["adjusted"],
                rank,
                stages[0]["borda"],
                stages[-1]["borda"],
                *[sum(s[k] for s in stages) / len(stages) for k in ("appeal", *TRAITS, "order_gap")],
                semantic[pid][c]["semantic"],
                semantic[pid][c]["semantic-adjusted"],
            ]
        result[pid] = marks
    return result


def local_vectors(text, semantic):
    result = {}
    for p, stories in text.items():
        result[p] = {}
        for c, m in stories.items():
            values = {**m, **semantic[p][c]}
            result[p][c] = [values.get(k, 0.0) for k in FEATURES]
    return result


def local_scores(split, payload):
    from rank_semantic import score_semantic

    result = []
    for filename, fn in (("text-scores.json", score_text), ("semantic-scores.json", score_semantic)):
        path = ART / split / filename
        if not path.exists():
            # The same text representation applies when two of a full field's candidates are read separately.
            parent = path.parent.parent / filename if split.endswith(("/top-two", "/matched")) else None
            if parent and parent.exists():
                full = read(parent)
                scores = {pid: {c: full[pid][c] for c in data["stories"]} for pid, data in payload.items()}
            else:
                scores = fn(payload)
            dump(path, scores)
        result.append(read(path))
    return result


def load_features(split, local_only=False):
    payload = read(WORK / split / "payloads.json")
    text, semantic = local_scores(split, payload)
    if local_only:
        return local_vectors(text, semantic)
    h = read(WORK / "astra" / split / "field-features.json")
    if set(h) != set(payload) or set(text) != set(h):
        raise ValueError("Missing field inputs")
    return vectors(h, text, semantic)


def score(v, model):
    if model["type"] in SIMPLE:
        ix = FEATURES.index(SIMPLE_MAP[model["type"]])
        return float(v[ix])
    selected = [v[FEATURES.index(k)] for k in model["features"]]
    return float(np.dot(np.asarray(selected) / model["scale"], model["weights"]))


def examples(features, manifest):
    examples = []
    for field in manifest:
        pid = field["prompt_id"]
        marks = features[pid]
        ranked = [c for c in sorted(field["candidates"], key=lambda c: c["rank"]) if c["id"] in marks]
        if len(ranked) != len(marks) or len(ranked) < 2:
            raise ValueError("Source and model fields disagree")
        x = np.array([marks[c["id"]] for c in ranked], dtype=float)
        times = np.array([c["created_utc"] for c in ranked])
        exposure = np.log1p((times - times.min()) / 1800.0)
        votes = np.array([c["votes"] for c in ranked])
        examples.append((pid, x, votes, exposure))
    return examples


def fit(ex, kind):
    if kind in SIMPLE:
        return {"type": kind}
    label = kind
    keys = LOCAL_FEATURES if kind.startswith("local-") else FEATURES
    kind = kind.removeprefix("local-")
    ix = [FEATURES.index(k) for k in keys]
    ex = [(pid, x[:, ix], votes, t) for pid, x, votes, t in ex]
    centered = np.concatenate([x - x.mean(axis=0) for _, x, _, _ in ex])
    scale = np.maximum(centered.std(axis=0), 0.12)
    xs = []
    starts = []
    wins = []
    losses = []
    time_gaps = []
    weights = []
    offset = 0
    for _, x, votes, time in ex:
        xs.append(x / scale)
        starts.append(offset)
        a, b = np.triu_indices(len(votes), k=1)
        keep = votes[a] > votes[b]
        a, b = a[keep], b[keep]
        if len(a):
            w = np.clip(np.log((np.maximum(votes[a], 0) + 2) / (np.maximum(votes[b], 0) + 2)), 0.2, 2.0)
            weights.extend(w / w.sum())
            wins.extend(offset + a)
            losses.extend(offset + b)
            time_gaps.extend(time[b] - time[a])
        offset += len(x)
    x = np.vstack(xs)
    starts = np.asarray(starts)
    sizes = np.diff(np.r_[starts, len(x)])
    a = np.asarray(wins)
    b = np.asarray(losses)
    time_gaps = np.asarray(time_gaps)
    weights = np.asarray(weights)

    def objective(theta):
        w, gamma = theta[:-1], theta[-1]
        u = x @ w
        loss = 2 * (w @ w + gamma**2)
        grad = 4 * w
        temporal = 4 * gamma
        if kind in ("top", "joint"):
            maximum = np.maximum.reduceat(u, starts)
            exp = np.exp(u - np.repeat(maximum, sizes))
            sums = np.add.reduceat(exp, starts)
            loss += float((np.log(sums) + maximum - u[starts]).sum())
            deriv = exp / np.repeat(sums, sizes)
            deriv[starts] -= 1
            grad = grad + x.T @ deriv
        if kind in ("joint", "equal-exposure"):
            margin = u[a] - u[b] + gamma * time_gaps
            loss += float(weights @ np.logaddexp(0.0, -margin))
            deriv = -weights * expit(-margin)
            delta = np.bincount(a, weights=deriv, minlength=len(x)) - np.bincount(
                b, weights=deriv, minlength=len(x)
            )
            grad = grad + x.T @ delta
            temporal += float(deriv @ time_gaps)
        return loss, np.r_[grad, temporal]

    bounds = [(None, None)] * len(scale) + ([(0, None)] if kind == "equal-exposure" else [(0, 0)])
    res = minimize(
        objective, np.zeros(len(scale) + 1), jac=True, bounds=bounds, method="L-BFGS-B", options={"ftol": 1e-11}
    )
    if not res.success:
        raise RuntimeError(str(res.message))
    return {
        "type": label,
        "features": list(keys),
        "weights": res.x[:-1].tolist(),
        "scale": scale.tolist(),
        "training_exposure": float(res.x[-1]),
    }


def ordered(marks, model, hashes):
    scores = {c: score(v, model) for c, v in marks.items()}
    return sorted(scores, key=lambda c: (-scores[c], draw("score-tie", hashes[c]))), scores


def evaluate(fields, features, model):
    got = []
    mrr = []
    concordance = []
    easier = []
    pair2 = []
    for field in fields:
        pid = field["prompt_id"]
        field_scores = features[pid]
        rows = [r for r in sorted(field["candidates"], key=lambda c: c["rank"]) if r["id"] in field_scores]
        order, s = ordered(field_scores, model, {r["id"]: r["sha256"] for r in rows})
        gold = rows[0]["id"]
        got.append(order[0] == gold)
        mrr.append(1 / (order.index(gold) + 1))
        pair2.append(order.index(gold) < order.index(rows[1]["id"]))
        pairs = []
        matched = []
        for i, a in enumerate(rows):
            for b in rows[i + 1 :]:
                if a["votes"] == b["votes"]:
                    continue
                correct = float(order.index(a["id"]) < order.index(b["id"]))
                pairs.append(correct)
                if a["created_utc"] >= b["created_utc"] - 3600:
                    matched.append(correct)
        if pairs:
            concordance.append(np.mean(pairs))
        if matched:
            easier.append(np.mean(matched))
    return {
        "correct": sum(got),
        "n": len(got),
        "mrr": float(np.mean(mrr)),
        "top_two": sum(pair2),
        "pair_concordance": float(np.mean(concordance)),
        "near_or_later_concordance": float(np.mean(easier)) if easier else None,
    }


def filter_fields(manifest, features):
    return [p for p in manifest if p["prompt_id"] in features]


def pair_data(split, local_only=False):
    manifest = read(ART / split / "manifest.json")["prompts"]
    sets = []
    for name in ("top-two", "matched"):
        v = load_features(f"{split}/{name}", local_only)
        fields = filter_fields(manifest, v)
        sets.append((fields, v))
    return sets


def learn(local_only=False):
    study = read(ART / "reader-fit" / "manifest.json")["prompts"]
    dev = read(ART / "tune" / "manifest.json")["prompts"]
    xfit = load_features("reader-fit", local_only)
    xtune = load_features("tune", local_only)
    study_pairs = pair_data("reader-fit", local_only)
    dev_pairs = pair_data("tune", local_only)
    field_examples = examples(xfit, study)
    pair_examples = [e for fields, v in study_pairs for e in examples(v, fields)]
    heads, metrics = {}, {}
    for context, train in (("field", field_examples), ("pair", pair_examples)):
        heads[context] = {}
        metrics[context] = {}
        for name in (*SIMPLE, *FITTED):
            if local_only and not (name.startswith("local-") or SIMPLE_MAP.get(name) in LOCAL_FEATURES):
                continue
            trained = fit(train, name)
            heads[context][name] = trained
            if context == "field":
                value = evaluate(dev, xtune, trained)
            else:
                a, b = [evaluate(fields, v, trained) for fields, v in dev_pairs]
                value = {
                    "top_two": a,
                    "matched": b,
                    "macro_accuracy": 0.5 * (a["correct"] / a["n"] + b["correct"] / b["n"]),
                }
            metrics[context][name] = value
    field_winner = max(
        heads["field"],
        key=lambda n: (
            metrics["field"][n]["correct"],
            metrics["field"][n]["mrr"],
            metrics["field"][n]["pair_concordance"],
        ),
    )
    pair_winner = max(
        heads["pair"],
        key=lambda n: (metrics["pair"][n]["macro_accuracy"], metrics["pair"][n]["top_two"]["correct"]),
    )
    prefix = "local-" if local_only else ""
    dump(
        ART / f"{prefix}development.json",
        {"metrics": metrics, "selected": {"field": field_winner, "pair": pair_winner}},
    )
    dump(ART / f"{prefix}study-heads.json", heads)
    return field_winner, pair_winner


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--local-only", action="store_true")
    print("Selected field and pair heads", learn(parser.parse_args().local_only))
