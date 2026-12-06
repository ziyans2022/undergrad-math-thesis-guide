# Review Rubric, Major-Specific Mapping and Hard Quality Gates

## 1. Scope first, then the eight-dimension rubric
Only a draft that is **complete and whose key materials are verifiable** gets a full 100-point grade; for partial chapters, an abstract only, or drafts missing core materials, give only the scores of the dimensions assessed and the denominator, and **never infer a full-thesis total from missing content**. The school's grading form takes precedence; this rubric is a diagnostic reference.

| key | Dimension | Max | General basis |
|---|---|---:|---|
| `topic` | Topic value and feasibility | 10 | Clear question, controllable scope, matched resources |
| `literature` | Literature review and background | 10 | Verifiable sources, thematic synthesis, leads to the question |
| `math` | Mathematical correctness and rigor | 20 | Domains, hypotheses, proofs, notation and boundary cases |
| `methods` | Soundness of methods | 15 | Matches the question, standard procedure, reproducible/implementable |
| `depth` | Core content and depth of analysis | 20 | Derivation / comparison / counterexamples / design rationale and independent analysis |
| `evidence` | Credibility of conclusions and evidence | 10 | Sources, scope of support and honest limitations |
| `structure` | Structure and logic | 5 | Chapter transitions; title–question–conclusion–abstract consistency |
| `format` | Academic conventions and format | 10 | Citation conventions, numbering of formulas/figures/tables, language and school template |

- **Per-dimension scoring anchors**: 90–100% complete and reliable; 80–<90% essentially complete, minor defects; 70–<80% main body holds, needs additions; 60–<70% important defects; <60% seriously inadequate. Always give integer scores with a located reason; unassessed dimensions are `null` (not `0`).
- **Default grades**: 90–100 excellent (优秀), 80–89 good (良好), 70–79 average (中等), 60–69 pass (及格), 0–59 fail (不及格). Recompute with `scripts/quality_gate.py review` (the `major` argument may be passed); its output uses the English labels `excellent` / `good` / `average` / `pass` / `fail`.

## 2. Core dimension mapping by branch and high-risk red lines (avoiding one-size-fits-all)
| Major branch | `math` (20) focus | `methods` (15) focus | `depth` (20) & `evidence` (10) focus | Branch-specific high-risk red lines (mark P0 / `blocked` on discovery) |
|---|---|---|---|---|
| **Math teacher education** | Analysis of the mathematics itself, boundaries of multiple solution methods, error remediation free of mathematical flaws | Alignment with curriculum standard/textbook, one-to-one match of strategies and pain points, implementable lesson plan | Specific "design rationale" (not empty phrases), variant gradient, honest distinction between expected and measured | Invented classroom measurements / interviews / questionnaires; invented curriculum-standard text; wrong solutions to mathematical examples |
| **Information and computing science** | Mathematical modeling, convergence/error/gradient derivations, numerical stability | Fair comparison protocol (same test problems / tolerance / budget / seed), standard pseudocode | Error-order / evaluation-cost analysis, analysis of boundary and failure cases, reproducible code | Hiding divergent/failed cases; reporting timings without running; pure library calls with no mathematical derivation; unfair comparison |
| **Statistics** | Mathematical assumptions of the model, properties of estimators, no misuse of interval and test principles | Data dictionary, reproducible cleaning, strict train/test or time-ordered split | Residual/VIF/calibration diagnostics, effect sizes and intervals, robustness and limitations | Train/test data leakage; random splits of time series; correlation written directly as causation; invented survey samples |

> For the mathematical theory branch, focus on the completeness of theorem hypotheses, step-by-step proofs without gaps, counterexamples showing necessity of hypotheses, and the line between known and original results.

## 3. Hard gates (take precedence over total score and grade)
1. **`blocked` (must be revised)**: any of `critical_math_error` (serious core mathematical error), `fabrication` (confirmed fabrication), `unsupported_central_claim` (central conclusion unsupported) holds → **a high total cannot offset it**; never grade it pass or excellent.
2. **`pending` (awaiting verification)**: key materials (original text of core citations, raw data, logs of unrun code) are unverified → cannot be called acceptable, but **unverified is not the same as fabricated**.
3. **`partial` (partial diagnosis)**: scope incomplete and none of the blocking issues above.
4. **`graded`**: a final grade is output only for a complete thesis with no blockers and no key pending items.

## 4. Standard output template for a review report
Write the report in the conversation's language (Chinese output: heading `## 审稿诊断报告`, priorities `P0 必须改` / `P1 建议改` / `P2 可选改`).
```markdown
## Review diagnostic report
- **Major branch and review scope**: (e.g. statistics / partial draft of Chapters 3–4; note on missing materials)
- **Gate status and score**: `blocked / pending / partial / graded`; score `xx / denominator` (with a grade if complete and unblocked)
- **Branch-specific check conclusions**: (item-by-item conclusions against the branch focus in §2 and cross-chapter consistency)

### Review issue list (by priority)
| ID | Priority | Location (only chapters/pages actually seen) | Problem | Impact | Minimal fix | Acceptance evidence |
|---|---|---|---|---|---|---|
| R1 | P0 must fix | e.g. Section 3.2, Table 3-1 | … | … | … | … |
| R2 | P1 should fix | … | … | … | … | … |
| R3 | P2 optional | … | … | … | … | … |
```
> You may point out citation conventions and similarity risks, but never claim to have run a plagiarism check (查重); after the review, continue into the revision loop with `references/workflows/revision-loop.md`.
