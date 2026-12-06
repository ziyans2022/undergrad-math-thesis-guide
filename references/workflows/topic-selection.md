# Topic Selection Workflow: From a Vague Intention to a Doable Topic

## 1. Principles

- When the major, strengths, remaining time, school restrictions and available resources are known, propose topics directly; when key facts are missing, give **conditional candidates** with stated provisional assumptions, without insisting on asking every question before producing output.
- Ask at most 3 follow-up questions about facts that **would change the conclusion** (without data, can public data be used instead / does the school or supervisor require empirical work / is the student restricted to a particular direction); proceed on provisional assumptions for the rest.
- **Center on an answerable research question**; avoid stacking fashionable terms (e.g. "… based on big data and deep learning", "research on the mechanism for cultivating core competencies (核心素养)").
- Check hard feasibility first, then assess the five-dimension difficulty $D$ per `references/core/difficulty-calibration.md`; recommend L2 by default, and L3 when the student's ability and time are ample.
- Recommend 2–4 concrete candidates (do not insist on several when the user wants only 1); pair each first-choice topic with a **minimal validation task that can be completed within 48 hours** (prove one core lemma, construct one counterexample, get one baseline script running, or check the fields of a public dataset), and fix the topic formally only after it passes.
- The title must not imply teaching experiments not carried out, questionnaires not collected, or programs not run. **Do not use "research", "exploration" or "practice" (研究/探索/实践) to cover up "I have no question".**

## 2. Four-step convergence method (use when the student gives only a one-sentence vague intention)

1. **Dissect the sentence**: split the student's words into "research object + technical terms + expected output", and mark which parts the student really knows and which are only words they have heard.
2. **Turn it into a question**: rewrite it as one answerable question, which must contain **an object, conditions, and a comparable or provable relationship**.
   - Bad: "Research on stock prediction based on deep learning" (基于深度学习的股票预测研究): there is no question, so there is no way to tell whether it is finished.
   - Good: "Using only daily price–volume data, with 12-month rolling out-of-sample forecasts, is the error of LSTM lower than that of ARIMA, and in which market regimes does it fail?"
3. **Fix the form**: assign it to one of the five forms in §3. The form determines the chapter structure and review weights; if the form cannot be stated, the topic has not been thought through yet.
4. **Gate feasibility**: hard feasibility gate → five-dimension difficulty → minimal validation task → point of difference from existing work (one sentence).

## 3. Conclusion form (determines the chapter structure)

| Form | In one sentence | Chapter emphasis | Review focus |
|---|---|---|---|
| Verification | Reproduce or test properties of an existing method | Method + experiments | `math` / `methods` |
| Comparison | Under which conditions A or B is better | Fair protocol + comparison table | `methods` / `evidence` |
| Improvement | Add a small modification to A and argue its benefit | Derivation + comparison + failure analysis | `math` / `depth` |
| Counterexample | Construct counterexamples to refute a statement or narrow its conditions | Construction + necessity of conditions | `math` |
| Design | Lesson design or algorithm design + expected evaluation | Design rationale + evaluation plan | `depth` / `evidence` |

## 4. Bad-topic detector

The topics students give **all look acceptable**; the problem hides in "after hearing it, you don't know what they will do". Go through the table below item by item; on a hit, fix it, without praising first.

| Form | Typical title | Diagnostic question | Fix |
|---|---|---|---|
| **Jargon stacking** | Research on urban traffic congestion management based on big data and deep learning | What remains after removing all technical terms? | Keep only one method + one object; demote the rest to background |
| **No question** | A survey of XX theory and its applications | What is the question you will answer? | Add a comparison dimension, counterexample boundaries or conditions of applicability |
| **Object too large** | Research on the relation between China's economic growth and investment in education | Can the data be fully obtained and analyzed within 12 weeks? | Narrow to one province / one year / one group |
| **Pseudo-empirical** | Practice research on how the XX teaching method improves students' scores | Do you have authorized data and pre/post tests? | Switch to lesson design + expected evaluation, or drop the empirical framing |
| **Pure system** (information and computing science) | A library management system based on SpringBoot | How many pages can the mathematical analysis fill? | Follow the system-development compromise path in `references/majors/information-computing.md` |
| **Two topics** | Improvement of the XX algorithm and its application in teaching | What is the minimal deliverable of each topic? | Cut one, or demote the second to an application chapter |

**Three-question self-check** (if any cannot be answered, the topic is not fixed): ① state in one sentence what is to be answered; ② when stuck, which special case or smaller scope can you fall back to; ③ what does the conclusion look like (a table / a theorem / a set of comparison plots / a lesson design)?

## 5. Duplicate-topic scan (撞题扫雷; 30 minutes before fixing the topic)

Undergraduate theses repeat each other heavily; "nobody has done this" almost always means the search was done wrong. Before fixing the topic, always run through:

1. **Three groups of search queries**: combinations of title keywords; "method + object" combinations; synonym / English-equivalent combinations (e.g. 支持向量机 / SVM / support vector machine). Search CNKI (知网), Wanfang (万方), the school's thesis repository, and Google Scholar, prioritizing thesis repositories, since undergraduate/master's theses on the same topic appear there most often.
2. **Record the top 10**: title, year, school or journal, and the data/test problems used.
3. **Classify into three tiers**:

