# Ribbon | Portfolio integration summary

Keep the [Phase 6 shortlist](screenshots/phase6_final.png) as the main decision image. Pair it with the [mobile reviewer view](screenshots/phase7_consultation.png) to show how the same gifts can be presented without exposing prices. The reviewer chose the planter and the shopper independently selected the gloves. Follow with [the editable note](screenshots/phase7_note.png) and [simulation summary](screenshots/phase7_checkout.png). All images use fictional data.

## Data and decision diagrams

- [Collaborative decision](diagrams/phase7_decision.svg)
- [Consultation authorization and data flow](diagrams/phase7_access.svg)
- [History transitions](diagrams/phase7_history.svg)

## Note generation and evidence

Manual notes allow full control. Local templates provide five tones and three length ceilings with two alternate openings. An LLM would require a separately approved provider, consent and evaluation. No model was called. All 150 synthetic template cases passed structural checks. This measures deterministic behavior, not satisfaction. See [comparison and latency](../outputs/reports/phase7_note_generation_evaluation.md).

The local run passed 99 Python tests, five frontend tests and both Chromium journeys. The browser test lost an accepted confirmation response and retried. History contained one planned gift. All 240 public design projections passed checks. See [results and caveats](../outputs/reports/phase7_privacy_and_validation_report.md) and the [demonstration steps](../outputs/reports/phase7_handoff.md).
