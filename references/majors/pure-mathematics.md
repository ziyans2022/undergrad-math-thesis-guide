# Mathematical Theory / Mathematics and Applied Mathematics (数学与应用数学)

## 1. Core positioning and chapter blueprint
- **Pure theory**: **a clear object and question + the conditions of applicability of known theorems + independent derivation / reconstruction of proofs / equivalent characterization / classification + typical examples and counterexamples**. No lesson design is needed, and numerical experiments are not required.
- **Applied mathematics / mathematical modeling**: if the topic involves applications of differential equations (e.g. the SIR epidemic model, Lotka–Volterra populations), optimization, graph theory or financial pricing, use the structure **"build the mathematical model → analyze theoretical properties (existence and uniqueness of solutions, equilibria and stability) → numerical simulation or validation on real instances"**, and also load `references/majors/information-computing.md` (if numerical solution is involved) or `references/majors/statistics.md` (if fitting to real data is involved).
- **Core chapter structure**:
  1. Basic definitions, notational conventions and background motivation
  2. Core propositions with complete proofs (or a comparison of multiple proofs of a classical theorem, and a generalization)
  3. Analysis of the necessity of key hypotheses (counterexamples and degenerate cases when a condition is dropped)
  4. Typical instances, classification of special cases, or comparison of method boundaries
  5. Summary and open questions

## 2. Minimum deliverables, common pitfalls and defense points
- **Minimum deliverables**: a clearly structured set of propositions and proofs in which every step is checkable (or a completion of details and comparison for existing theorems), at least 2 nontrivial representative examples, and at least 1 counterexample showing the necessity of a hypothesis or an analysis of the method's boundary. Known theorems are clearly attributed, never passed off as original discoveries; a conclusion that cannot be proved must have its hypotheses narrowed or be rewritten as an open question; finite computation must never replace a general proof.
- **Common failure points**: ① a topic set at graduate frontier level (e.g. general manifolds, weak solutions of complicated PDEs) that stalls midway; ② stitching together copied textbook theorems with no classification, comparison or completion of details of one's own; ③ implicit hypotheses left out (e.g. forgetting the closed interval, invertibility, real symmetry, the division-by-zero case); ④ confusing "necessary condition" and "sufficient condition".
- **Defense points**: reproduce the key step of the main theorem without notes; answer "If condition X is dropped, does the conclusion still hold? Give a counterexample"; explain which part of the derivation was done independently.

## 3. Balanced-difficulty topic bank (L2 default, with some L3 upgrade points)

### I. Linear algebra and matrix theory
1. Condition analysis and comparison of tightness of the Gershgorin circle theorem for estimating eigenvalues of real matrices (L2; can be upgraded to a comparison with Brauer's ovals of Cassini)
2. Characterizing properties of diagonally dominant matrices, bounds on the inverse, and degenerate counterexamples (L2)
3. Theoretical comparison of the conditions of applicability, uniqueness and numerical stability of matrix factorizations (LU / QR / SVD) (L2)
4. Spectral structure and diagonalization of circulant matrices, and their application to recurrence problems (L2)

### II. Elementary number theory and basic algebra
5. Solution structure of linear congruences and systems of congruences, construction algorithms, and the non-coprime case (L2)
6. Computational properties of quadratic residues and the Legendre/Jacobi symbols, with typical applications (L2)
7. Finding the fundamental solution of the Pell equation by continued fractions, and the structure generating the solution set (L2–L3)
8. Applications of the Sylow theorems in finite groups to the classification of groups of small order (e.g. order $pq$, $p^2q$) (L2–L3)

### III. Mathematical analysis and combinatorics
9. The logical relations between uniform continuity, the Lipschitz condition and bounded derivatives, with counterexample constructions (L2)
10. Boundaries of applicability and comparison of tests for uniform convergence of function series (Weierstrass / Dirichlet / Abel) (L2)
11. Generating functions vs. the characteristic-root method for linear recurrences with constant coefficients (including repeated roots and the inhomogeneous case) (L2)
12. Combinatorial interpretations of the Catalan numbers, and comparison of multiple proofs of the recurrence and the closed formula (L2)

### IV. Differential equations and applied mathematical modeling (can be paired with the information and computing science module for simulation)
13. Phase-plane analysis of the stability of equilibria of 1D and 2D autonomous differential equations, and comparison of typical biological models (L2)
14. Derivation of the basic reproduction number $R_0$ and stability of the disease-free equilibrium for SIR/SEIR epidemic models with vaccination or a latent period (L2–L3)

### V. Abstract algebra and geometry/topology (pure mathematics extensions)
15. Classification and isomorphism testing of finite groups of small order (order ≤ 16): the class equation, the Sylow theorems and semidirect product constructions (L2–L3)
16. Construction of finite fields $\mathbb{F}_{p^n}$, proof that the multiplicative group is cyclic, and counting irreducible polynomials (L2)
17. When unique factorization holds and fails in integral domains: comparing $\mathbb{Z}[i]$ and $\mathbb{Z}[\sqrt{-5}]$ (L2)
18. Burnside's lemma in coloring enumeration, and a comparison of several proofs (L2)
19. The Euler characteristic of surfaces and several proofs of the classification of regular polyhedra (L2)
20. Computing the fundamental groups of the circle and the torus, and their application to fixed-point theorems (the 2D Brouwer case) (L2–L3)
21. Curvature of plane curves, the Frenet formulas, and a structured account of the proof of the four-vertex theorem (L2–L3)

### VI. Real analysis, complex analysis and introductory functional analysis
22. Riemann vs. Lebesgue integrability: the Dirichlet function, Thomae's function and the dominated convergence theorem (L2–L3)
23. The Banach fixed-point theorem and its application to existence and uniqueness for integral equations and ODEs (L2)
24. Classification of methods and conditions of applicability for computing real integrals with the residue theorem (L2)
25. Comparison of several proofs of the Weierstrass approximation theorem (Bernstein polynomials, convolution kernels) (L2)
26. Construction and proof of continuous nowhere-differentiable functions (the Weierstrass function, the van der Waerden function) (L2–L3)

### VII. Combinatorics, graph theory and probability
27. Upper bounds on the chromatic number of graphs (Brooks' theorem) and verification on small graphs (L2)
28. Proof of the Ramsey number $R(3,3)=6$ and lower bounds from the probabilistic method (L2–L3)
29. Recurrence of random walks: comparative proofs for the 1D, 2D and 3D lattices (L2–L3)
30. The Pólya urn model and first applications of the martingale convergence theorem (L2–L3)

> After choosing a topic, carry out proofs and content generation according to `references/workflows/proof-and-generation.md`: small examples first, list two or more proof routes, search for counterexamples in parallel, and deliver with status labels.
