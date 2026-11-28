"""Rank complete drafts for one prompt or compare two Writer runs on aligned prompts."""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re


import contests as C
import versus as V
from field_reader import run_field
from rank_data import HERE, draw
from rank_model import SIMPLE_MAP, local_vectors, vectors
from rank_policy import apply_incumbent, verdict
from rank_semantic import WEIGHTS, score_semantic
from rank_text import MODEL_PATH, score_text
from top1 import read
from top1_sample import digest, dump

DEFAULT = HERE / "writer-judge.json"


def file_digest(path):
    if path.suffix in {".md", ".py", ".json"}:
        return digest(path.read_text(encoding="utf-8"))
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_release(path=None):
    gate = False
    if path is None:
        if not DEFAULT.is_file():
            raise ValueError("No active release. Use --release to exercise a frozen candidate.")
        pointer = read(DEFAULT)
        path = HERE / pointer["release"]
        if file_digest(path) != pointer["sha256"]:
            raise ValueError("The active release digest differs")
        if pointer.get("transfer_evidence"):
            evidence = HERE / pointer["transfer_evidence"]
            if file_digest(evidence) != pointer["transfer_sha256"]:
                raise ValueError("The generated-fiction validation record differs")
            report = read(evidence)
            record = report["readers"]["selected"]["accepted_decisive"]
            worse = any(
                p.get("delta", 0) < 0 and p["exact_mcnemar_p"] < 0.05 for p in report["accepted_paired"].values()
            )
            gate = record["n"] >= 25 and record["wilson95"][0] >= 0.65 and not worse
    spec = read(path)
    for name, sha in spec["runtime_files"].items():
        if file_digest(HERE / name) != sha:
            raise ValueError(f"Frozen component differs: {name}")
    return {**spec, "writer_promotion_verified": gate}


def draft_text(raw):
    # Discard editorial front matter and generic draft labels before sending prose to a reader.
    raw = re.sub(r"\A---\s*\n.*?\n---[ \t]*(?:\n|$)", "", raw.lstrip("\ufeff"), count=1, flags=re.S).strip()
    raw = re.sub(r"\A#\s+(?:draft|version|candidate|story)\s+[\w-]+[ \t]*\n", "", raw, count=1, flags=re.I).strip()
    if not raw:
        raise ValueError("A draft is empty")
    return raw


def identify(drafts):
    items = sorted(drafts, key=lambda x: (digest(x[1]), x[0]))
    stories, lookup = {}, {}
    for i, (name, text) in enumerate(items, 1):
        c = f"c{i:03d}"
        stories[c] = text
        lookup[c] = name
    return stories, lookup


def input_key(payload):
    return {
        p: {"prompt_sha256": digest(d["prompt"]), "stories": {c: digest(s) for c, s in d["stories"].items()}}
        for p, d in payload.items()
    }


def incumbent_predictions(payload, out, spec, live, jobs):
    from rank_pairs import legacy
    from top1 import ARMS, config, tournament

    predictions = {}
    for context in ("field", "pair"):
        arm = spec["reader"][context].get("incumbent")
        portion = {p: d for p, d in payload.items() if (len(d["stories"]) == 2) == (context == "pair")}
        if not arm or not portion:
            continue
        base = out / "incumbent" / context
        if context == "pair":
            result = legacy(base, portion, live, jobs, spec["provider"])
            predictions.update({p: (r[arm]["choice"], r[arm]["accepted"]) for p, r in result.items()})
        else:
            brackets = {
                p: [(c, True) for c in sorted(d["stories"], key=lambda c: draw("bracket", p, c))]
                for p, d in portion.items()
            }
            state = {a: brackets.copy() for a in ARMS}
            settings = config(base, spec["provider"]) if live else read(base / "reader-settings.json")
            winners, _ = tournament(base, state, portion, settings, live, jobs)
            predictions.update({p: rows[0] for p, rows in winners[arm].items()})
    return predictions


