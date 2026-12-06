# Undergraduate Mathematics Thesis Guide · v2.8

An agent skill (`undergrad-math-thesis-guide`) that supervises undergraduate mathematics theses. **The skill content is written in English; replies and thesis text follow the user's input language** (Chinese in, Chinese out, using standard Chinese mathematical terminology and Chinese thesis conventions; English in, English out). Chinese trigger terms are kept in the skill description so Chinese requests still activate it. It covers **every area of undergraduate mathematics**: analysis, algebra, geometry and topology, number theory, combinatorics, differential equations, probability and statistics, numerical and scientific computing, optimization, mathematical modeling and mathematics education, with a dedicated proof-construction and content-generation workflow (examples, counterexamples, generalizations, multiple proofs) usable from every track. The entry point is `SKILL.md`, which loads files from `references/` on demand through a task-to-dependency matrix (only 2–3 files per turn).

## Repository layout
- `SKILL.md`: entry point, anti-ghostwriting scaffold, routing and cross-track linkage, on-demand loading matrix, and a standard project handoff card.
- `references/core/`: `quality-and-methods.md` (mathematical verification, evidence protocol, research methods), `difficulty-calibration.md` (five-dimensional difficulty and hard blockers) and `language-and-english-writing.md` (language protocol, Chinese and English thesis conventions).
- `references/majors/`: four track guides, **each with its own core templates, a difficulty-balanced topic bank and common pitfalls** (math education: curriculum-standard and textbook comparison, lesson-design tables; information and computing science: math-first rules for ML, pseudocode, EOC formulas and code appendices; statistics: per-model diagnostic cheat sheets and conventions for turning SPSS/R/Python output into three-line tables).
- `references/workflows/`: 10 end-to-end workflows, including `proof-and-generation.md` for pure-mathematics proofs and generated examples, counterexamples and generalizations (chapter skeletons for each track, track-specific review mappings and red-line lists, data dictionary / Table 1 / three-line table templates, code generation and reproducibility conventions).
- `assets/templates/`: five runnable skeletons you can adapt directly: `convergence_study.py` (stopping criterion vs. acceptance condition, true error vs. bound, EOC continuity), `mc_simulation.py` (coverage, effective sample size, paired differences, BCa status, separate random streams), `heat_equation_study.py` (spatial order, temporal order, CFL), `heteroskedastic_regression.py` (OLS, HC3, diagnostics, three-line table), `leakage_safe_classification.py` (stratified, grouped and time-based splits with in-fold pipelines).
- `scripts/quality_gate.py`: a deterministic tool using only the Python 3 standard library (`difficulty`, `review`, `lint`, `audit`).
- `examples/worked-cases.md`: small end-to-end examples for all four tracks (including typical corrections and level-4 defense questions).
- `tests/`: unit tests and 41 behavioral evaluation cases used during development. When deploying to a runtime-only skill platform, you can package just `SKILL.md`, `references/`, `examples/`, `scripts/` and `assets/`.

## Optional helper tools (Python 3)
`scripts/quality_gate.py` uses only the standard library. The five template scripts in `assets/templates/` need NumPy (`mc_simulation.py` optionally uses SciPy):

```sh
pip install -r requirements.txt
```

Without NumPy, the unit tests skip the template cases automatically and run the rest.

Run from the skill root:

```sh
# 1. Recompute the five-dimensional difficulty score
python scripts/quality_gate.py difficulty '{"scores":{"knowledge":2,"materials":2,"methods":2,"workload":3,"independence":2},"feasibility":"feasible"}'

# 2. Recompute review thresholds, warnings and optional track-specific emphasis
python scripts/quality_gate.py review '{"scores":{"math":16,"depth":14},"scope":"partial","major":"statistics"}'

# 3. Static check of a Markdown / LaTeX draft (placeholders, heading levels, label/ref, cite/bib,
#    Chinese 图/表 and English Figure/Table references, abstract length, track-specific heuristics in the draft's language)
python scripts/quality_gate.py lint path/to/draft.md --major math-education
python scripts/quality_gate.py lint path/to/draft.tex --bib path/to/refs.bib --major information-computing

# 4. Run the automated unit tests
python -m unittest discover -s tests -v

# 5. Reconcile numbers in the text with script output (decimals, percentages, scientific notation;
#    integers must be enabled explicitly)
python scripts/quality_gate.py audit path/to/draft.md --results results/
python scripts/quality_gate.py audit path/to/draft.tex --results results/exp1.csv results/model.json --include-integers

# 5b. Reconcile by file / row key / column name, to catch "copied method A's coverage as method B's"
python scripts/quality_gate.py audit path/to/draft.md --results results/coverage.csv --keyed --key-column method

# 6. Run the five template scripts directly (self-check with --quick first, then increase B)
python assets/templates/convergence_study.py --out results
python assets/templates/mc_simulation.py --quick --out results
python assets/templates/heat_equation_study.py --out results
python assets/templates/heteroskedastic_regression.py --quick --out results
python assets/templates/leakage_safe_classification.py --out results
```

On Windows, if quoting is awkward, save the JSON to a file and pass it as `@input.json` (for example `python scripts/quality_gate.py review @input.json`). The tool only does deterministic recomputation and static text checks; it does not replace judging a mathematical proof or verifying that evidence is genuine.
