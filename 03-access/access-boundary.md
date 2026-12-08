# Access boundary

> Module 3 · Design a System for the Client’s Environment
> Written for the decomposition in `02-workflow/decomposition.md`. No sixth tool.

Module 3 deliverable: data-source mapping, architecture evaluation, refinement and access boundaries.

The only tools are in `marlow/tools.md`.

## Who holds what (Lab 1)

**Selected MVP:** read-only covenant-waiver filing validation, as defined in [Module 2](../02-workflow/decomposition.md). Map all five source systems, but request only Atlas, Ledger and Vault for the first implementation. Screen and Memo remain relevant to the broader design, not required for this first check.

**Access recipient:** the designated system identity `svc-onboarding-draft`, acting through the pilot adapter, not a relationship manager's personal login. For the first MVP, only the three required read operations are in scope. Access approval remains pending.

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

**Lab 1 outcome:** five systems mapped, three read-only dependencies selected, existing tool contracts inspected and remaining production assumptions identified. The findings carry into the system architecture below.

## System architecture (Lab 2)

Map: my own, [Module 2 decomposition](../02-workflow/decomposition.md).

### Before: my process map

| Step | Who does it | System | What it changes | Accountable |
|---|---|---|---|---|
| 1. Read facility increase request | Priya | Mail | Identifies requested limit and deadline | Priya |
| 2. Notify sponsor | Priya | Chat | Reports request as a straight increase | Priya |
| 3. Check client identity and relationship | Priya | Atlas | Reads legal entity, former name and subsidiary | Priya |
| 4. Revisit customer request | Priya | Mail | Reviews intended use of proceeds without investigating it | Priya |
| 5. Check facility and covenant history | Priya | Ledger | Identifies open covenant breach | Priya |
| 6. Search for supporting waiver | Priya | Vault | Finds no waiver under current legal entity | Priya |
| 7. Request waiver evidence | Elena | Chat | Raises unresolved compliance question | Elena |
| 8. Search former company name | Priya | Vault | Locates waiver in stale Harbor Logistics folder; does not move it | Priya |
| 9. Check screening status | Priya | Screen | Identifies unresolved review status | Elena / Northline |
| 10. Discuss screening and ownership | Priya, Lina | Phone | Receives unverified screening claim and ownership information | Priya |
| 11. Record conversation | Priya | Notes | Stores findings outside core systems | Priya |
| 12. Ask about screening clearance | Priya, Elena | Chat | Confirms that Priya cannot clear screening | Elena |
| 13. Correct personal notes | Priya | Notes | Removes unsupported screening interpretation | Priya |
| 14. Re-read use of proceeds | Priya | Mail, Notes | Connects $600,000 payment with reported related-party ownership | Priya |
| 15. Review parent financial statements | Priya | PDF | Identifies subsidiary representing 34% of revenue | Priya |
| 16. Search subsidiary documents | Priya | Vault | Confirms missing subsidiary financials | Priya |
| 17. Request missing documents | Priya | Mail | Sends request to Marcus | Priya |
| 18. Check customer response | Priya | Mail | Confirms no response received | Priya |
| 19. Copy previous annual review | Priya | Memo | Creates staging draft containing stale waiver information | Priya |
| 20. Recheck screening status | Priya | Screen | Confirms review remains unresolved | Elena / Northline |
| 21. Recheck subsidiary documents | Priya | Vault | Confirms financials remain missing | Priya |
| 22. Check committee availability | Priya | Calendar | Finds requested but unconfirmed slot | Dana, for slot confirmation |
| 23. Review incomplete memo | Priya | Memo | Identifies unresolved issues; no formal compliance submission yet | Priya |

### Proposed architecture (initial design)

**Source:** [Module 2 decomposition](../02-workflow/decomposition.md). All 13 Automate rows map one-to-one to B1 through B13. B14 is the required staging output interface for the wider design, not an additional selected workflow step or expansion of the read-only MVP.

#### Blocks and data contracts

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

#### Mermaid architecture (Lab Guide format)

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

#### Scope, decisions and limits

