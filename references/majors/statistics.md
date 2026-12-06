# Statistics (统计学)

## 1. Core positioning and chapter blueprint
- **Positioning**: **an answerable statistical question + lawful real/public data (or an explicitly declared Monte Carlo simulation study) + exploratory analysis + a reasonable model and baseline + assumption diagnostics and uncertainty quantification**.
- **Triage first: parameter inference or predictive evaluation.** If the concluding sentence is "for each one-unit increase in X, Y changes on average by how much", it is parameter inference, and the focus is standard errors, intervals and heteroskedasticity; if the concluding sentence is "how accurately does the model predict new samples", it is predictive evaluation, and the focus is splitting, preprocessing leakage and calibration. The two workflows must not be mixed: using $R^2$ to talk about effects in a prediction task, or AUC to talk about accuracy in an inference task, both answer the wrong question.
- **Directly adaptable skeletons**: for parameter inference, `assets/templates/heteroskedastic_regression.py` (OLS / conventional SE / HC3, BP and Cook, automatic three-line table, coverage simulation); for predictive evaluation, `assets/templates/leakage_safe_classification.py` (stratified/grouped/time-ordered splits, in-fold Pipeline, threshold selection on a validation set and a calibration table); for simulation studies, `assets/templates/mc_simulation.py`.
- **Core chapter structure**: research question and data dictionary → data source / license / sampling method / missingness and cleaning log → exploratory analysis (Table 1 and distribution plots) → model choice, assumptions and strict splitting → estimation/prediction results (effect size + SE + confidence interval) → model-specific diagnostics, robustness checks and limits of inference.
- **Sampling determines the strength of conclusions**: only probability sampling supports inference about a population; a convenience sample supports only within-sample description and exploratory associations. See §6 for how to handle it.

