#!/usr/bin/env python3
"""Have a Codex reader judge hand-offs that judge/contests.py or judge/versus.py has dealt.

A batch of contests, read by Codex under a label of its own:

    python3 judge/contests.py batch tune-1 --judge judge/judge-0.md --per 10 --name judge-0-codex --model codex
    python3 judge/codex.py tune-1 judge-0-codex [--model <name>] [--effort <low|medium|high>] [--jobs 4] [--only 1,2]
    python3 judge/contests.py score tune-1

Any other hand-offs (ours against theirs, two of ours), read again by Codex beside the readings they already have:

    python3 judge/codex.py --files tmp/writer/base-3/handoffs/rpair-*.txt tmp/writer/base-3/handoffs/ppair-*.txt
    python3 judge/versus.py score base-3 --answers answers-codex

In that form each answer goes to an `answers-codex` folder next to the hand-offs' `answers` folder, under the
hand-off's own name. Add --dry to either form to build the messages and report their size without calling Codex.

The Codex CLI has to be installed and signed in (`codex login status`). Each hand-off becomes one `codex exec` call.
The reader is given the judge's instructions and its stories in the message itself, is started in an empty folder
and is told to open nothing, so it cannot come across the key. Its last message is saved as the answer file. A
hand-off that already has all its lines is skipped, so the command can be run again after a failure.
"""
import glob
import json
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def arg(argv, name, default=None):
    return argv[argv.index(name) + 1] if name in argv and argv.index(name) + 1 < len(argv) else default


def message(handoff):
    """The hand-off with its files folded in, so the reader needs to open nothing."""
    text = handoff.read_text(encoding="utf-8")
    files = []
    for entry in re.findall(r"^[ \t]*- (.+)$", text, re.M):
        path = Path(entry.removesuffix(", the three stories already marked. You write nothing about them.").strip())
        if path.is_absolute():
            files.append(path)
    first = re.search(r"^Read (.+?) first and follow it", text, re.M)
    if not first:
        raise ValueError("Missing reader instruction path in %s" % handoff)
    instructions = Path(first.group(1)).read_text(encoding="utf-8").strip()
    solo = "ONE " in text and "PAIR " not in text
    parts = ["You are one reader. Everything you need is in this message. Run no commands, open no files, search "
             "for nothing. Your instructions come first, then what you are to read.",
             "", "# Your instructions", "", instructions, ""]
    for f in files:
        parts += ["", "-" * 60, "", f.read_text(encoding="utf-8").strip(), ""]
    ids = re.findall(r"^(?:PAIR|ONE) ([\w-]+)\b", text, re.M)
    templates = re.findall(r"^`((?:PAIR|CMP|ANS|ONE) <[^`]+)`$", instructions, re.M)
    if not ids or not templates or len(set(ids)) != len(ids):
        raise ValueError("Missing or duplicate ballot IDs or missing form in %s" % handoff)
    form = [re.sub(r"<[^>]+>", name, template, count=1) for template in templates for name in ids]
    parts += ["", "-" * 60, "",
              "That is everything. Each %s is a separate piece of reading: finish one before you start the next, and "
              "do not compare across them." % ("story" if solo else "pair"),
              "",
              "Your whole reply is your report. Write it as the instructions say, and end it with these lines filled "
              "in, one each, with nothing after them:", ""] + form
    return "\n".join(parts) + "\n", form


def complete(path, form):
    if not path.is_file() or not form:
        return False
    lines = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        parts = line.split()
        if not parts or parts[0] not in ("PAIR", "CMP", "ONE", "ANS"):
            continue
        size = 3 if parts[0] == "ANS" else 2
        key = tuple(parts[:size])
        if key in lines:
            return False
        lines[key] = parts[size:]
    for template in form:
        parts = template.split()
        kind = parts[0]
        values = lines.pop(tuple(parts[:3 if kind == "ANS" else 2]), [])
        if kind == "PAIR":
            if len(values) != 2 or values[0] not in ("one", "two") or values[1] not in ("sure", "fairly", "toss"):
                return False
            continue
        fields = set(re.findall(r"\b(\w+)=<", template))
        if not fields or len(fields) != len(values):
            return False
        numbers = bool(fields & {"lost", "clash"})
        for field in values:
            name, _, value = field.partition("=")
            if name not in fields:
                return False
            fields.remove(name)
            if name == "glad":
                valid = re.fullmatch(r"\d+(?:\.\d+)?", value) and 1 <= float(value) <= 10
            elif numbers:
                valid = re.fullmatch(r"\d+", value)
            elif kind == "CMP":
                valid = value in ("one", "two", "same")
            else:
                valid = value in ("yes", "somewhat", "no")
            if not valid:
                return False
    return not lines


