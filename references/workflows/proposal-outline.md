# Opening Report (开题报告) and Section-Level Outlines by Major

## 1. Core principles
- **Strictly separate expected from completed**: the opening report must not describe experiments not yet run, propositions not yet proved, or surveys not yet conducted as "completed/verified".
- **School template first**: the usual reference figures (main text 8000–15000 Chinese characters (字), Chinese abstract 300–500 characters) are adjustable references only; if the school specifies otherwise, the school's rules always win.
- **Structure strictly matches the major**: never force an "experimental validation / classroom measurement chapter" on a pure-theory thesis or on a teacher-education student without a practicum, and never omit the "data source, cleaning and model diagnostics chapter" from a statistics thesis.
- **Milestones are measured by checkable outputs**: schedule as "materials/data obtained → minimal proof or baseline running → first draft of core chapters → integration and cross-chapter checks → defense preparation", never using word count as a substitute for progress.

## 2. Standard skeleton of an opening report
(Chinese output uses the school's Chinese section names, typically 选题背景与研究意义, 国内外研究现状, 研究问题与目标, 研究方法与技术路线, 可行性分析, 进度安排, 预期成果, 参考文献.)
```markdown
1. Background and significance of the topic (use only verifiable grounds; avoid empty slogans)
2. State of research in China and abroad (review by theme; unverified items get [待核验] placeholders)
3. Core research questions and objectives (2–3 specific, testable objectives)
4. Research methods and technical route (including the mathematical tools / algorithms / statistical models / teaching-analysis path)
5. Materials needed and feasibility (literature, data sources and licenses, software environment)
6. Schedule (based on the remaining weeks and checkable milestones)
7. Expected results and risk fallback plan (the fallback if a core step is blocked)
8. References (list only verified items; mark leads still to be checked separately)
```
In English output the placeholder is `[pending verification]`.

## 3. Standard chapter skeletons for three directions (ready to use)

### A. Math teacher education (default version without a practicum)
- Chapter 1 Introduction (statement of the problem, significance, literature review, research approach)
- Chapter 2 Curriculum standard and analysis of the mathematics itself (checking curriculum-standard requirements, comparison of textbook arrangement, core mathematical methods and boundary conditions)
- Chapter 3 Learning difficulties and analysis of typical error examples (distinguish literature-based from constructed error examples; attribution analysis)
- Chapter 4 Targeted teaching strategies and a complete lesson design (strategy–pain-point mapping, lesson-design table with design rationale, variant examples and exercises)
- Chapter 5 Expected evaluation plan, teaching reflection and limitations (without measured data, write only the evaluation rubric and expected performance; with authorized practicum data, switch to empirical statistical analysis and link the statistics module)

### B. Information and computing science
- Chapter 1 Introduction (problem background, application motivation, review of related algorithms, main work of this thesis)
- Chapter 2 Mathematical model and preliminaries (formalization of the problem, input/output specification, basic definitions and norm/error concepts)
- Chapter 3 Algorithmic principles and theoretical analysis (baseline and comparison algorithms, standard pseudocode, convergence/termination/complexity or gradient derivations)
- Chapter 4 Numerical experiments and fair comparison (experimental protocol and environment, error tables and verification of the order of convergence, comparison of iteration/evaluation cost, analysis of boundary and failure cases)
- Chapter 5 Conclusion and outlook (method-selection advice, limitations and directions for improvement; the appendix contains the code structure and reproduction instructions)

### C. Statistics
- Chapter 1 Introduction (research question, practical background, literature review, research framework)
- Chapter 2 Data source, preprocessing and exploratory analysis (data dictionary, license and sampling, missingness mechanism and cleaning log, descriptive statistics tables and visualization; for simulation studies, describe the data-generating process (DGP) and seed settings)
- Chapter 3 Statistical models and methodological principles (baseline and candidate model formulas, core assumptions, estimation and validation/splitting scheme)
- Chapter 4 Empirical / simulation results and model diagnostics (three-line tables of parameter estimates / effect sizes / confidence intervals, diagnostics such as residuals / collinearity / calibration / white noise, robustness checks)
- Chapter 5 Conclusions, limits of inference and recommendations (distinguish association from causation; state the boundaries of out-of-sample extrapolation)

## 4. Detailed outline template down to the section level
| Section number and title | Question this section answers | Core content and line of argument | Theorems / examples / data / figures needed | Checkable output of this section | Prerequisites |
|---|---|---|---|---|---|
| 1.1 Research background and statement of the problem | Why study this specific question | … | Verified references L1–L3 | A clear problem statement | Literature verification |
| 2.1 … | … | … | … | … | 1.1 |
