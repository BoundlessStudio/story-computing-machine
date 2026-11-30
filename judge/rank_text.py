"""Learn within-prompt preference from the prose. Publication timing is a training nuisance only."""

import argparse
import itertools
import json
import math
import random
import re
import sqlite3

import numpy as np
from scipy import sparse
from scipy.optimize import minimize
from scipy.special import expit
from sklearn.feature_extraction.text import HashingVectorizer
from threadpoolctl import threadpool_limits

from rank_data import ART, DB, WORK, draw
from top1_sample import dump

WORD = re.compile(r"[a-z]+(?:'[a-z]+)?", re.I)
LINK = re.compile(r"https?://\S+|(?<!\w)/?[ru]/[A-Za-z0-9_]+", re.I)
STOP = set(
    "a an the their your our there this that these those being been have has for with would could should "
    "and but you are they from after into story write where when".split()
)
FULL = HashingVectorizer(n_features=32768, ngram_range=(1, 2), norm="l2", dtype=np.float32)
PART = HashingVectorizer(n_features=8192, ngram_range=(1, 2), norm="l2", dtype=np.float32)
MODELS = ("raw", "adjusted")
MODEL_PATH = ART / "text-weights.npz"


def measure(prompt, story):
    text = LINK.sub("", story.replace("’", "'")).strip()
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()] or [""]
    words = WORD.findall(text.casefold())
    prompt_words = set(WORD.findall(prompt.casefold())) - STOP
    opening, closing = paragraphs[0], paragraphs[-1]
    n = max(1, len(words))

    # All surface measurements are proportions. The sparse text vectors also have unit norm.
    def overlap(tokens):
        return len(prompt_words.intersection(tokens)) / max(1, len(prompt_words))

    measures = [
        overlap(words),
        overlap(words[:80]),
        overlap(words[-80:]),
        sum(w in prompt_words for w in words) / n,
        sum(w in {"i", "me", "my", "we", "our", "us"} for w in words) / n,
        sum(w in {"you", "your", "yours"} for w in words) / n,
        sum(bool(re.match('[“"‘]', p)) for p in paragraphs) / len(paragraphs),
    ]
    measures.extend(text.count(ch) / n for ch in ("?", "!", "…", "—", '"', "“", "'", "*"))
    return text, opening, closing, measures


def features(items):
    text, opening, closing, measurements = zip(*(measure(p, s) for p, s in items))
    return sparse.hstack(
        (
            FULL.transform(text),
            PART.transform(opening),
            PART.transform(closing),
            sparse.csr_matrix(np.asarray(measurements, dtype=np.float32)),
        ),
        format="csr",
    )


def comparisons(pid, entries):
    # A bounded set per prompt balances large and small fields. Include a contest at the top.
    n = len(entries)
    rng = random.Random(draw("supervision", pid))
    if n <= 8:
        pairs = list(itertools.combinations(range(n), 2))
    else:
        pairs = {(0, 1)}
        for j in rng.sample(range(1, n), min(6, n - 1)):
            pairs.add((0, j))
        while len(pairs) < 28:
            pairs.add(tuple(sorted(rng.sample(range(n), 2))))
        pairs = sorted(pairs)
    first = min(s["created_utc"] for s in entries)
    exposure = [math.log1p(max(0, s["created_utc"] - first) / 1800) for s in entries]
    out = []
    for a, b in pairs:
        high, low = entries[a]["votes"], entries[b]["votes"]
        if high == low:
            continue
        reliability = min(2.0, max(0.2, math.log((max(0, high) + 2) / (max(0, low) + 2))))
        out.append((a, b, exposure[b] - exposure[a], reliability))
    mass = sum(v[-1] for v in out)
    return [(a, b, e, w / mass) for a, b, e, w in out]


