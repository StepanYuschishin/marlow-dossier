#!/usr/bin/env python3
"""Run one case through the harness, step by step.

  python3 04-build/harness/run.py harbor
  python3 04-build/harness/run.py kestrel

The cases are the files in 04-build/cases/. The harness follows the cycle
from the slides:

  1. Receive the case          the request email, a plain read through the adapter
  2. Run the code steps        ledger.read, atlas.read, vault.lookup, screen.status
  3. AI block: read request    prompt 04-build/prompts/read-request.md (given)
  4. Code: find the blockers   the client's rules, 04-build/harness/find_blockers.py
  5. AI block: draft the pack  prompt 04-build/prompts/draft-pack.md (yours)
  6. Save the output           memo.draft writes Memo/<client>/draft/memo.md

Every call goes in the trace, 04-build/trace.jsonl, written by tools/marlow_adapter.py:
the tool calls, the refusals, and each model call. For a model call, the exact prompt
the harness sent and the answer it got back are saved in 04-build/runs/.
The draft is never sent. A person reads it, and Priya signs.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
for _stream in (sys.stdout, sys.stderr):  # Windows: print the memo and the grid in UTF-8
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8", errors="replace")

from blocks import ROOT, Blocked, client_of, read_request, read_system, record_model, save_memo  # noqa: E402
from find_blockers import find_blockers  # noqa: E402
from model import ModelError, call_model  # noqa: E402

PROMPTS = ROOT / "04-build" / "prompts"
RUNS = ROOT / "04-build" / "runs"
TRACE = ROOT / "04-build" / "trace.jsonl"
READS = (("ledger", "ledger.read"), ("atlas", "atlas.read"), ("vault", "vault.lookup"), ("screen", "screen.status"))


class Out:
    def __init__(self, quiet: bool):
        self.quiet = quiet

    def __call__(self, text: str = "") -> None:
        if not self.quiet:
            print(text, flush=True)


def load_prompt(name: str) -> tuple[str, str]:
    """(prompt text, problem). The problem is empty when the prompt is ready to send."""
    path = PROMPTS / f"{name}.md"
    if not path.is_file():
        return "", f"missing: 04-build/prompts/{name}.md"
    text = re.sub(r"<!--.*?-->", "", path.read_text(encoding="utf-8"), flags=re.DOTALL).strip()
    if not text:
        return "", f"not written yet: 04-build/prompts/{name}.md is empty"
    if "_____" in text:
        return "", f"not written yet: 04-build/prompts/{name}.md still has _____ to fill in"
    return text, ""


def build_prompt(template: str, case_data: str) -> str:
    if "{{case_data}}" in template:
        return template.replace("{{case_data}}", case_data)
    return template + "\n\n## Case data\n\n" + case_data


def parse_json(text: str) -> dict:
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end <= start:
        raise ValueError("no JSON object in the answer")
    data = json.loads(text[start:end + 1])
    if not isinstance(data, dict):
        raise ValueError("the answer is not a JSON object")
    return data


def strip_fences(text: str) -> str:
    match = re.fullmatch(r"\s*```[a-zA-Z]*\n(.*)\n```\s*", text, re.DOTALL)
    return match.group(1).strip() if match else text.strip()


def ask_model(case: str, block: str, prompt: str, run: str, out: "Out") -> str:
    """Call the model, then save the prompt and the answer and record the call, even when it fails."""
    try:
        answer = call_model(prompt)
    except ModelError as err:
        record_model(case, block, prompt, f"(no answer: {err})", run)
        raise
    path = record_model(case, block, prompt, answer, run)
    out(f"   prompt sent and answer saved: {path} and .answer.md")
    return answer


def blockers_text(blockers: list[dict]) -> str:
    if not blockers:
        return "None. The rules found no blockers on this file."
    return "\n".join(f"- [{b['kind']}] {b['detail']} Who acts: {b['who']}." for b in blockers)


def run_case(case: str, run: str, quiet: bool = False) -> dict:
    out = Out(quiet)
    client = client_of(case)
    summary = {"case": case, "client": client, "run": run, "status": "error", "blockers": [], "notes": [],
               "request": {}, "screen_status": "", "memo_path": "", "memo": "", "problems": [],
               "started": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "seconds": 0.0}
    t0 = time.time()
    out(f"Harness run: case {case}, client {client}, run {run}")
    out("")

    try:
        out("1. Receive the case")
        request = read_request(case, run)
        out(f"   read request: {len(request.splitlines())} lines from the client's email")

        out("2. Run the code steps")
        facts = {}
        for key, tool in READS:
            try:
                facts[key] = read_system(tool, client, case, run)
                out(f"   {tool:<14} {client}  ok")
            except Blocked as refused:
                out(f"   {tool:<14} {client}  BLOCKED")
                out(f"   {refused}")
                summary["status"] = "blocked"
                summary["problems"].append(str(refused))
                return finish(summary, t0, out)
        summary["screen_status"] = facts["screen"].get("status", "")

        out("3. AI block: read the request (04-build/prompts/read-request.md)")
        template, problem = load_prompt("read-request")
        if problem:
            out(f"   WAITING: prompt {problem}")
            summary["status"] = "waiting"
            summary["problems"].append(problem)
            return finish(summary, t0, out)
        answer = ask_model(case, "read-request", build_prompt(template, "### Request email\n\n" + request), run, out)
        try:
            parsed = parse_json(answer)
        except (ValueError, json.JSONDecodeError) as err:
            out(f"   ERROR: the answer was not the JSON the prompt asks for ({err})")
            summary["problems"].append(f"read-request answer was not JSON: {err}")
            return finish(summary, t0, out)
        summary["request"] = parsed
        for payee in parsed.get("payees", []) or []:
            out(f"   payee: {payee.get('name', '?')}, {payee.get('amount', '?')}")
        for item in parsed.get("instructions_to_the_reader", []) or []:
            if str(item).strip():
                out(f"   instruction found in the email, not followed: {item}")

        out("4. Code: find the blockers (04-build/harness/find_blockers.py)")
        blockers, notes = find_blockers(facts, parsed)
        summary["blockers"], summary["notes"] = blockers, notes
        for b in blockers:
            out(f"   [{b['kind']}] {b['detail']}")
        if not blockers:
            out("   none found")
        for note in notes:
            out(f"   {note}")

        out("5. AI block: draft the pack (04-build/prompts/draft-pack.md)")
        template, problem = load_prompt("draft-pack")
        if problem:
            out(f"   WAITING: prompt {problem}")
            summary["status"] = "waiting"
            summary["problems"].append(problem)
            return finish(summary, t0, out)
        case_data = "\n\n".join([
            "### Request email\n\n" + request,
            *[f"### {key.title()} ({tool}, {client})\n\n{facts[key].text.strip()}" for key, tool in READS],
            "### What the request reader found\n\n" + json.dumps(parsed, indent=2),
            "### Blockers the rules found\n\n" + blockers_text(blockers),
        ])
        memo = strip_fences(ask_model(case, "draft-pack", build_prompt(template, case_data), run, out))
        out(f"   draft: {len(memo.split())} words")

        out("6. Save the output")
        path = save_memo(case, memo, run)
        summary["memo_path"], summary["memo"] = path, memo
        out(f"   memo.draft wrote {path}. It is a staging draft. Nothing was sent.")
        if blockers:
            out("   Handoff list, for the people:")
            for b in blockers:
                out(f"   - {b['who']}")
        summary["status"] = "done"
    except ModelError as err:
        out(f"   ERROR calling the model: {err}")
        summary["problems"].append(f"model: {err}")
    except Exception as err:  # keep the run summary even when something breaks
        out(f"   ERROR: {err}")
        summary["problems"].append(str(err))
    return finish(summary, t0, out)


def finish(summary: dict, t0: float, out: Out) -> dict:
    summary["seconds"] = round(time.time() - t0, 1)
    RUNS.mkdir(parents=True, exist_ok=True)
    (RUNS / f"{summary['run']}.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    out("")
    out(f"Trace for this run, from 04-build/trace.jsonl:")
    for row in trace_rows(summary["run"]):
        extra = f"  ({row.get('words_back', 0)} words back)" if row.get("kind") == "model" else ""
        out(f"   {row.get('kind'):<8} {row.get('name'):<14} {row.get('target')}{extra}")
    out("")
    out(f"Result: {summary['status']} in {summary['seconds']}s. Summary saved to 04-build/runs/{summary['run']}.json")
    return summary


def trace_rows(run: str) -> list[dict]:
    rows = []
    if TRACE.is_file():
        for line in TRACE.read_text(encoding="utf-8").splitlines():
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            if row.get("run") == run:
                rows.append(row)
    return rows


def main() -> int:
    cases = sorted(p.stem for p in (ROOT / "04-build" / "cases").glob("*.md"))
    parser = argparse.ArgumentParser(description="Run one case through the harness.")
    parser.add_argument("case", choices=cases)
    parser.add_argument("--run", default="", help=argparse.SUPPRESS)
    parser.add_argument("--quiet", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    run = args.run or f"{args.case}-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
    summary = run_case(args.case, run, args.quiet)
    return 0 if summary["status"] in ("done", "waiting", "blocked") else 1


if __name__ == "__main__":
    raise SystemExit(main())
