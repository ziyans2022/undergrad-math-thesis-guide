# Code Generation, Reproduction and Code Review Workflow

## 1. Scope

**Triggers**: writing algorithm/statistics scripts, rewriting or debugging existing code, reproducing a table or figure from a paper, tidying a notebook into deliverable code, checking whether numbers in the thesis match code output.

**Allowed**: giving complete, runnable code. Code is a research tool and does not count as "ghostwriting the thesis text".

**Never lowered**: the student must be able to explain, block by block, why the core statements are written as they are; a third party must be able to reproduce the same tables from the commands in the appendix; **any code that was not run is labeled `[未运行]` (English output: `[not run]`), and no timing, iteration count, $p$ value or accuracy may be reported for it**.

**Never generated**: fake run logs, fake random results, rewriting scripts meant to evade plagiarism checks (查重), scrapers that collect unauthorized data.

## 2. Choice of language and dependencies

| Scenario | First choice | Notes |
|---|---|---|
| Numerical algorithms, convergence/error experiments | Python 3.10+ standard library | Small problems do not need numpy; the pure standard library is easiest to reproduce |
| Large-scale numerics, matrix computation | Python + NumPy | Never solve linear systems with `inv(A)`; see §5 |
| Statistical modeling and three-line tables | R (`modelsummary`/`broom`) or Python (`statsmodels`) | If the school or supervisor specifies software, use it |
| School requires MATLAB | MATLAB | State the version and toolboxes in the appendix; explain the behavioral difference between `\` and `pinv` |

Version constraints: pin `requirements.txt` or `environment.yml` to the minor version (e.g. `numpy==1.26.*`); the appendix gives the run commands and hardware.

## 3. Deliverable directory structure

```text
code/          01_clean.py  02_eda.py  03_model.py  04_diagnostics.py  05_tables.py
data/          raw/  (read-only, with download script and license note)  processed/
results/       *.csv  *.json   ← the single data source for the thesis tables
figures/       *.pdf (vector); do not commit png screenshots
README.md      run order, dependencies, expected runtime, inputs and outputs of each script
run_all.sh     reproduce all tables and figures in one step
```

Rules: **one script does one thing**; all intermediate products are written to disk as CSV/JSON, never "passed along in memory"; tables in the text take numbers only from `results/`, never retyped by hand.

## 4. The four reproducibility essentials

| Element | Minimum requirement |
|---|---|
| Seed | Record the base seed; for multiple scenarios / parallel runs, derive with `SeedSequence(base).spawn(k)`; never use the global `np.random.seed` |
| Environment | Python/R version, key package versions, operating system; when timing is involved, also record CPU model and thread count |
| Parameters | All hyperparameters are read from the command line or a config file, no hard-coded magic numbers; the values actually used are saved together with the results |
| Output | Each run produces timestamped JSON metadata (parameters, seed, versions) in the same directory as the CSV |

Run-record block (put it in the thesis appendix or at the end of the experiment chapter; in Chinese output the heading is `### 运行记录` and the field names are translated):

```markdown
### Run record
- Environment: Python 3.11.6 / NumPy 1.26.4 / Windows 11 / 8 cores
- Command: `python code/03_model.py --alpha 0.05 --seed 20260101 --out results`
- Seed: 20260101, 4 scenario sub-seeds derived with `SeedSequence`
- Output: `results/mc_coverage.csv` (12 rows), `results/model_fit.json`
- Anomalies and notes: the test problem $(x-1)^3$ degrades to linear convergence under Newton's method; see Section 4.2 of the text
```

## 5. Numerical implementation red lines (information and computing science)

