# Access boundary

> Module 3 · Design a System for the Client’s Environment
> Written for the decomposition in `02-workflow/decomposition.md`. No sixth tool.

Replace every blank. Commit this file with the message `Write the access boundary.`

The only tools are in `marlow/tools.md`.

## Data source map (Lab 1)

**Selected MVP:** read-only covenant-waiver filing validation, as defined in [Module 2](../02-workflow/decomposition.md). Map all five source systems, but request only Atlas, Ledger and Vault for the first implementation. Screen and Memo remain relevant to the broader design, not required for this first check.

| System | Known business/data contact | What to request | Data provided to the design | MVP |
|---|---|---|---|---|
| Atlas | Relationship Data Team can write; Priya Shah owns the client relationship | Case-scoped read access and identity field definitions | Client ID, canonical legal entity; verify availability of former-name and subsidiary fields | Required |
| Ledger | Onboarding Operations; Sam Okonkwo leads the desk | Read access to the selected facility and covenant history | Facility ID, client linkage, balances, covenant thresholds, historical breaches, open flags | Required |
| Vault | Relationship Manager files documents; Priya is the case contact | Read-only waiver lookup; document path, entity-folder match and facility-linkage semantics | Document existence/location, filing status; verify attachment and waiver coverage evidence | Required |
| Screen | Northline operates the system; Elena Voss is the compliance contact | Read-only status contract and escalation rules, when this slice is approved | Exact clear/review/block status and match string | Later |
| Memo | Priya drafts/signs; Ruth Pell records committee minutes | Draft template and staging-only write boundary, when drafting is in scope | Committee pack structure; staging draft output | Later |

**Ownership caveat:** the dossier identifies operational contacts and authorized writers, not all technical system owners, credential issuers or access approvers. The technical owner and named sign-off for each required system are TBD; ask the listed contact to route the request. No approval or access delivery date is assumed.

Sources: [system inventory](../marlow/README.md), [cast](../marlow/cast.md), [tool specification](../marlow/tools.md), [Atlas](../marlow/systems/atlas.md), [Ledger](../marlow/systems/ledger.md), [Vault](../marlow/systems/vault.md), [Screen](../marlow/systems/screen.md), [Memo](../marlow/systems/memo.md).

## Integration contracts: confirmed simulator versus proposed design

The repository provides a local Python CLI adapter, not production bank REST endpoints or OpenAPI schemas. [Adapter implementation](../tools/marlow_adapter.py) and [usage/permissions](../tools/PERMISSIONS.md) define its actual interface. The adapter returns Markdown fixtures for read tools, not JSON API responses.

| Tool | Documented intent | Actual simulator interface and output |
|---|---|---|
| `atlas.read` | Read one client | `call atlas.read CL-7781`; returns Atlas Markdown fixture |
| `ledger.read` | Read one facility | `call ledger.read FAC-1844`; returns Ledger Markdown fixture |
| `vault.lookup` | Read by client ID and document type | `call vault.lookup CL-7781`; returns full Vault Markdown fixture; no document-type filter implemented |
| `screen.status` | Read one client's screening status | `call screen.status CL-7781`; returns Screen Markdown fixture |
| `memo.draft` | Create staging draft only | `call memo.draft --body-file <path>`; writes fixed staging file `Memo/CL-7781/draft/facility.md` |

Commands above are arguments to `python3 tools/marlow_adapter.py`. The documented request email and policies may also be accessed using the adapter's allowlisted `read` command. These reads are not additional bank tools.

### Proposed MVP application contract

The orchestrator uses the three existing read tools, validates case linkage, parses returned evidence into typed fields and applies the approved credit policy. The JSON below is the desired internal contract, not an existing adapter response or a new tool.

```mermaid
flowchart TD
    I["Case request<br/>Client ID + Facility ID"] --> O["Workflow orchestrator<br/>Fixed read-only sequence"]
    O --> A["atlas.read<br/>Canonical entity"]
    O --> L["ledger.read<br/>Facility + covenant + breach flag"]
    O --> V["vault.lookup<br/>Document path + filing evidence"]
    A --> N["Normalize and validate evidence<br/>Check client/facility linkage"]
    L --> N
    V --> N
    N --> P["Structured case payload"]
    P --> R["Deterministic policy check"]
    R --> S["PASS / FAIL / UNKNOWN<br/>Source references + reason + action"]
    R -.-> T["Audit trace"]
    classDef data fill:#e8edff,stroke:#4263eb,color:#111827
    classDef control fill:#eee8ff,stroke:#7950d2,color:#111827
    class A,L,V,P data
    class O,N,R,T control
```

