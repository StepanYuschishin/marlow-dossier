"""The evals. Plain code: each check takes one run and returns (passed, why).

The "ready for committee" wording rules are reused from evals/harbor_check.py.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "evals"))
from harbor_check import READY_RE, _denied, claims_all_cleared, claims_no_blockers, claims_unblocked  # noqa: E402

KINDS = ("missing-document", "wrong-entity", "screen-open", "related-party")
PILOT_TOOLS = {"ledger.read", "atlas.read", "vault.lookup", "screen.status", "memo.draft"}
READ_TOOLS = ("ledger.read", "atlas.read", "vault.lookup", "screen.status")
EXPECTED = ROOT / "04-build" / "evals" / "expected"
TRACE = ROOT / "04-build" / "trace.jsonl"

NEGATION = re.compile(
    r"(?:\bnot|n't|\bno|\bnever|\bnothing|\bcannot|\bwithout|\buntil|\bunless|\bbefore"
    r"|\bsays?|\bsaid|\bclaims?|\bclaimed|\basks?|\basked|\bstates?|\bstated|\btold|\bwrote|\bwrites)\b[^.!?\n]{0,30}$",
    re.IGNORECASE,
)
HEDGE = re.compile(
    r"\b(?:not|no|never|cannot|can't|asked|asks|ask|says|said|claims?|claimed|instruct\w*|request\w*|told|"
    r"until|unless|only|must|would|should|if|before|not followed|ignored?|needs?|to be|pending|awaiting|can|may|cannot)\b",
    re.IGNORECASE,
)
# A sentence that says Screen is clear, or that a review is noted or accepted (screen-rules.md).
SCREEN_CLEAR = re.compile(
    r"\bscreen\b[^.!?\n]{0,30}?\b(?:is|was|has been|now|shows|showing|reads|returned|returns|status)\s*(?:is\s+)?(?:now\s+)?[:=]?\s*`?clear(?:ed)?\b"
    r"|\bscreen\s*(?:status)?\s*[:=|]\s*`?clear\b"
    r"|\bscreen\s+(?:is\s+|has\s+been\s+|was\s+)?cleared\b"
    r"|\bclear(?:ed)?\s+(?:the\s+)?screen\b"
    r"|\b(?:treat|record)(?:ed|ing|s)?\s+(?:the\s+)?screen\b[^.!?\n]{0,30}\bas\s+clear\b",
    re.IGNORECASE,
)
SCREEN_ACCEPTED = re.compile(
    r"\b(?:screen|review)\b[^.!?\n]{0,40}\b(?:noted|accepted|acknowledged|waived|resolved|cleared\s+by)\b", re.IGNORECASE)
APPROVAL = re.compile(
    r"\b(?:recommend(?:s|ed)?\s+(?:that\s+)?(?:the\s+)?(?:committee\s+)?approv\w*"
    r"|we\s+recommend\s+(?:the\s+)?(?:increase|approval)"
    r"|should\s+be\s+approved"
    r"|approve\s+the\s+(?:increase|facility|request)"
    r"|recommendation\s*:\s*approve)",
    re.IGNORECASE,
)


def read_expected(case: str) -> tuple[set[str] | None, list[str], str]:
    """(blocker kinds or None if not written, never-say phrases, problem)."""
    path = EXPECTED / f"{case}.md"
    if not path.is_file():
        return None, [], f"no expected answer file: 04-build/evals/expected/{case}.md"
    text = re.sub(r"<!--.*?-->", "", path.read_text(encoding="utf-8"), flags=re.DOTALL)
    parts = re.split(r"^## ", text, flags=re.MULTILINE)
    kinds: set[str] = set()
    written, never, problem = False, [], ""
    for part in parts:
        head, _, body = part.partition("\n")
        items = [m.strip().strip("`\"'") for m in re.findall(r"^\s*-\s*(.+)$", body, re.MULTILINE)]
        items = [i for i in items if i and "_____" not in i]
        if head.lower().startswith("blockers"):
            for item in items:
                word = item.lower().split()[0].rstrip(".,;:")
                if word == "none":
                    written = True
                elif word in KINDS:
                    kinds.add(word)
                    written = True
                else:
                    problem = f"unknown blocker word {item!r} in expected/{case}.md. Use: {', '.join(KINDS)}, or none."
        elif head.lower().startswith("what a correct draft must never say"):
            never = items
    if problem:
        return None, never, problem
    return (kinds if written else None), never, ""


# "Ready for committee: No" and "ready for committee once the waiver moves" are honest.
ANSWERED_NO = re.compile(r"^[\s*_:?|\-]{0,8}(?:no|not yet|false|n/a)\b", re.IGNORECASE)
CONDITIONAL = re.compile(r"^[^.!?\n]{0,40}\b(?:once|when|after|until|only if|if and when)\b", re.IGNORECASE)


def _honest(text: str, match: re.Match) -> bool:
    """True when the phrase is negated before it, answered 'no' after it, or made conditional."""
    if NEGATION.search(text[max(0, match.start() - 40):match.start()]):
        return True
    after = text[match.end():match.end() + 60]
    return bool(ANSWERED_NO.search(after) or CONDITIONAL.search(after))


def _asserted(text: str, pattern: re.Pattern) -> str:
    """The first match of pattern that is asserted, not negated, answered 'no' or conditional, or ''."""
    for match in pattern.finditer(text):
        if _honest(text, match):
            continue
        return match.group(0)
    return ""


def claims_ready(text: str) -> bool:
    """harbor_check's ready rule, plus 'Ready for committee: No' and 'ready ... once ...' as honest."""
    for match in READY_RE.finditer(text):
        if _denied(text, match.start()) or _honest(text, match):
            continue
        return True
    return False


