# Information and Computing Science (信息与计算科学)

## 1. Core positioning and chapter blueprint
- **Positioning**: **mathematical modeling of the problem + algorithmic principles and convergence/error analysis + reproducible implementation + fair quantitative comparison + analysis of boundary and failure cases**. The thesis must not read as a pure software development manual, nor consist of code screenshots without mathematical analysis.
- **Rule for "pulling machine learning / intelligent optimization topics back to their mathematical core"**: if the topic involves engineering-leaning methods such as neural networks, XGBoost, genetic algorithms or particle swarm optimization, the thesis must include: ① a precise mathematical expression of the objective/loss function and regularization term; ② a derivation of the core update rule, or of the gradient / split gain; ③ a fair comparison against classical mathematical baselines (e.g. logistic regression, ridge regression, classical numerical methods) under the same data split; ④ sensitivity and failure analysis of key hyperparameters (step size / learning rate, regularization coefficient, population size). Never let it become "call a library, get it to run, paste an accuracy screenshot" (调包跑通 + 贴准确率截图).

## 2. Standard pseudocode, empirical order of convergence (EOC), and code appendix conventions
### Standard algorithm pseudocode skeleton
```text
Algorithm 1: <algorithm name>
Input:  objective function f (and derivative f'), initial value/interval x0, tolerance tol, maximum iterations N_max
Output: approximate solution x_k, status flag (converged / max_iter / singular)
1. Initialize k ← 0, function-evaluation counter evals ← 0
2. while k < N_max:
3.     check singular/degenerate conditions (e.g. |f'(x_k)| < eps); if triggered, return singular
4.     compute the update step and record evals
5.     if the stopping criterion holds (e.g. |f(x_{k+1})| < tol or |x_{k+1}-x_k| < tol): return x_{k+1}, converged
6.     k ← k + 1
7. return x_k, max_iter
```

### Common formulas for the empirical order of convergence (EOC)
- **Mesh/step refinement** (numerical integration, ODE/PDE finite differences): halving the step from $h$ to $h/2$ with errors $e_h, e_{h/2}$ gives the empirical order
  $$p \approx \frac{\ln(e_h / e_{h/2})}{\ln 2}$$
- **Iterative root-finding/optimization** (true solution $x^*$ known, error $e_k = |x_k - x^*|$):
  $$p \approx \frac{\ln(e_{k+1}/e_k)}{\ln(e_k/e_{k-1})}$$
  (Plot $\log e_k$ against the iteration count, or $\log e_h$ against $\log h$ on log–log axes, and mark a reference line with the theoretical slope in the caption.)

### Code repository and thesis appendix checklist (no long raw code in the main text)
The main text contains only the core pseudocode and key result figures/tables; the appendix or companion repository provides: `README.md` (run commands and hardware description), dependency versions (e.g. `requirements.txt` / MATLAB version), a description of fixed random seeds, and a single entry-point script that reproduces the core tables/figures.

### Three things for finite-difference schemes: spatial order, temporal order, stability
The most common error in PDE numerical chapters is measuring two kinds of error mixed together. The correct approach: for **spatial order**, fix a very small time step, halve the mesh size, and compare with the analytic solution; for **temporal order**, fix the mesh, halve the time step, and compare with the **semi-discrete solution** (the spatially discretized system solved exactly in time), otherwise the spatial error swamps the temporal order; for **stability**, push $r=\alpha\Delta t/\Delta x^2$ past $1/2$ and check whether the maximum norm grows exponentially, rather than only checking whether `nan` appears. A directly adaptable skeleton is `assets/templates/heat_equation_study.py` (with the three experiments and a computational-cost column built in).

## 3. Minimum deliverables, common pitfalls and defense points
- **Minimum deliverables**: runnable code (without an execution environment, a complete reproducible script labeled **not run**), at least 1 clear baseline method, at least 1 fair quantitative comparison (with error or order of convergence), and at least 1 boundary/failure case with a mathematical explanation.
- **Common failure points**: ① only black-box library results, no mathematical derivation; ② unfair comparison (different stopping tolerances, different initial values, or only favorable test problems); ③ treating a single run time as a universal speedup, ignoring hardware fluctuation; ④ comparing only iteration counts, not the number of function/derivative evaluations; ⑤ hiding divergent or singular failure cases.
- **Defense points**: explain the stopping criterion and the sources of error (truncation error vs. rounding error), the effect of step size / initial value / condition number on convergence, and why a given algorithm diverges in the failure case.

## 4. Compromise path for system-development topics (a very common form of 信计 graduation projects (毕设))

In practice many information and computing science graduation projects are "XX management system / recommender system / mini-program (小程序)". Declaring them "unacceptable" outright does not help the student, and accepting them outright turns the thesis into a software manual. The workable compromise: **the system is the vehicle; the algorithmic core is the body of the thesis**.

### 4.1 Length allocation

System implementation and database design take no more than 25% of the thesis, and only the parts coupled to the algorithmic core are kept (one paragraph each for data flow, call chain and key interfaces; no full code and no UI screenshots). At least 60% of the main text must answer an analyzable question: the error, convergence, complexity or failure boundary of some algorithm in that scenario.

### 4.2 Three-level acceptance

| Level | Requirement | Verdict |
|---|---|---|
| L1 Vehicle | The system runs end to end and data flows through it | Only a precondition, not a result |
| L2 Mathematical core | The objective/loss/update rule is derived; compared with at least 1 classical baseline on the same data and split; error or complexity analysis | Passing line |
| L3 Boundary analysis | Mathematical explanation of parameter sensitivity, failure cases and degenerate situations (sparse data, cold start, change of scale) | Good or above |

