"""Run isolated generation and readership calls with replayable request evidence."""

import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "judge"))

from reader_backend import backend_settings, codex_read
from top1 import now, read
from top1_sample import digest, dump

WRITER_SYSTEM = "You are a fiction writer. Use only the supplied text. Return the complete story by itself."
READER_SYSTEM = "You are a fiction reader. Follow the reading instructions and use only the text provided."
OPENING = (
    "Write the complete story you would post in reply to this r/WritingPrompts prompt, for the readers "
    "who clicked it wanting to see what someone would make of it. Return the story alone, with no title, "
    "prompt, or note."
)


def model_settings(recipe):
    reader = backend_settings(recipe["reader_provider"])
    args = reader["argv"].copy()
    args[args.index("-m") + 1] = recipe["writer_model"]
    args[args.index('model_reasoning_effort="low"')] = f'model_reasoning_effort="{recipe["writer_effort"]}"'
    writer = {**reader, "model": recipe["writer_model"], "argv": args}
    return {"writer": writer, "reader": reader}


def parallel(label, jobs, keys, function):
    results = {}
    if not keys:
        return results
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        futures = {pool.submit(function, key): key for key in keys}
        try:
            for index, future in enumerate(as_completed(futures), 1):
                results[futures[future]] = future.result()
                if index % 25 == 0 or index == len(keys):
                    print(f"{label}  {index}/{len(keys)}", flush=True)
        except BaseException:
            for future in futures:
                future.cancel()
            raise
    return {key: results[key] for key in keys}


def call(path, model, message, system, parse, live=True):
    expected = digest(system + "\n\n" + message)

    def parsed(record):
        if (
            record["request_sha256"] != expected
            or record["models"] != [model["model"]]
            or record["tool_events"] != 0
            or not record["request_id"]
        ):
            raise ValueError(f"The saved request differs at {path}")
        return parse(record["raw"])

    if path.is_file():
        return parsed(read(path))
    if not live:
        raise ValueError(f"Missing saved response at {path}")
    pending = path.parent / "attempts"
    offset = len(list(pending.glob(path.stem + "-*.json")))
    for attempt in range(1, 5):
        start = now()
        try:
            result = codex_read(shutil.which("codex"), model, message, system, timeout=300)
        except subprocess.TimeoutExpired:
            error = "CLI timeout"
        except (RuntimeError, ValueError) as exc:
            error = str(exc)
        else:
            item = {**result, "request_sha256": expected, "started_utc": start, "finished_utc": now()}
            try:
                value = parsed(item)
            except ValueError as exc:
                error = str(exc)
            else:
                dump(path, item)
                return value
        dump(
            pending / f"{path.stem}-{offset + attempt:03d}.json",
            {"request_sha256": expected, "started_utc": start, "error": error},
        )
        if attempt == 4 or re.search(
            r"weekly limit|usage limit|quota|429|model.*not supported", error, re.IGNORECASE
        ):
            raise RuntimeError(f"{path.name} {error}")
        time.sleep(attempt)


def story(raw):
    text = raw.strip()
    if not text or text in {"DONE", "READY"} or text.startswith("```"):
        raise ValueError("Expected complete story prose")
    return text


def draft(prompts, numbers, directory, models, jobs, live=True):
    brief = (HERE / "brief.md").read_text(encoding="utf-8").strip()
    keys = [(p, d) for p in prompts for d in numbers]

    def make(key):
        pid, number = key
        message = f"{OPENING}\n\n{brief}\n\nWriting prompt\n{prompts[pid]}\n"
        return call(
            directory / f"{pid}-draft-{number}.json", models["writer"], message, WRITER_SYSTEM, story, live
        )

    outputs = parallel("Drafts", jobs, keys, make)
    return {pid: {f"d{d}": outputs[pid, d] for d in numbers} for pid in prompts}
