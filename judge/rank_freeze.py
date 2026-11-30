"""Freeze model selection on development evidence before opening the independent tests."""

import argparse
from importlib import metadata
import platform
from threadpoolctl import threadpool_limits

from rank_data import ART, HERE, WORK
from rank_model import learn
from rank_policy import calibration
from top1 import ARMS, now, read
from top1_sample import dump
from writer_judge import file_digest, load_release


def development_incumbents():
    baseline = ART / "astra" / "tune"
    scores = read(baseline / "results.json")["readers"]
    primary = {a: scores[a]["correct"] / scores[a]["prompts"] for a in ARMS}
    pair = {a: [] for a in ARMS}
    for view in ("top-two", "matched"):
        records = read(baseline / view / "baseline-pairs.json")
        key = {r["prompt_id"]: r["preferred"] for r in read(ART / "tune" / view / "manifest.json")["prompts"]}
        if set(records) != set(key):
            raise ValueError("Incomplete tuning baseline")
        for a in ARMS:
            pair[a].append(sum(r[a]["choice"] == key[p] for p, r in records.items()) / len(key))
    return {"field": primary, "pair": {a: sum(v) / len(v) for a, v in pair.items()}}


def freeze():
    path = ART / "frozen.json"
    if path.exists():
        load_release(path)
        return
    incumbent_scores = development_incumbents()
    out = {
        "protocol": 1,
        "provider": "astra",
        "field_reader_model": "gpt-6.2-astra",
        "weights": {
            k: (ART / name).relative_to(HERE).as_posix()
            for k, name in (("lexical", "text-weights.npz"), ("semantic", "semantic-weights.npz"))
        },
        "incumbent_tuning": incumbent_scores,
        "training_runtime": {
            "python": platform.python_version(),
            "packages": {
                n: metadata.version(n)
                for n in (
                    "numpy",
                    "scipy",
                    "scikit-learn",
                    "onnxruntime",
                    "tokenizers",
                    "pyarrow",
                    "torch",
                    "threadpoolctl",
                )
            },
        },
    }
    optional_runtime = WORK / "ort-directml"
    if optional_runtime.is_dir():
        out["training_runtime"]["encoder_runtime"] = {
            d.metadata["Name"]: d.version for d in metadata.distributions(path=[str(optional_runtime)])
        }
    with threadpool_limits(limits=2):
        for mode in ("local", "reader"):
            local = mode == "local"
            prefix = "local-" if local else ""
            if not (ART / (prefix + "development.json")).exists():
                learn(local)
            dev = read(ART / (prefix + "development.json"))
            heads = read(ART / (prefix + "study-heads.json"))
            out[mode] = {}
            for context in ("field", "pair"):
                label = dev["selected"][context]
                result = dev["metrics"][context][label]
                metric = result["correct"] / result["n"] if context == "field" else result["macro_accuracy"]
                record = {
                    "model": heads[context][label],
                    "development_accuracy": metric,
                    "calibration": calibration(context, label, local),
                }
                if not local:
                    best = max(ARMS, key=lambda a: incumbent_scores[context][a])
                    record["incumbent"] = best if incumbent_scores[context][best] > metric else None
                out[mode][context] = record
    files = [
        "field-reader.md",
        "field_reader.py",
        "reader_backend.py",
        "judge-0.md",
        "judge-8.md",
        "top1.py",
        "top1_sample.py",
        "contests.py",
        "versus.py",
        "rank_data.py",
        "rank_model.py",
        "rank_pairs.py",
        "rank_policy.py",
        "rank_text.py",
        "rank_semantic.py",
        "writer_judge.py",
    ]
    files.extend((ART / n).relative_to(HERE).as_posix() for n in ("text-weights.npz", "semantic-weights.npz"))
    out["runtime_files"] = {name: file_digest(HERE / name) for name in files}
    study_code = [
        "rank_arena.py",
        "rank_eval.py",
        "rank_freeze.py",
        "rank_personal.py",
        "../dataset/build.py",
        *((ART / n).relative_to(HERE).as_posix() for n in ("PROTOCOL.md", "DEVELOPMENT.md")),
    ]
    out["evaluation_files"] = {name: file_digest(HERE / name) for name in study_code}
    out["development_files"] = {
        name: file_digest(ART / name)
        for name in (
            "training.json",
            "text-fit.json",
            "semantic-fit.json",
            "reader-fit/manifest.json",
            "tune/manifest.json",
            "development.json",
            "local-development.json",
            "study-heads.json",
            "local-study-heads.json",
            "astra/tune/results.json",
            "astra/tune/top-two/baseline-pairs.json",
            "astra/tune/matched/baseline-pairs.json",
        )
    }
    out["frozen_utc"] = now()
    dump(path, out)
    print("Frozen", file_digest(path))
    for mode in ("reader", "local"):
        print(
            mode,
            {
                k: (v["model"]["type"], v.get("incumbent"), v["calibration"]["threshold"])
                for k, v in out[mode].items()
            },
        )


def activate():
    from writer_judge import DEFAULT

    load_release(ART / "frozen.json")
    for name in ("confirm", "arena"):
        report = read(ART / name / "metrics.json")
        if report["freeze_sha256"] != file_digest(ART / "frozen.json") or set(report["readers"]) != {
            "selected",
            "learned",
            "local",
            "judge",
            "plain",
        }:
            raise ValueError("Missing or mismatched independent comparison")
    evidence = ART / "arena" / "metrics.json"
    dump(
        DEFAULT,
        {
            "release": (ART / "frozen.json").relative_to(HERE).as_posix(),
            "sha256": file_digest(ART / "frozen.json"),
            "transfer_evidence": evidence.relative_to(HERE).as_posix(),
            "transfer_sha256": file_digest(evidence),
        },
    )
    print("Active release. Writer promotion verified:", load_release()["writer_promotion_verified"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("freeze", "activate"))
    freeze() if parser.parse_args().action == "freeze" else activate()
