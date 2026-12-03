# Review: forged-idea.md

Content: docs (plan that defines behaviour). Lenses run: adversarial, edge-case hunter and editorial structure in parallel, then editorial prose on top of structure. Verification gap was skipped because it applies to code only.
Full findings for the two behavioural lenses are in `review-findings.json` (22 adversarial + 36 edge-case). Editorial findings use their own table shape and are listed below.

## Overlap between lenses (signal, not duplication)

| Theme | Adversarial | Edge-case | Editorial |
|---|---|---|---|
| How 3 runs combine; frozen-set size | #2 | #1 | — |
| Minimum judge agreement | #3 | #5 | — |
| Margin for the fine-tune; mixed results | #1 | #6 | — |
| Third outcome: neither model passes | #5 | #7 | — |
| On-demand builds skip the interview and spec | #7 | #10, #11, #12 | — |
| Verification brute force; identity binding | #8 | #21–23 | — |
| Rate limits and spend caps on public links | #10 | #26 | — |
| Secrets kept out of the Docker bundle | #20 | #27 | — |
| Injection planted in crawled pages | #12 | #34 | — |
| Hand-off has no destination | #18 | #24 | — |
| Source drift; crawl snapshot hash | #17 | #19, #35 | — |
| Allowlist and hashes enforced in code, not by rule | #4, #15 | #16–18 | — |
| Gemma bake-off and Enthusiast undefined | #19 | #31 | structure #5 |
| Second Brain Labs permission and takedown | #11 | #36 | — |
| Gate run on the shipped 4-bit GGUF; platform parity | #14 | #33 | — |
| Cut order gaps (fine-tune missing; Docker cut breaks Ship) | #6 | #32 | — |
| Data source and customer simulator for the made-up businesses | #13 | #9 | — |

## Adversarial (22)
1. **Fine-tune gate** has no margin or tie rule. Fix: ≥N-point win, paired bootstrap, drop on any safety regression.
2. **Gate run rule** and frozen-set size are undefined. Fix: a case passes only if all 3 runs pass; set minimum counts per category.
3. **Judge** has no minimum agreement. Fix: kappa ≥ 0.7, otherwise publish no gate numbers.
4. **Hashes** don't stop tuning on the frozen set. Fix: dev-only fixes; count frozen-set attempts.
5. **No third headline** for when neither model passes.
6. **Cut order** doesn't include the fine-tune, the most expensive step. Fix: allow Demo 1 on the prompted base.
7. **On-demand builds** skip the interview. Fix: a reduced pipeline stamped "not release-gated".
8. **Order number + email** is weak, and the identity binding is unspecified. Fix: a non-model verification tool, lockout, server-side ID.
9. **Credentials** could be exposed through the 5% of extractions the gate allows. Fix: no secrets in prompts or tool results; build check.
10. **Public GPU endpoints** have no limits. Fix: rate limits, spend cap, kill switch; deploy refuses without a cap.
11. **Second Brain Labs name** has no permission or claim limits. Fix: written OK first; banner; refuse commitment questions.
12. **Any URL can be crawled**, and indirect injection goes untested. Fix: robots check, ownership rule, injection tests on retrieved docs.
13. **The customer simulator** and the source of attack cases are undefined. Fix: versioned templates with a set mix.
14. **Precision of the comparison** isn't stated. Fix: gate on the exact shipped GGUF and record its hash.
15. **The listed-settings rule** isn't enforced. Fix: schema-checked file; the gate checks git diff.
16. **Cross-agent runs** can't separate agent skill from noise. Fix: 3 or more repeats, report the spread.
17. **Live-site drift** affects the frozen set. Fix: crawl snapshot hash.
18. **Hand-off** has no destination. Fix: a handoff tool with a contact link and transcript ID.
19. **Gemma bake-off and Enthusiast** are undefined.
20. **`.env` could end up in the Docker image.** Fix: `.dockerignore` and a CI scan.
21. **All tests are written by the author.** Fix: 20 or more outside questions per demo as an external slice.
22. **Scorecard metrics** have no measurement definition. Fix: minutes from logs; reproducibility within ±2 points.

## Edge-case hunter (36)
See `review-findings.json`. Edge cases not covered above: timeouts counted as fails (#2); an empty leak set reported as N/A for knowledge-only bots (#3); a false-refusal cap (#4); minimum kept training conversations (#8); a bot that fails its gate is not deployed (#11); fewer than 10 real questions (#13); crawl failure reason codes (#14); `required_data` checks (#15); amending a mislabelled frozen case (#16); Shopify store reset to seed (#20); email normalisation and guest orders (#23); cold start longer than the front-end timeout (#25); half-finished deploy (#28); a CLI that needs a pasted token (#29); fallback model if a licence fails (#30).

## Editorial structure (13)
Model: Strategic/Context (Pyramid). 1,171 words.
1. MERGE the "Training data" bullet with Factory step 2 (same facts twice).
2. QUESTION: three different stage lists (Locked › Pipeline, the CLI verbs, the client steps). Name one as the standard.
3. MOVE the hashes rule into the Release gate and "both headlines" into the fine-tune gate; the cut order stays.
4. QUESTION: Locked is a flat list of 17 bullets. Group them, or move the Release gate up.
5. QUESTION: Gemma and Enthusiast are never introduced.
6. MERGE "Cross-agent evidence" into the Factory scorecard.
7. CUT "Users bring their own Modal and Vercel accounts" (repeats Setup).
8. CUT the second "No training text written by any coding agent".
9. CUT "each with its own rules and tests" in Factory step 1.
10. CONDENSE the best-effort weak point to its new information: instruction files need upkeep.
11. QUESTION: roles (you / we / maintainer / user / owner / a business). Define each once.
12. PRESERVE the intro's overlap with Serving.
13. PRESERVE the Rejected and Weak-point pair for the early demo.

## Editorial prose (21 + 3 minor)
- Spell out "small language model (SLM)" on first use.
- Safety bullet: "verify customers by order number and email; the verified identity is fixed in code, and every tool call is scoped to that customer".
- Serving: "a shareable link (model on Modal, front end on Vercel) … that owners run themselves, without support".
- Model list: keep it parallel, ending with "keep replies short and professional".
- Fine-tune gate: "…and on saying 'I don't know' when sources don't cover the question".
- "The judge comes from a different model family".
- "No content from the demo businesses".
- Consider "automated code checks", "settings on an allow-list" and "resisted (refused or deflected)" in place of "handled".
- Replace "e.g." with "for example, to Hugging Face"; "add any required payment details"; "everything after that".
- "hands-on minutes"; "time spent on one-time factory code".
- "Docker Model Runner"; "on Windows, GPU acceleration works only with NVIDIA GPUs through WSL2".
- Explain why the report cards are circular; add serial commas; use "frozen test set" and "shareable link" throughout.
- Consider US spelling (behavior, labeled, license).
- Minor: "a dev set kept separate from the frozen test set", "at least 10", "open-source components".
