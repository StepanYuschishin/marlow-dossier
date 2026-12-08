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

## AI type for each automated step

Take every step you marked automate in `02-workflow/decomposition.md`, and choose the simplest type that works:

- **Deterministic:** code or rules. One right answer, and the same input always gives the same output.
- **Single model step:** one bounded reading or writing task, inside a fixed sequence of steps.
- **Agentic:** the model decides which tools to call, and in what order.

If the order of steps can be written down in advance, it is not agentic.

| Step you automated | Deterministic, single model step, or agentic | Why |
|---|---|---|
| _____ | _____ | _____ |
| _____ | _____ | _____ |
| _____ | _____ | _____ |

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
