"""Persist a bounded shelf of winners and freeze the shelf used by each selection."""
import json
import os
import sqlite3
import subprocess
from contextlib import closing
from pathlib import Path

from collection_selector import WINDOW
from engine import HERE, ROOT, digest, dump, read

STARTER = HERE / "evaluations/collection-selection-2026-12-06/starter-shelf.json"


def database_path():
    if override := os.environ.get("WRITER_HISTORY_DB"):
        return Path(override).expanduser().resolve()
    try:
        repo = subprocess.run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"],
                              cwd=ROOT, capture_output=True, text=True, check=True)
    except (OSError, subprocess.CalledProcessError):
        return HERE / "runs" / ".winner-history.sqlite3"
    return Path(repo.stdout.strip()) / "story-writer" / "winner-history.sqlite3"


def recent(db, use_starter):
    rows = db.execute("SELECT entry FROM winners ORDER BY seq DESC LIMIT ?", (WINDOW,)).fetchall()
    saved = [json.loads(row[0]) for row in reversed(rows)]
    if not use_starter:
        return saved
    keys = {row["key"] for row in saved}
    return ([r for r in read(STARTER) if r["key"] not in keys] + saved)[-WINDOW:]


def with_history(folder, signature, decide, live, use_starter=True):
    checkpoint = folder / "history.json"

    def run(snapshot):
        if snapshot["signature"] != signature:
            raise ValueError("The shelf belongs to different finalists")
        shelf = snapshot["shelf"]
        version = digest(json.dumps(shelf, ensure_ascii=False, sort_keys=True))
        return decide(shelf, folder / "passes" / version)

    if checkpoint.exists():
        return run(read(checkpoint))
    if not live:
        raise ValueError("Missing recorded winner history")
    path = database_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    token = digest(str(folder.resolve()) + "\n" + signature)
    with closing(sqlite3.connect(path, timeout=3600)) as db, db:
        # Only winner selection is serialized. Drafting and the independent readings can run concurrently.
        db.execute("BEGIN IMMEDIATE")
        db.execute("CREATE TABLE IF NOT EXISTS winners "
                   "(seq INTEGER PRIMARY KEY AUTOINCREMENT, prompt TEXT NOT NULL UNIQUE, entry TEXT NOT NULL)")
        db.execute("CREATE TABLE IF NOT EXISTS selections (token TEXT PRIMARY KEY, snapshot TEXT NOT NULL)")
        receipt = db.execute("SELECT snapshot FROM selections WHERE token = ?", (token,)).fetchone()
        snapshot = json.loads(receipt[0]) if receipt else {"signature": signature, "shelf": recent(db, use_starter)}
        selected, entries, evidence = run(snapshot)
        if not receipt:
            db.executemany("INSERT OR REPLACE INTO winners(prompt, entry) VALUES (?, ?)",
                           [(r["key"], json.dumps(r, ensure_ascii=False)) for r in entries])
            db.execute("DELETE FROM winners WHERE seq NOT IN (SELECT seq FROM winners ORDER BY seq DESC LIMIT ?)",
                       (WINDOW,))
            db.execute("INSERT INTO selections VALUES (?, ?)", (token, json.dumps(snapshot, ensure_ascii=False)))
    # A crash after commit recovers the exact snapshot from the receipt, without publishing twice.
    dump(checkpoint, snapshot)
    return selected, entries, evidence