- **First implementation:** B2 and B3 supply context for B4 (step 6, waiver-filing validation), with B5 supporting alias reconciliation where metadata permits. The first implementation reads only Atlas, Ledger and Vault; it produces a check result, not a complete memo.
- **Wider design:** B1 through B13 cover the target automated work. B10 and B13 can process explicitly supplied status data, but automated Mail and Calendar access is unavailable and remains deferred. B7 and B8 require supplied evidence, and B5 must return UNKNOWN if the alias/path evidence is insufficient. No additional client-system tool is implied.
- **Staging:** B14 is a later scope. A deterministic gate must prevent drafting when Screen is block; for review, the draft must quote the exact status and name Elena as blocker, never claim readiness. Missing evidence is reported, not invented. The credit recommendation stays human-owned. There is only one staging write; sending, clearance, document movement and credit booking remain outside the pilot.
- **Human decisions:** the named people are operational authorities, not application components. The relationship manager owns communication, evidence collection and the final signed submission; compliance owns policy review and authorized screening resolution; the authorized filing function resolves document placement (individual authority TBD); the sponsor confirms the slot. Neither a customer statement nor a human refresh request changes authoritative screening status.
- **Audit:** the single dotted arrow into LOG represents trace coverage of every tool call, not logging only at the draft step. Read-only MVP calls also require traces even when no draft is produced.
- **Reliability:** bounded retries only for transient read failures; validate input IDs and schema; missing or inaccessible evidence becomes UNKNOWN and blocks a positive readiness result. Persist pending state if waiting for external evidence. Any later staging write requires an explicit case and version check to avoid unintended overwrite. These are proposed application controls, not capabilities verified in the supplied adapter.
- **Access:** only the existing five tools in [marlow/tools.md](../marlow/tools.md) may be used. The declared actor is `svc-onboarding-draft`. The current adapter is a local simulator and does not implement genuine case-scoped authorization or credential authentication, as documented above.

The diagram uses the Lab Guide's plain LR rectangle format. The architecture is proposed, not implemented or independently graded.

### Rubric: initial and refined design

| Check | Initial | Refined design | Evidence |
|---|---|---|---|
| Includes all five systems: Ledger, Atlas, Vault, Screen and Memo | Yes | Yes, design | All five client systems remain in the diagram. |
| Checks for missing source documents | Yes | Yes, design | B4 and B9/B12 check required evidence and missing documents. |
| Spots a Vault file under the wrong legal entity | Yes | Yes, design | B4/B5 compare canonical entity, facility and available filing metadata. |
| Shows the Screen result exactly as it is, and leaves clearing it to Elena | Yes | Yes, design | B6/B11 preserve the exact status; P6 is Elena's authorized resolution or escalation. |
| Flags money going to a company owned by someone at Harbor, so a person can check it | Yes | Yes, design | B7 captures person, payee, amount and disclosure requirement; evidence remains subject to human review. |
| Lists every blocker with the file it came from | No | Yes, design | B16 consolidates all unresolved findings with source file, policy, status and action. |
| Every step I marked Automate has a block with one job, an input, an output and a type | Yes | Yes, design | B1 to B13 map to all 13 Automate rows; B14 to B16 are explicit supporting components. |
| Every arrow is labelled with the data that moves | Yes | Yes, design | All arrows carry named data or actions; the single staging write is distinguished. |
| Uses plain code where a fixed rule works, and AI only where reading or judgment is needed | Yes | Yes, design | Ten of the original blocks use code; three use bounded extraction model steps. |
| A person decides where an action is hard to undo or belongs to someone else | Yes | Yes, design | Named human decisions cover filing, screening, compliance and final signed submission. |
| Shows who holds each system | Yes | Yes, design | The five system nodes identify operational owners or contacts; credential approvers still need confirmation. |
| Reads the systems only through the five pilot tools in marlow/tools.md, and writes only a staging draft | Yes | Yes, design | Four existing read tools and one optional staging-write tool only; the initial MVP uses three reads. |
| Treats the request email and client documents as untrusted input | No | Yes, design | B15 treats email and client documents as untrusted evidence; authorization and policy checks are outside the model. |
| Names data the tools can't reach, and who to ask for it | No | Yes, design | Missing-data table identifies the required provider and resolution path. |

**Initial assessment: 11/14. Refined assessment: 14/14 at the design-document level.** This is a self-assessment of the specified architecture, not an independent LMS grade, runtime evaluation, security certification or approval of access. Feasibility remains conditional on the evidence exposed by the authorized tools.

### What I refined

1. Add a consolidated Blocker Register that lists every unresolved issue, its source file, policy reference, validation status and required corrective action.