1. **No `inv(A)`**. Solve $Ax=b$ with `np.linalg.solve`; for least squares use `lstsq` (QR/SVD); the normal equations square the condition number.
2. **Beware catastrophic cancellation**: subtracting large numbers, `exp` overflow, the one-pass variance formula. When needed, switch to `log-sum-exp`, `math.fsum`, or compute after centering.
3. **Declare the error measure explicitly**: bisection uses the interval half-width, iterative methods use $|x_k-x^*|$; without the true solution, the step $|x_{k+1}-x_k|$ is only a **proxy**, and this must be stated in the text.
4. **State which stopping criterion is used**: $|f(x)|<\varepsilon$ and $|x_{k+1}-x_k|<\varepsilon$ are not equivalent; at multiple roots or on flat regions the former declares convergence while the true error is still large.
5. **Never report EOC in the rounding-contaminated region**: when the error approaches $10^{-15}$, $\ln(e_{k+1}/e_k)$ is pure noise and the measured $p$ is inflated; when fewer than 3 usable error points remain, leave it blank rather than forcing a value.
6. **Divergence returns a status instead of crashing**: detect `inf`/`nan`, derivative underflow and exploding iterates, and return one of `converged / max_iter / singular / stagnated / diverged`.
7. **Timing is not the main metric**: wall-clock time is dominated by the machine and its load; report mainly the number of function/derivative evaluations; if time is reported, warm up, repeat $\ge 5$ times, report the median and interquartile range, and disable multithreading.
8. **List the stopping condition and the experiment's acceptance condition separately**: `status=converged` only says "the algorithm stopped by its own criterion", not "it reached the error the thesis claims". Cross-method comparisons must use **the same forward-error target** and report the iterations/evaluations needed to reach it. The CSV must have at least separate columns for: approximate solution, residual, true error, error bound, stop reason, whether the target was achieved.
9. **Do not use a product for the bracket test**: in bisection, testing same sign at the endpoints with `fa * fb > 0` underflows to 0 when $|f|\sim10^{-200}$, misjudging "no root" as "bisectable"; compare signs directly. In root-finding loops, place the convergence test after the update, otherwise a final step that lands exactly on the root is recorded as `max_iter`.

A directly adaptable skeleton is `assets/templates/convergence_study.py` (implements items 3–9 above and outputs a step-by-step trace). For the spatial order / temporal order / CFL of the 1D heat equation, see `assets/templates/heat_equation_study.py`.

## 6. Statistical implementation red lines (statistics)

**Triage first: parameter inference or predictive evaluation.** Parameter inference cares about coefficients, effect sizes and standard errors; its core risks are heteroskedasticity, omitted variables, and writing correlation as causation. Predictive evaluation cares about generalization error; its core risks are splitting and preprocessing leakage. The two workflows have different checklists; first ask whether the thesis's concluding sentence is "for each one-unit increase in X, Y changes on average by how much" or "how accurately the model predicts new samples".

- **Parameter inference**: report the point estimate, conventional SE and robust SE (HC3 under heteroskedasticity), 95% CI, $n$ and the handling of missing data; under heteroskedasticity never report only the OLS SE. Template: `assets/templates/heteroskedastic_regression.py` (with BP, Cook, automatic three-line table and coverage simulation).
- **Predictive evaluation**: first choose a stratified/grouped/time-ordered split according to the study design, then use a `Pipeline` to put imputation, standardization and feature selection inside the training folds; choose thresholds only on validation folds, and evaluate on the test set only once. Template: `assets/templates/leakage_safe_classification.py`.

| Check | Common practice / rule-of-thumb threshold | What must be written in the thesis |
|---|---|---|
| Splitting | Split train/test first, then fit standardization and imputation within the training set; time series use rolling splits in time order | Splitting method, sample size of each set, whether stratified |
| Multicollinearity | VIF $>5$ needs attention, $>10$ is severe | VIF table and treatment (drop / merge / regularize) |
| Influential points | Check each point with Cook's distance $>4/n$ | Number detected, whether a sensitivity analysis was done |
| Heteroskedasticity | Residuals vs. fitted plot + Breusch–Pagan | Test statistic, $p$ value, whether robust standard errors were used |
| Autocorrelation | Residual ACF/PACF + Ljung–Box (lag $\min(10, n/5)$) | Lag, statistic, $p$ value |
| Classification | Class proportions, PR-AUC, recall, Brier score and calibration curve | Whether imbalance handling was done only within the training set |
| Missing data | Report missingness rate; $>5\%$ requires explaining the mechanism, $>40\%$ consider dropping and justify | Mechanism assumption (MCAR/MAR/MNAR) and imputation model |
| Simulation studies | $B\ge 1000$, report MCSE $=\sqrt{\hat p(1-\hat p)/B}$; separate data stream from bootstrap stream | $B$, seed, DGP parameters, valid/failed counts, MCSE |
| Interval comparison | Compute paired differences on the same samples; report the difference and its MCSE | Paired coverage difference and paired MCSE, not the difference of two independent coverages |

**Reporting precision**: coefficients and ORs to 2–3 decimals, CIs at the same precision as point estimates, $p<0.001$ uniformly written as `<0.001`, **`p=0.000` must never appear**; table notes give $n$, the test, one- or two-sided, and the reference group.

A directly adaptable skeleton is `assets/templates/mc_simulation.py` (coverage, valid/failed counts, paired differences, BCa degeneracy status and data/resampling separation are all implemented).

