# Decision log

| Status | Choice | Rationale and alternatives |
|---|---|---|
| Approved scope | Independent fictional retailer, local Phase 0 only | Preserve team credit and leave historical and portfolio repositories untouched |
| Provisional implementation | Vite React TypeScript and FastAPI Pydantic, independently tested | Exercises intended stack without coupling the placeholder to API availability. Defer PWA and storage |
| Local tooling | uv with Python 3.12.14, Node 26.15.1 and npm 11.21.3 | Available runtimes with successful checks. Lock transitive packages for repeatability. Reassess supported production versions before deployment |
| Proposed Phase 1 | Synthetic products plus separate UCI transaction study | Documented reuse path. Walmart samples need rights checks. Amazon is larger and less directly aligned |
| Open | Market, currency, target categories, fulfillment assumptions, consent and retention | Define evaluation scope before collecting data. Compare guest-only sessions with opt-in persistence |
| Open | Ranking baselines, relevance labels, stopping rule and diversity target | Decide after profiling. Compare fixed interaction counts with confidence-based stopping |
| Deferred | Hosting, iframe policy, AI provider and costs | Review independent guest demo and fallback before connecting any live service |
