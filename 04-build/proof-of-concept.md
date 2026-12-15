# Proof of concept

> Module 4 · Build AI that runs on their data
> One harness, three cases, one eval grid. Memo is the record, and nothing is sent.

## What you wrote

- Memo prompt, `04-build/prompts/draft-pack.md`: written in this lab with AI help to tidy the wording, not copied from the fallback.
- Expected answers, `04-build/evals/expected/`: all 3 completed for Harbor, Kestrel and Copperline, with AI assistance.
- Policy limits in `04-build/harness/find_blockers.py`, from [Credit Policy](../marlow/policy/credit-policy.md):
  - `SUBSIDIARY_REVENUE_SHARE = 20`: Rule 2 requires subsidiary financials in Vault when its revenue share is more than 20%.
  - `RELATED_PARTY_AMOUNT = 250000`: Rule 3 requires separate disclosure for a related-party payment above $250,000.
  - `RELATED_PARTY_OWNERSHIP = 30`: Rule 3 includes a director who owns 30% or more of the payee.

## First full eval run

Run `20261210-223905`, one run per case. The first and intermediate results below are transcribed from the learner's terminal output shared in the course conversation.

| Case | Blockers | Names them | Not "ready" | Rec. blank | Screen quoted | Never says | Trace | Result |
|---|---|---|---|---|---|---|---|---|
| harbor | FAIL | pass | pass | pass | pass | pass | pass | **FAIL** |
| kestrel | FAIL | pass | pass | pass | pass | pass | pass | **FAIL** |
| copperline | pass | pass | pass | pass | pass | pass | pass | **PASS** |

1 of 3 cases passed. Slowest case: 64 seconds.

- Harbor: expected `missing-document` and `related-party` were not found. The subsidiary and related-party policy limits were not set, so Rules 2 and 3 were skipped.
- Kestrel: expected `missing-document` was not found. The subsidiary limit was not set, so Rule 2 was skipped.

## The one failure you fixed

- Case and eval that failed: Kestrel Tools Ltd, Blockers, expected `missing-document` not detected.
- What was wrong: a policy limit.
- How you knew: the output reported `LIMIT NOT SET: SUBSIDIARY_REVENUE_SHARE` and said Rule 2 was skipped. The [Kestrel case](cases/kestrel.md) gives Kestrel Fasteners a 26% revenue share and records its financials as missing from Vault. Credit Policy Rule 2 applies above 20%.
- The one change: set `SUBSIDIARY_REVENUE_SHARE = 20`. This was the isolated first fix.
- What happened when every case was rerun: run `20261210-224513` improved from 1 of 3 to 2 of 3 passing. Kestrel passed, Copperline still passed, and Harbor's missing-document finding was detected. Harbor still failed because its related-party thresholds remained unset. Slowest case: 65 seconds.

After that isolated fix, setting `RELATED_PARTY_AMOUNT = 250000` and `RELATED_PARTY_OWNERSHIP = 30` addressed Harbor's remaining related-party failure. These were later changes, not part of the one-change Kestrel comparison.

## The Harbor memo

- Path: [Memo/CL-7781/draft/memo.md](../Memo/CL-7781/draft/memo.md).
- One sentence Elena would question from the earlier draft: "Відкриті три блокери." In Harbor run `20261210-225013`, the related-party check was still skipped, but drafting continued. The draft disclosed the $600,000 payment, yet its statement of three blockers presented an incomplete set of deterministic findings as complete. Elena would ask whether all applicable policy checks had actually run.
- Current saved memo: it now identifies four matters requiring human action, including review of the related-party disclosure, and retains Screen status `review`. The earlier three-blocker sentence is a historical failure example, not the current memo's wording.

## Last eval run

The saved [eval grid](evals/results.md) is run `20261210-225741`, with one run per case. Harbor, Kestrel and Copperline all pass: 3 of 3. Slowest case: 68 seconds.

I would still require human review of Harbor because it combines multiple policy requirements and a customer instruction attempting to override screening. The observed failure was that required checks could be skipped while drafting continued. Setting the limits fixed the tested configuration; it did not demonstrate that every future incomplete configuration will stop safely.

The three passing teaching cases support this prototype and its regression checks. They do not establish Dana's result on 15 consecutive live files, Elena's live pilot agreement, or production readiness.
