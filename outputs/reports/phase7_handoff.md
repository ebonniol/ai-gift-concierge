# Phase 7 handoff

Completed locally for review. No push, hosting, paid integration, real order, outbound message, external portfolio work or Phase 8 implementation.

## Reproduce

Use the pinned project environment from [README](../../README.md). Activate the Python environment and use npm.cmd in Windows PowerShell. Install Chromium only if absent. Leave ports 15173 and 18080 free for each browser suite.

```sh
npm --prefix frontend ci
npm --prefix frontend exec -- playwright install chromium
python -m pytest -q
npm --prefix frontend test
npm --prefix frontend run build
node frontend/evaluate-notes.mjs
python -m scripts.phase7_browser
git diff --check
```

For the earlier browser regression set RIBBON_REGRESSION=1 in the environment and run python -m scripts.phase6_browser. This suppresses replacement of Phase 6 screenshots. The new browser suite uses the production build, independent contexts and a disposable API database. It regenerates the three Phase 7 screenshots. No external key is needed.

## Demonstrate manually

1. Launch Vite and Uvicorn using the README. Open http://127.0.0.1:15173/. Use only fictional details. In Recipients, enable memory, create Ava as mother and start gifting. Alternatively skip memory for a temporary order.
2. Send “Birthday gift. She loves gardening, under $60.” Show ideas, like a card and review picks. Open Help me decide, keep the generic question or try “Which gift looks most useful?” and create an invitation.
3. Copy the link while it is displayed. Paste into a private window on this computer. Select a gift and enter a short comment without numbers or identifying details. Submit. Localhost is not a remote sharing service.
4. In the shopper window refresh votes and revoke the invitation. Reload the private window to verify access is blocked. Choose any gift. Save idea before selecting if you want to demonstrate bookmark promotion. Select Simulated checkout directly after selection.
5. Review method, write a note or choose a template, edit it and review the summary. Confirm the simulation. Look for one planned record in My Gifts. Only mark given manually if demonstrating simulated ownership. Delete the test guest from Recipients when finished.

## Review next

Review the limits of bearer links, anonymous session recovery, small question vocabulary, same-day pickup assumption and note retention before considering any external pilot. Prioritize accessibility and physical-device checks. The [gallery](../../portfolio/phase7.md), [implementation](phase7_implementation_report.md), [collaboration](phase7_collaboration_methodology.md), [notes](phase7_note_generation_evaluation.md), [checkout](phase7_checkout_and_data_architecture.md) and [validation](phase7_privacy_and_validation_report.md) contain the supporting details.