Illustrative internal input, based on the Harbor dossier:

```json
{
  "client_id": "CL-7781",
  "facility_id": "FAC-1844",
  "legal_entity": "Harbor & Co",
  "covenant": {
    "period": "2024-Q3",
    "coverage_ratio": 1.6,
    "minimum_ratio": 2.0,
    "breach_flag": "open"
  },
  "waiver": {
    "document_path": "Harbor Logistics/waivers/2024-11-12-coverage-waiver.pdf",
    "correct_entity_folder": false,
    "attached_to_facility": false
  }
}
```

Expected finding: FAIL, open breach with waiver incorrectly filed. An unavailable or insufficient field becomes UNKNOWN; a filename alone cannot establish signature validity or waiver coverage. This is a proposed result from the source records, not an executed test.

## Access request and unresolved dependencies

| Dependency | Required clarification / proposed action | Proposed contact |
|---|---|---|
| Technical ownership | Identify the owner authorized to approve the case-scoped account and read operations for Atlas, Ledger and Vault; obtain approval in a ticket before live access | Relationship Data Team, Onboarding Operations, Relationship Manager to route |
| Data contract | Confirm ID linkage, field types, missing-value semantics, and waiver path/attachment meaning | Respective data contacts |
| Missing evidence | If an authorized interface cannot expose required metadata, request an approved export or reduce scope; do not infer missing facts | Data owner and compliance |
| Access setup | Request dedicated service identity, least privilege and secrets handling; agree delivery date and validate one returned record against the source before live integration | Named system owner and security, TBD |

### Important implementation limitations

- The CLI checks that an ID is supplied, but returns a fixed fixture for each read tool regardless of the ID. It does not enforce object-level authorization, ID matching or document-type filtering. Do not claim that production isolation is implemented.
- The adapter enforces its tool-name allowlist and refuses the three named prohibited verbs. The first MVP must additionally restrict its own callable operations to the three required reads, excluding the available staging-write tool and screening tool.
- The trace currently records timestamp, adapter, operation kind, name and target. The service-account identity is documented in the tool specification but is not authenticated or explicitly recorded by this simulator. Actor attribution, secure credential storage and record-level authorization are production requirements, not verified capabilities.
- No live endpoints, credentials, approvals, delivery dates or additional connectors have been invented. A real bank integration would require confirmation with the actual owners; the course can proceed using the provided fixtures.

**Lab 1 outcome:** five systems mapped, three read-only dependencies selected, existing tool contracts inspected and remaining production assumptions identified. The following sections are reserved for the next lab.

## Proposed system architecture (Lab 2)

**Source:** [Module 2 decomposition](../02-workflow/decomposition.md). All 13 Automate rows map one-to-one to B1 through B13. B14 is the required staging output interface for the wider design, not an additional selected workflow step or expansion of the read-only MVP.

### Blocks and data contracts

