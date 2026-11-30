"""Open two reserved Arena shards once for a frozen comparison on human-voted fiction."""

import argparse
from concurrent.futures import ThreadPoolExecutor

from evidence_inventory import all_evidence, check_inventory, evidence_digest
from paired_reader import input_keys, read_pairs
from rank_arena import HASHES as EARLY
from rank_arena import REV, ROOT
from rank_data import ART as LEGACY
from rank_data import HERE, WORK as CACHE
from rank_eval import interval, paired, summarize
from rank_model import local_vectors
from rank_policy import verdict
from rank_replication import HASHES as REPLICATION
from rank_replication import eligible_rows, fetch
from reader_backend import backend_settings
from top1 import now, read
from top1_sample import dump, normalized
from writer_judge import judge, load_release

ART = HERE / "evaluations" / "generated-fiction-2026-11-28"
WORK = CACHE / "generated-fiction-2026-11-28"
OLD = {**dict(enumerate(EARLY)), **REPLICATION}
FINAL = {
    4: "2c50b4b3f6a5c02d660f5a70d5006332ddc00f5eb21f8e4d92bde3856647969b",
    5: "de59f74dce7477beaec55936b31a88537b93c5cbb4b483cfc6879a6862ce5e3b",
}
SEALED = {6: "1a32a1c6934ebcaa3019643a08fb57563ee0a9be282d3222def3c572a49e9f4c"}
ARMS = ("plain", "judge", "research")
RUNTIME = (
    "generated_fiction_test.py",
    "paired_reader.py",
    "rank_arena.py",
    "rank_replication.py",
    "rank_eval.py",
    "top1.py",
    "reader_backend.py",
    "judge-0.md",
    "judge-8.md",
)


def freeze():
    (CACHE / "arena-source").mkdir(parents=True, exist_ok=True)
    no_open = next(iter(SEALED))
    if (CACHE / "arena-source" / f"train-{no_open:05d}-of-00007.parquet").exists():
        raise ValueError("The designated reserve is already in the project data cache")
    previous = LEGACY / "frozen.json"
    load_release(previous)
    names = [HERE / n for n in RUNTIME] + [ART / "PROTOCOL.md", previous]
    hashes = {p.relative_to(HERE).as_posix(): evidence_digest(p) for p in names}
    path = ART / "freeze.json"
    if not path.exists():
        if any((CACHE / "arena-source" / f"train-{i:05d}-of-00007.parquet").exists() for i in FINAL):
            raise ValueError("Final source parts were cached before the freeze")
        dump(
            path,
            {
                "recorded_utc": now(),
                "source": ROOT,
                "revision": REV,
                "prior_shards": OLD,
                "test_shards": FINAL,
                "sealed_shards": SEALED,
                "reader": backend_settings("astra"),
                "research_release": previous.relative_to(HERE).as_posix(),
                "inputs": hashes,
            },
        )
    spec = read(path)
    if spec["inputs"] != hashes:
        raise ValueError("The frozen Arena comparison changed")
    return spec


def sample():
    with ThreadPoolExecutor(2) as pool:
        paths = dict(zip(FINAL, pool.map(lambda i: fetch(i, FINAL[i]), FINAL), strict=True))
    titles, answers, sessions = set(), set(), set()
    for i, sha in OLD.items():
        for _, key, record, _ in eligible_rows(i, fetch(i, sha)):
            titles.add(key)
            answers.update(record["candidate_sha256"].values())
            sessions.add(record["session_sha256"])
    writer = HERE.parent / "writer" / "evaluations"
    for directory in writer.iterdir():
        for path in directory.glob("**/prompts.json"):
            titles.update(normalized(r["prompt"]) for r in read(path)["prompts"])
    personal = read(LEGACY / "personal" / "manifest.json")["prompts"]
    personal_hashes = {r["prompt_sha256"] for r in personal}
    for r in personal:
        answers.update(r["candidate_sha256"].values())
    pool = (row for i, path in paths.items() for row in eligible_rows(i, path))
    records, data = [], {}
    for _, key, record, row in sorted(pool, key=lambda x: (x[0], x[2]["shard"])):
        pid, session = record["prompt_id"], record["session_sha256"]
        shas = set(record["candidate_sha256"].values())
        if (
            pid in data
            or key in titles
            or session in sessions
            or shas & answers
            or record["prompt_sha256"] in personal_hashes
        ):
            continue
        titles.add(key)
        answers.update(shas)
        sessions.add(session)
        records.append(record)
        data[pid] = row
    if {r["shard"] for r in records} != set(FINAL):
        raise ValueError("A registered final shard supplied no eligible prompts")
    dump(ART / "manifest.json", {"source": ROOT, "revision": REV, "shards_sha256": FINAL, "prompts": records})
    dump(WORK / "payloads.json", data)
    return records, data


