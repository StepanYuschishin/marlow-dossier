# Incident note: Screen did not answer on go-live day

To: Elena Voss (compliance) and Dana Ruiz (head of commercial banking)
Cc: Priya Shah (relationship manager)
From: the FDE on the Marlow pilot

## What happened, and when

At 00:02 Monday, Northline's Screen feed stopped responding. Northline had migrated its API from v2 to v3, but our integration was still calling v2. Each request timed out after 30 seconds, causing drafts to display "review, case: none" without verified screening data. The issue was identified at 11:00 and the connection was restored at 11:47.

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

Six credit files were affected: Albury Tooling, Fenmore Dairy, Kestrel Tools, Harbor & Co, Copperline Foods and Ridgeway Print.

Two drafts were generated at 00:02 and four at 09:04. All displayed unverified screening statuses. Priya was instructed not to submit Kestrel's affected draft before its 14:00 committee meeting.

## What we did and what happens next

We investigated the trace, notified Priya and Elena, and identified the outdated Northline v2 connection. Marlow IT switched the integration to v3 at 11:47.

A Kestrel canary test passed at 11:49, returning "clear" in 190 ms. All six affected drafts were regenerated at 11:57, and Priya confirmed the updated queue at 12:04.

Next, Marlow IT should implement integration health monitoring and alerts for API version changes. Any unavailable screening status should block use of the affected draft rather than appear as a verified result. Target: Tuesday, subject to owner confirmation.

## When you will hear from us again

Elena, Dana and Priya will receive the next incident status update by 13:00 Monday, before Kestrel's 14:00 committee meeting. The update will confirm recovery status and outstanding preventive actions.