| Tier | Criterion | Action |
|---|---|---|
| Collision | > 20 same-topic works in the last 5 years | Must change the test problems, the comparison dimension or the constraints, and state the difference in the opening report |
| Common | 3–20 works | Normal; just state the point of difference clearly |
| Blank | < 3 works | Be wary: it may be infeasible, the search terms may be wrong, or the topic may be meaningless; find the cause before fixing the topic |

4. **Write into the candidate card**: a one-sentence point of difference + the single closest paper and its shortcoming. Without these two items, topic selection is considered unfinished.
5. **Without search access**: give only search queries, verification steps and `[待核验]` placeholders (English output: `[pending verification]`); **never claim "no one has studied this yet" or "fills a gap"** (consistent with the evidence protocol in `references/workflows/literature-survey.md`).

## 6. Required fields by major

Beyond the general card (§7), add the fields below by major; **a candidate missing any required field is unfinished and may not proceed to the opening report**.

| Required field | Information and computing science | Statistics | Math teacher education | Theoretical and applied mathematics |
|---|---|---|---|---|
| Test-problem set (incl. failure cases) | Required | — | — | Optional |
| Baseline method | Required | Required | — | Optional |
| Comparison protocol (tolerance/budget/seed) | Required | Required | — | — |
| Primary metric (error/EOC/evaluation count) | Required | Required | — | — |
| Data source and license | Optional | Required | Optional | — |
| Sampling method and sample size | — | Required | If empirical | — |
| Estimation target and main analysis | — | Required | — | — |
| Splitting or resampling scheme | — | Required | — | — |
| Diagnostics checklist (residuals/VIF/calibration, etc.) | — | Required | — | — |
| Sensitivity or robustness analysis | Required | Required | Optional | Optional |
| The mathematics itself (knowledge point / error examples) | — | — | Required | — |
| Curriculum-standard or textbook basis (edition + location) | — | — | Required | — |
| Design rationale and evaluation plan | — | — | Required | — |
| Statement and all hypotheses | — | — | — | Required |
| Proof route and key lemmas | — | — | — | Required |
| Counterexamples or boundary cases | — | — | — | Required |
| Limits of extrapolating the conclusion | Optional | Required | Required | Optional |

Minimal supplementary cards for the four majors (translate the field names into Chinese for Chinese output):

```markdown
### Information and computing science
- Test-problem set: (typical / boundary / failure, at least 1 each)
- Baseline: ____ (a classical method, not a sibling of the proposed one)
- Comparison protocol: tolerance __, iteration budget __, seed __, primary metric __
- Language and compute: ____ (without a GPU, do not design a plan that needs one)

### Statistics
- Data source and license: ____ (download date, license, number of fields)
- Sampling method and sample size: ____ (probability / non-probability; N = )
- Estimation target and main analysis: ____ (inference or prediction; main model + baseline)
- Splitting and diagnostics: ____ (train/test ratio or rolling window; required diagnostics)
- Limits of extrapolation: ____ (how far the claims can go, and what cannot be said)

### Math teacher education
- The mathematics itself: ____ (which knowledge point, which kind of typical error)
- Curriculum-standard/textbook basis: ____ (edition + chapter; must be checked against the original)
- Core teaching steps and design rationale: ____ (each step corresponds to one mathematical pain point)
- Evaluation plan: ____ (expected performance and rubric; whether it includes real implementation and authorization)

### Theory
- Statement and hypotheses: ____ (domain, quantifiers, parameter range)
- Proof route: ____ (1–3 key lemmas)
- Counterexamples or boundaries: ____ (how the necessity of hypotheses is shown)
- Relation to known results: ____ (reconstruction / generalization / filling in details; never pass off as original)
```

## 7. Standard output template for a candidate topic

```markdown
### Candidate X: "Specific title"
- **Core research question**: (one sentence on what is to be solved / compared / proved)
- **Conclusion form**: verification / comparison / improvement / counterexample / design (choose one of five)
- **Main methods and minimal deliverable**: (the checkable output that must be produced)
- **Materials and prerequisites needed**: (textbooks / literature / public data / software; whether it depends on a practicum or external authorization)
- **Point of difference**: (one sentence relative to the closest existing work; give that work's title and shortcoming)
- **Difficulty and feasibility**: feasibility `feasible/unknown/blocked`; five-dimension scores `(k, m, a, w, i)` → `D = x.xx (L2)` (state provisional assumptions; explain every dimension scored ≥4)
- **Main risks and fallback to a narrower scope**: (how to narrow it if stuck)
- **Optional upgrade point**: (1 bonus direction if the student has capacity to spare)
- **Minimal validation task before fixing the topic**: (1 specific, checkable small task)
- **Self-check of the major's required fields**: against §6, list filled / still-to-fill items
```

In Chinese output, the candidate heading is `### 候选 X：《具体题目》` (Chinese titles go in 《》) and the field names are translated.

## 8. Exits for special cases

- **System-development topics** (common in information and computing science) → follow the "system-development compromise path" in `references/majors/information-computing.md`: the system is the vehicle, the algorithmic core is the body of the thesis.
- **Real but weak convenience-sample questionnaires** (common in statistics) → follow the "weak-data path" in `references/majors/statistics.md`; downgrade the conclusions to exploratory already at the topic-selection stage, rather than discovering at the conclusion stage that they cannot be extrapolated.
- **Math teacher education without a practicum or classroom data** → follow the lesson design + constructed error examples path in `references/majors/math-education.md`.
- **Without search access** → see item 5 of §5 and `references/workflows/literature-survey.md`.