def judge(payload, out, spec, local=False, replay=False, jobs=6):
    if not payload or any(not d["prompt"].strip() or len(d["stories"]) < 2 for d in payload.values()):
        raise ValueError("Each prompt needs text and at least two complete drafts")
    mode = "local" if local else "reader"
    inputs = input_key(payload)
    identity = digest(
        json.dumps(
            {k: v for k, v in spec.items() if k != "writer_promotion_verified"}, sort_keys=True, ensure_ascii=False
        )
    )
    request = {"mode": mode, "model_sha256": identity, "inputs": inputs}
    if replay:
        if read(out / "input-key.json") != request:
            raise ValueError("Replay inputs or release differ")
    else:
        dump(out / "input-key.json", request)
    path = out / "text-signals.json"
    if path.exists():
        signals = read(path)
    elif replay:
        raise ValueError("Missing saved text signals")
    else:
        contexts = {"pair" if len(d["stories"]) == 2 else "field" for d in payload.values()}
        models = [spec[mode][ctx]["model"] for ctx in contexts]
        weights = {k: HERE / v for k, v in spec.get("weights", {}).items()}
        uses_encoder = any(
            any(k.startswith("semantic") for k in m.get("features", [SIMPLE_MAP.get(m["type"], "")]))
            for m in models
        )
        semantic = (
            score_semantic(payload, weights.get("semantic", WEIGHTS))
            if uses_encoder
            else {
                p: {c: {"semantic": 0.0, "semantic-adjusted": 0.0} for c in d["stories"]}
                for p, d in payload.items()
            }
        )
        signals = {
            "lexical": score_text(payload, weights.get("lexical", MODEL_PATH)),
            "semantic": semantic,
            "encoder_used": uses_encoder,
        }
        dump(path, signals)
    if local:
        history = {}
        features = local_vectors(signals["lexical"], signals["semantic"])
    else:
        history = run_field(payload, out, not replay, jobs, spec["provider"])
        features = vectors(history, signals["lexical"], signals["semantic"])
    incumbents = {} if local else incumbent_predictions(payload, out, spec, not replay, jobs)
    predictions = {}
    for pid, d in payload.items():
        context = "pair" if len(d["stories"]) == 2 else "field"
        selected = spec[mode][context]
        result = verdict(
            features[pid], inputs[pid]["stories"], history.get(pid), selected["model"], selected["calibration"]
        )
        if pid in incumbents:
            apply_incumbent(result, *incumbents[pid])
        if history:
            result["reader_marks"] = {
                c: {
                    "readings": len(stages) * 2,
                    **{
                        k: stages[-1][k]
                        for k in (
                            "follow",
                            "heart",
                            "laugh",
                            "talk",
                            "size",
                            "payoff",
                            "prompt",
                            "appeal",
                            "order_gap",
                        )
                    },
                }
                for c, stages in history[pid].items()
            }
        predictions[pid] = result
    dump(out / "judgments.json", predictions)
    files = [out / name for name in ("input-key.json", "text-signals.json", "judgments.json")]
    if not local:
        files.append(out / "field-settings.json")
        files.extend((out / "field-ballots").rglob("*.json"))
        files.extend((out / "incumbent").rglob("*.json"))
    dump(out / "evidence.json", {f.relative_to(out).as_posix(): file_digest(f) for f in sorted(files)})
    return predictions


def one_prompt(prompt_path, drafts):
    prompt = prompt_path.read_text(encoding="utf-8").strip()
    if len(set(p.resolve() for p in drafts)) != len(drafts):
        raise ValueError("A draft file was supplied more than once")
    stories, lookup = identify([(str(p.resolve()), draft_text(p.read_text(encoding="utf-8"))) for p in drafts])
    return {"prompt": {"prompt": prompt, "stories": stories}}, {"prompt": lookup}, {}


