"""Verify Jamie's blind ballot, the four pre-recorded predictions, and the historical comparisons."""
from datetime import datetime
from pathlib import Path
import re
import subprocess

from top1 import ARMS, ART, HERE, digest, draw, dump, eligible_reading, parse, read, request_text


def historical_prose(ref):
    text = subprocess.check_output(["git", "show", ref], cwd=HERE.parent).decode("utf-8").strip()
    text = re.sub(r"\A---\r?\n.*?\r?\n---(?:\r?\n|$)", "", text, count=1, flags=re.S).strip()
    lines = text.splitlines()
    while lines and (not lines[0].strip() or lines[0].startswith("# ")):
        lines.pop(0)
    return "\n".join(lines).strip()


def replay(out=ART):
    personal = out / "personal"
    settings = read(out / "reader-settings.json")
    packet = (personal / "READ.md").read_text(encoding="utf-8")
    provenance = read(personal / "fresh-provenance.json")
    human = read(personal / "human-ballot.json")
    if digest(packet) != human["packet_sha256"] or digest(packet) != provenance["packet_sha256"]:
        raise ValueError("The reading packet differs from the one Jamie read")
    if human["choice"] not in ("A", "B", "no preference"):
        raise ValueError("Invalid human ballot")
    prompt, remainder = packet.split("\n## Draft A\n")
    a, remainder = remainder.split("\n## Draft B\n")
    b, _ = remainder.split("\n## Your ballot\n")
    fresh = {"prompt": prompt.split("\n", 1)[1].strip(), "stories": {"A": a.strip(), "B": b.strip()}}
    for side, text in fresh["stories"].items():
        if digest(text) != provenance["drafts"][side]["sha256"]:
            raise ValueError("Draft text differs from the authoring record")
    payload = {"fresh": fresh}
    for name, row in read(personal / "historical-sources.json").items():
        ref = row["A"]["git_ref"]
        _, path = ref.split(":", 1)
        source = HERE.parent / Path(path).with_name("prompt.md")
        line = next(s for s in source.read_text(encoding="utf-8").splitlines() if "[WP]" in s)
        stories = {side: historical_prose(meta["git_ref"]) for side, meta in row.items()}
        if any(digest(text) != row[side]["judged_sha256"] for side, text in stories.items()):
            raise ValueError("Historical prose differs from the judged version")
        payload[name] = {"prompt": line.removeprefix("[WP] ").strip(), "stories": stories}
    results = {}
    for name in payload:
        results[name] = {}
        for arm in ARMS:
            ballots = []
            for order in (1, 2):
                path = personal / "predictions" / f"{name}-{arm}-{order}.json"
                record = read(path)
                sides = ["A", "B"]
                if bool(int(draw("personal-primary", name), 16) % 2) != (order == 2):
                    sides.reverse()
                task = {"arm": arm, "pid": name, "order": order, "slot": 0, "sides": sides}
                request = request_text(settings["readers"][arm], [task], payload)
                if (record["tasks"] != [task] or record["request_sha256"] != digest(request)
                        or record["models"] != [settings["model"]] or record["system_sha256"] != digest(settings["system_prompt"])):
                    raise ValueError(f"Personal prediction request differs: {path}")
                if name == "fresh" and (human["prediction_sha256"].get(path.name) != digest(path.read_text(encoding="utf-8"))
                        or datetime.fromisoformat(record["finished_utc"]) > datetime.fromisoformat(human["recorded_utc"])):
                    raise ValueError("Prediction differs from the pre-ballot record")
                choice, = parse(record["raw"], 1, arm)
                side = choice["choice"]
                follow = choice.get("traits", {}).get("follow")
                ballots.append({"order": order, "choice": sides[side == "two"], "confidence": choice["confidence"],
                                "eligible": eligible_reading(side, choice["confidence"], follow, arm == "judge")})
            first, second = ballots
            verdict = {"ballots": ballots, "confirmed": first["choice"] if first["choice"] == second["choice"]
                       and all(b["eligible"] for b in ballots) else None}
            if name == "fresh":
                verdict["primary_matches_human"] = first["choice"] == human["choice"] if human["choice"] in ("A","B") else None
            results[name][arm] = verdict
    dump(personal / "results.json", results)
    return results


if __name__ == "__main__":
    for case, arms in replay().items():
        print(case, {arm: ([b["choice"] for b in v["ballots"]], v["confirmed"]) for arm, v in arms.items()})
