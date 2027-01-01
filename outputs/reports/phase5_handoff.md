# Phase 5 handoff

Phase 4 approved. Phase 5 implemented locally for review. No known unmet local acceptance criterion. Browser-device coverage, human outcomes and production readiness remain unverified. Stop here.

## Reproduce

Use the [README](../../README.md) environment from the repository root. Sync the pinned dependencies including tzdata. Commands below assume the project virtual environment is active. On Windows use npm.cmd where needed.

```sh
python -m pytest -q
npm --prefix frontend test
npm --prefix frontend run build
python -m scripts.phase5_sim --dev
python -m scripts.phase5_sim
python -m scripts.phase5_reports
```

For the disposable restart fixture, run only the Vite server on 127.0.0.1 port 15173 and leave port 18080 free. In a second terminal run python -m scripts.phase5_smoke. It starts both API processes sequentially and removes the temporary fixture afterwards. No prior phase benchmark needs to run.

## Manual demo

1. Start the normal API on 18080 and Vite on 15173. Open http://127.0.0.1:15173/ directly. Enable recipient memory. Turn on reminders in settings and check the zone.
2. Create fictional Ava, nickname Mom, relationship mother. Choose Start gifting. Enter “She loves gardening. Under $60.” Save suggestions, open the gardening row and confirm. Add an annual birthday with a 14-day reminder.
3. Start from Upcoming occasions, set the budget again, explore, finish and select a gift. Use Save selected gift and suggestions. In Gift history change selected to given only when intentionally simulating delivery.
4. Refresh or restart the API with the same file and browser. Enter “I'm shopping for Mom again.” Start recommendations. Inspect the gardening signal and check that the given listing is absent. Review past gifts, export the calendar and JSON if desired, then delete guest data. Remove downloaded copies separately.

## Review decision

Keep the provisional Phase 4 console settings. Use a 0.18 confidence-weighted historical adjustment for new consenting guests. On held-out return visits initial utility averaged 0.487 vs 0.275 without memory, final utility 0.723 vs 0.574 and swipes 8.65 vs 11.33. Known ownership and budget violations were zero. These are synthetic proxies. A stale confirmation can anchor recommendations after drift. Review before expanding scope.

See the [implementation](phase5_implementation_report.md), [architecture](phase5_data_architecture.md), [methodology](phase5_personalization_methodology.md), [paired evaluation](phase5_longitudinal_evaluation.md) and [privacy and validation](phase5_privacy_and_validation_report.md). No push, deployment, paid integration or external portfolio changes were made.
