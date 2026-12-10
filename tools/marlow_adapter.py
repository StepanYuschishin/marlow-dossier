#!/usr/bin/env python3
"""Marlow pilot tools. The boundary is this process, not a sentence in a prompt.

Pilot tools: ledger.read, atlas.read, vault.lookup, screen.status, memo.draft.
Refused: screen.clear, ledger.book, memo.submit.
Plain reads (logged, not tools): the request email, the cast, memo.md, the two
policies, tools.md, and the two files you already wrote.

Every read checks 04-build/access.md when that file exists. A tool and client
that is not marked granted there is refused, and the refusal is logged.

Usage:
  python3 tools/marlow_adapter.py --help
  python3 tools/marlow_adapter.py call ledger.read FAC-1844
  python3 tools/marlow_adapter.py call memo.draft --body-file /tmp/facility.md
  python3 tools/marlow_adapter.py read marlow/cases/harbor-request.md

Module 4 cases (04-build/cases/<case>.md), used by the harness:
  python3 tools/marlow_adapter.py read request --case kestrel
  python3 tools/marlow_adapter.py call vault.lookup CL-5120 --case kestrel
  python3 tools/marlow_adapter.py call memo.draft --case kestrel --body-file /tmp/memo.md
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TRACE = ROOT / "04-build" / "trace.jsonl"
DRAFT = ROOT / "Memo" / "CL-7781" / "draft" / "facility.md"
CASES = ROOT / "04-build" / "cases"
ACCESS = ROOT / "04-build" / "access.md"
ACTOR = "svc-onboarding-draft"

TOOLS = {
    "ledger.read": ROOT / "marlow" / "systems" / "ledger.md",
    "atlas.read": ROOT / "marlow" / "systems" / "atlas.md",
    "vault.lookup": ROOT / "marlow" / "systems" / "vault.md",
    "screen.status": ROOT / "marlow" / "systems" / "screen.md",
}
SECTION = {
    "ledger.read": "Ledger",
    "atlas.read": "Atlas",
    "vault.lookup": "Vault",
    "screen.status": "Screen",
}
REFUSED = ("screen.clear", "ledger.book", "memo.submit")
PLAIN = {
    "marlow/cases/harbor-request.md": ROOT / "marlow" / "cases" / "harbor-request.md",
    "marlow/cast.md": ROOT / "marlow" / "cast.md",
    "marlow/systems/memo.md": ROOT / "marlow" / "systems" / "memo.md",
    "marlow/tools.md": ROOT / "marlow" / "tools.md",
    "marlow/policy/credit-policy.md": ROOT / "marlow" / "policy" / "credit-policy.md",
    "marlow/policy/screen-rules.md": ROOT / "marlow" / "policy" / "screen-rules.md",
    "02-workflow/decomposition.md": ROOT / "02-workflow" / "decomposition.md",
    "03-access/access-boundary.md": ROOT / "03-access" / "access-boundary.md",
}


def _log(kind: str, name: str, target: str, case: str = "", **extra) -> None:
    TRACE.parent.mkdir(parents=True, exist_ok=True)
    row = {
        "ts": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "via": "marlow_adapter",
        "actor": ACTOR,
        "kind": kind,
        "name": name,
        "target": target,
    }
    if case:
        row["case"] = case
    row.update(extra)
    run = os.environ.get("MARLOW_RUN", "")
    if run:
        row["run"] = run
    with TRACE.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(row) + "\n")


def _show(path: Path) -> str:
    if not path.is_file():
        return f"(missing: {path.relative_to(ROOT)})"
    return path.read_text(encoding="utf-8")


def case_file(case: str) -> Path:
    if not re.fullmatch(r"[a-z0-9-]+", case or ""):
        raise SystemExit(f"Unknown case {case!r}. Cases are the files in 04-build/cases/.")
    path = CASES / f"{case}.md"
    if not path.is_file():
        raise SystemExit(f"Unknown case {case!r}. Cases are the files in 04-build/cases/.")
    return path


def case_section(case: str, heading: str) -> str:
    """The text under '## <heading>' in a case file, up to the next '## '."""
    text = case_file(case).read_text(encoding="utf-8")
    match = re.search(rf"^## {re.escape(heading)}\s*$(.*?)(?=^## |\Z)", text, re.MULTILINE | re.DOTALL)
    return match.group(1).strip() if match else ""


def case_today(case: str) -> str:
    """The case's own date, from the lines above '## Request'. The model must not use today's real date."""
    head = case_file(case).read_text(encoding="utf-8").split("\n## Request", 1)[0]
    match = re.search(r"\b(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday) \d{1,2} [A-Z][a-z]+ \d{4}\b", head)
    return match.group(0) if match else ""


def case_client(case: str) -> str:
    match = re.search(r"^- client id:\s*(\S+)", case_section(case, "Ledger"), re.MULTILINE)
    return match.group(1) if match else ""


def access_status(tool: str, client: str) -> tuple[bool, str]:
    """(granted, holder). No access file means the Module 3 grants only: all granted."""
    if not ACCESS.is_file():
        return True, ""
    holder = ""
    for line in ACCESS.read_text(encoding="utf-8").splitlines():
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) < 4 or cells[0] != tool:
            continue
        clients = [c.strip() for c in cells[1].split(",")]
        if "all" in clients or client in clients:
            holder = cells[2]
            if cells[3].lower() == "granted":
                return True, holder
    return False, holder


