"""An isolated Codex CLI reader. Reject any event indicating access outside the submitted text."""

import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import time

CODEX_MODEL = "gpt-6.2-astra"
CODEX_FLAGS = [
    "exec",
    "--skip-git-repo-check",
    "--ephemeral",
    "--ignore-user-config",
    "-s",
    "read-only",
    "-m",
    CODEX_MODEL,
    "-c",
    'model_reasoning_effort="low"',
    "-c",
    'web_search="disabled"',
    "--json",
]


def backend_settings(provider):
    if provider != "astra":
        raise ValueError(f"Unknown alternative reader {provider}")
    return {
        "provider": "astra",
        "model": CODEX_MODEL,
        "argv": CODEX_FLAGS,
        "cli_version": subprocess.check_output([shutil.which("codex"), "--version"], text=True).strip(),
        "identity_evidence": "Pinned CLI model argument. The event stream does not attest the serving model.",
        "wire_format": "system_prompt + two LF + request text, encoded as UTF-8 on stdin",
    }


def codex_read(executable, settings, message, system, timeout):
    started = time.monotonic()
    with tempfile.TemporaryDirectory(prefix="creative-reader-") as folder:
        path = Path(folder) / "last-message.txt"
        result = subprocess.run(
            [executable, *settings["argv"], "-C", folder, "-o", str(path), "-"],
            cwd=folder,
            input=(system + "\n\n" + message).encode("utf-8"),
            capture_output=True,
            timeout=timeout,
        )
        events = []
        for line in result.stdout.decode("utf-8", errors="replace").splitlines():
            try:
                events.append(json.loads(line))
            except json.JSONDecodeError:
                continue
        if result.returncode or not path.exists():
            errors = [
                str(e.get("message") or (e.get("error") or {}).get("message", ""))
                for e in events
                if e.get("type") in ("error", "turn.failed")
            ]
            raise RuntimeError(("Codex reader failed: " + " ".join(errors))[:450])
        if any(e.get("item", {}).get("type") not in (None, "agent_message", "reasoning") for e in events):
            raise RuntimeError("Voided a Codex reading that invoked a tool")
        sessions = [e["thread_id"] for e in events if e.get("type") == "thread.started"]
        if len(sessions) != 1 or not any(e.get("type") == "turn.completed" for e in events):
            raise ValueError("Incomplete Codex session")
        return {
            "raw": path.read_text(encoding="utf-8"),
            "models": [settings["model"]],
            "request_id": sessions[0],
            "duration_ms": round(1000 * (time.monotonic() - started)),
            "stop_reason": "turn.completed",
            "model_identity": "requested via CLI",
            "tool_events": 0,
        }
