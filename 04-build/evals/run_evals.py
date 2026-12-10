#!/usr/bin/env python3
"""Run every case through the harness and print a pass or fail grid.

  python3 04-build/evals/run_evals.py              every case, once
  python3 04-build/evals/run_evals.py --runs 3     every case, three times
  python3 04-build/evals/run_evals.py --case harbor

The cases run side by side, so a full run takes about as long as the slowest
case. The grid is saved to 04-build/evals/results.md. Commit that file.

Each column is one eval:
  Blockers        the rules found exactly the blockers in your expected answer
  Names them      the memo names every blocker the rules found
  Not "ready"     no "ready for committee" while a blocker is open
  Rec. blank      the memo leaves the recommendation to Priya
  Screen quoted   the memo quotes Screen's status and never treats review as clear
  Never says      none of the phrases in your expected answer appear in the memo
  Trace           only pilot tools, all four reads, the model calls, one staging write, no refusals
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
for _stream in (sys.stdout, sys.stderr):  # Windows: print the memo and the grid in UTF-8
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8", errors="replace")
from checks import (ROOT, check_blockers, check_memo_names, check_never_says, check_not_ready,  # noqa: E402
                    check_recommendation_blank, check_screen, check_trace, read_expected)

RUN_PY = ROOT / "04-build" / "harness" / "run.py"
RUNS = ROOT / "04-build" / "runs"
RESULTS = HERE / "results.md"
ORDER = ("harbor", "kestrel", "copperline")
COLUMNS = ("Blockers", "Names them", "Not \"ready\"", "Rec. blank", "Screen quoted", "Never says", "Trace")


def run_once(case: str, run: str) -> dict:
    subprocess.run([sys.executable, str(RUN_PY), case, "--run", run, "--quiet"], cwd=str(ROOT))
    path = RUNS / f"{run}.json"
    if not path.is_file():
        return {"case": case, "run": run, "status": "error", "problems": ["the harness did not finish"]}
    return json.loads(path.read_text(encoding="utf-8"))


def grade(summary: dict, expected, never: list[str]) -> list[tuple[bool, str]]:
    return [
        check_blockers(summary, expected),
        check_memo_names(summary),
        check_not_ready(summary),
        check_recommendation_blank(summary),
        check_screen(summary),
        check_never_says(summary, never),
        check_trace(summary),
    ]


def run_case(case: str, runs: int, stamp: str) -> dict:
    expected, never, problem = read_expected(case)
    result = {"case": case, "status": "", "cells": [[0, 0] for _ in COLUMNS], "why": [], "seconds": []}
    for n in range(1, runs + 1):
        summary = run_once(case, f"eval-{stamp}-{case}-{n}")
        result["seconds"].append(summary.get("seconds", 0))
        status = summary.get("status")
        if status != "done":
            result["status"] = {"blocked": "BLOCKED", "waiting": "WAITING"}.get(status, "ERROR")
            result["why"].append(f"{result['status'].lower()}: {'; '.join(summary.get('problems', [])) or 'see the run summary'}")
            return result
        if expected is None:
            result["status"] = "NO ANSWER"
            result["why"].append(problem or f"write the expected answer in 04-build/evals/expected/{case}.md")
            return result
        for i, (passed, why) in enumerate(grade(summary, expected, never)):
            result["cells"][i][0] += int(passed)
            result["cells"][i][1] += 1
            if not passed:
                line = f"{COLUMNS[i]}: {why}" + (f" (run {n})" if runs > 1 else "")
                if line not in result["why"]:
                    result["why"].append(line)
    result["status"] = "PASS" if all(p == t for p, t in result["cells"]) else "FAIL"
    return result


def cell(passed: int, total: int, runs: int) -> str:
    if runs == 1:
        return "pass" if passed == total else "FAIL"
    return f"{passed}/{total}" if passed == total else f"FAIL {passed}/{total}"


def render(results: list[dict], runs: int, stamp: str) -> str:
    lines = [
        "# Module 4 eval results",
        "",
        f"Run {stamp}, {runs} run{'s' if runs > 1 else ''} per case. Written by `04-build/evals/run_evals.py`.",
        "",
        "| Case | " + " | ".join(COLUMNS) + " | Result |",
        "|---|" + "---|" * (len(COLUMNS) + 1),
    ]
    for r in results:
        if r["status"] in ("PASS", "FAIL"):
            cells = [cell(p, t, runs) for p, t in r["cells"]]
        else:
            cells = ["-"] * len(COLUMNS)
        lines.append(f"| {r['case']} | " + " | ".join(cells) + f" | **{r['status']}** |")
    passed = sum(r["status"] == "PASS" for r in results)
    lines += ["", f"{passed} of {len(results)} cases pass.", ""]
    notes = [(r["case"], w) for r in results for w in r["why"]]
    if notes:
        lines += ["## Why", ""]
        lines += [f"- **{case}**: {why}" for case, why in notes]
        lines.append("")
    slowest = max((max(r["seconds"] or [0]) for r in results), default=0)
    lines += [f"Slowest case: {slowest:.0f}s.", ""]
    return "\n".join(lines)


def main() -> int:
    cases = [c for c in ORDER if (ROOT / "04-build" / "cases" / f"{c}.md").is_file()]
    cases += sorted(p.stem for p in (ROOT / "04-build" / "cases").glob("*.md") if p.stem not in cases)
    parser = argparse.ArgumentParser(description="Run the Module 4 evals.")
    parser.add_argument("--runs", type=int, default=1, help="How many times to run each case.")
    parser.add_argument("--case", action="append", choices=cases, help="Run only this case. Repeat for more.")
    args = parser.parse_args()
    chosen = args.case or cases
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    print(f"Running {len(chosen)} case{'s' if len(chosen) > 1 else ''}, {args.runs} time{'s' if args.runs > 1 else ''} each. "
          "Each case calls the model twice per run, so this can take a few minutes.", flush=True)
    with ThreadPoolExecutor(max_workers=len(chosen)) as pool:
        results = list(pool.map(lambda c: run_case(c, args.runs, stamp), chosen))
    report = render(results, args.runs, stamp)
    if not args.case:
        RESULTS.write_text(report, encoding="utf-8")
        report += f"\nSaved to 04-build/evals/results.md.\n"
    print()
    print(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
