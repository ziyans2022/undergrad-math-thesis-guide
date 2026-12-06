# Math Teacher Education (数学师范) / Teaching Research

## 1. Core positioning and chapter blueprint
- **Positioning**: more mathematical depth than a "mere lesson plan" (纯教案), more practical than "pure theoretical research". Core formula: **a specific knowledge point + analysis of the curriculum standard (课标) / textbooks and of the mathematics itself + evidence of difficulty / constructed error examples (构造错例) + teaching strategies with a design rationale + comparison and reflection**.
- **Default assumption: no teaching practicum (教育实习)**: real classroom implementation is not required; measured effects may be discussed only when real, authorized implementation material exists. Never invent interviews, questionnaires, grade sheets, or experimental-class pre/post tests.
- **Linking to statistics when real practicum/questionnaire data exist**: if the student genuinely has questionnaire or pre/post-test data authorized by the school/supervisor, also load `references/majors/statistics.md` and report properly the sampling method, sample size, questionnaire reliability and validity (e.g. Cronbach's $\alpha$), the paired $t$ test or Wilcoxon signed-rank test, and effect sizes; **a pre/post difference without random assignment must not be asserted as a causal claim that "the teaching method caused the score improvement"**.

## 2. Curriculum-standard alignment and textbook-edition comparison framework
Chinese teacher-education theses very often involve the *General High School Mathematics Curriculum Standard (2017 edition, revised 2020)* (《普通高中数学课程标准（2017 年版 2020 年修订）》) or the *Compulsory Education Mathematics Curriculum Standard (2022 edition)* (《义务教育数学课程标准（2022 年版）》), and comparisons of the PEP edition A (人教 A 版) / Beijing Normal University edition (北师大版) / Jiangsu Education edition (苏教版) textbooks.
- **Red line**: without the original text, or without having checked it, **never invent quoted sentences from the curriculum standard, page numbers, or example numbers in some textbook edition**; use the placeholder `[待核对课标/教材原文]` (English output: `[to be checked against the original curriculum standard / textbook]`) and list the items to look up.
- **Four dimensions for textbook comparison**: ① ordering of content and connection to prerequisites; ② the context in which concepts are introduced (geometric intuition / real-world problem / formal definition); ③ the difficulty gradient and variant structure of examples and exercises; ④ how explicitly mathematical thinking methods are made visible (e.g. combining numbers and shapes (数形结合), case analysis (分类讨论), functions and equations (函数与方程)).

## 3. Standard lesson-design table and how to write the "design rationale" (设计意图)
Every key teaching step must state a checkable **design rationale**; ban all-purpose empty phrases such as "stimulate students' interest in learning, cultivate core competencies (核心素养)":
- **Bad (empty)**: "Use Example 1 to consolidate using derivatives to find extrema, and stimulate students' thinking."
- **Good**: "Example 1 deliberately constructs a quadratic whose interior minimum is smaller than both endpoint values, exposing the blind spot of 'checking only the endpoints', and leads students to turn 'holds on the whole interval' (区间恒成立) into 'the minimum on the closed interval is nonnegative'."

| Teaching step (duration) | Teacher activity / key question | Student activity / expected response | Design rationale (must be tied to a mathematical principle and a specific pain point) | Corresponding objective / assessment point |
|---|---|---|---|---|
| Step 1: context and exposing the error example (8 min) | Give a parametric always-holds problem on a closed interval; first show the wrong solution that "checks only the endpoints" | Attempt independently and work out why substituting endpoints misses solutions | Create cognitive conflict; reveal that endpoint values are not the minimum on the interval | Can point out the counterexample point $x=1$ orally |
| Step 2: distilling the general method and contrasting boundaries (15 min) | Compare three methods: completing the square, derivatives, separating the parameter | Groups compare the conditions under which each method fails | Make clear that separating the parameter requires first discussing the sign of the denominator, to prevent blind division | Can correctly complete the case analysis in Variant 1 |

In Chinese output, the table headers are 教学环节（时长） | 教师活动 / 关键提问 | 学生活动 / 预期反应 | 设计意图 | 对应目标 / 评价点.

## 4. Minimum deliverables, common pitfalls and defense points
- **Minimum deliverables**: without data, a checkable comparison of multiple solution methods, a correct diagnosis and remediation of error examples, and a complete lesson design with assessment criteria (labeled "expected performance" (预期表现)); with real data, add the collection authorization, sampling, assessment instruments and an account of confounding factors.
- **Common failure points**: ① topic too large (e.g. "Strategies for cultivating core competencies in high school mathematics"); ② written as a mere lesson plan, lacking mathematical principles and analysis of method boundaries; ③ design rationales that are all empty clichés; ④ using GeoGebra only to show animations without analyzing the mechanism of the cognitive breakthrough; ⑤ constructed error examples written up as "a survey found that students at some school commonly make this error".
- **Defense points**: explain independently the core mathematical theorem and the conditions under which the method fails, why the teaching step targets that cause of error, and what to keep or cut if class time is halved.

## 5. Balanced-difficulty topic bank (L2 default, feasible without a practicum)

### I. In-depth analysis of a knowledge point + lesson design
1. Analysis of difficulties and teaching strategies for "extremum problems" (最值问题) in applications of derivatives in high school
2. Infusing the idea of "functions and equations" (函数与方程思想) into problem-solving teaching in high school
3. Comparison of the "spatial vector method" (空间向量法) and the "synthetic method" (综合法) in high school solid geometry, and the teaching choice between them
4. Teaching research on the idea of "set up but do not solve" (设而不求) in high school analytic geometry
5. Lesson design for overcoming difficulties in "graphs and properties of trigonometric functions" in high school
6. Teaching comparison of shifted subtraction (错位相减) and telescoping (裂项相消) in "summation of sequences" in high school
7. Teaching difficulties and countermeasures for graph transformations of "quadratic functions" in junior high school
8. Problem-solving teaching for "at least" (至少) and "exactly" (恰好) problems in high school "probability"

### II. Integrating methods / strategies
9. Design research on problem-chain teaching (问题链教学) in "applications of the derivative" in high school (may become practice research if real implementation material exists)
10. Application of variation teaching (变式教学) to the definitions and properties of "conic sections" in high school
11. Application of combining numbers and shapes (数形结合) in teaching "inequalities" in high school
12. Using combining numbers and shapes in teaching "zeros of functions" problems
13. Problem-driven lesson design for "positional relationship between a line and a circle" in high school

### III. Analysis assisted by information technology
14. Using GeoGebra to overcome teaching difficulties with "cross-sections of solids" in high school
15. GeoGebra-assisted inquiry-based lesson design for "transformations of function graphs"
16. Lesson design research on the "definition of the ellipse" in high school supported by dynamic software (may study practice if implementation material exists)

### IV. Problem types and problem-solving teaching
17. Problem-solving strategies and teaching research for "always-holds problems" (恒成立问题) in applications of derivatives in high school
18. Teaching the general method for "chord-length problems" (弦长问题) in high school analytic geometry
19. Common misconceptions and teaching countermeasures in proofs of "perpendicularity relations" in high school solid geometry
20. Teaching research on the idea of "case analysis" (分类讨论) in high school function problems

> **Topic tip**: prefer topics with "analysis of difficulties", "comparison of methods", "misconceptions and countermeasures" or "infusion of mathematical ideas"; high school content carries a thinking load better suited to an undergraduate thesis, and junior high topics should be fairly integrative; the title must not imply a teaching experiment that was not carried out.
