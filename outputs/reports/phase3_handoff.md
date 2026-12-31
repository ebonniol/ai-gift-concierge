# Phase 3 handoff

Phase 3 is implemented locally. Stop before convergence, shortlist optimization and production decisions. No publication, external service activation or portfolio repository changes.

## What to carry forward

Use fixed updates plus diagonal contextual UCB as a Phase 4 comparison arm. Retain fixed greedy as a simpler control and fractional Beta with epsilon-greedy for uncertainty analysis. At 25 simulated swipes fixed UCB yielded 0.6707 mean diagnostic utility against 0.5609 for static hybrid. The paired gain was 0.1098 +/- 0.0362. Its 0.0035 +/- 0.0103 advantage over fixed greedy does not establish a policy winner.

Fixed UCB had cumulative regret 11.55 and precision@5 about 0.74. Its top-five cross-category pair fraction was only 0.109 and utility estimation error about 0.335. The high ranking score can coexist with narrow suggestions and inaccurate utility estimates. Compare effort, stability and diversity before selecting any stopping rule. Beta epsilon achieved 0.6267 utility and lower error near 0.223. The console retains Beta epsilon as its default.

Noisy profile cues can hurt. At 25 swipes the no-conversation condition exceeded the default by 0.0421, while an accurate cue improved it by 0.0579. Test confidence-aware initialization. Keep trend weight bounded and optional. The observed average trend difference was uncertain.

## Owner decisions

1. Review the [benchmark](phase3_benchmark_report.md), [sensitivity analysis](phase3_sensitivity_report.md), [simulation assumptions](phase3_simulation_report.md) and [validation](phase3_validation_report.md). Select candidate trade-offs for a separately authorized Phase 4.
2. If historical experiments are desired, review individual listings for suitability and permitted use before creating a local allowlist as described in [implementation](phase3_implementation_report.md). Existing taxonomy labels do not establish suitability. No historical data is necessary for the demo.
3. Consider independent multi-label judgments and new extraction prompts before making generalization claims. No credential, payment or account setup is needed.

See [methodology](phase3_recommendation_methodology.md) for update equations and the separation of learning, exploration and ranking.
