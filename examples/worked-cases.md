# End-to-End Mini Demonstrations for the Four Majors (all constructed; none is a finished thesis)

These cases are written in English for reference. When the user writes in Chinese, produce the equivalent content in Chinese (e.g. the title in case 1 would be 《高中导数应用中“恒成立问题”的解题策略与教学设计》).

## 1. Math teacher education: lesson design for "always-holds problems" (恒成立问题) with derivatives in high school (version without a practicum)
- **Title**: Problem-solving strategies and lesson design for "always-holds problems" in applications of derivatives in high school
- **Core question**: why do students so often lose marks on closed-interval always-holds problems by "checking only the endpoints" (只验端点) or "blindly separating the parameter" (盲目参变分离)? How can a lesson design overcome this?
- **Key mathematical analysis and constructed error example**: for $x\in[0,2]$, $x^2-2x+a\ge 0$ if and only if $a\ge 1$ (completing the square gives $(x-1)^2+a-1\ge 0$, with the minimum attained at the interior point $x=1$). Constructed error example: substituting only the endpoints $x=0,2$ wrongly gives $a\ge 0$.
- **Teaching excerpt and a high-quality design rationale**: show the wrong "check only the endpoints" solution → guide students to sketch the parabola and discover that it dips below the $x$-axis at $x=1$ (**design rationale**: create cognitive conflict and turn "holds on the interval" precisely into the equivalent "the minimum on the closed interval is nonnegative", rather than vaguely writing "stimulate interest").
- **Correcting common mistakes**: do not write the constructed error example up as "a survey found that 60% of students at some school make this error"; the end of the thesis contains only the evaluation rubric and expected performance, with no invented measured improvement.
- **Defense L4 question**: "If the closed interval $[0,2]$ is changed to the open interval $(0,2)$, does your equivalence with 'the minimum is nonnegative' still hold?"

## 2. Information and computing science: fair comparison and failure analysis of root-finding algorithms
- **Title**: Verification of the order of convergence of bisection, secant and Newton's method for root-finding, and comparison of sensitivity to the initial value
- **Core question**: under the same residual threshold and evaluation budget, how do the three trade off order of convergence and total evaluation cost at simple roots, multiple roots and points where the derivative is singular?
- **Fair-comparison excerpt**: with $f(x)=x^2-2$ as the simple-root test problem (bisection initial interval $[1,2]$, Newton initial value $x_0=1$, tolerance $|f(x)|<10^{-10}$), count the total evaluations of $f$ and $f'$ in addition to steps, and compute the empirical order of convergence $p\approx \ln(e_{k+1}/e_k)/\ln(e_k/e_{k-1})$; **failure cases must be included**: $x_0=0$ (triggers the singular stop $f'(0)=0$) and the multiple root $(x-1)^3$ (Newton degrades to linear convergence).
- **Correcting common mistakes**: when the code has not actually been run, give only the table frame with `[未运行]` (English output: `[not run]`), and never invent timings or iteration counts; never use a single run time to claim a universal speedup.
- **Defense L4 question**: "Why can the secant method, which computes $f$ only once per step, use less total computation than the quadratically convergent Newton method when $f'$ is expensive to compute?"

## 3. Statistics: regression diagnostics on public data and a leakage-prevention demonstration
- **Title**: Multiple linear regression modeling, heteroskedasticity diagnostics and comparison of robust estimators on a public dataset
- **Core question**: in the presence of heteroskedasticity and multicollinearity, how do ordinary OLS, weighted least squares (WLS) and robust regression (Huber) differ in the precision of parameter estimates and in interval coverage?
- **Standard workflow excerpt**: first build the data dictionary (recording source and date, license, missing rates and the reference groups of categorical variables) and the descriptive statistics Table 1 → if there is a prediction task, **split train/test first, then fit standardization and imputation on the training set only** → report a three-line table (estimated coefficients, SE, 95% confidence intervals, $p$ values, VIF) → attach a residual Q–Q plot and a residuals vs. fitted plot.
- **Correcting common mistakes**: never paste raw SPSS/R console screenshots; never write a significant regression coefficient on observational data as "variable X causes Y to rise" (变量 X 导致 Y 上升); for time-series forecasting, use rolling splits in time order.
- **Defense L4 question**: "If the residuals show clear funnel-shaped heteroskedasticity, are the OLS coefficient estimates still unbiased? Which part of the inference breaks down?"

## 4. Mathematical theory: reconstructing the solution structure of linear congruences
- **Title**: Solution structure of the linear congruence $ax\equiv b \pmod m$ and analysis of the non-coprime case
- **Core result and counterexamples**: let $m\ge 2, d=\gcd(a,m)$; a solution exists if and only if $d\mid b$, and then there are exactly $d$ solutions that are pairwise incongruent modulo $m$ (necessity follows from divisibility; sufficiency is constructed from Bézout's identity: after cancelling $d$, the unique solution modulo $m/d$ lifts to $d$ classes). Counterexamples: $4x\equiv 3 \pmod 6$ has no solution; $4x\equiv 2 \pmod 6$ has solutions $x\equiv 2,5 \pmod 6$. Clearly labeled as a reconstruction of a classical theorem, with no claim of originality.
