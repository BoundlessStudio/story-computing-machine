"""Standalone two-draft comparisons for learning, matched controls and Writer validation."""

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from field_reader import run_field
from rank_data import ART, WORK, draw
from top1 import ARMS, batches, collect, config, matches, read, request_text, votes_from_files
from top1_sample import digest, dump


def make_view(split, view):
    out = ART / split / view
    original = read(ART / split / "manifest.json")["prompts"]
    full = read(WORK / split / "payloads.json")
    payload, entries = {}, []
    for field in original:
        pid = field["prompt_id"]
        candidates = sorted(field["candidates"], key=lambda c: c["rank"])
        if view == "top-two":
            a, b = candidates[:2]
            if a["votes"] == b["votes"]:
                continue
        elif view == "matched":
            pairs = [
                (a, b)
                for i, a in enumerate(candidates)
                for b in candidates[i + 1 :]
                if a["votes"] >= max(10, 1.5 * max(1, b["votes"]))
                and a["votes"] > b["votes"]
                and a["created_utc"] >= b["created_utc"] - 3600
            ]
            if not pairs:
                continue
            a, b = min(pairs, key=lambda ab: draw("matched", pid, ab[0]["id"], ab[1]["id"]))
        else:
            raise ValueError("Unknown pair population")
        sides = sorted((a, b), key=lambda c: draw("pair-view", pid, c["id"]))
        payload[pid] = {
            "prompt": full[pid]["prompt"],
            "stories": {s["id"]: full[pid]["stories"][s["id"]] for s in sides},
        }
        entries.append(
            {
                "prompt_id": pid,
                "prompt_sha256": field["prompt_sha256"],
                "preferred": a["id"],
                "candidate_sha256": {s["id"]: s["sha256"] for s in sides},
            }
        )
    dump(out / "manifest.json", {"population": view, "prompts": entries})
    dump(WORK / split / view / "payloads.json", payload)
    return payload


def check_inputs(rows, payload):
    if len(rows) != len(payload) or {r["prompt_id"] for r in rows} != payload.keys():
        raise ValueError("Pair IDs differ from the source manifest")
    for r in rows:
        d = payload[r["prompt_id"]]
        if r["prompt_sha256"] != digest(d["prompt"]) or r["candidate_sha256"] != {
            c: digest(s) for c, s in d["stories"].items()
        }:
            raise ValueError("Pair differs from its blind input record")


def legacy(out, payload, live, workers, provider="opus", verify_text=True):
    settings = config(out, provider) if live else read(out / "reader-settings.json")
    state = {a: {pid: [(c, True) for c in sorted(d["stories"])] for pid, d in payload.items()} for a in ARMS}
    tasks = matches(state, 1)
    folder = out / "pair-ballots"
    if live:
        folder.mkdir(parents=True, exist_ok=True)
        schedule = batches(tasks, payload)
        with ThreadPoolExecutor(workers) as pool:
            futures = []
            for i, b in enumerate(schedule, 1):
                message = request_text(settings["readers"][b[0]["arm"]], b, payload)
                futures.append(pool.submit(collect, folder / f"batch-{i:04d}.json", b, message, settings))
            try:
                for f in as_completed(futures):
                    f.result()
            except BaseException:
                for f in futures:
                    f.cancel()
                raise
    votes = votes_from_files(folder, tasks, settings, payload if verify_text else None, set())
    results = {}
    for pid in payload:
        results[pid] = {}
        for arm in ARMS:
            a, b = (votes[arm, pid, 0, i] for i in (1, 2))
            results[pid][arm] = {
                "choice": a["candidate"],
                "reverse": b["candidate"],
                "accepted": a["candidate"] == b["candidate"] and a["eligible"] and b["eligible"],
            }
    dump(out / "baseline-pairs.json", results)
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("field", "baseline", "replay-field", "replay-baseline"))
    parser.add_argument("split")
    parser.add_argument("--view", choices=("top-two", "matched"))
    parser.add_argument("--jobs", type=int, default=6)
    parser.add_argument("--provider", choices=("opus", "astra"), default="astra")
    args = parser.parse_args()
    name = args.split + ("/" + args.view if args.view else "")
    payload = make_view(args.split, args.view) if args.view else read(WORK / name / "payloads.json")
    relative = (Path("astra") if args.provider == "astra" else Path()) / name
    out = ART / relative
    check_inputs(read(ART / name / "manifest.json")["prompts"], payload)
    if args.action.endswith("baseline"):
        legacy(out, payload, args.action == "baseline", args.jobs, args.provider)
    else:
        history = run_field(payload, out, args.action == "field", args.jobs, args.provider)
        dump(WORK / relative / "field-features.json", history)
