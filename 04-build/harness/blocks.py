"""The code blocks. Each one is a fixed read through tools/marlow_adapter.py,
so every call lands in the trace (04-build/trace.jsonl). No model runs here.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ADAPTER = ROOT / "tools" / "marlow_adapter.py"


class Section(dict):
    """'- key: value' lines from one tool result. Keys are lower case. A key can repeat."""

    def __init__(self, text: str):
        super().__init__()
        self.text = text
        self.multi: dict[str, list[str]] = {}
        for line in text.splitlines():
            match = re.match(r"^\s*-\s*([^:]+):\s*(.*)$", line)
            if match:
                key, value = match.group(1).strip().lower(), match.group(2).strip()
                self.multi.setdefault(key, []).append(value)
                self.setdefault(key, value)

    def get(self, key, default=None):  # noqa: D401
        return super().get(key.lower(), default)

    def get_all(self, key: str) -> list[str]:
        return self.multi.get(key.lower(), [])


class Blocked(Exception):
    """The adapter refused a read because the service account has no access."""


def adapter(*args: str, run: str = "", stdin: str | None = None) -> subprocess.CompletedProcess:
    env = dict(os.environ)
    env["PYTHONIOENCODING"] = "utf-8"  # Windows: pass text as UTF-8, not the console code page
    if run:
        env["MARLOW_RUN"] = run
    return subprocess.run(
        [sys.executable, str(ADAPTER), *args],
        cwd=str(ROOT), env=env, input=stdin, capture_output=True,
        text=True, encoding="utf-8", errors="replace",
    )


def read_request(case: str, run: str) -> str:
    result = adapter("read", "request", "--case", case, run=run)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "could not read the request")
    return result.stdout.strip()


def read_system(tool: str, client: str, case: str, run: str) -> Section:
    result = adapter("call", tool, client, "--case", case, run=run)
    if result.returncode == 3:
        raise Blocked(result.stderr.strip())
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or f"{tool} failed")
    return Section(result.stdout)


def client_of(case: str) -> str:
    text = (ROOT / "04-build" / "cases" / f"{case}.md").read_text(encoding="utf-8")
    match = re.search(r"^- client id:\s*(\S+)", text, re.MULTILINE)
    return match.group(1) if match else ""


def record_model(case: str, block: str, prompt: str, answer: str, run: str) -> str:
    """Save what the model was sent and what came back, and log the call in the trace."""
    runs = ROOT / "04-build" / "runs"
    runs.mkdir(parents=True, exist_ok=True)
    sent, back = runs / f"{run}.{block}.prompt.md", runs / f"{run}.{block}.answer.md"
    sent.write_text(prompt, encoding="utf-8")
    back.write_text(answer, encoding="utf-8")
    rel = lambda p: p.relative_to(ROOT).as_posix()
    adapter("model", block, "--case", case, "--prompt-file", rel(sent), "--answer-file", rel(back), run=run)
    return rel(sent)


def save_memo(case: str, memo: str, run: str) -> str:
    result = adapter("call", "memo.draft", "--case", case, run=run, stdin=memo)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "memo.draft failed")
    return result.stdout.strip().replace("Wrote ", "")