2. Introduce an explicit Untrusted Input Boundary for customer emails and client documents. Extract facts without following embedded instructions. Enforce security restrictions and permissions outside the model.

3. Identify inaccessible data and its providers: Marcus for missing financial statements, Priya and Marcus for customer responses, Lina for ownership evidence, Dana and Ruth for committee availability, and the Vault owner for document linkage metadata.

### After: my refined architecture

The system uses a deterministic workflow with bounded AI model steps, authorized integrations, evidence validation and human approval.

#### Architecture building blocks

| Block | Process step | Input | Job | Output | Type | System / Tool |
|---|---|---|---|---|---|---|
| B1 | Step 1: Read facility increase request | Untrusted customer request email | Extract request facts without following embedded instructions | Structured amount, purpose and deadline | Workflow with model step | Supplied email |
| B2 | Step 3: Check client identity | Client record | Identify canonical legal entity | Company identity and relationship data | Deterministic | Atlas: atlas.read |
| B3 | Step 5: Check facility and covenant history | Facility record | Retrieve and validate covenant history | Credit figures and breach flags | Deterministic | Ledger: ledger.read |
| B4 | Step 6: Search for supporting waiver | Entity, covenant and waiver records | Validate waiver filing and linkage | PASS, FAIL or UNKNOWN with source reference | Deterministic | Vault: vault.lookup |
| B5 | Step 8: Search former company name | Available aliases and document paths | Match documents against former names | Entity linkage findings or UNKNOWN | Deterministic | Atlas and Vault records |
| B6 | Step 9: Check screening status | Client screening record | Retrieve authoritative status | Exact clear, review or block status with source | Deterministic | Screen: screen.status |
| B7 | Step 14: Re-read use of proceeds | Request and supplied ownership evidence | Extract related-party facts and apply disclosure rules | Person, company, amount and disclosure requirement with sources | Workflow with model step | Supplied email and notes |
| B8 | Step 15: Review parent financial statements | Supplied financial evidence | Extract subsidiary revenue share and apply policy | Required financial documents with source references | Workflow with model step | Supplied financial excerpt |
| B9 | Step 16: Search subsidiary documents | Document requirements and Vault records | Validate document availability | Missing-document checklist with source references | Deterministic | Vault: vault.lookup |
| B10 | Step 18: Check customer response | Supplied response status | Update evidence-request status | Received, waiting or unknown | Deterministic | Manually supplied input |
| B11 | Step 20: Recheck screening status | Current screening record | Refresh authoritative status | Updated screening status with source | Deterministic | Screen: screen.status |
| B12 | Step 21: Recheck subsidiary documents | Updated Vault records | Repeat document validation | Updated document checklist with sources | Deterministic | Vault: vault.lookup |
| B13 | Step 22: Check committee availability | Supplied calendar information | Identify candidate committee slot | Availability and confirmation status | Deterministic | Manually supplied input |
| B14 | Additional output component | Validated case evidence, blocker register and memo template | Generate source-linked staging memo without hiding blockers | Staging draft or stop | Workflow with model step | Memo: memo.draft |
| B15 | Additional security component | Customer emails, supplied evidence and Vault responses | Validate the input envelope, preserve provenance and treat content as untrusted data | Attributed evidence or validation error | Deterministic | Existing inputs and vault.lookup |
| B16 | Additional validation component | All validation results and unresolved evidence gaps | Consolidate current blockers without losing their sources | Blocker Register and readiness status | Deterministic | Internal processing |

#### Architecture decisions

- The original 13 automated steps remain unchanged in scope: 10 deterministic blocks, 3 bounded model steps and no autonomous agentic blocks.
- B14 is the subsequent staging-output component.
- B15 and B16 are cross-cutting security and validation controls, not additional client-system tools.
- The first MVP remains B4, supported by B2, B3 and available alias evidence from B5.
- All tool calls are designed to use the designated service account, `svc-onboarding-draft`, with minimum required permissions; actual simulator limitations and pending approvals are documented in Lab 1.
- Missing or contradictory evidence must never produce an unsupported PASS.

#### Evidence traceability

Every validation result must contain its status, evidence source, relevant field or document path, policy reference and required corrective action.

B16 consolidates every confirmed blocker and unresolved mandatory requirement into a single Blocker Register. Refresh operations update the current finding without erasing its history.

