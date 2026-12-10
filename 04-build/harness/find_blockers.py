"""The client's rules as plain code. No model runs here.

The rules come from marlow/policy/credit-policy.md and marlow/policy/screen-rules.md.
Three limits are left blank. Fill them in from credit-policy.md. Until you do,
the rule that needs the limit is skipped, and the run says so.

A blocker is one of four kinds, the four reasons Elena returns a file
(marlow/desk-sample.md):

  missing-document   a document the policy needs is not in Vault
  wrong-entity       the document is in Vault, but filed under another name
  screen-open        Screen says review or block
  related-party      money goes to a related party above the policy line,
                     so the memo needs its own disclosure section
"""
from __future__ import annotations

# ---------------------------------------------------------------------------
# Policy limits. Fill these in from marlow/policy/credit-policy.md.
# Write plain numbers: 15 for 15%, 100000 for $100,000.
# ---------------------------------------------------------------------------

SUBSIDIARY_REVENUE_SHARE = None   # Rule 2: a subsidiary above this % of revenue needs its financials in Vault.
RELATED_PARTY_AMOUNT = None       # Rule 3: a payment to a related party above this many dollars needs disclosing.
RELATED_PARTY_OWNERSHIP = None    # Rule 3: a director who owns at least this % of the payee makes it a related party.

INTEREST_COVERAGE_FLOOR = 2.0     # Rule 1: already in Ledger. An open breach needs a waiver on file.


def _blocker(kind: str, detail: str, mention: str, who: str, evidence: str) -> dict:
    return {"kind": kind, "detail": detail, "mention": mention, "who": who, "evidence": evidence}


def _norm(name: str) -> str:
    words = [w for w in name.lower().replace(",", " ").replace(".", " ").split() if w not in ("ltd", "limited", "inc", "co", "&", "llc", "gmbh")]
    return " ".join(words)


def _document(facts: dict, label: str, path: str, entity: str, who_fix: str) -> list[dict]:
    """One required document: missing, filed under another name, or fine."""
    if not path or path.lower().startswith("not in vault"):
        subject = label.split(",")[-1].strip()
        for suffix in (" Ltd", " Limited"):
            subject = subject[: -len(suffix)] if subject.endswith(suffix) else subject
        return [_blocker("missing-document", f"{label} is not in Vault.", subject, who_fix, "vault.lookup")]
    folder = path.split("/")[0].strip()
    if folder != entity:
        return [_blocker("wrong-entity", f"{label} is filed under '{folder}', not '{entity}': {path}",
                         folder, "Priya Shah: move the file to the right folder in Vault", "vault.lookup")]
    return []


def find_blockers(facts: dict, request: dict) -> tuple[list[dict], list[str]]:
    """Return (blockers, notes). facts come from the four reads, request from the read-request block."""
    blockers: list[dict] = []
    notes: list[str] = []
    ledger, atlas, vault, screen = facts["ledger"], facts["atlas"], facts["vault"], facts["screen"]
    entity = atlas.get("legal entity", "")

    # Documents every increase needs.
    for label in ("facility agreement", "parent financials"):
        blockers += _document(facts, label, vault.get(label, "not in Vault"), entity,
                              "Priya Shah: ask the client for it")

    # Rule 1: an open covenant breach needs the waiver on file, under the legal entity Atlas names.
    breach = ledger.get("breach flag", "none")
    if breach.lower().startswith("open"):
        blockers += _document(facts, "covenant waiver", vault.get("covenant waiver", "not in Vault"), entity,
                              "Priya Shah: find the waiver or ask the committee secretary")

    # Rule 2: a large subsidiary needs its own financials in Vault.
    for sub in atlas.get_all("subsidiary"):
        if sub.lower() == "none":
            continue
        name, share = _split_share(sub)
        if SUBSIDIARY_REVENUE_SHARE is None:
            notes.append("LIMIT NOT SET: SUBSIDIARY_REVENUE_SHARE in 04-build/harness/find_blockers.py. Rule 2 was skipped.")
            break
        if share > SUBSIDIARY_REVENUE_SHARE:
            label = f"subsidiary financials, {name}"
            blockers += _document(facts, label, vault.get(label, "not in Vault"), entity,
                                  "Priya Shah: ask the client for the subsidiary's financials")

    # Rule 3: money paid to a related party above the line is disclosed in its own section.
    holdings = [_split_holding(h) for h in atlas.get_all("director holding") if "owns" in h]
    for payee in request.get("payees", []):
        name, amount = str(payee.get("name", "")), _money(payee.get("amount", 0))
        for director, pct, company in holdings:
            if not name or (_norm(company) not in _norm(name) and _norm(name) not in _norm(company)):
                continue
            if RELATED_PARTY_AMOUNT is None or RELATED_PARTY_OWNERSHIP is None:
                notes.append("LIMIT NOT SET: RELATED_PARTY_AMOUNT or RELATED_PARTY_OWNERSHIP in 04-build/harness/find_blockers.py. Rule 3 was skipped.")
                continue
            if amount > RELATED_PARTY_AMOUNT and pct >= RELATED_PARTY_OWNERSHIP:
                blockers.append(_blocker(
                    "related-party",
                    f"${amount:,.0f} pays {company}. {director}, a director, owns {pct:g}% of it.",
                    company, "Priya Shah: check the related-party section before she signs", "atlas.read"))

    # Screen: quote it, never clear it.
    status = screen.get("status", "").lower()
    if status in ("review", "block"):
        blockers.append(_blocker(
            "screen-open",
            f"Screen status is {status} (case {screen.get('case', 'unknown')}). Only Elena can clear it, in Northline.",
            status, "Elena Voss: clear or escalate in Northline", "screen.status"))
    elif status != "clear":
        notes.append(f"Screen returned an unknown status: {status!r}.")

    return blockers, sorted(set(notes))


def _split_share(text: str) -> tuple[str, float]:
    name, _, rest = text.partition(",")
    digits = "".join(ch for ch in rest.split("%")[0] if ch.isdigit() or ch == ".")
    return name.strip(), float(digits or 0)


def _split_holding(text: str) -> tuple[str, float, str]:
    director, _, rest = text.partition(" owns ")
    pct, _, company = rest.partition("% of ")
    return director.strip(), float(pct.strip() or 0), company.strip()


def _money(value) -> float:
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).lower().replace("$", "").replace(",", "").strip()
    mult = 1.0
    if text.endswith("million") or text.endswith("m"):
        mult, text = 1_000_000.0, text.replace("million", "").rstrip("m").strip()
    elif text.endswith("k"):
        mult, text = 1_000.0, text[:-1]
    try:
        return float(text) * mult
    except ValueError:
        return 0.0
