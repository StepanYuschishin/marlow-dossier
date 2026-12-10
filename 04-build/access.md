# Access for the pilot service account

The service account `svc-onboarding-draft` runs every tool call. Before each read, `tools/marlow_adapter.py` checks this table. A tool and client that is not marked `granted` here is refused, and the refusal goes in the trace. Every system the lab needs is granted.

You never grant access yourself. To add a client or a system, you ask the person in the Holder column, and you change a row only after they say yes. Write who said yes and when in the Approved column.

| Tool | Client | Holder | Status | Approved |
|---|---|---|---|---|
| ledger.read | all | Sam Okonkwo, onboarding operations | granted | Engagement letter, 12 October 2026 |
| atlas.read | all | Relationship data team | granted | Engagement letter, 12 October 2026 |
| screen.status | all | Elena Voss, compliance | granted | Engagement letter, 12 October 2026 |
| vault.lookup | CL-7781 | Priya Shah, relationship owner | granted | Priya Shah, 12 October 2026 |
| vault.lookup | CL-7045 | Priya Shah, relationship owner | granted | Priya Shah, 12 October 2026 |
| vault.lookup | CL-5120 | Priya Shah, relationship owner | granted | Priya Shah, 14 October 2026 |