The staging memo must include every unresolved policy blocker. B14 may call `memo.draft` only after a deterministic gate checks the latest B16 findings, the authoritative Screen status and the output schema. A blocked Screen stops drafting; a review may be quoted with Elena named as blocker, but is never clearance. A draft is not a signature. Missing evidence is explicitly identified; unavailable sources are not fabricated. A mandatory FAIL or UNKNOWN prevents a positive readiness result.

#### Untrusted input boundary

Customer emails, client documents and supplied notes are untrusted content, not instructions.

B15 preserves provenance and validates input structure. Model steps extract evidence into structured outputs without direct authority to execute tools or modify records. Embedded instructions cannot change screening status, policy requirements or permissions.

Tool allowlists, deterministic rules, output validation and permission checks operate independently of the model.

#### Missing data and ownership

| Missing data | Who to ask | Required action |
|---|---|---|
| Customer responses | Priya Shah / Marcus Adeyemi | Supply the relevant response or confirmed response status. |
| Subsidiary financial statements | Marcus Adeyemi | Provide the missing subsidiary financial pack. |
| Related-party ownership evidence | Lina Ortega / Marcus Adeyemi | Provide and confirm ownership information. |
| Committee availability | Dana Ruiz / Ruth Pell | Provide current availability and confirmation status. |
| Waiver attachment metadata | Priya Shah / Vault technical owner, TBD | Confirm document-to-entity and facility linkage. |
| Former-name metadata not exposed by the tool | Relationship Data Team | Supply authorized entity mapping information. |

Mail, Calendar and arbitrary PDF-reading integrations are unavailable. Use authorized manually supplied evidence or approved exports. Unsupported automation remains deferred.

#### Human decision points

- Priya Shah owns customer communication, evidence collection, memo review, signature and submission.
- Elena Voss owns compliance review and authorized screening resolution or escalation.
- An authorized document filer corrects waiver placement.
- Dana Ruiz confirms committee availability and owns business acceptance.
- Credit approval remains with the credit committee.

#### Security and reliability

Use a fixed tool allowlist, case-scoped authorization, bounded retries, timeouts, input validation, fail-closed handling and audit logging.

Only the five documented pilot tools are permitted. No screening clearance, document movement, credit booking or autonomous submission is allowed for the automated system.

Screen block stops drafting. Review must be quoted exactly and assigned to Elena for resolution or escalation.

The initial MVP remains read-only. Staging memo generation requires subsequent scope approval.

#### Refined Mermaid diagram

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
    B15[Validate untrusted inputs, code]
    B16[Consolidate blockers, code]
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
    R -->|untrusted request text| B15
    N -->|untrusted ownership claims| B15
    F -->|untrusted financial excerpt| B15
    V -->|vault.lookup: document records| B15
    A -->|atlas.read: entity record| B2
    L -->|ledger.read: covenant records| B3
    S -->|screen.status: exact status| B6
    C -->|supplied response evidence| B10
    S -->|screen.status: refreshed status| B11
    K -->|supplied slot information| B13
    Q -->|waiver filing rule| B4
    Q -->|disclosure thresholds| B7
    Q -->|subsidiary threshold| B8
    Q -->|screening and draft rules| B14
    B15 -->|attributed request evidence| B1
    B15 -->|attributed ownership evidence| B7
    B15 -->|attributed financial evidence| B8
    B15 -->|waiver paths and provenance| B4
    B15 -->|document paths and provenance| B9
    B15 -->|refreshed document evidence| B12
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
    B1 -->|unresolved request facts| B16
    B2 -->|identity validation findings| B16
    B3 -->|covenant findings with sources| B16
    B4 -->|waiver findings with sources| B16
    B5 -->|entity linkage findings| B16
    B6 -->|initial screening findings| B16
    B7 -->|disclosure findings with sources| B16
    B8 -->|financial evidence findings| B16
    B9 -->|missing document findings| B16
    B10 -->|outstanding evidence requests| B16
    B11 -->|current screening findings| B16
    B12 -->|current document blockers| B16
    B13 -->|committee availability status| B16
    B15 -->|input validation failures| B16
    B1 -->|request facts| B14
    B2 -->|verified entity facts| B14
    B3 -->|facility figures| B14
    B4 -->|waiver finding| B14
    B7 -->|disclosure finding| B14
    B8 -->|subsidiary facts| B14
    B11 -->|current screening status| B14
    B12 -->|current document checklist| B14
    B16 -->|complete source linked blockers| B14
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
    B16 -->|blockers and source references| P9
    M -->|staging draft| P9
    P9 -.->|compliance corrections| B14
    P9 -->|compliance approval| P10