**Random-stream discipline**: data generation and resampling must use two independent substreams (`SeedSequence(...).spawn(2)`). With one shared stream, changing the number of bootstrap replicates from 500 to 1000 also changes the subsequent samples, so "sample changed" gets mixed into "method difference". Acceptance criterion: changing only `--boot` must leave the data fingerprint bit-for-bit unchanged.

## 7. Figure conventions (a frequent failure point in Chinese theses)

```python
import matplotlib
matplotlib.use("Agg")                      # required in environments without a GUI
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["Noto Sans CJK SC", "SimHei", "Microsoft YaHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False  # otherwise minus signs render as boxes
plt.rcParams["figure.dpi"] = 120
plt.rcParams["savefig.dpi"] = 300
plt.rcParams["savefig.bbox"] = "tight"
plt.rcParams["axes.grid"] = True
plt.rcParams["grid.alpha"] = 0.3
```

Hard requirements: **save as PDF/EPS vector graphics**, never paste screenshots; one figure makes one point; log–log plots draw a reference line with the theoretical slope; error bars state whether they are standard deviation, standard error or 95% CI; use a colorblind-friendly palette (e.g. Okabe–Ito: `#0072B2 / #D55E00 / #009E73 / #CC79A7`); captions give $n$, the random seed (if randomness is involved) and axis units.

Self-check: after exporting, **actually open the figure and check whether Chinese characters have turned into boxes** (方块字); do not assume all is well just because the code raised no error.

## 8. Code review checklist (for existing code)

| # | Check | Failing sign |
|---|---|---|
| 1 | Can the thesis tables/figures be reproduced in one step | Only by manually editing parameters and rerunning |
| 2 | Are seeds fixed and recorded | Results differ every time with no explanation |
| 3 | Does preprocessing leak into the test set | Standardizing on the full data before splitting |
| 4 | Is the comparison fair | Inconsistent stopping criteria, budgets, initial values |
| 5 | Are there failure/boundary cases | Only well-converging test problems are shown |
| 6 | Is it numerically stable | Uses `inv`, normal equations, unhandled overflow |
| 7 | Are results written to disk | Only `print`; numbers copied by hand |
| 8 | Is debugging code left over | Commented-out old results, `TODO` |
| 9 | Are figures vector graphics with correct Chinese text | png screenshots, boxes instead of characters |
| 10 | Can the README be followed as written | Missing dependency versions or run order |

## 9. Reconciling with the numbers in the thesis

Every number in the text, tables and captions must be traceable to a row of some CSV under `results/`. Practice: the table note says "Data source: `results/xxx.csv`, generated by `code/0x_*.py`, parameters in Appendix A" (Chinese: 数据来源：`results/xxx.csv`，由 `code/0x_*.py` 生成，参数见附录 A). Never hand-edit a value in Word without writing it back into the script; this is the hard flaw most easily caught at the defense.

Use `python scripts/quality_gate.py audit draft.md --results results/` for a mechanical check: it compares decimals, percentages and scientific notation in the draft against the result files at their displayed precision (exact Decimal comparison) and lists the lines with values that do not match. Integers (section numbers, years, page numbers) are skipped by default; add `--include-integers` when needed.

When there are many table references, add `--keyed` to check by **file / row key / column name**: the results row key that appears on a line of the text (e.g. method name A/B) decides which results row that line's values must come from. When A's coverage is copied as B's number, the report says (in Chinese, since `audit` diagnostics are printed in Chinese) that the value appears in row 3 of coverage.csv, row key B, column coverage, while this line's key is A, pinpointing the wrong row or column directly. Passing the reconciliation does not mean the conclusion is correct, only that "no number was miscopied"; `1e-13` and `0` are no longer treated as equal because of a tolerance.

## 10. Quick list of common pitfalls

One, "it runs, so it is done", with no baseline and no failure case; two, treating a single wall-clock time as a speedup; three, notebook cells run out of order, so it cannot be reproduced after a restart; four, sample size, seed and parameters exist only in the chat history; five, all Chinese text in figures shows as boxes, discovered only after exporting to PDF; six, numbers in the text differ from code output in one decimal place, and nobody can say which is right; seven, treating `converged` as "reached the accuracy", and residual-target-met as error-target-met; eight, data generation and bootstrap share one random stream, so changing the number of resamples also changes the sample; nine, standardizing on the full data before splitting in a prediction task, or letting the same subject span folds.
