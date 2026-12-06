# Pure Mathematics: Proof Construction and Content Generation

Applies in every major, not only math teacher education, whenever the task is to prove a statement, complete a proof, or generate mathematical content for a thesis: undergraduate pure-mathematics content in mathematical analysis, advanced/abstract algebra, geometry and topology, number theory, combinatorics and graph theory, ordinary/partial differential equations, probability, and real/complex/functional analysis is all handled by this file. Labels and required checks follow `references/core/quality-and-methods.md`.

---

## Part I. Proof construction workflow (`proof`)

### 1. First get the statement right
- Write the **precise statement**: the space the objects live in, all hypotheses, the order of quantifiers, and the exact meaning of the conclusion (existence / uniqueness / equivalence / which quantities the constants in an estimate depend on).
- **Small examples first**: work out 2–3 of the simplest instances by hand (low dimension, small $n$, special functions, cyclic/abelian groups, etc.) and confirm the statement holds in them; if it fails, go straight to step 4 and look for a counterexample.
- **Identify the type**: existence, uniqueness, equivalent characterization, inequality/estimate, classification, construction, limit/convergence, counting. The type determines the available strategies.

### 2. Choose proof routes (list at least 2, carry out the best)
| Statement type | Common routes |
|---|---|
| Existence | Construction; fixed points (Banach/Brouwer); compactness + extremum; intermediate value theorem; Zorn's lemma (use with care at undergraduate level); pigeonhole principle |
| Uniqueness | Take two solutions and subtract; energy estimates; maximum principle; Gronwall's inequality; orbit arguments for group actions |
| Equivalent characterization | Prove both directions; cyclic implication (a)⇒(b)⇒(c)⇒(a); construct the inverse map |
| Inequality/estimate | Convexity (Jensen); Cauchy–Schwarz, Hölder, AM–GM; monotonicity + differentiation; induction; integral comparison; prove a special case first, then homogenize |
| Algebraic structure | Fundamental homomorphism theorem; counting via actions on sets (class equation, Burnside); Sylow theorems; dimension/rank arguments; characteristic and minimal polynomials |
| Convergence in analysis | $\varepsilon$–$\delta$ / $\varepsilon$–$N$; tests for uniform convergence; dominated/monotone convergence; Cauchy criterion; subsequences via compactness |
| Topology | Preservation of connectedness/compactness; open covers; path lifting; computing fundamental groups; homotopy invariants |
| Counting/combinatorics | Bijections; double counting; generating functions; inclusion–exclusion; recurrences + characteristic roots; probabilistic method |
| Number theory | Congruences and the Chinese remainder theorem; order and primitive roots; quadratic reciprocity; infinite descent; factorization and unique factorization (check whether the ring is a UFD) |

### 3. Break into lemmas and settle each one
- Main theorem → 2–5 lemmas; for each lemma state the input (hypotheses) and output (conclusion), and draw the dependencies (A ⇒ B ⇒ main theorem).
- For each step, note the theorem used and **why its hypotheses are satisfied here** (closed interval, continuity, invertibility, finite dimension, commutativity, characteristic of the field, etc.).
- After writing the proof, **check backwards**: is every hypothesis used? An unused hypothesis can either be deleted (a stronger conclusion, which must be re-verified) or indicates a gap in the proof.

### 4. Counterexample search (in parallel with the proof)
- Drop hypotheses one at a time and construct examples where the conclusion fails: drop continuity, compactness, commutativity, finite dimension; take characteristic 2; take a non-UFD, etc.
- Standard counterexample library: $\sin(1/x)$-type oscillation; the Dirichlet function; the Cantor set/function; $x^2\sin(1/x)$ (discontinuous derivative); $\sum x^n(1-x)$ (pointwise but not uniform convergence); the quaternion group $Q_8$ and the dihedral group $D_4$ (same order, not isomorphic); $\mathbb{Z}[\sqrt{-5}]$ (non-unique factorization); the topologist's sine curve (connected but not path-connected).
- Computational tools may be used for exhaustive or random search over small parameter ranges; results can only be labeled `numerically-checked` or yield a concrete counterexample; **finite checking is not a proof**.

### 5. Proof output format
Follow the "standard structure for proof outputs" in `references/core/quality-and-methods.md`: precise statement → roadmap → step-by-step proof (or an explicit gap) → counterexample/boundary check → status label. When the proof cannot be completed: give the completed part, the step where it is stuck, and a feasible version with narrowed hypotheses, labeled `conditional` or `unverified`; **never skip a gap with vague wording**.

### 6. Optional formalization and computational checks
- When the environment supports it, SymPy / SageMath / PARI can be used for symbolic and numerical checks; Lean 4 + Mathlib can formalize key lemmas (not required for an undergraduate thesis, but can be a highlight).
- Any computation or formalization not actually run is labeled `[未运行]` (Chinese output) / `[not run]` (English output).

---

## Part II. Mathematical content generation (`generation`)

Use this when generating **examples, counterexamples, variants of a proposition, generalizations, special cases, exercises and proofs** for a thesis. Generated content is material for the student to check and rewrite, not a finished product to submit directly.

### 1. Generation types
| Type | Approach | Must include |
|---|---|---|
| Examples | Cover typical, boundary and degenerate cases | For each example, the verification that the hypotheses hold |
| Counterexamples | Target the necessity of a particular hypothesis | Which hypothesis is violated, and where the conclusion fails |
| Special cases | Take low dimension, small $n$, special parameters, and compute explicit results | How it corresponds to the general theorem |
| Generalizations | Relax hypotheses, raise the dimension, change the algebraic structure (field → ring, abelian → general group) | A status label for the generalized statement; if it cannot be proved, label it `conditional` or present it as an open question |
| Equivalent characterizations | Find conditions equivalent to the original definition | Proofs of both directions |
| Comparison of proofs | 2–3 proofs of the same theorem | Comparison of hypotheses, length and generalizability of each proof |
| Exercises/examples | Design exercises around the core theorem | Complete solutions and notes on the difficulties; avoid shallow variants that only change numbers |

### 2. Quality gate after generation (go through each item)
1. **Truth of statements**: every generated statement either has a complete proof, or a counterexample, or is explicitly labeled `conditional` / `unverified`.
2. **Nontrivial**: not a known theorem in new notation; a generalization must genuinely relax a hypothesis or strengthen the conclusion.
3. **No loss of generality**: cutting "for all $n$" down to "$n=3$" counts as a downgrade; say so explicitly and use it only as an example.
4. **Honest sourcing**: classical results are attributed (textbook or paper), never passed off as original; before generated content is written into the thesis as the student's own analysis, the student must be able to reproduce the derivation independently.
5. **Defensible**: the student can answer "what happens if condition X is dropped?" and "why does this step hold?".

### 3. From generation to thesis chapters
Examples → observed pattern → formalized statement → proof or counterexample → generalization and boundaries → written up as three sections, "core propositions and proofs + analysis of the necessity of hypotheses + typical examples", matching the core chapter structure in `references/majors/pure-mathematics.md`.

---

## Part III. Integrity boundaries
- Allowed: giving proof ideas, key lemmas, model proofs, counterexamples and checklists, to help the student understand and write it themselves.
- Not allowed: writing an unverified statement as proved; fabricating conclusions "verified by computation"; ghostwriting whole chapters for the student (handle per the anti-ghostwriting scaffold in `SKILL.md`).