def run_one(handoff, out, model, effort, logs):
    text, form = message(handoff)
    if complete(out, form):
        return out.name, "kept"
    if out.exists():
        out.replace(out.with_suffix(".invalid"))
    cmd = ["codex", "exec", "--skip-git-repo-check", "--ephemeral", "-s", "read-only", "--json"]
    if model:
        cmd += ["-m", model]
    if effort:
        cmd += ["-c", 'model_reasoning_effort="%s"' % effort]
    pending = out.with_suffix(".pending")
    pending.unlink(missing_ok=True)
    log = logs / (out.stem + ".jsonl")
    with tempfile.TemporaryDirectory(prefix="codex-reader-") as directory, open(log, "w", encoding="utf-8") as events:
        done = subprocess.run([*cmd, "-C", directory, "-o", str(pending), "-"], input=text, encoding="utf-8",
                              stdout=events, stderr=subprocess.STDOUT)
    ran = [l for l in log.read_text(encoding="utf-8", errors="replace").splitlines()
           if '"command_execution"' in l or '"file_change"' in l or '"web_search"' in l or '"mcp_tool_call"' in l]
    if ran:                                     # it was told to read only its message; a reader that looked elsewhere is void
        if pending.is_file():
            pending.replace(out.with_suffix(".void"))
        return out.name, "VOID: it ran %d tool calls" % len(ran)
    if done.returncode or not complete(pending, form):
        return out.name, "FAILED (exit %d): see %s" % (done.returncode, log)
    pending.replace(out)
    return out.name, "done"


def main(argv):
    if len(argv) < 3:
        sys.exit(__doc__)
    model, effort, dry = arg(argv, "--model"), arg(argv, "--effort"), "--dry" in argv
    if argv[1] == "--files":
        patterns = [f for f in argv[2:] if not f.startswith("--") and f.endswith(".txt")]
        hands = sorted({Path(f).resolve() for pattern in patterns for f in glob.glob(pattern)})
        outs = [h.parent.parent / "answers-codex" / (h.stem + ".md") for h in hands]
        logs = [h.parent.parent / "codex-logs" for h in hands]
    else:
        run, label = argv[1], argv[2]
        work = ROOT / "tmp" / "judge" / run
        key = json.loads((ROOT / "tmp" / "judge-held" / run / "key.json").read_text(encoding="utf-8"))
        if label not in key["dealt"]:
            sys.exit("%s has not been dealt in %s. Deal it first with contests.py batch (or solo) --name %s." % (label, run, label))
        hands = sorted((work / "handoffs").glob(label + "-[0-9]*.txt"))
        only = arg(argv, "--only")
        if only:
            keep = {int(n) for n in only.split(",")}
            hands = [h for h in hands if int(h.stem.rsplit("-", 1)[1]) in keep]
        outs = [work / "answers" / (h.stem + ".md") for h in hands]
        logs = [work / "codex-logs"] * len(hands)
    if not hands:
        sys.exit("No hand-offs matched.")
    if dry:
        for h in hands:
            text, form = message(h)
            print("%-28s %6d words, %d lines to fill in" % (h.name, len(text.split()), len(form)))
        return 0
    for folder in set(logs) | {o.parent for o in outs}:
        folder.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(int(arg(argv, "--jobs", 4))) as pool:
        jobs = [pool.submit(run_one, h, o, model, effort, lg) for h, o, lg in zip(hands, outs, logs)]
        bad = 0
        for j in jobs:
            name, how = j.result()
            bad += how not in ("done", "kept")
            print("%-28s %s" % (name, how), flush=True)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