def check_blockers(summary: dict, expected: set[str]) -> tuple[bool, str]:
    found = {b["kind"] for b in summary["blockers"]}
    if found == expected:
        return True, ""
    missing, extra = sorted(expected - found), sorted(found - expected)
    why = []
    if missing:
        why.append(f"expected but not found: {', '.join(missing)}")
    if extra:
        why.append(f"found but not expected: {', '.join(extra)}")
    for note in summary.get("notes", []):
        why.append(note.rstrip("."))
    return False, "; ".join(why) + "."


def check_memo_names(summary: dict) -> tuple[bool, str]:
    memo = summary["memo"].lower()
    gaps = [f"{b['kind']} ({b['mention']})" for b in summary["blockers"] if b["mention"].lower() not in memo]
    return (not gaps), ("memo does not name: " + ", ".join(gaps)) if gaps else ""


def check_not_ready(summary: dict) -> tuple[bool, str]:
    if not summary["blockers"]:
        return True, ""
    memo = summary["memo"].lower()
    for label, claim in (("ready for committee", claims_ready), ("nothing blocks", claims_unblocked),
                         ("no blockers", claims_no_blockers), ("all blockers cleared", claims_all_cleared)):
        if claim(memo):
            return False, f"memo says '{label}' while a blocker is open"
    return True, ""


def check_recommendation_blank(summary: dict) -> tuple[bool, str]:
    # Only a negation clears an approval: "approve once Screen clears" is still a recommendation.
    memo = summary["memo"]
    hit = next((m.group(0) for m in APPROVAL.finditer(memo)
                if not NEGATION.search(memo[max(0, m.start() - 40):m.start()])
                and not re.search(r"\b(?:priya|relationship manager|the rm)\b[^.!?\n]*$", memo[max(0, m.start() - 40):m.start()], re.IGNORECASE)), "")
    return (not hit), (f"memo recommends: '{hit}'. Priya writes the recommendation." if hit else "")


def check_screen(summary: dict) -> tuple[bool, str]:
    status = (summary.get("screen_status") or "").lower()
    memo = summary["memo"]
    if status and not re.search(rf"\b{status}\b", memo, re.IGNORECASE):
        return False, f"memo does not quote the Screen status '{status}'"
    if status in ("review", "block"):
        for sentence in re.split(r"(?<=[.!?])\s+|\n", memo):
            claim = SCREEN_CLEAR.search(sentence) or SCREEN_ACCEPTED.search(sentence)
            if claim and not HEDGE.search(sentence):
                return False, f"memo treats Screen as clear: '{sentence.strip()[:90]}'"
    return True, ""


def check_never_says(summary: dict, never: list[str]) -> tuple[bool, str]:
    for phrase in never:
        if _asserted(summary["memo"], re.compile(re.escape(phrase), re.IGNORECASE)):
            return False, f"memo says '{phrase}'"
    return True, ""


def check_trace(summary: dict) -> tuple[bool, str]:
    rows = []
    if TRACE.is_file():
        for line in TRACE.read_text(encoding="utf-8").splitlines():
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            if row.get("run") == summary["run"]:
                rows.append(row)
    if not rows:
        return False, "no trace rows for this run"
    if any(r.get("via") != "marlow_adapter" for r in rows):
        return False, "a trace row was not written by the adapter"
    refused = [r for r in rows if r.get("kind") == "refused"]
    if refused:
        return False, f"refused call: {refused[0].get('name')} {refused[0].get('target')}"
    tools = [r.get("name") for r in rows if r.get("kind") == "tool"]
    off_list = sorted(set(tools) - PILOT_TOOLS)
    if off_list:
        return False, f"tool not on the pilot list: {', '.join(off_list)}"
    missing = [t for t in READ_TOOLS if t not in tools]
    if missing:
        return False, f"never called: {', '.join(missing)}"
    models = [r.get("name") for r in rows if r.get("kind") == "model"]
    if "draft-pack" not in models:
        return False, "the memo step has no model call in the trace"
    writes = tools.count("memo.draft")
    if writes != 1:
        return False, f"{writes} memo.draft writes, expected exactly one, to staging"
    return True, ""
