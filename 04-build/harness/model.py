"""The model call. The harness sends one prompt and gets text back.

By default it runs Claude Code headless (`claude -p`) with no tools, so it uses
the login you already have: no API key and no extra cost. The model cannot call
a tool from here. Only the code blocks call tools, through the adapter.

The `claude` command has to be installed and signed in on this computer. The
harness looks for it on your PATH, then where the installers put it.

To use another agent, set MODEL_CMD to a command that reads the prompt on stdin
and prints the answer, for example:  MODEL_CMD="codex exec -"
"""
from __future__ import annotations

import os
import shlex
import shutil
import subprocess
import tempfile
from pathlib import Path

TIMEOUT = int(os.environ.get("MODEL_TIMEOUT", "240"))
FLAGS = ["-p", "--tools", "", "--output-format", "text", "--no-session-persistence"]

INSTALL_HELP = (
    "The 'claude' command was not found on this computer. Install Claude Code's command-line tool:\n"
    "     Mac:                 curl -fsSL https://claude.ai/install.sh | sh\n"
    "     Windows PowerShell:  irm https://claude.ai/install.ps1 | iex\n"
    "   Then open a new terminal, type claude, press Enter, sign in with your Claude account, and type /exit."
)
SANDBOX_HELP = ("This shell is a sandbox where claude cannot reach the model, such as a Cowork chat in the Claude app. "
                "Run the lab in Claude Code on your own computer: the Code tab in the Claude app, or claude in your terminal.")
LOGIN_HELP = ("The 'claude' command is installed but not signed in. Open a terminal, type claude, press Enter, "
              "sign in with your Claude account in the browser, then type /exit and run this again.")


class ModelError(Exception):
    pass


def find_claude() -> str:
    found = shutil.which("claude")
    if found:
        return found
    home = Path.home()
    for candidate in (home / ".local" / "bin" / "claude", home / ".local" / "bin" / "claude.exe",
                      home / ".claude" / "local" / "claude", Path("/opt/homebrew/bin/claude"),
                      Path("/usr/local/bin/claude")):
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return str(candidate)
    return ""


def _env() -> dict:
    env = dict(os.environ)
    # The lab runs inside a Claude Code session. The headless call is a separate one.
    for key in ("CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT", "CLAUDE_CODE_SSE_PORT"):
        env.pop(key, None)
    return env


def _run(cmd: list[str], prompt: str) -> subprocess.CompletedProcess:
    # Run outside the repo, so the call sees only the prompt, not the repo's files.
    with tempfile.TemporaryDirectory() as tmp:
        return subprocess.run(cmd, input=prompt, capture_output=True, text=True, encoding="utf-8",
                              errors="replace", timeout=TIMEOUT, cwd=tmp, env=_env())


def call_model(prompt: str) -> str:
    custom = os.environ.get("MODEL_CMD", "").strip()
    if custom:
        cmds = [shlex.split(custom)]
    else:
        claude = find_claude()
        if not claude:
            raise ModelError(INSTALL_HELP)
        cmds = [[claude, *FLAGS], [claude, "-p"]]
    last = ""
    for cmd in cmds:
        try:
            result = _run(cmd, prompt)
        except subprocess.TimeoutExpired:
            raise ModelError(f"The model took longer than {TIMEOUT} seconds.")
        except FileNotFoundError:
            raise ModelError(f"Could not run: {cmd[0]}")
        out = (result.stderr or "") + (result.stdout or "")
        if result.returncode == 0 and result.stdout.strip():
            return result.stdout.strip()
        if not custom and "not enabled in this environment" in out.lower():
            raise ModelError(SANDBOX_HELP + "\n   (" + out.strip()[-200:] + ")")
        if not custom and any(word in out.lower() for word in ("/login", "not logged in", "log in", "invalid api key", "authentication")):
            raise ModelError(LOGIN_HELP + "\n   (" + out.strip()[-200:] + ")")
        last = out.strip()
    raise ModelError(last[-600:] or "The model returned nothing.")
