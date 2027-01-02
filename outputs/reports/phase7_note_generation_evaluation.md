# Gift notes | Local evaluation

The existing provider protocol interprets conversation turns and has a mock implementation. No approved live text-generation client was available. The assistant offers manual writing and visibly labeled local templates. No prompt, draft or personal line is sent to a model, included in checkout requests or stored in SQLite.

Approach | Availability | Controls and limits
---|---|---
Manual | Implemented | Up to 500 characters, editable through review
Local templates | Implemented | Five tones, three length ceilings and two alternating openings per tone
LLM-assisted | Unavailable | No quality, latency or cost comparison was performed

The template uses the explicit occasion label and a limited set of relationship salutations. It appends an optional shopper line verbatim if it fits, followed by tone and length dependent sentences. The UI warns that lines may be skipped. Regeneration replaces the draft. Final edits belong to the shopper. The generator does not construct stories or infer a family history. Drafts can be lost when navigating away or refreshing.

## Fixtures and measurements

Run node frontend/evaluate-notes.mjs under the project's Node 26 environment. Five occasions (birthday, anniversary, Christmas, graduation and new home) × five tones (heartfelt, warm and casual, funny, formal, short and simple) × three ceilings (110, 210 and 340 characters) × two variations yielded 150 cases. All 150 contained their occasion and designated opening and fit the length ceiling. Zero matched the four screened personal-claim phrases. These checks test string inclusion and limits. They cannot establish subjective tone quality or detect arbitrary unsupported claims in shopper text.

After one warm-up, 100 local batches of 150 suggestions took a median 0.0264 ms per batch and p95 0.1086 ms per batch on this machine. Timing excludes rendering and assertions. External model calls and API cost were both zero. The browser test also wrote a manual draft, generated and regenerated an assisted draft, edited it and verified the edit on the summary. No human satisfaction or conversion study was conducted.
