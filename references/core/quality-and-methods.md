# Core Quality Protocol and Mathematical Research Method

This file combines three core standards: **mathematical and computational verification**, **evidence and academic integrity**, and **from examples to research content**. Use the sections that match the current task; do not apply long checklists to simple steps.

---

## Part I. Mathematical and computational verification protocol

### 1. Conclusion status labels (multiple labels allowed; a tool check never automatically upgrades to `proved`)
- `proved`: a complete mathematical proof without logical gaps has been given.
- `conditional`: the conclusion depends on hypotheses that are not yet verified or were added (the specific conditions must be listed).
- `counterexample`: an explicit counterexample refuting the original proposition has been given.
- `symbolically-checked`: checked by symbolic computation (e.g. SymPy) under the stated hypotheses.
- `numerically-checked`: passed numerical tests over a finite range of samples/parameters (**not a general proof**).
- `unverified`: not yet checked.

### 2. Required checks by object
| Object | Required checks |
|---|---|
| Definitions and propositions | Domain, order of quantifiers ($\forall/\exists$), implicit hypotheses, variable types and units, scope of the conclusion |
| Proofs | The hypotheses of every theorem each step relies on, whether equivalence ($\iff$) and implication ($\Rightarrow$) are confused, division by zero / sign / boundary cases, misuse of the converse |
| Identities and inequalities | Domain, singularities/branches, case analysis on the sign of parameters, conditions for equality, whether an extremum exists (e.g. continuity on a closed interval) |
| Algorithms | Input/output specification, termination, convergence/correctness conditions, rounding error and boundary failure cases, complexity assumptions |
| Statistics | Data source and missingness mechanism, sample representativeness, model assumptions, train/test data leakage, residual diagnostics and uncertainty |
| Teaching exercises | Independent solution check, conditions under which each alternative solution method applies, the root cause of constructed error examples and their correct remediation |

### 3. Computational tools and error-correction protocol
- Prefer direct, verifiable mathematical derivation; when numerical/symbolic checks are needed, use the available Python/SymPy/SageMath/R.
- When something is actually run, record the tool version (when available), input parameters, random seed, output and limitations; when only code is provided, label it prominently as **not run** (`[未运行]` in Chinese output, `[not run]` in English output), and never invent logs or present a random experiment as a measurement.
- When an error is found: **keep the original proposition / original location → give a counterexample or pinpoint the faulty step → give a minimal fix → state the conditions for re-verification**.

---

## Part II. Evidence, data and academic integrity protocol

### 1. Evidence record table format
| Claim | Source / location | Status | Scope of support | Still needed |
|---|---|---|---|---|
| (the specific claim) | (author-year / section / data table) | `verified`/`pending`/`unsupported`/`fabricated` | (which conditions only it supports) | (full text missing / test missing, etc.) |

- **Distinguish two things**: whether the source's metadata really exists vs. whether the source's body text supports the current claim. Having found only the title/abstract, never claim to have read the full text.
- `verified`: author, title, year, venue/DOI (if any) and the quoted body content have all been checked.
- `pending`: body text not obtained or metadata not verified; use it only as a search lead, with the placeholder `[待核验]` (English output: `[pending verification]`); **this is not the same as fabrication**.
- `unsupported`: the available material does not support the conclusion; delete it, weaken the wording, or add evidence; do not automatically treat it as fabrication.
- `fabricated`: there is clear evidence it was invented; it must not appear in the text, and in review it is listed as a P0 serious issue.
- Without a search tool, provide only search queries and verification steps; never guess a DOI, author, title or page number.

### 2. Classification of data and teaching materials
- **Four kinds of data must be distinguished explicitly**: real collected data, real public data, simulated data, and hand-constructed examples. Record source / access date, license, sample size, fields, cleaning and handling of missing values.
- **Simulated data**: state the generating mechanism, distribution parameters, random seed and limitations; never present it as a real survey, and never use simulated significance to prove a real-world effect.
- **Teaching research**: without a practicum or authorized classroom data, use mathematical analysis + textbook comparison + constructed error examples + lesson design and expected evaluation; strictly never invent student interviews, questionnaires, classroom observations, or experimental-class pre/post tests. Real data on minors must be de-identified and comply with the school's approval and informed-consent requirements.

---

## Part III. From examples to undergraduate mathematical research content

Research path: **Example → Pattern → Question → Analysis → Validation → Application**. An undergraduate thesis does not require a major original theorem, but examples by themselves are not the final result. Distilling a **clear question, conditions of applicability, a comparison of methods, or counterexample boundaries** already constitutes acceptable undergraduate analysis.

1. **Choose examples**: cover typical cases, boundary cases and failure cases; state where each comes from or how it was constructed.
2. **Distill**: extract comparable variables, structures or properties; distinguish "a pattern observed in the examples" from "a general proposition".
3. **Formalize**: state the domain, parameters, quantifiers and hypotheses; choose a route (proof / classification / equivalent reformulation / counterexample / numerical error / experimental comparison / lesson design).
4. **Minimal provable core**: first conquer the smallest provable proposition; if the original proposition is false, give a counterexample and a corrected proposition under narrowed hypotheses.
5. **Cross-validate**: combine derivation, boundary checks and symbolic/numerical tool checks; bind each conclusion to its scope of validity.
6. **Return to application and limitations**: bring the result back to teaching strategy, algorithm choice, statistical interpretation or theoretical structure, and state limitations honestly.

> **Typical demonstration (a parametric inequality that must hold for all $x$, 含参恒成立)**: for all $x \in I$, $f(x,a) \ge 0$. If $f(x,a)=g(x)-a$ and $I$ is nonempty, the condition is equivalent to $a \le \inf_{x\in I} g(x)$, but the infimum need not be attained (conditions such as continuity on a closed interval are needed to guarantee a minimum); if $f(x,a)=h(x)a+g(x)$, one must split into the cases $h(x)>0$, $h(x)<0$, $h(x)=0$, and cannot simply separate the parameter and divide (参变分离).

### Standard structure for proof outputs
1. **Precise statement with all hypotheses** (including domain, quantifiers, cited theorems and their hypotheses)
2. **Proof roadmap** (1–3 sentences on the core idea)
3. **Step-by-step proof, or an explicitly marked logical gap**
4. **Counterexample / boundary check / tool-check record**
5. **Conclusion status label** (e.g. `proved` / `conditional` / `counterexample`)