| Block | Process-map step | Input | One job | Output | Type | Client system / tool |
|---|---|---|---|---|---|---|
| B1 | 1. Read facility increase request | Supplied request email | Extract request facts, preserving claims and sources. | Amount, purpose, deadline, entity references | Workflow with a model step | Request email, plain read; no Mail API |
| B2 | 3. Check client identity and relationship | Selected client ID, request entity references | Read and normalize the canonical entity and available aliases. | Entity, owner, available relationship metadata | Deterministic | Atlas: atlas.read |
| B3 | 5. Check facility and covenant history | Selected facility ID, canonical entity | Read facility records and verify available client linkage. | Balances, covenant history, breach flag, linkage status | Deterministic | Ledger: ledger.read |
| B4 | 6. Search for supporting waiver | Canonical entity, covenant flag, waiver lookup, credit policy | Check required waiver location and supported facility linkage. | Source-linked PASS, FAIL or UNKNOWN | Deterministic | Vault: vault.lookup; Atlas and Ledger evidence |
| B5 | 8. Search former company name | Available aliases and returned Vault paths | Identify candidate waiver paths under known former names. | Alias-match evidence or UNKNOWN | Deterministic | Atlas and Vault returned data; no new search tool |
| B6 | 9. Check screening status | Selected client ID | Retrieve and preserve exact screening status. | Clear, review or block; match reference | Deterministic | Screen: screen.status |
| B7 | 14. Re-read use of proceeds | Supplied request facts, ownership notes, credit policy | Extract attributed payee, amount and ownership claims; evaluate disclosure rule with code. | Required disclosure, evidence or unresolved facts | Workflow with a model step | Request email and supplied notes; no Mail or Notes API |
| B8 | 15. Review parent financial statements | Supplied financial excerpt, credit policy | Extract subsidiary revenue share and evaluate the document requirement with code. | Required subsidiary evidence or UNKNOWN | Workflow with a model step | Supplied financial excerpt; Vault lookup cannot read arbitrary PDFs |
| B9 | 16. Search subsidiary documents | Required document types, selected case | Check whether required documents are present and correctly filed using available metadata. | Document checklist and gaps | Deterministic | Vault: vault.lookup; document-type filtering is not implemented in simulator |
| B10 | 18. Check customer response | Manually supplied response or response status | Update the local evidence-request status. | Received, waiting or UNKNOWN | Deterministic | Supplied status only; automatic mailbox monitoring deferred |
| B11 | 20. Recheck screening status | Refresh request or case-review event | Re-read authoritative screening status. | Current exact status and match reference | Deterministic | Screen: screen.status |
| B12 | 21. Recheck subsidiary documents | New evidence or refresh request, prior checklist | Re-run the same required-document check. | Updated document checklist and blockers | Deterministic | Vault: vault.lookup |
| B13 | 22. Check committee availability | Manually supplied calendar availability | Summarize candidate slot and confirmation status. | Candidate or unconfirmed slot | Deterministic | Supplied calendar data only; automatic Calendar integration deferred |
| B14 | Required output interface; later scope | Validated case findings, current screening status, memo template | Generate a source-linked staging memo subject to deterministic output gates. | Staging draft or stop; recommendation blank | Workflow with a model step | Memo: memo.draft (only staging write) |

**Architecture decision:** the 13 mapped blocks comprise 10 deterministic blocks and 3 workflows with a single model step. No autonomous agent is required; the tool order and exception routing can be defined in advance. B14 is a separate later model step with code-enforced staging and output gates. A model extracts or drafts; code validates fields and applies explicit rules.

### Mermaid architecture (Lab Guide format)

```mermaid
flowchart LR
    L[Ledger, held by Sam Okonkwo]
    A[Atlas, Relationship Data Team]
    V[Vault, filed by Priya Shah]
    S[Screen, Northline and Elena Voss]
    M[Memo, Priya Shah and Ruth Pell]
    R[Customer request email]
    N[Supplied ownership call notes]
    F[Supplied parent financial excerpt]
    C[Supplied customer response status]
    K[Supplied calendar availability]
    Q[Approved credit and screening policies]
    B1[Extract request facts, AI]
    B2[Read client identity, code]
    B3[Check covenant history, code]
    B4[Validate waiver filing, code]
    B5[Match former names, code]
    B6[Read screening status, code]
    B7[Extract related party facts, AI]
    B8[Extract subsidiary facts, AI]
    B9[Check subsidiary documents, code]
    B10[Check supplied response, code]
    B11[Refresh screening status, code]
    B12[Refresh document checklist, code]
    B13[Check supplied calendar, code]
    B14[Draft staging memo, AI]
    LOG[Audit log of every tool call]
    P1[Priya informs Dana]
    P2[Elena requests waiver evidence]
    P3[Authorized filer corrects waiver placement]
    P4[Priya discusses screening and ownership]
    P5[Priya records conversation evidence]
    P6[Elena clears or escalates screening]
    P7[Priya requests missing documents]
    P8[Dana confirms committee slot]
    P9[Elena reviews policy compliance]
    P10[Priya reviews signs and sends]
    R -->|request text| B1
    A -->|atlas.read: entity record| B2
    L -->|ledger.read: covenant records| B3
    V -->|vault.lookup: waiver paths| B4
    S -->|screen.status: exact status| B6
    N -->|attributed ownership claims| B7
    F -->|financial excerpt| B8
    V -->|vault.lookup: document paths| B9
    C -->|supplied response evidence| B10
    S -->|screen.status: refreshed status| B11
    V -->|vault.lookup: refreshed paths| B12
    K -->|supplied slot information| B13
    Q -->|waiver filing rule| B4
    Q -->|disclosure thresholds| B7
    Q -->|subsidiary threshold| B8
    Q -->|screening and draft rules| B14
    B1 -->|request entity facts| B2
    B2 -->|canonical entity| B3
    B2 -->|legal entity evidence| B4
    B3 -->|open breach evidence| B4
    B2 -->|available former names| B5
    B4 -->|candidate waiver paths| B5
    B5 -.->|alias match evidence| B4
    B1 -->|amount and payee claims| B7
    B8 -->|required financial documents| B9
    B9 -->|prior document findings| B12
    B10 -->|response evidence status| B12
    B6 -->|prior screening status| B11
    B1 -->|request facts| B14
    B2 -->|verified entity facts| B14
    B3 -->|facility figures| B14
    B4 -->|waiver finding| B14
    B7 -->|disclosure finding| B14
    B8 -->|subsidiary facts| B14
    B11 -->|current screening status| B14
    B12 -->|current document checklist| B14
    B14 ==>|memo.draft: staging draft| M
    B14 -.->|all tool calls| LOG
    B1 -->|request summary| P1
    B5 -->|waiver location issue| P2
    P2 -.->|filing correction request| P3
    P3 -.->|refresh request| B4
    B6 -->|unresolved screening match| P4
    P4 -.->|customer statements| P5
    P5 -.->|recorded ownership evidence| N
    B6 -->|review or block status| P6
    P6 -.->|refresh request| B11
    B9 -->|missing document list| P7
    P7 -.->|customer response if received| C
    B13 -->|candidate slot| P8
    M -->|staging draft| P9
    P9 -.->|compliance corrections| B14
    P9 -->|compliance approval| P10
```

