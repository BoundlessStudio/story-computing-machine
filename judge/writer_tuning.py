"""Summarize an aligned Writer comparison by prompt using its saved reads."""

import argparse
from pathlib import Path

from field_reader import replay_evidence
from rank_pairs import legacy
from scipy.stats import binomtest
from top1 import ARMS, TRAITS, read
from top1_sample import dump
from writer_judge import file_digest, input_key, judge, load_release, writer_runs


def comparison(choices, runs):
    incumbent, challenger = (choices.count(run) for run in runs)
    n = len(choices)
    neutral = n - incumbent - challenger
    if neutral != choices.count(None) or not n:
        raise ValueError("A comparison must cover every judged prompt exactly once")
    decisive = challenger + incumbent
    # Simultaneous exact intervals keep uncertainty even when all observed choices agree.
    before, after = (binomtest(wins, n).proportion_ci(0.975) for wins in (incumbent, challenger))
    return {
        "incumbent": incumbent,
        "challenger": challenger,
        "unresolved": neutral,
        "net_challenger_preference": (challenger - incumbent) / n,
        "net_exact95": [after.low - before.high, after.high - before.low],
        "exact_sign_p": binomtest(challenger, decisive, 0.5).pvalue if decisive else None,
    }


def summarize(payload, labels, judgments, history, baselines, runs):
    per_prompt = {}
    for pid, drafts in labels.items():
        a, b = (next(c for c, name in drafts.items() if name == run) for run in runs)
        row = dict.fromkeys(("judge", "plain", "both_readers", "qualified"))
        traits = dict.fromkeys(TRAITS)
        identical = payload[pid]["stories"][a] == payload[pid]["stories"][b]
        if not identical:
            for arm in ARMS:
                reading = baselines[pid][arm]
                first, second = reading["choice"], reading["reverse"]
                row[arm] = drafts[first] if first == second else None
            row["both_readers"] = row["judge"] if row["judge"] == row["plain"] else None
            row["qualified"] = drafts.get(judgments[pid]["recommended"])
            first, second = (history[pid][c][-1]["orders"] for c in (a, b))
            for trait in TRAITS:
                differences = [y[trait] - x[trait] for x, y in zip(first, second, strict=True)]
                if all(d > 0 for d in differences):
                    traits[trait] = runs[1]
                elif all(d < 0 for d in differences):
                    traits[trait] = runs[0]
        per_prompt[pid] = {**row, "traits": traits, "identical": identical}

    return {
        "readers": {
            name: comparison([r[name] for r in per_prompt.values()], runs)
            for name in ("judge", "plain", "both_readers", "qualified")
        },
        "traits": {
            name: comparison([r["traits"][name] for r in per_prompt.values()], runs) for name in TRAITS
        },
        "per_prompt": per_prompt,
    }


def replay(run_a, run_b, directory, release=None):
    payload, labels, missing = writer_runs(run_a, run_b)
    if not payload:
        raise ValueError("No complete comparable Writer drafts")
    key = read(directory / "draft-key.json")
    if key != {"labels": labels, "missing": missing}:
        raise ValueError("Writer runs differ from the recorded comparison")
    checksums = read(directory / "evidence.json")
    for name, expected in checksums.items():
        path = directory / name
        if not path.resolve().is_relative_to(directory.resolve()) or file_digest(path) != expected:
            raise ValueError(f"Writer evidence differs: {name}")
    spec = load_release(release)
    judgments = judge(payload, directory, spec, replay=True)
    if read(directory / "evidence.json") != checksums:
        raise ValueError("The replay did not account for all saved Writer evidence")
    histories = replay_evidence(
        {pid: hashes["stories"] for pid, hashes in input_key(payload).items()}, directory
    )
    baselines = legacy(directory / "incumbent" / "pair", payload, False, 1)
    report = {
        "runs": [run_a, run_b],
        "compared": len(payload),
        "missing": missing,
        "comparison_sha256": file_digest(directory / "evidence.json"),
        **summarize(payload, labels, judgments, histories, baselines, (run_a, run_b)),
    }
    dump(directory / "tuning.json", report)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_a")
    parser.add_argument("run_b")
    parser.add_argument("--out", required=True, type=Path, help="Directory from judge-runs")
    parser.add_argument("--release", type=Path, help="Previously frozen release used for the comparison")
    args = parser.parse_args()
    report = replay(args.run_a, args.run_b, args.out, args.release)
    print(f"Compared {report['compared']} prompts. Missing drafts on {len(report['missing'])} prompts.")
    print("Reader       Incumbent / Challenger / Unresolved    Net preference for challenger (95% interval)")
    for name, row in report["readers"].items():
        low, high = row["net_exact95"]
        print(
            f"{name:<12} {row['incumbent']} / {row['challenger']} / {row['unresolved']}    net {row['net_challenger_preference']:+.1%} [{low:+.1%}, {high:+.1%}]"
        )
    print(args.out / "tuning.json")
