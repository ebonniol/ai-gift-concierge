# Conversational extraction

![Conversation pipeline](../figures/phase2_conversation.svg)

## What a turn does

The server anchors relative dates to its local calendar at session initialization. The rules normalize apostrophes and selected aliases, identify the recipient, then parse USD limits, occasion and delivery, interests, polarity and ownership. A switch clears the prior request, history and clarification memory. A reset creates an empty snapshot. The shopping session retains candidate preferences only. There is no database write or confirmation of persistent facts.

Budget bounds use integer minor units. Under $50 is represented as a 5000-cent ceiling in this prototype. Approximate wording sets a flag. Next Friday means the next strictly future Friday. Before a weekday subtracts a day. Before the weekend maps to Friday. Dates marked as occasions are distinct from delivery. Unresolved amounts and dates are surfaced for clarification. The last valid budget survives a malformed correction.

A shopper exclusion affects this session even when the recipient likes that activity. Ownership text does not imply dislike. Potential taxonomy roots are inferred from a vocabulary, not product recommendations. A bare topic is a low-confidence candidate. Scores are heuristic markers rather than calibrated probabilities. Unknown scalar fields remain null. The schema can represent stored preferences but no store supplies them yet.

## Adaptive clarification

One question per turn at most. Prioritize conflicts, ambiguous amounts and urgent delivery, then missing budget and finally interests. Optional questions are asked once. A shopper who is unsure can explore broadly. No automatic age or gender prompt. Conflicts are provisional until corrected. A fixed four-question intake always asks recipient, occasion, budget and interests, even if already supplied. The [evaluation](phase2_evaluation_report.md) compares simulated prompt counts. It does not measure real completion time or satisfaction.

## Provider alternative

The independent provider path sends one first-turn utterance, date, extraction instructions and JSON schema to Provider.complete. No raw output becomes instructions, HTML, a query or an executable expression. Pydantic rejects unexpected fields and invalid ranges. Stored claims are forbidden. The local policy replaces generated questions. Invalid JSON, validation errors and common transport failures trigger rules. Follow-ups always use local state handling. The mock proves contract behavior only.

A later approved server adapter could implement complete using a structured-output API, enforce timeouts, data minimization and cost caps and inject the provider into turn. Keep keys server-side. Assess consent, semantic errors and prompt injection before activation. Schema validity cannot verify truth. There is no paid integration or model-quality comparison.

## Optional speech

[MDN](https://developer.mozilla.org/en-US/docs/Web/API/SpeechRecognition) describes limited implementation and possible remote processing. [Compatibility tables](https://caniuse.com/speech-recognition) show partial mobile support including Chrome for Android and Safari on iOS. Feature-detect standard and prefixed constructors at runtime. Use localhost or HTTPS, explicit consent and browser microphone controls. The app only inserts editable text and retains no audio. Browser or provider retention is outside app control. Typed input stays available. Device testing remains outstanding.