def research_predictions(payload, keys, spec, live, jobs):
    directory = ART / "research-text"
    release = load_release(HERE / spec["research_release"])
    if live:
        return judge(payload, directory, release, local=True, jobs=jobs)
    inputs = read(directory / "input-key.json")
    if inputs["inputs"] != keys or inputs["mode"] != "local":
        raise ValueError("The research model saw different drafts")
    signals = read(directory / "text-signals.json")
    features = local_vectors(signals["lexical"], signals["semantic"])
    model = release["local"]["pair"]
    result = {
        pid: verdict(features[pid], k["stories"], None, model["model"], model["calibration"])
        for pid, k in keys.items()
    }
    if read(directory / "judgments.json") != result:
        raise ValueError("The research scores did not replay")
    return result


def metrics(records):
    decisive = [r for r in records if r["preferred"]]
    return {
        "pairs": len(records),
        "decisive": len(decisive),
        "readers": {
            a: {
                **summarize(records, a),
                "reverse": interval([r["predictions"][a]["reverse"] == r["preferred"] for r in decisive]),
                "agreed_decisive": interval(
                    [
                        r["predictions"][a]["choice"] == r["preferred"]
                        for r in decisive
                        if r["predictions"][a]["stable"]
                    ]
                ),
            }
            for a in ARMS
        },
        "paired": {a: paired(records, a, "plain") for a in ("judge", "research")},
    }


def run(jobs, live=True, verify_source=False):
    spec = freeze()
    if live or verify_source:
        records, payload = sample()
    else:
        records, payload = read(ART / "manifest.json")["prompts"], None
    keys = {
        r["prompt_id"]: {"prompt_sha256": r["prompt_sha256"], "stories": r["candidate_sha256"]}
        for r in records
    }
    if payload is not None and input_keys(payload) != keys:
        raise ValueError("Reconstructed Arena input hashes differ")
    reads = read_pairs(
        ART / "ballots",
        keys,
        payload,
        arms=ARMS[:2],
        live=live,
        workers=jobs,
        backend=spec["reader"],
    )
    research = research_predictions(payload, keys, spec, live, jobs)
    results = []
    for r in records:
        pid = r["prompt_id"]
        pred = {
            a: {
                "choice": x["choice"],
                "reverse": x["reverse"],
                "stable": x["agreed"] is not None,
                "recommended": x["qualified"],
            }
            for a, x in reads[pid].items()
        }
        pick = research[pid]["choice"]
        pred["research"] = {"choice": pick, "reverse": pick, "stable": True, "recommended": None}
        results.append({**r, "predictions": pred})
    dump(ART / "predictions.json", results)
    result = {
        "freeze_sha256": evidence_digest(ART / "freeze.json"),
        "pooled": metrics(results),
        "shards": {i: metrics([r for r in results if r["shard"] == i]) for i in FINAL},
    }
    dump(ART / "results.json", result)
    summary = {a: result["pooled"]["readers"][a]["forced"] for a in ARMS}
    print("Final human-vote comparison", summary)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("freeze", "run", "replay", "seal", "verify"))
    parser.add_argument("--jobs", type=int, default=10)
    parser.add_argument(
        "--source", action="store_true", help="Reconstruct source text and verify request digests on replay"
    )
    args = parser.parse_args()
    if args.action == "freeze":
        freeze()
        print("Frozen readers and test shards. Shard 6 reserved.")
    elif args.action in ("run", "replay"):
        run(args.jobs, args.action == "run", args.source)
    else:
        count = check_inventory(ART / "EVIDENCE.sha256", all_evidence(ART), verify=args.action == "verify")
        print(f"{count} evidence files checked")
