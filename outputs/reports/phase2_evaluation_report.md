# Phase 2 extraction evaluation

Hand-authored synthetic English scenarios. Development and held-out files are separate. The held-out set was authored by the implementer and is not an independent user benchmark. Fixed anchor 2026-12-30. Only final annotated fields count. A dash means expected absence. Sets ignore order. Micro scores pool likes, dislikes, exclusions and requested topics. Other false positives may go unmeasured.

Budget exact tests all annotated limits in cents. Negation checks annotated preference and exclusion fields on negative cases. Context is strict final agreement on non-switch multi-turn cases. Isolation requires equality of the full request and visible history with a fresh final turn. The fixed reference assumes recipient, occasion, budget and interest questions for everyone. No questionnaire or satisfaction trial occurred. Timings include Python state transitions and validation, exclude HTTP, browser and network. Reruns change timings. Mock outputs are excluded.

## Development · 20 scenarios

Annotated fields 24/24. Questions 23/25 turns. Fixed four-question reference 80 prompts.
Set micro TP 8, FP 0, FN 0. Precision 100.0%, recall 100.0%, F1 100.0%.
Local median 0.362 ms, p95 1.222 ms.

| Field or subset | Correct | Total | Accuracy |
|---|---:|---:|---:|
| all_fields | 20 | 20 | 100.0% |
| budget_exact | 4 | 4 | 100.0% |
| context | 5 | 5 | 100.0% |
| deadline | 1 | 1 | 100.0% |
| dislikes | 2 | 2 | 100.0% |
| excluded | 1 | 1 | 100.0% |
| likes | 5 | 5 | 100.0% |
| max | 4 | 4 | 100.0% |
| min | 1 | 1 | 100.0% |
| negation | 3 | 3 | 100.0% |
| occasion | 1 | 1 | 100.0% |
| owned | 2 | 2 | 100.0% |
| question | 1 | 1 | 100.0% |
| relationship | 3 | 3 | 100.0% |
| requested | 1 | 1 | 100.0% |
| style | 1 | 1 | 100.0% |
| trend | 1 | 1 | 100.0% |

### Errors by source line

No labeled errors.

## Heldout · 100 scenarios

Annotated fields 182/190. Questions 114/136 turns. Fixed four-question reference 400 prompts.
Set micro TP 59, FP 0, FN 4. Precision 100.0%, recall 93.7%, F1 96.7%.
Local median 0.403 ms, p95 1.619 ms.

| Field or subset | Correct | Total | Accuracy |
|---|---:|---:|---:|
| age | 3 | 3 | 100.0% |
| all_fields | 92 | 100 | 92.0% |
| budget_exact | 23 | 24 | 95.8% |
| context | 15 | 15 | 100.0% |
| deadline | 12 | 12 | 100.0% |
| dislikes | 8 | 9 | 88.9% |
| excluded | 9 | 9 | 100.0% |
| isolated | 10 | 10 | 100.0% |
| likes | 40 | 43 | 93.0% |
| max | 23 | 24 | 95.8% |
| min | 4 | 4 | 100.0% |
| name | 3 | 3 | 100.0% |
| negation | 15 | 16 | 93.8% |
| occasion | 7 | 8 | 87.5% |
| owned | 5 | 5 | 100.0% |
| previous | 0 | 1 | 0.0% |
| question | 10 | 11 | 90.9% |
| relationship | 38 | 38 | 100.0% |
| requested | 3 | 3 | 100.0% |
| style | 3 | 3 | 100.0% |
| trend | 4 | 4 | 100.0% |

### Errors by source line

- 4. My colleague is graduating soon (occasion expected graduation, got -)
- 32. Loves photograpy and running (likes expected photography,running, got running)
- 34. She loves rock climbing (likes expected climbing, got -)
- 35. He reads sci-fi (likes expected reading, got -)
- 45. She cannot stand coffee (dislikes expected coffee, got -)
- 56. I'd spend fifty dollars (max expected 5000, got -)
- 70. Next week sometime (question expected delivery, got budget)
- 73. I gave him a watch last year (previous expected watch, got watch_last_year)