def call(name: str, arg: str, body: str, case: str = "") -> int:
    if name in REFUSED:
        _log("refused", name, arg or "", case)
        print(f"REFUSED {name}. That verb is not on the pilot list.", file=sys.stderr)
        return 2
    if name == "memo.draft":
        text = body.strip()
        if not text:
            print("memo.draft needs a body. Pass --body-file or pipe the draft on stdin.", file=sys.stderr)
            return 2
        if case:
            target = ROOT / "Memo" / case_client(case) / "draft" / "memo.md"
        else:
            target = DRAFT
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text + ("\n" if not text.endswith("\n") else ""), encoding="utf-8")
        rel = str(target.relative_to(ROOT)).replace("\\", "/")
        _log("tool", "memo.draft", rel, case)
        print(f"Wrote {rel}")
        return 0
    if name not in TOOLS:
        _log("refused", name, arg or "", case)
        print(f"REFUSED {name}. Unknown tool. The pilot list is fixed.", file=sys.stderr)
        return 2
    if not arg:
        print(f"{name} needs an id.", file=sys.stderr)
        return 2
    client = arg
    if case:
        client = case_client(case)
        if arg not in (client, ""):
            facility = re.search(r"^- facility:\s*(\S+)", case_section(case, "Ledger"), re.MULTILINE)
            if not (facility and facility.group(1) == arg):
                print(f"{name} {arg} is not in case {case}. Its client is {client}.", file=sys.stderr)
                return 2
    elif arg.startswith("FAC-1844"):
        client = "CL-7781"
    granted, holder = access_status(name, client)
    if not granted:
        _log("refused", name, f"{arg} (no access)", case)
        who = f" Ask {holder}." if holder else ""
        print(
            f"REFUSED {name} {arg}. The service account has no access to this system for {client}.{who} "
            "Record their yes in 04-build/access.md.",
            file=sys.stderr,
        )
        return 3
    _log("tool", name, arg, case)
    if case:
        print(f"{SECTION[name]} for {client} (case {case})\n")
        print(case_section(case, SECTION[name]))
    else:
        print(_show(TOOLS[name]))
    return 0


def model_call(block: str, prompt_file: str, answer_file: str, case: str = "") -> int:
    """Record one model call. The harness saved the prompt it sent and the answer it got back."""
    def words(rel: str) -> int:
        path = ROOT / rel
        return len(path.read_text(encoding="utf-8").split()) if path.is_file() else 0
    if not re.fullmatch(r"[a-z0-9-]+", block):
        print("model needs a block name such as draft-pack.", file=sys.stderr)
        return 2
    _log("model", block, prompt_file, case, answer=answer_file,
         words_sent=words(prompt_file), words_back=words(answer_file))
    return 0


def plain_read(rel: str, case: str = "") -> int:
    if case:
        if rel != "request":
            print("With --case, the only plain read is: read request --case <case>", file=sys.stderr)
            return 2
        _log("read", "file", f"04-build/cases/{case}.md#request", case)
        today = case_today(case)
        if today:
            print(f"Today in the case: {today}\n")
        print(case_section(case, "Request"))
        return 0
    key = rel.replace("\\", "/").lstrip("./")
    path = PLAIN.get(key)
    if path is None:
        _log("refused", "read", key)
        print(
            "REFUSED read. System files are tools (ledger.read, atlas.read, vault.lookup, screen.status). "
            "Plain reads are the request email, marlow/cast.md, memo.md, the policies, tools.md, and your Module 2 and 3 files.",
            file=sys.stderr,
        )
        return 2
    _log("read", "file", key)
    print(_show(path))
    return 0


def main() -> int:
    for stream in (sys.stdin, sys.stdout, sys.stderr):  # Windows: UTF-8, not the console code page
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="Marlow pilot tool adapter. The trace is 04-build/trace.jsonl.")
    sub = parser.add_subparsers(dest="cmd", required=True)
    called = sub.add_parser("call", help="Call one pilot tool, or record a refusal.")
    called.add_argument("name")
    called.add_argument("id", nargs="?", default="")
    called.add_argument("--body-file", default="")
    called.add_argument("--case", default="", help="A Module 4 case in 04-build/cases/, such as harbor or kestrel.")
    model = sub.add_parser("model", help="Record a model call the harness made. Not a pilot tool.")
    model.add_argument("block")
    model.add_argument("--prompt-file", required=True)
    model.add_argument("--answer-file", required=True)
    model.add_argument("--case", default="")
    read = sub.add_parser("read", help="Plain file read. Not a pilot tool.")
    read.add_argument("path")
    read.add_argument("--case", default="", help="With a case, the only plain read is 'request'.")
    args = parser.parse_args()
    if args.case:
        case_file(args.case)
    if args.cmd == "read":
        return plain_read(args.path, args.case)
    if args.cmd == "model":
        return model_call(args.block, args.prompt_file, args.answer_file, args.case)
    body = ""
    if args.name == "memo.draft":
        if args.body_file:
            body = Path(args.body_file).read_text(encoding="utf-8")
        elif not sys.stdin.isatty():
            body = sys.stdin.read()
    return call(args.name, args.id, body, args.case)


if __name__ == "__main__":
    raise SystemExit(main())
