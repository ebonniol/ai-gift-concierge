# Phase 6 | Local validation, 2027-01-02

## Results

- Python pytest passed 89 tests, including all 88 previous cases and the public catalog projection check. One upstream Starlette/AnyIO deprecation warning remains. An early elevated run hit temporary-directory fixture setup errors. The full suite passed in the project sandbox.
- Vitest passed all 3 existing frontend tests. TypeScript and Vite production build passed after correcting the DM Sans stylesheet path.
- scripts.phase6_browser started a disposable SQLite fixture and local Uvicorn server. frontend/phase6.mjs started Vite and Playwright Chromium. The end-to-end journey passed. It exercised navigation, prompt submission, two actual emulated touch drags, dedicated super-like, right-arrow like, pass button, liked review, finish, selection, refresh, continue, revised $1 budget and infeasible state.
- The saved-profile journey enabled memory, created fictional Ava, edited her nickname, enabled reminders, added a recurring birthday, started from Home, selected and explicitly saved a gift, verified history after reload and erased the guest. A deliberately aborted session request showed recovery controls. Refresh and retry worked. A separate tab opened without an active shopping session. A same-origin iframe exposed its new-tab fallback. The analysis view accepted the same gardening input and displayed the first card and score details.
- Automated width checks on Home and discovery passed at 360, 390, 430, 768, 1280 and 1440 CSS pixels. Checked document overflow and visible control right edges. Reviewed mobile and desktop captures. Additional mobile checks covered final options, profile and history. Chromium reported reduced-motion card animation disabled. The card label described the keyboard alternative. Calculated contrast for blue on white, dark ink on yellow and muted text on white was 7.16, 10.49 and 6.11 to one respectively. This samples the palette and does not certify WCAG conformance.

## Analytical regression

Before storefront changes, the approved 5206449 API returned the following for “Mom loves gardening, under $60” with the console defaults. The browser test asserts the card titles in order and the same three final titles. Feedback was like, pass, super-like, like, pass with no reason. Manual finish followed five votes. The hybrid rule had not yet advised stopping in the baseline.

Position | Baseline and browser card | Baseline score
---|---|---
1 | Dawn Gardening gloves | 0.773426
2 | Coastal Watering can | 0.998791
3 | Forest Garden tools set | 0.898380
4 | Ceramic planter | 1.229204
5 | Midnight Balcony planter | 1.260751

Both produced Forest Garden tools set ($8), Ceramic planter ($21) and Dawn Gardening gloves ($17), in that order. The test compares visible decisions. It does not assert floating-point score identity across all policies or rerun historical benchmarks.

## Remaining manual checks

Test on physical iOS and Android devices, including slow networks and scrolling. Try VoiceOver or TalkBack, text zoom, high contrast, microphone permission denial and recognition. Test third-party frame cookie blocking separately and verify calendar import in target clients. Review loading indicators under throttling. The journey covers request failure but does not prove safe recovery for every interrupted write. No real data, external invitations, account authentication or public deployment was tested.
