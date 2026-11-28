"""Out-of-fold confidence calibration and the decision rule used on Writer drafts."""

import math

import numpy as np
from scipy.optimize import minimize_scalar
from scipy.special import logsumexp

from rank_data import ART, WORK, draw
from rank_model import examples, filter_fields, fit, load_features, ordered
from top1 import read, wilson


def probabilities(scores, scale):
    if not scores:
        raise ValueError("No candidate scores")
    maximum = max(scores.values())
    values = {c: math.exp((v - maximum) * scale) for c, v in scores.items()}
    total = sum(values.values())
    return {c: v / total for c, v in values.items()}


def order_check(history, first, second):
    if not history:
        return False, "no independent reading"
    depth = max(map(len, history.values()))
    if len(history[first]) != depth or len(history[second]) != depth:
        return False, "finalists did not share the last reading"
    a, b = history[first][-1]["orders"], history[second][-1]["orders"]
    if any(x["rank"] >= y["rank"] for x, y in zip(a, b, strict=True)):
        return False, "reading order or reader preference disagreed"
    if any(x["follow"] < y["follow"] for x, y in zip(a, b, strict=True)):
        return False, "preferred story was harder to follow"
    return True, "both readings agreed and could follow the preferred story"


def verdict(marks, hashes, history, model, cal):
    order, scores = ordered(marks, model, hashes)
    if len(order) < 2:
        raise ValueError("At least two stories are required")
    p = probabilities(scores, cal["scale"])
    a, b = order[:2]
    good, reason = order_check(history, a, b)
    if hashes[a] == hashes[b]:
        good, reason = False, "the finalists have identical text"
    elif good and (cal["threshold"] is None or p[a] < cal["threshold"]):
        good, reason = False, "below the calibrated recommendation threshold"
    return {
        "order": order,
        "scores": scores,
        "reddit_probabilities": p,
        "choice": a,
        "recommended": a if good else None,
        "reason": reason,
    }


def apply_incumbent(result, choice, confirmed):
    """An incumbent can determine first place. Its decision and the calibrated head must agree to promote."""
    original = result["choice"]
    result["learned_choice"] = original
    result["order"] = [choice, *[c for c in result["order"] if c != choice]]
    result["choice"] = choice
    if choice != original or not confirmed:
        result.update(
            recommended=None, reason="the incumbent and calibrated readings did not confirm the same winner"
        )
    return result


def study_sets(context, local_only):
    full = read(ART / "reader-fit" / "manifest.json")["prompts"]
    sets = []
    for view in ("",) if context == "field" else ("/top-two", "/matched"):
        name = "reader-fit" + view
        marks = load_features(name, local_only)
        fields = filter_fields(full, marks)
        h = {} if local_only else read(WORK / "astra" / name / "field-features.json")
        sets.append((view, fields, marks, h, examples(marks, fields)))
    return sets


def calibration(context, selected, local_only=False):
    sets = study_sets(context, local_only)
    training = [e for *_, ex in sets for e in ex]
    observations = {}
    for fold in range(5):

        def partition(pid):
            return int(draw("calibration", pid), 16) % 5

        model = fit([e for e in training if partition(e[0]) != fold], selected)
        for view, fields, marks, h, _ in sets:
            for field in fields:
                pid = field["prompt_id"]
                if partition(pid) != fold:
                    continue
                candidates = [c for c in field["candidates"] if c["id"] in marks[pid]]
                hashes = {c["id"]: c["sha256"] for c in candidates}
                gold = min(candidates, key=lambda c: c["rank"])["id"]
                order, s = ordered(marks[pid], model, hashes)
                check, _ = order_check(h.get(pid), *order[:2])
                observations.setdefault(pid, []).append((view, s, gold, order[0], check))
    # Take one view per source prompt for interval estimation and calibration.
    rows = [min(v, key=lambda x: draw("calibration-view", pid, x[0])) for pid, v in observations.items()]

    def objective(scale):
        return sum(logsumexp(np.array(list(s.values())) * scale) - s[gold] * scale for _, s, gold, _, _ in rows)

    opt = minimize_scalar(objective, bounds=(0.0, 50.0), method="bounded")
    scale = float(opt.x)
    reliability = [(probabilities(s, scale)[win], gold == win, check) for _, s, gold, win, check in rows]
    threshold = None
    coverage = []
    for t in (0.35, 0.40, 0.45, 0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90, 0.95):
        subset = [ok for p, ok, check in reliability if check and p >= t]
        hits = sum(subset)
        lo, hi = wilson(hits, len(subset))
        coverage.append({"threshold": t, "prompts": len(subset), "correct": hits, "wilson95": [lo, hi]})
        if threshold is None and len(subset) >= 25 and lo >= 0.65:
            threshold = t
    return {
        "scale": scale,
        "threshold": threshold,
        "calibration_prompts": len(rows),
        "correct": sum(r[1] for r in reliability),
        "brier_top": sum((p - ok) ** 2 for p, ok, _ in reliability) / len(rows),
        "coverage": coverage,
        "target": "Reddit vote winner. Automatic recommendations require agreement, follow and supported coverage.",
    }
