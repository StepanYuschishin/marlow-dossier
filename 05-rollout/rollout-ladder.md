# Rollout rung

> Module 5 · Drive adoption with a staged rollout
> Harbor today. The rungs change who uses the draft. They do not add a tool.

## Today

- Rung (shadow, assisted, or supervised): **shadow**.
- Evidence: The supplied Module 5 slide, "Which rung does the evidence support?", states that Priya has not pasted anything to committee, Elena has not agreed that the blockers match her returns, and the slice of 15 has not started. The [desk sample](../marlow/desk-sample.md) gives a baseline of 11 days from request to committee pack and 2.3 compliance returns per file. These are baseline figures, not measured pilot improvements. The [Module 4 eval results](../04-build/evals/results.md), run 20261210-225741, show 3 of 3 teaching cases passing. Those results do not establish live use, Elena's agreement, or completion of a shadow pilot.

## Gate to the next rung

- Next rung: **assisted**.
- Gate: Compare the draft's blockers with Elena's actual compliance returns on the files in the pilot. Elena must confirm that they match before Priya starts using draft text in her committee pack. A clean trace or a feeling of speed does not satisfy this gate.
- Still refused: `memo.submit`, `screen.clear`, and `ledger.book`. The [five pilot tools](../marlow/tools.md) remain four reads and one staging write through `memo.draft`. The next rung grants no new tool or permission. Priya still reviews the memo, writes the credit recommendation, signs, and sends it. Assigning a person to a blocker does not resolve the blocker or make an incomplete case ready for committee.

The later assisted-to-supervised gate is separate: on the same 15 consecutive files, median request-to-committee-pack time must be 5 days or under, with zero returns for missing source documents, wrong-entity Vault filings, unresolved Screen status, or undisclosed related-party use of proceeds, within the checks the pilot may perform. These are [Dana's agreed numbers](../marlow/engagement.md), not results already achieved. Priya still signs at supervised. There is no fourth rung in this engagement.

## Incident path

| When | Who | Does |
|---|---|---|
| The draft is wrong | Sam Okonkwo | Turns off the drafting workflow the same day. The model neither authorizes nor prevents the shutdown. |
| That hour | Priya Shah | Stops using the affected draft and returns to the manual file. |
| A wrong figure left the building | Dana Ruiz | Is told that an incorrect figure has gone outside the organization. |

If the miss exposed a policy hole, Elena Voss receives the file the same day.

These responsibilities follow the supplied Module 5 slide, "A person, the same day", and the [named roles](../marlow/cast.md). This document records the rollout decision and incident path for the course scenario. It does not claim that a live gate has been passed or that the technical shutdown mechanism has been tested.

## Benchmark pre-flight check

This section addresses the later "Plan the Marlow rollout" lab. The seven-phase schedule is pending the phase cards and schedule fields in the current Lab Guide; the repository still contains the earlier three-rung lab. No seven-phase order has been inferred.

- Measure: elapsed time from customer request to committee pack, in days, together with the number of compliance returns for the four agreed causes.
- Pass level: a median cycle time of 5 days or less, and zero returns caused by a missing source document, wrong legal-entity filing in Vault, unresolved Screen status, or undisclosed related-party use of proceeds, within the checks the pilot is allowed to perform.
- Number of cases: the same 15 consecutive pilot files for both measures. The desk baseline is an 11-day median. These values come from [Dana's engagement letter](../marlow/engagement.md).
- Evidence required to finish the benchmark: the measured cycle times and return outcomes for that cohort. The [Module 4 result](../04-build/evals/results.md) is 3 of 3 teaching cases passing, not evidence that the 15-file benchmark has passed.
- Proposed stop rule: if a required policy limit is unset, a required check is skipped, or a required finding is omitted from the draft, halt the affected drafting workflow and do not release that draft for use. Priya returns to the manual file that hour; Sam disables the affected workflow the same day. Elena reviews a policy-related miss. This follows the observed Module 4 failure described in [the proof of concept](../04-build/proof-of-concept.md): drafting continued even though policy checks had been skipped.
- Control status: the stop rule is proposed for the rollout. This document does not claim that a hard stop has been implemented or tested. The existing five-tool boundary and human signature requirements remain in force.

The material does not specify whether days are calendar or working days, or how unfinished files enter the calculation. Agree those measurement details before starting the cohort rather than choosing them after seeing the results.
