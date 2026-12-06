# Experiment, Algorithm and Data Analysis Workflow

## 1. First distinguish "design plan" from "actual execution"
- With a real data file: first check the file, fields, missing values, source and license.
- Without data: provide a complete experiment/collection plan or a **prominently labeled simulation design**, and never invent measured data or questionnaire samples.
- With a code execution environment: actually run it and record the environment/versions, input parameters, random seed, output, anomalies and limitations; without one, provide reproducible code prominently labeled **not run**, and never report invented timings, iteration counts or $p$ values.

## 2. Experimental minimums by major
- **Information and computing science**: unify the test problems, initial values/intervals, floating-point precision, stopping criterion and maximum iteration budget; besides iteration counts, also count function/derivative evaluations and the empirical order of convergence (EOC); include a mathematical explanation of at least 1 boundary or failure case.
- **Statistics**: state the estimation target, the sample and the missingness mechanism; for prediction tasks, **split train/test first (time series split by time), then fit standardization/imputation/feature selection on the training set only**, ruling out data leakage; report effect sizes, standard errors/confidence intervals and assumption diagnostics, and never write correlation directly as causation.
- **Math teacher education**: without authorized classroom data, do only the lesson design and an expected-evaluation plan; with real authorized implementation, report the sample, assessment instruments, reliability and validity, implementation procedure, approval and authorization, and confounding factors (linking `references/majors/statistics.md`).

## 3. Standard table templates for experiments and data analysis

Cells marked `[not run]` are to be filled only from actual script output; in Chinese output write them as `[未运行]`. Translate the column headers into Chinese for Chinese output.

### A. Statistics prerequisite: data dictionary and descriptive statistics table (Table 1) template
| Variable | Type | Unit / coding (incl. reference group) | Missing rate | Mean ± SD or median [IQR] / count (%) | Cleaning rule |
|---|---|---|---:|---|---|
| `y` (target variable) | Continuous / binary | e.g. `0=no (reference), 1=yes` | `[not run]` | `[not run]` | Keep raw value / drop missing |

### B. Information and computing science: fair algorithm comparison table template (three-line table)
| Algorithm | Initial value / parameters | Stopping criterion | True error / error bound | Target $10^{-10}$ reached? | Steps / evaluations to target | EOC | Median time | Status / stop reason |
|---|---|---|---|---:|---:|---:|---:|---|
| Bisection (baseline) | $[1,2]$ | Interval half-width $<10^{-10}$ | `[not run]` | `[not run]` | `[not run]` | ≈1 | `[not run]` | converged / bracket_tol |
| Newton's method | $x_0=1.0$ | $|f(x)|<10^{-10}$ | `[not run]` | `[not run]` | `[not run]` | ≈2 | `[not run]` | converged / residual_tol |
| Newton's method (failure case) | $x_0=0.0$ | Same as above | — | No | — | — | — | singular / singular derivative |

> A status column saying `converged` does not mean the target was reached; true error, error bound and "target reached?" must be separate columns, and accuracy across methods is compared only by the cost of reaching the same target.

### C. Statistics: regression / inference results reporting template (three-line table)
| Variable / model | Estimate (effect size / OR) | Conventional SE | HC3 robust SE | 95% confidence interval | $p$ value | Diagnostic notes (VIF / BP / Cook / calibration) |
|---|---:|---:|---:|---|---:|---|
| Intercept / feature X | `[not run]` | `[not run]` | `[not run]` | `[not run]` | `[not run]` | e.g. VIF < 5; rely on HC3 when BP $p<0.05$ |

### D. Standard six-step structure of an experiment report
1. **Experimental question and hypotheses** → 2. **Source and generating mechanism of data / test problems** (real / public / simulated; seed and license) → 3. **Methods compared and the fair-comparison protocol** → 4. **Actual results, or a `[未运行]` / `[not run]` expected table frame** → 5. **Error / diagnostics / failure-case analysis and limitations** → 6. **Reproduction steps** (dependency versions, commands, seeds).