## 2. Quick reference: required diagnostics by model
| Model type | Required assumptions and diagnostics | Common errors / red lines |
|---|---|---|
| **Multiple linear regression** | Linearity, normality of residuals (Q–Q plot), homoskedasticity (residuals vs. fitted values / Breusch–Pagan), multicollinearity (VIF), influential points (Cook's distance) | Ignoring heteroskedasticity and using ordinary OLS standard errors; looking only at $R^2$ and not at residual plots; detecting heteroskedasticity but not reporting HC3 |
| **Logistic / classification models** | Class proportions, confusion matrix, ROC-AUC and **PR-AUC / F1 / recall**, probability calibration (Brier score / calibration curve), check for complete separation | Reporting only accuracy under class imbalance; letting the test set take part in SMOTE or standardization |
| **Time series models** | Stationarity tests (ADF/KPSS), autocorrelation/partial autocorrelation (ACF/PACF), residual white-noise test (Ljung–Box), **rolling splits in time order** | Randomly shuffling the train/test split, leaking future information |
| **Monte Carlo simulation** | Explicit data-generating process (DGP), fixed random seed, number of replications $B$ (usually $\ge 1000$), bias, mean squared error (MSE), coverage and **Monte Carlo standard error (MCSE)** | Using simulated significance to claim "a real-world law holds"; not reporting $B$ and the seed |

## 3. Converting raw SPSS / R / Python output into academic three-line tables (三线表)
- **Never paste screenshots of raw software output into the main text** (e.g. SPSS gray-background multi-column boxes, monospaced console screenshots of R's `summary()`).
- When reorganizing into an academic three-line table, keep: **variable names (including the reference group of categorical variables), estimated coefficients / odds ratios (OR), standard errors (SE), 95% confidence intervals, $p$ values (with a uniform precision, e.g. $<0.001$), sample size $n$ and goodness-of-fit indicators**.
- Common software pitfalls: check the **reference level** of categorical variables; confirm whether the test defaults to two-sided or one-sided; when preprocessing in a pipeline in R/Python, make sure scaling/imputation happens inside the cross-validation folds (e.g. `Pipeline` / `recipes`).

## 4. Minimum deliverables, common pitfalls and defense points
- **Minimum deliverables**: a complete data dictionary, reproducible cleaning and modeling code (labeled **not run** if there is no environment), a reasonable baseline model, tests of key assumptions with diagnostic plots/tables, effect sizes or confidence intervals, and an honest statement of the limits of inference.
- **Common failure points**: ① **data leakage** (standardizing / imputing / selecting features before the split); ② writing regression significance on observational data directly as "a causal relationship"; ③ misreading the $p$ value (as "the probability the null hypothesis is true" or "the effect is large"); ④ reporting only accuracy under class imbalance; ⑤ passing simulated data off as a real social survey.
- **Defense points**: explain sample representativeness and extrapolation risk, what happens if each model assumption is violated, whether the conclusion is robust to an alternative model, and how to interpret a confidence interval.

## 5. Balanced-difficulty topic bank (L2 default) and lawful data sources

### I. Regression analysis and diagnostics (public data)
1. Multiple linear regression modeling on public data, multicollinearity diagnostics, and comparison of Ridge/Lasso regularization
2. Comparison of OLS, weighted least squares (WLS) and robust regression (Huber) estimates in the presence of heteroskedasticity and outliers
3. Parameter interpretation, ROC/PR evaluation and calibration testing of logistic regression for binary classification

### II. Class imbalance, classification and predictive evaluation
4. Comparison of the effects of resampling (SMOTE/undersampling) and cost-sensitive learning on classifier performance under class imbalance
5. Tree-model baselines (decision tree, random forest) vs. linear models on public tabular data: prediction error and interpretability (with strict cross-validation)

### III. Monte Carlo simulation studies (no external data dependence; feasibility is very easy to control)
6. Simulation comparison of coverage and width of confidence intervals for a population mean ($t$ interval, bootstrap percentile/BCa) under small samples and skewed distributions
7. Simulation study of the bias in parameter estimates from mean imputation, regression imputation and multiple imputation under different missingness mechanisms (MCAR / MAR)
8. Simulation comparison of Type I error and power of the Bonferroni, Holm and Benjamini–Hochberg (FDR) methods in multiple hypothesis testing
9. Monte Carlo comparison of the power of one-way ANOVA and the Kruskal–Wallis test under non-normality and unequal variances

### IV. Time series and nonparametric methods
10. Seasonal decomposition, and rolling-forecast baseline comparison of ARIMA and exponential smoothing (ETS), on public economic/meteorological time series
11. Effect of bandwidth selection methods (Silverman's rule of thumb vs. cross-validation) on distribution-fitting error in kernel density estimation
12. Kaplan–Meier estimation and assumption tests and application of the Cox proportional hazards model on public survival data

### V. Weak data / convenience samples (must be handled per §6)

13. Reliability and validity testing of a scale and exploration of associations from a convenience-sample questionnaire (explicitly no extrapolation, with a sensitivity analysis that removes suspicious subsamples)
14. Comparing the consistency of conclusions from a convenience sample and public data on the same research question (a methodological discussion focused on analyzing sources of bias)

### VI. Bayesian and hierarchical models (mainly simulation studies; best feasibility)

15. Bayesian estimation of a binomial proportion: prior sensitivity, and simulation comparison of credible intervals vs. frequentist interval coverage (report $B$ and MCSE)
16. Shrinkage in hierarchical linear models (random intercept) compared with complete pooling and no pooling (using a simulated DGP or public grouped data)
17. Demonstration of MCMC convergence diagnostics: behavior and misuse of trace plots, $\hat R$ and effective sample size on simple conjugate/non-conjugate models

### VII. Causal inference (observational data; identification assumptions must be passed first)

18. Propensity score matching and inverse probability weighting: simulation study of covariate balance diagnostics (standardized mean differences) and estimation bias
19. The parallel-trends test for difference-in-differences (DID), and bias simulation when the assumption is violated (constructing a DGP with pre-trends)
20. The weak-instrument problem in instrumental variables: simulation of the first-stage $F$ statistic against estimation bias and confidence-interval coverage

> All seven categories require the **identification assumptions** to be stated up front: observational data can only give causal estimates "under a given set of assumptions", and causality must never be claimed on a significant $p$ value alone. Without real data, use a simulated DGP and explicitly declare the work a simulation study.

### Common lawful public data sources (record download date and license)
- **Chinese official sources**: National Bureau of Statistics of China (国家统计局; annual/quarterly macro data), public datasets from the China Meteorological Data Service (中国气象数据网), and local government open-data platforms (政府数据开放平台).
- **International standard public repositories**: UCI Machine Learning Repository, Kaggle (check for CC0/MIT/open licenses), World Bank Open Data, classic teaching datasets built into R/Python (e.g. data shipped with `statsmodels`, `scikit-learn`, `ISLR`; suitable for method comparison and diagnostic demonstrations).

## 6. Real but weak convenience-sample data: what can and cannot be done

The third most common situation in undergraduate statistics theses is neither "no data" nor "well-documented public data", but **a convenience-sample questionnaire the student distributed themselves** (classmates, friends and family, online snowballing). It is not fabrication, but it cannot be written up as probability sampling either.

### 6.1 Criteria

The data are weak if any one of these holds: non-probability sampling; the response rate cannot be computed or is extremely low; the sample composition differs markedly from the target population on key variables (e.g. distribution of year, gender, major); repeated responses by the same person cannot be ruled out.

### 6.2 Allowed and forbidden

| Allowed | Forbidden |
|---|---|
| Descriptive statistics and distributions (explicitly limited to this sample) | Inferring population proportions ("68% of students at our university …") |
| Scale reliability and validity analysis (Cronbach's $\alpha$, exploratory factor analysis) | Causal conclusions |
| Exploratory analysis of associations between variables (with effect sizes and confidence intervals, labeled exploratory) | Writing $p<0.05$ as "proved" |
| Applying a statistical method to these data (method demonstration) | Claiming the sample is representative |
| Discussion against public data or existing literature | Back-inferring population characteristics from the sample size |

### 6.3 Must report

Sampling method (how respondents were reached), numbers distributed / returned / valid, response rate (or why it cannot be computed), the deviation of the sample composition from the target population, rules for handling missing and invalid questionnaires, and informed consent and ethics.

### 6.4 Three remedies

**Post-stratification weighting**: only when the population distribution is known (e.g. headcount per year); state that weighting lowers the effective sample size and increases variance. **Sensitivity analysis**: rerun the main analysis after removing suspicious subsamples (e.g. all from one department) and see whether the conclusion flips. **Repositioning**: reframe the thesis from "survey research" to "application and limitations of a method on a convenience sample", with conclusions written as exploratory findings.

### 6.5 Wording contrast

Bad: "The survey shows that 68% of students at our university have mild anxiety." (调查显示，我校 68% 的大学生存在轻度焦虑。) Good: "In this convenience sample ($n=132$; response rate cannot be computed; 71% female), the mean scale score is …; because sampling was non-probabilistic, the result cannot be extrapolated to all students at the university and serves only as an example of applying the method." (在本便利样本（$n=132$，回收率无法计算，女生占 71%）中，量表得分均值为……；由于抽样为非概率抽样，该结果不能外推到全校学生，仅作为方法应用的示例。)

### 6.6 The line between weak data and fabrication

Real but low-quality data **are not fabrication**; reporting them truthfully is enough. Writing a convenience sample up as "300 students were randomly selected" is academic misconduct. If the student has already invented a sample, handle it as `fabricated` per `references/core/quality-and-methods.md`, and never help cover it up.
