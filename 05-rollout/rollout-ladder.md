# Rollout plan

> Module 5 · Drive adoption with a staged rollout
> The Marlow pilot, from the first test to the last site.

## The benchmark pre-flight check

> Move to integrated testing when there are zero failed cases, with exact matches to the expected blocker categories and all existing draft and trace checks passing, across a proposed benchmark of 15 consecutive real case files with reviewed expected answers, and no stop event has been triggered. Stop the benchmark and pause progression on any skipped mandatory policy check, omitted required blocker, false claim of Screen clearance, or claim of committee readiness while mandatory requirements remain unresolved. Sam stops the affected workflow and Priya returns to manual processing.

The zero-failure level and proposed 15-file benchmark adapt Dana's zero-return requirement and cohort size. They are a proposed benchmark gate, not evidence that her operational pilot gate has passed. It checks draft defects against expected answers; it does not measure actual compliance returns or request-to-committee-pack cycle time. Dana's separate median target of 5 days or less must be measured in the operational pilot.

Module 4 currently demonstrates 3 of 3 teaching cases passing, not 15 consecutive real cases. The stop rule addresses the observed failure in which unset policy limits caused required checks to be skipped while drafting continued. It is a rollout requirement, not a claim that the hard stop is already implemented.

Sources: [Dana's pilot gate](../marlow/engagement.md), [Module 4 findings](../04-build/proof-of-concept.md), and [saved eval results](../04-build/evals/results.md).

## Schedule

| Phase | Weeks | What it proves |
|---|---|---|
| Benchmark and iterate | weeks 1 to 3 | It is good enough to show the client. |
| Integrated testing | weeks 4 to 5 | It works beyond the cases it was built with. |
| UAT | weeks 6 to 7 | The super users can do the work with it. |
| Pre-production on real data | weeks 8 to 9 | It holds up on real cases. |
| Go-live at the first site | week 10 | It works with real consequences. |
| Hypercare | weeks 11 to 13 | It is stable. |
| Widen to the rest of the desk | weeks 14 to 15 | It holds up across the whole desk. |

The weeks are relative positions in the Lab Guide's 15-week exercise. They are not confirmed project dates, and a phase does not advance merely because its scheduled time has elapsed.