def training_arrays():
    matrices, items, win, lose, gaps, weights = [], [], [], [], [], []
    offset = 0
    with sqlite3.connect(DB) as con:
        rows = con.execute(
            "SELECT pid,manifest,payload FROM fields WHERE usable=1 AND split='study' ORDER BY draw LIMIT -1 OFFSET 384"
        )
        for pid, m, pay in rows:
            roster = json.loads(m)["candidates"]
            data = json.loads(pay)
            for a, b, e, w in comparisons(pid, roster):
                win.append(a + offset)
                lose.append(b + offset)
                gaps.append(e)
                weights.append(w)
            items.extend((data["prompt"], data["stories"][s["id"]]) for s in roster)
            offset += len(roster)
            if len(items) >= 800:
                matrices.append(features(items))
                items = []
        if items:
            matrices.append(features(items))
    x = sparse.vstack(matrices, format="csr")
    return x, np.asarray(win), np.asarray(lose), np.asarray(gaps), np.asarray(weights)


def fit_model(x, win, lose, gaps, weights, adjusted):
    # Differentiate each paired comparison through its two stories, without duplicating sparse rows.
    transposed = x.T.tocsr()

    def objective(params):
        beta, exposure = params[:-1], params[-1]
        score = x @ beta.astype(np.float32)
        signed = score[win] - score[lose] + exposure * gaps
        loss = weights @ np.logaddexp(0.0, -signed) + 0.5 * (beta @ beta + exposure**2)
        derivative = -weights * expit(-signed)
        ds = np.bincount(win, weights=derivative, minlength=x.shape[0]) - np.bincount(
            lose, weights=derivative, minlength=x.shape[0]
        )
        grad = transposed @ ds.astype(np.float32) + beta
        return loss, np.r_[grad, derivative @ gaps + exposure]

    bounds = [(None, None)] * x.shape[1] + [(0, None) if adjusted else (0, 0)]
    with threadpool_limits(limits=2):
        res = minimize(
            objective,
            np.zeros(x.shape[1] + 1),
            jac=True,
            method="L-BFGS-B",
            bounds=bounds,
            options={"maxiter": 120, "ftol": 1e-8, "gtol": 1e-4, "maxcor": 7},
        )
    if not res.success:
        raise RuntimeError(str(res.message))
    return res.x[:-1].astype(np.float32), {
        "iterations": res.nit,
        "training_loss": float(res.fun),
        "exposure_coefficient": float(res.x[-1]),
    }


def train():
    x, win, lose, gaps, weights = training_arrays()
    print(f"Training on {x.shape[0]} stories and {len(win)} comparisons", flush=True)
    models = {}
    records = {}
    for name in MODELS:
        models[name], records[name] = fit_model(x, win, lose, gaps, weights, name == "adjusted")
        print(name, records[name], flush=True)
    if MODEL_PATH.exists():
        with np.load(MODEL_PATH, allow_pickle=False) as previous:
            if any(not np.allclose(models[k], previous[k], atol=0.0005) for k in MODELS):
                raise ValueError("Retrained text weights differ from the saved model")
    else:
        np.savez_compressed(MODEL_PATH, **models)
    dump(
        ART / "text-fit.json",
        {
            "stories": x.shape[0],
            "comparisons": len(win),
            "models": records,
            "weights_sha256": __import__("hashlib").sha256(MODEL_PATH.read_bytes()).hexdigest(),
        },
    )


def score_text(payload, model_path=MODEL_PATH):
    with np.load(model_path, allow_pickle=False) as models:
        coefficients = np.column_stack([models[k] for k in MODELS])
    result = {}
    for pid, data in payload.items():
        ids = sorted(data["stories"])
        matrix = features([(data["prompt"], data["stories"][c]) for c in ids])
        scores = matrix @ coefficients
        result[pid] = {c: dict(zip(MODELS, map(float, row))) for c, row in zip(ids, scores, strict=True)}
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("train", "score"))
    parser.add_argument("--split", default="tune")
    args = parser.parse_args()
    if args.action == "train":
        train()
    else:
        payload = json.loads((WORK / args.split / "payloads.json").read_text(encoding="utf-8"))
        dump(ART / args.split / "text-scores.json", score_text(payload))