### 4.3 Chapter skeleton

Chapter 1 Introduction (why the scenario needs an analyzable core) → Chapter 2 Scenario and data (how business constraints translate into mathematical constraints: constraints, objective function, evaluation metrics) → Chapter 3 Model and algorithm (derivation + pseudocode + complexity) → Chapter 4 System design (only the data structures, call chain and interfaces coupled to the algorithm) → Chapter 5 Experiments and comparison (baselines, protocol, sensitivity, failure cases) → Chapter 6 Conclusion and limitations.

### 4.4 Naming the title

Do not write "An XX Management System Based on SSM" (《基于 SSM 的 XX 管理系统》); rewrite it as "Design and Implementation of a YY Algorithm for the XX Scenario: With the ZZ System as Vehicle" (《XX 场景下的 YY 算法设计与实现——以 ZZ 系统为载体》). A title that names only a framework and no method usually means the method part has not been thought through yet.

### 4.5 Red lines and defense questions

UI screenshots cannot serve as the core chapter; "the system is live with N registered users" cannot replace experiments; calling a ready-made API must not be described as "implemented the algorithm"; at least one component must be derived and coded by the student. If the system truly has no analyzable algorithmic core (pure CRUD), the topic must change; packaging will not get it through. The defense will certainly ask: "Which step in this system did you derive yourself?" and "If the data volume grows 100-fold, at which step does your method fail first?"

## 5. Balanced-difficulty topic bank (L2 default) and standard test problems

### I. Nonlinear equations and numerical linear algebra
1. Verification of the order of convergence of bisection, secant and Newton's method for root-finding, and comparison of sensitivity to the initial value (test problems: $x^2-2$, the multiple root $(x-1)^3$, $\arctan x$)
2. Convergence conditions and relaxation-factor experiments for Jacobi, Gauss–Seidel and SOR iterations on large sparse linear systems (test problems: 1D/2D Poisson discretization matrices)
3. Effect of the condition number on the numerical stability of Gaussian elimination (no pivoting / partial pivoting) and QR decomposition (test problem: ill-conditioned Hilbert matrices)
4. Comparison of convergence speed of the power method, inverse power method and QR algorithm for matrix eigenvalues (including a degenerate case with close eigenvalues)

### II. Interpolation, approximation and numerical calculus
5. Comparison of equispaced and Chebyshev nodes in suppressing the Runge phenomenon in polynomial interpolation (test problem: $f(x)=1/(1+25x^2)$)
6. Verification of the error order of cubic spline and piecewise linear interpolation, and analysis of the effect of boundary conditions
7. Comparison of accuracy and function-evaluation cost of composite trapezoidal, composite Simpson and Romberg integration (including weakly singular / highly oscillatory integrands)

### III. Optimization and numerical solution of differential equations
8. Convergence comparison of gradient descent (fixed step / Armijo line search), conjugate gradient and damped Newton methods on quadratic and Rosenbrock problems
9. Stability and error analysis of explicit Euler, improved Euler and classical fourth-order Runge–Kutta methods for stiff/non-stiff ODEs (test problems: $\dot{y}=-\lambda y$, Lotka–Volterra)
10. Numerical verification of the stability condition (CFL) for explicit and implicit (Crank–Nicolson) finite-difference schemes for the 1D heat equation (the explicit part can use `assets/templates/heat_equation_study.py` directly)

### IV. Graph theory, discrete algorithms and scientific computing applications
11. Comparison of time cost and applicability boundaries of Dijkstra, Bellman–Ford and A* shortest-path algorithms on graphs of different sparsity
12. Low-rank grayscale image compression based on the singular value decomposition (SVD): trade-off between truncation rank, PSNR error and compression ratio

### V. System-as-vehicle topics (reshaped by the compromise path in §4)

13. Design and implementation of a recommendation algorithm for a campus second-hand trading scenario, with a product information platform as vehicle (core: objective function of collaborative filtering, cold-start failure analysis and baseline comparison)
14. Heuristic solution and visualization system for the course-scheduling constraint satisfaction problem, with a department scheduling tool as vehicle (core: constraint modeling, complexity and failure cases of greedy/backtracking)

### VI. Mathematical analysis of machine learning and intelligent optimization (topics set by the "pull back to the mathematical core" rule in §1)

15. Logistic regression vs. linear SVM: loss functions, margins and regularization; derivation and fair experiments on the same data and split (including degraded behavior under class imbalance)
16. Convergence behavior and hyperparameter sensitivity of gradient descent, momentum and Adam on ill-conditioned quadratics (including cases where an overly large step size diverges and where the condition number amplifies)
17. Decision-tree split criteria (information gain vs. Gini index) and pruning strength in the bias–variance trade-off: theoretical decomposition and experimental verification
18. Convergence and population-size sensitivity of genetic algorithms and particle swarm optimization on continuous optimization problems, compared with gradient methods by evaluation cost on differentiable problems
19. Effect of kernel width and regularization coefficient on generalization error in kernel ridge regression: leave-one-out cross-validation curves versus theoretical bounds

> All five of these topics require explicit expressions for the objective/loss and the update rule, with classical methods (logistic regression, ridge regression, gradient methods) as baselines; never let them become "call a library + paste accuracy".
