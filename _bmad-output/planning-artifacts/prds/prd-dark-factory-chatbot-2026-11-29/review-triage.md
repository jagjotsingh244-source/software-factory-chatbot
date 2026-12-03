# Reviewer Gate Triage

There were four reviews, with 9 critical and 36 high findings in total:

| Review | Critical | High | Medium | Low |
|---|---|---|---|---|
| Rubric (`review-rubric.md`) | 0 | 7 | 11 | 3 |
| Security (`review-security.md`) | 2 | 9 | 11 | 5 |
| ML evaluation (`review-ml-eval.md`) | 3 | 10 | 12 | 5 |
| Outsider (`review-outsider.md`) | 4 | 10 | 10 | 8 |

Below, the critical and high findings are merged into themes.

## Decisions for the user
- **D1. Modal, DPO and credits:** what happens when credits run short. Sources: rubric H1, outsider A2.
- **D2. Cost claim method and target:** sources are rubric H3, outsider B2 and ML H7.
- **D3. Statistical power for the headline claims:** a CI-based non-inferiority test, the demo case count, and the no-worse list. Sources: ML C2, H8 and H10, outsider B3.
- **D4. Judge for builders' bots:** which model, its family, its cost, and who labels the calibration cases. Sources: outsider A1, ML H2 and H3.
- **D5. Demo verification code:** a random single-use code shown in a demo inbox, instead of the fixed 0000. Sources: security H9 and C2.
- **D6. SaaS customer-data bot:** no data path and no demo. Sources: rubric H7, outsider A5.
- **D7. Launch rule** if the fine-tune or parity fails. Source: rubric H2.
- **D8. Scope realism:** the never-cut list holds the most expensive work. Source: outsider B1.
- **D9. Demo-link abuse:** a rate limit or spend cap, which would reverse an accepted forge risk. Sources: outsider B7, security (medium).

## Autofix batch (restores consistency, no new product decision)
- **A1. Gemini fairness rules:** sources are ML C1 and outsider B4.
- **A2. Frozen-set isolation and authorship:** sealed demo confirmation set, near-duplicate checks, held-out attack families, dev-holdout split for keeping the adapter. Sources: ML C3, H1, H4, H5, H6 and H9, rubric H5, security H8.
- **A3. Threat model for the coding agent:** sources are security C1, H1, H2 and H3.
- **A4. Enforcing test data:** sources are rubric H6 and security C2.
- **A5. Data and rendering safety:** identity enforced server-side, PII scans of the snapshot and DPO pairs, sanitised chat rendering, transcript rules. Sources: security H4, H5, H6 and H7.
- **A6. Builder honesty and experience:** sources are outsider A3, A4, A6, A7, A8 and B5.
- **A7. "Demo bot" term clash:** source is rubric H4.
