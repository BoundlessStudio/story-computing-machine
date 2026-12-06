"""Run the matched selector trial or replay from its evidence directory."""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from zipfile import Path as ZipPath, ZipFile

ART = Path(__file__).resolve().parent
sys.path.insert(0, str(ART.parents[1]))
from collection_selector import describe, load_rosters, prepare, prompt_key, select
from engine import ROOT, digest, dump, parallel, read
from evidence_inventory import evidence_digest
from manuscript_audit import audit
from paired_reader import input_keys, pair, read_pairs

PRIOR = ART.with_name("independent-stories-2026-12-05")
WORK = ROOT / "tmp" / ART.name
GROUPS = read(ART / "prompts.json")
PROMPTS = {p: text for group in GROUPS.values() for p, text in group.items()}


def inputs(work):
    if evidence_digest(PRIOR / "readings.zip") != read(ART / "freeze.json")["prior_archive"]:
        raise ValueError("The reference manuscripts have changed")
    with ZipFile(PRIOR / "readings.zip") as z:
        source = ZipPath(z) / "candidate"
        winners, models = read(source / "finished.json"), read(source / "models.json")
        plain = read(ZipPath(z) / "plain" / "finished.json")
        fields, incumbents = {}, {}
        for group, prompts in GROUPS.items():
            section = source / group
            slate, chosen = load_rosters(prompts, winners, section / "readings" / "selection", section / "work")
            fields.update(slate)
            incumbents.update(chosen)
    for arm, stories in (("current", winners), ("plain", plain)):
        dump(work / arm / "finished.json", stories)
    for arm in ("current", "candidate", "cold"):
        dump(work / arm / "models.json", models)
    return fields, incumbents, models


def seed(work, models, jobs, live):
    index = (ROOT / "stories/PROMPTS-2026-12-02.md").read_text(encoding="utf8")
    records = re.findall(r"^\| \[(s\d+-\d+)\]\([^\n]*? \| \[[^\n]*?\]\(([^()]+/story\.md)\) \|", index, re.M)
    if len(records) != 1000:
        raise ValueError("December source manifest changed")
    rows = sorted(records, key=lambda row: digest("collection-shelf-v1\n" + row[0]))[:16]

    def load(row):
        pid, rel = row
        path = ROOT / "stories" / rel
        text = path.read_text(encoding="utf8").strip()
        prompt = path.with_name("prompt.md").read_text(encoding="utf8").removeprefix("# Prompt").strip()
        prompt = prompt.removeprefix("[WP]").strip()
        return {"key": prompt_key(prompt), "prompt": prompt, "sha256": digest(text),
                "card": describe(prompt, text, work / "seed", models["reader"], live),
                "source": path.relative_to(ROOT).as_posix()}

    entries = list(parallel("Reading the starter shelf", jobs, rows, load).values())
    if {r["key"] for r in entries} & {prompt_key(p) for p in PROMPTS.values()}:
        raise ValueError("The starter shelf overlaps the test prompts")
    dump(work / "seed.json", entries)
    return entries


def generate(arm, work, jobs, live):
    fields, old, models = inputs(work)
    recipe = read(ART / "freeze.json")["recipe"]
    if arm == "seed":
        seed(work, models, jobs, live)
        return
    shelf = read(work / "seed.json") if arm == "candidate" else []
    cards, votes = prepare(fields, work / "shared", recipe, models, jobs, live)
    stories, entries = select(fields, old, cards, votes, shelf, work / arm, models, live)
    dump(work / arm / "finished.json", stories)
    dump(work / arm / "entries.json", entries)


def compare(control, work, jobs, live):
    versions = {a: read(work / a / "finished.json") for a in (control, "candidate")}
    folder = work / ("versus-" + control)
    payload, key = {}, {}
    for p, prompt in PROMPTS.items():
        payload[p], key[p] = pair(prompt, {a: stories[p] for a, stories in versions.items()})
    dump(folder / "key.json", key)
    read_pairs(folder, input_keys(payload), payload, arms=("plain", "judge"), live=live, workers=jobs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("seed", "candidate", "cold", "prepare", "versus-current", "versus-plain",
                                           "books-current", "books-candidate", "books-cold"))
    parser.add_argument("--jobs", type=int, default=12)
    args = parser.parse_args()
    if args.stage.startswith("books-"):
        inputs(WORK)
        audit(PROMPTS, WORK, args.stage[6:], "books", args.jobs, True, check_setups=True)
    elif args.stage.startswith("versus-"):
        compare(args.stage[7:], WORK, args.jobs, True)
    elif args.stage == "prepare":
        fields, _, models = inputs(WORK)
        prepare(fields, WORK / "shared", read(ART / "freeze.json")["recipe"], models, args.jobs, True)
    else:
        generate(args.stage, WORK, args.jobs, True)