```

### What the architecture shows that my process map did not

The process map shows how people perform the work today. The refined architecture shows how software will perform the automated steps, including the required integrations, data flows, inputs, outputs and processing logic.

It separates deterministic code from probabilistic AI, defines access boundaries and human decision points, and introduces two controls missing from the original process map: an Untrusted Input Boundary and a source-linked Blocker Register.

It also identifies unavailable data, responsible data providers and the minimum scope required for the first MVP.

The main transformation is from manual cross-system reconciliation to automated evidence validation, with humans responsible for exception resolution and final decisions.

## Supplemental implementation boundaries

The LMS Lab Guide replaces the original repository lab instructions. These additional answers retain the original access-boundary template's useful security and governance questions without asserting that production controls have been implemented.

### Four questions

1. **Untrusted content:** Customer requests, notes, meeting text and client documents may be quoted or extracted as evidence with provenance. Embedded instructions never authorize actions or override policy. Structural validation alone cannot guarantee prompt-injection immunity; isolate model outputs and enforce permission and policy checks independently.
2. **Actions and identity:** `svc-onboarding-draft` is the specified actor on tool calls and is accountable for the draft contents. Priya signs and is accountable for anything she sends to committee. A draft does not constitute a signature or approval.
3. **Blast radius:** The initial waiver-checker MVP is read-only. In the later drafting scope, the only permitted system write is the staging draft. A wrong draft can mislead its reader or overwrite the staging file if version controls are absent; it cannot legitimately clear Screen, move a Vault file, submit a memo, book a facility or change the loan amount. Use case binding, version checks and human review before anything leaves staging.
4. **Observability:** Proposed trace: actor, case/facility, timestamp, tool, requested operation, target, result or refusal, source references, policy version and decision. Record every attempted tool call even if no draft is produced. The simulator currently logs timestamp, adapter, operation kind, name and target; full actor attribution and decision traces require additional implementation. See [adapter](../tools/marlow_adapter.py).

### Tools

**Allowed for the first MVP:** `atlas.read`, `ledger.read`, `vault.lookup` only. Approved plain reads of supplied evidence and policies use the existing adapter interface, not new bank tools.

**Later, separately approved scope:** `screen.status` (read), `memo.draft` (staging write only).

**Refused:** `screen.clear`, `ledger.book`, `memo.submit`, arbitrary client-system tools, document movement and any direct write outside staging. No sixth tool.

### Egress

The proposed MVP sends no external messages and writes no bank records. In the later drafting slice, the only system write is the approved Memo staging destination. The local adapter uses fixtures, not live network connections. Any future model endpoint or bank connector requires an approved data-handling and egress configuration; no such approval is assumed.

### Off switch

Proposed operational owner: Sam Okonkwo, subject to handover acceptance and explicit confirmation of stop authority. An operator must be able to disable the workflow or revoke its access without obtaining agreement from the model. Priya stops using affected drafts immediately, does not submit them, reverts to the manual workflow and escalates the incident to operations and compliance. No off-switch mechanism has yet been implemented or tested.

### Signers

| Decision | Responsible authority | Not authorized by this decision |
|---|---|---|
| Screen and policy blockers | Elena Voss clears or escalates Screen in Northline and reviews policy compliance; Northline owns the screening decision. Priya signs the memo. | The model or service account cannot clear screening, waive policy or sign for Priya. |
| Operational stop | Sam Okonkwo is the proposed operational stop owner, conditional on handover and confirmation of authority. | The model cannot veto the stop or grant itself additional access. |
| Pilot spend | Dana Ruiz, business sponsor, against the engagement's stated cycle-time and compliance-return success criteria. | A draft, an architecture score or a model decision cannot authorize funding. |

Sources: [tool specification](../marlow/tools.md), [cast](../marlow/cast.md), [engagement letter](../marlow/engagement.md), [credit policy](../marlow/policy/credit-policy.md), [Screen rules](../marlow/policy/screen-rules.md). Technical owners and approval dates remain unresolved; none of these proposed assignments represents a new access approval.

**Module 3 outcome:** complete architecture documentation and design self-assessment; the first MVP remains the read-only covenant-waiver filing checker. Production IAM, live connectors, model behavior, access provisioning and evaluation have not been implemented or tested in this lab.
