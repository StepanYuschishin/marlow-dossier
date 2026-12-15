# Incident note: Screen did not answer on go-live day

To: Elena Voss (compliance) and Dana Ruiz (head of commercial banking)
Cc: Priya Shah (relationship manager)
From: the FDE on the Marlow pilot

## What happened, and when

Northline moved its Screen feed from v2 to v3 at midnight on Sunday, but the pilot continued calling the old v2 endpoint. From Monday 00:02, Screen requests received no answer and timed out after 30 seconds. The drafting workflow substituted "review, case: none" when no authoritative status arrived. This affected six drafts from the overnight and 09:04 runs. At 11:17 Elena confirmed the feed change, and at 11:47 Marlow IT pointed the pilot to v3. A Kestrel canary at 11:49 returned the real status, clear, in 190 ms. All six affected drafts were regenerated at 11:57; Priya confirmed the updated queue at 12:04.

### Timeline (Monday)

- 00:02 First Screen call with no answer, in the overnight batch.
- 09:04 Go-live run drafts four files. Every Screen call times out.
- 09:30 Priya reports that every draft says Screen review.
- 11:00 Found where it fails: the Screen call gets no answer, since midnight.
- 11:02 Triage call: Fix today.
- 11:05 Holding message to Priya.
- 11:12 Messaged Elena with the evidence.
- 11:17 Elena: Northline moved the feed to v3 at midnight on Sunday. She calls Marlow IT.
- 11:47 Marlow IT points the pilot at the v3 feed.
- 11:49 Canary: Kestrel drafted once. Screen answered in 190 ms, clear.
- 11:57 Re-drafted every file from the outage window (six files).
- 12:04 Priya confirms the re-drafted queue.

## What we first thought

The failure appears to be in the connection to Northline's Screen v2 feed. Screen requests now time out after 30 seconds, and the system falls back to "review, case: none" for every file. Earlier runs returned valid statuses in about 200 ms. The firewall maintenance is a possible cause that IT needs to verify. This is not yet a confirmed root cause.

## Triage

Fix today. Why: Northline's Screen feed is not responding. All six drafts show "review, case: none" after a 30-second timeout. This is a source-system failure that must be fixed today. No draft should be submitted with an unverified screening status.

## Who it affected

Six files in Priya's queue: Albury Tooling (CL-6610) and Fenmore Dairy (CL-6633), drafted at 00:02; Kestrel Tools (CL-5120), Harbor & Co (CL-7781), Copperline Foods (CL-7045) and Ridgeway Print (CL-6702), drafted at 09:04. Every affected draft displayed "review, case: none" without a genuine Screen response. Priya was told not to submit Kestrel's affected draft ahead of its 14:00 committee slot. This incident record does not establish that any draft was sent externally.

## What we did and what happens next

We identified the Screen request timeouts in the run history and trace, chose Fix today, and instructed Priya to hold the affected Kestrel draft. Elena received evidence and confirmed that Northline had migrated the feed from v2 to v3. Marlow IT updated the pilot endpoint at 11:47. The isolated Kestrel canary returned clear in 190 ms. We then regenerated all six drafts with fresh data. The updated queue showed clear for Albury, Fenmore, Kestrel and Ridgeway; Harbor remained review (NS-4491), and Copperline remained review (NS-5102). Priya confirmed the new queue at 12:04; she remains responsible for reviewing all other blockers before any committee submission.

Proposed preventive action, not yet implemented: Marlow IT should add an integration health check and an alert for vendor feed version changes by Tuesday, the next business day. If an authoritative Screen read times out, the workflow should block use of the affected draft and surface a distinct source-unavailable error rather than presenting a synthetic review status as a confirmed screening result. The owner and deadline are proposed for confirmation.

## When you will hear from us again

Next incident status update to Elena, Dana and Priya by 13:00 Monday, ahead of Kestrel's 14:00 committee slot. Report separately when the preventive control is assigned, implemented and verified; do not treat the restored feed alone as proof that the recurrence risk is closed.
