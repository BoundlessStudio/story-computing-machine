"""Compare two complete drafts with the plain reader in both orders."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import top1
from evidence_inventory import evidence_digest
from reader_backend import CODEX_MODEL
from top1_sample import digest, dump

RETRYABLE = (
    "voided a codex reading",
    "cli timeout",
    "missing ballot",
    "unknown ballot line",
    "invalid or duplicate trait",
    "invalid choice or confidence",
    "unknown or duplicate ballot line",
    "missing trait",
    "incomplete codex session",
)


def pair(payload_prompt, drafts):
    if len(drafts) != 2:
        raise ValueError("Supply exactly two draft files or stories")
    ordered = sorted(drafts, key=lambda name: (digest(drafts[name]), name))
    labels = dict(zip(("c001", "c002"), ordered, strict=True))
    return {"prompt": payload_prompt, "stories": {c: drafts[n] for c, n in labels.items()}}, labels


def input_keys(payload):
    return {
        p: {
            "prompt_sha256": digest(row["prompt"]),
            "stories": {c: digest(t) for c, t in row["stories"].items()},
        }
        for p, row in payload.items()
    }


def read_pairs(directory, keys, payload=None, *, arms=("plain",), live=True, workers=8, backend=None):
    """Read or replay from exact input keys. Supply prose to verify the full request digests."""
    if not keys or any(set(k["stories"]) != {"c001", "c002"} for k in keys.values()):
        raise ValueError("Every blind input requires two candidates")
    if (live and payload is None) or (payload is not None and input_keys(payload) != keys):
        raise ValueError("Incomplete or different blind inputs")
    if not arms or len(set(arms)) != len(arms) or set(arms) - top1.ARMS.keys():
        raise ValueError("Choose the plain reader, the seven-question reader, or both")
    config_path = directory / "reader-settings.json"
    spec = top1.config(directory, "astra") if live else top1.read(config_path)
    instructions = {arm: (top1.HERE / name).read_text(encoding="utf-8") for arm, name in top1.ARMS.items()}
    if (
        spec["model"] != CODEX_MODEL
        or spec.get("provider") != "astra"
        or spec["system_prompt"] != top1.SYSTEM
        or spec["readers"] != instructions
        or (backend is not None and any(spec[k] != v for k, v in backend.items()))
    ):
        raise ValueError("The paired reader differs from its recorded configuration")
    tasks = top1.matches(
        {a: {p: [(c, True) for c in sorted(k["stories"])] for p, k in keys.items()} for a in arms}, 1
    )
    folder = directory / "pair-ballots"
    dump(directory / "pair-inputs.json", {"inputs": keys, "arms": list(arms)})
    if live:
        batches = list(enumerate(top1.batches(tasks, payload), start=1))

        def collect(item):
            number, batch = item
            message = top1.request_text(spec["readers"][batch[0]["arm"]], batch, payload)
            path = folder / f"batch-{number:04d}.json"
            for attempt in range(4):
                try:
                    top1.collect(path, batch, message, spec)
                    return
                except (ValueError, RuntimeError) as exc:
                    if attempt == 3 or not any(cause in str(exc).casefold() for cause in RETRYABLE):
                        raise

        with ThreadPoolExecutor(workers) as pool:
            list(pool.map(collect, batches))
    votes = top1.votes_from_files(folder, tasks, spec, payload, set())
    marks = {}
    for path in sorted(folder.glob("batch-*.json")):
        record = top1.read(path)
        group = record["tasks"]
        if record["tool_events"] != 0 or record["stop_reason"] != "turn.completed":
            raise ValueError(f"Unclean reader session in {path.name}")
        arm = group[0]["arm"]
        for task, row in zip(group, top1.parse(record["raw"], len(group), arm), strict=True):
            sides = task["sides"]
            traits = {
                trait: None if side == "same" else sides[int(side == "two")]
                for trait, side in row.get("traits", {}).items()
            }
            k = top1.task_key(task)
            marks[k] = {**votes[k], "confidence": row["confidence"], "traits": traits}
    outcomes = {}
    for pid in keys:
        outcomes[pid] = {}
        for arm in arms:
            first, reverse = (marks[arm, pid, 0, order] for order in (1, 2))
            pick = first["candidate"]
            agree = pick == reverse["candidate"]
            outcomes[pid][arm] = {
                "choice": pick,
                "reverse": reverse["candidate"],
                "agreed": pick if agree else None,
                "qualified": pick if agree and first["eligible"] and reverse["eligible"] else None,
                "orders": [first, reverse],
                "traits": {t: c if c == reverse["traits"][t] else None for t, c in first["traits"].items()},
            }
    dump(directory / "pairs.json", outcomes)
    return outcomes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prompt", required=True, type=Path)
    parser.add_argument("drafts", nargs=2, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument(
        "--diagnostics", action="store_true", help="Also obtain the seven-question trait ballot"
    )
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    prompt = args.prompt.read_text(encoding="utf-8").strip()
    drafts = {str(p.resolve()): p.read_text(encoding="utf-8").strip() for p in args.drafts}
    if not prompt or not all(drafts.values()):
        raise ValueError("A nonempty prompt and two nonempty drafts are required")
    data, labels = pair(prompt, drafts)
    if len(set(data["stories"].values())) == 1:
        raise ValueError("The two drafts have identical text")
    dump(
        args.out / "draft-key.json",
        {
            "stories": labels,
            "inputs": {n: evidence_digest(p) for n, p in zip(drafts, args.drafts, strict=True)},
        },
    )
    payload = {"prompt": data}
    arms = ("plain", "judge") if args.diagnostics else ("plain",)
    result = read_pairs(args.out, input_keys(payload), payload, arms=arms, live=not args.replay)["prompt"]
    for arm, row in result.items():
        print(f"{arm} {labels.get(row['agreed'], 'unresolved')}")
    print(args.out / "pairs.json")


if __name__ == "__main__":
    main()