def writer_runs(a, b):
    if a == b:
        raise ValueError("Choose two distinct Writer runs")
    slots = {run: V.prompt_slots(V.run_info(run)) for run in (a, b)}
    rows = {r["id"]: r["prompt"] for r in C.table()}
    payload, labels, missing = {}, {}, {}
    for pid in sorted(slots[a].keys() | slots[b].keys()):
        drafts = []
        for run in (a, b):
            slot = slots[run].get(pid)
            path = V.paths(run)[0] / "stories" / (str(slot) + ".md")
            raw = path.read_text(encoding="utf-8") if slot is not None and path.is_file() else ""
            if not raw.strip():
                missing.setdefault(pid, []).append(run)
            else:
                drafts.append((run, draft_text(raw)))
        if len(drafts) == 2:
            stories, lookup = identify(drafts)
            payload[pid] = {"prompt": rows[pid], "stories": stories}
            labels[pid] = lookup
    return payload, labels, missing


def select_run(name, incumbent, challenger, results, labels, verified):
    if not re.fullmatch(r"[\w.-]+", name) or name in (".", "..", incumbent, challenger):
        raise ValueError("Use a new run name without a directory component")
    base = V.run_info(incumbent)
    left = V.prompt_slots(base)
    right = V.prompt_slots(V.run_info(challenger))
    sources, decisions = {}, {}
    for pid, slot in left.items():
        r = results.get(pid)
        rec = labels[pid][r["recommended"]] if r and r["recommended"] else None
        promote = verified and rec == challenger
        sources[slot] = (challenger, right[pid]) if promote else (incumbent, slot)
        decisions[slot] = {
            "prompt_id": pid,
            "selected": sources[slot][0],
            "readable_challenger": r is not None,
            "qualified": rec,
            "promoted": promote,
        }
    if not sources:
        raise ValueError("The incumbent has no stories")
    V.save_selection(
        name,
        sources,
        {
            "from": base["from"],
            "compared": [incumbent, challenger],
            "transfer_gate_passed": verified,
            "decisions": decisions,
            "settled": {
                s: bool(
                    verified
                    and decision["qualified"] in (incumbent, challenger)
                    or base.get("settled", {}).get(s, False)
                )
                for s, decision in decisions.items()
            },
        },
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    single = sub.add_parser("rank")
    single.add_argument("--prompt", type=Path, required=True)
    single.add_argument("--draft", type=Path, required=True, action="append")
    compare = sub.add_parser("compare-runs")
    compare.add_argument("run_a")
    compare.add_argument("run_b")
    compare.add_argument(
        "--select",
        metavar="NEW_RUN",
        help="Start with run A and use a validated recommendation to promote a challenger",
    )
    for p in (single, compare):
        p.add_argument("--out", type=Path, required=True)
        p.add_argument("--release", type=Path)
        p.add_argument("--local", action="store_true", help="Use the separately trained standalone model")
        p.add_argument("--replay", action="store_true")
        p.add_argument("--jobs", type=int, default=6)
    args = parser.parse_args(argv)
    spec = load_release(args.release)
    payload, labels, missing = (
        one_prompt(args.prompt, args.draft) if args.action == "rank" else writer_runs(args.run_a, args.run_b)
    )
    if not payload and not (args.action == "compare-runs" and args.select):
        raise ValueError("No complete comparable prompts")
    dump(args.out / "draft-key.json", {"labels": labels, "missing": missing})
    results = judge(payload, args.out, spec, args.local, args.replay, args.jobs) if payload else {}
    verified = spec["writer_promotion_verified"] and not args.local
    if args.action == "rank":
        r = results["prompt"]
        names = labels["prompt"]
        print("Ranking:", [names[c] for c in r["order"]])
        print("Recommendation:", names[r["recommended"]] if r["recommended"] else "abstain", f"({r['reason']})")
        print(
            "Writer selection:",
            "validated for two-draft promotion" if verified and len(r["order"]) == 2 else "advisory",
        )
    else:
        forced = Counter(labels[p][r["choice"]] for p, r in results.items())
        accepted = Counter(
            labels[p][r["recommended"]] if r["recommended"] else "abstain" for p, r in results.items()
        )
        summary = {
            "compared": len(results),
            "missing_prompts": len(missing),
            "forced_choices": dict(forced),
            "recommendations": dict(accepted),
            "writer_promotion_verified": verified,
        }
        dump(args.out / "comparison.json", summary)
        if args.select:
            select_run(
                args.select,
                args.run_a,
                args.run_b,
                results,
                labels,
                verified,
            )
        print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    main()