### Scope, decisions and limits

- **First implementation:** B2 and B3 supply context for B4 (step 6, waiver-filing validation), with B5 supporting alias reconciliation where metadata permits. The first implementation reads only Atlas, Ledger and Vault; it produces a check result, not a complete memo.
- **Wider design:** B1 through B13 cover the target automated work. B10 and B13 can process explicitly supplied status data, but automated Mail and Calendar access is unavailable and remains deferred. B7 and B8 require supplied evidence, and B5 must return UNKNOWN if the alias/path evidence is insufficient. No additional client-system tool is implied.
- **Staging:** B14 is a later scope. A deterministic gate must prevent drafting when Screen is block; for review, the draft must quote the exact status and name Elena as blocker, never claim readiness. Missing evidence is reported, not invented. The credit recommendation stays human-owned. There is only one staging write; sending, clearance, document movement and credit booking remain outside the pilot.
- **Human decisions:** the named people are operational authorities, not application components. The relationship manager owns communication, evidence collection and the final signed submission; compliance owns policy review and authorized screening resolution; the authorized filing function resolves document placement (individual authority TBD); the sponsor confirms the slot. Neither a customer statement nor a human refresh request changes authoritative screening status.
- **Audit:** the single dotted arrow into LOG represents trace coverage of every tool call, not logging only at the draft step. Read-only MVP calls also require traces even when no draft is produced.
- **Reliability:** bounded retries only for transient read failures; validate input IDs and schema; missing or inaccessible evidence becomes UNKNOWN and blocks a positive readiness result. Persist pending state if waiting for external evidence. Any later staging write requires an explicit case and version check to avoid unintended overwrite. These are proposed application controls, not capabilities verified in the supplied adapter.
- **Access:** only the existing five tools in [marlow/tools.md](../marlow/tools.md) may be used. The declared actor is `svc-onboarding-draft`. The current adapter is a local simulator and does not implement genuine case-scoped authorization or credential authentication, as documented above.

The diagram uses the Lab Guide's plain LR rectangle format. The architecture is proposed, not implemented or independently graded.

## Four questions

1. **Untrusted content.** What may be quoted, and what is not an order?
   - _____
2. **Actions, and whose identity.** Who is the actor on the draft, and who is accountable for anything that leaves staging?
   - _____
3. **Blast radius.** What can a wrong draft change before a person sees it?
   - _____
4. **Observability.** What does the trace have to show?
   - _____

## Tools

Allowed: _____

Refused: _____

## Egress

Outbound goes only to: _____

## Off switch

Who turns the draft off the same day, without the model agreeing: _____

What the relationship manager does that hour: _____

## Signers

| Decision | Signs | Does not sign |
|---|---|---|
| Screen, and the policy holes | _____ | _____ |
| The off switch | _____ | _____ |
| The spend | _____ | _____ |
