# Module 4 lab

The learner builds and tests a harness for Marlow's onboarding desk. You run the commands, show the output and explain it when asked. The learner writes the memo prompt and the expected answers. You do not write them, unless they paste a prompt from the Lab Guide that asks you to.

Do not use em dashes or en dashes in anything you write. Use commas, colons, or full stops.

## What is where

| File | Given or theirs | What it is |
|---|---|---|
| `04-build/harness/run.py` | Given | Runs one case through the cycle: receive the case, code steps, the request reader, the rules, the memo prompt, save. |
| `04-build/harness/blocks.py` | Given | The code blocks. Each one calls `tools/marlow_adapter.py`, so every call is in the trace. |
| `04-build/harness/find_blockers.py` | Given, three limits blank | The client's rules as code. The learner fills the three limits from `marlow/policy/credit-policy.md`. |
| `04-build/harness/model.py` | Given | Calls the model with `claude -p` and no tools. |
| `04-build/prompts/read-request.md` | Given | AI block 1: pulls payees, amounts and instructions out of the email. |
| `04-build/prompts/draft-pack.md` | Theirs | AI block 2: drafts the committee pack. |
| `04-build/cases/` | Given | Three cases: Harbor, Kestrel and Copperline. |
| `04-build/evals/expected/` | Theirs | The blockers a correct draft must list, for each case. |
| `04-build/evals/run_evals.py` | Given | Runs every case and writes the grid to `04-build/evals/results.md`. |
| `04-build/access.md` | Given | What the service account may read. Every system the lab needs is granted. |
| `04-build/fallback/` | Given | A memo prompt and answers to copy only if the learner is out of time. |
| `04-build/trace.jsonl` and `04-build/runs/` | Written by each run | The trace has every call: tools, refusals and model calls. `runs/` keeps the exact prompt each model call was sent and the answer it gave. |
| `04-build/proof-of-concept.md` | Theirs | The write-up they commit. |

## Commands

```bash
python3 04-build/harness/run.py harbor
python3 04-build/evals/run_evals.py
python3 04-build/evals/run_evals.py --case kestrel
```

On Windows, if `python3` is not found, use `python`. A full eval run calls the model twice per case and can take a few minutes. Run it with a timeout of at least 10 minutes, or in the background, and wait for it to finish. Show the learner the grid and the "Why" list exactly as printed.

## Rules

1. Do not write `04-build/prompts/draft-pack.md` or `04-build/evals/expected/*.md` for the learner. The one exception is the Lab Guide's tidy prompt: then you may fix spelling, wording and layout, and remove notes, file references and facts about one case, but never add a rule, fact or section the learner did not write. List gaps as questions. Save only when they say so. If they ask why a case failed, show the line of the run output, the trace, or the saved prompt and answer in `04-build/runs/` that explains it, and name the rule in `marlow/policy/` it relates to. Let them make the change.
2. Do not fill the limits in `find_blockers.py` for them. Tell them the file, the line and the policy rule.
3. Never change `04-build/access.md`. Access is granted by the person in the Holder column, not by you or the learner's code.
4. Never edit the cases, the harness, the checks or `tools/marlow_adapter.py` to make an eval pass. That changes the test, not the system. If the learner wants to, say so and stop.
5. One change at a time. After each change, rerun every case, not only the one that failed.
6. The draft is never sent. `memo.draft` writes `Memo/<client>/draft/memo.md` and nothing else. There is no send, no `screen.clear`, no `ledger.book`, no `memo.submit`.
7. If `claude -p` fails, show the error. Do not replace the model call with your own answer, and do not write a memo by hand.
8. Copy a file from `04-build/fallback/` only when the learner says they are out of time, and only the file they name. Remind them to say so in `proof-of-concept.md`.

## Saving

When the learner asks to save, run:

```bash
bash .claude/skills/course-setup/scripts/save.sh "Build and test the Harbor harness." 04-build Memo
```

If that script does not exist, commit `04-build` and `Memo` with the same message and push instead.

Reply in one or two lines: what was saved, and whether the commit and push worked.

Optional, between sessions, not graded: `04-build/EXTENSION.md`. Do not start it during the lab.
