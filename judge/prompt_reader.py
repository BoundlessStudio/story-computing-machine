"""Counterbalanced high-effort pair readings under the requester's and plain reader's instructions."""

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed

from field_reader import replay_evidence
from rank_data import ART, HERE, WORK
from rank_eval import paired, summarize
from rank_pairs import check_inputs
from rank_policy import order_check
from reader_backend import backend_settings
import top1 as T
from top1_sample import dump
from writer_judge import file_digest

OUT = ART / "prompt-reader"
ROLE = (
    "You are the person who asked for the story in the writing request. Read both complete drafts for pleasure. "
    "Decide which gives you more of the experience you asked for and which you would rather read again. "
    "You can enjoy both and still prefer one."
)


def settings():
    s = backend_settings("astra")
    s["argv"] = [v.replace('model_reasoning_effort="low"', 'model_reasoning_effort="high"') for v in s["argv"]]
    original = (HERE / "judge-8.md").read_text(encoding="utf8").split("\n\n")
    original[1] = ROLE
    original[2] = "Read each story once before answering the questions."
    reader = "\n\n".join(original).replace(
        "Then say which story the readers preferred.", "Then choose which story you would rather read again."
    )
    return {
        **s,
        "readers": {"judge": reader, "plain": (HERE / "judge-0.md").read_text(encoding="utf8")},
        "system_prompt": T.SYSTEM,
        "effort": "high",
        "cases_per_context": 1,
    }


def collect(split, live, jobs):
    path = OUT / "settings.json"
    if live and not path.exists():
        dump(path, settings())
    cfg = T.read(path)
    manifest = T.read(ART / split / "manifest.json")["prompts"]
    rosters = {r["prompt_id"]: r["candidate_sha256"] for r in manifest}
    source = WORK / split / "payloads.json"
    data = T.read(source) if source.is_file() else None
    if live and data is None:
        raise ValueError("Missing prompt and story text")
    if data is not None:
        check_inputs(manifest, data)
    state = {a: {p: [(c, True) for c in sorted(h)] for p, h in rosters.items()} for a in T.ARMS}
    tasks = T.matches(state, 1)
    folder = OUT / split / "ballots"
    if live:
        folder.mkdir(exist_ok=True, parents=True)

        def one(t):
            b = [t]
            message = T.request_text(cfg["readers"][t["arm"]], b, data)
            f = folder / f"batch-{t['pid']}-{t['arm']}-{t['order']}.json"
            for attempt in range(4):
                try:
                    T.collect(f, b, message, cfg)
                    return
                except RuntimeError as exc:
                    if attempt == 3 or "voided a codex reading" not in str(exc).lower():
                        raise

        with ThreadPoolExecutor(jobs) as pool:
            futures = [pool.submit(one, t) for t in tasks]
            for i, f in enumerate(as_completed(futures), 1):
                f.result()
                if i % 40 == 0:
                    print(split, i, len(tasks), "readings", flush=True)
    votes = T.votes_from_files(folder, tasks, cfg, data, set())
    old = {r["prompt_id"]: r["predictions"] for r in T.read(ART / split / "predictions.json")}
    history = replay_evidence(rosters, ART / "astra" / split)
    records = []
    for r in manifest:
        p = r["prompt_id"]
        predictions = {"original": old[p]["selected"], "plain": old[p]["plain"]}
        for a, name in (("judge", "requester"), ("plain", "high-plain")):
            primary, reverse = (votes[a, p, 0, i] for i in (1, 2))
            pick = primary["candidate"]
            other = next(c for c in rosters[p] if c != pick)
            follows = order_check(history[p], pick, other)[0]
            stable = pick == reverse["candidate"]
            predictions[name] = {
                "choice": pick,
                "reverse": reverse["candidate"],
                "stable": stable,
                "recommended": pick
                if follows and stable and primary["eligible"] and reverse["eligible"]
                else None,
            }
        records.append({"prompt_id": p, "preferred": r["preferred"], "predictions": predictions})
    dump(OUT / split / "predictions.json", records)
    metrics = {n: summarize(records, n) for n in ("requester", "high-plain", "original", "plain")}
    dump(
        OUT / split / "metrics.json",
        {"readers": metrics, "paired": {n: paired(records, n, "original") for n in ("requester", "high-plain")}},
    )
    print(
        split,
        {
            n: (v["forced"]["correct"], v["accepted_decisive"]["correct"], v["accepted_decisive"]["n"])
            for n, v in metrics.items()
        },
    )
    if split == "arena":
        eligible = []
        old = metrics["original"]
        for n in ("requester", "high-plain"):
            m = metrics[n]
            qualified = m["accepted_decisive"]
            previous = old["accepted_decisive"]
            if m["forced"]["correct"] >= old["forced"]["correct"] + 3 or (
                qualified["n"] >= previous["n"]
                and qualified["correct"] > previous["correct"]
                and qualified["wilson95"][0] >= 0.65
            ):
                eligible.append(n)
        dump(
            OUT / "screen.json",
            {
                "eligible": eligible,
                "settings_sha256": file_digest(path),
                "implementation_sha256": file_digest(HERE / "prompt_reader.py"),
                "protocol_sha256": file_digest(ART / "PROMPT-READER-TRIAL.md"),
                "metrics_sha256": file_digest(OUT / "arena" / "metrics.json"),
            },
        )
    return metrics


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("run", "replay"))
    parser.add_argument("split")
    parser.add_argument("--jobs", type=int, default=10)
    args = parser.parse_args()
    collect(args.split, args.action == "run", args.jobs)
