# Chapter Writing, Typesetting Conventions and Legitimate Similarity Reduction (合规降重)

## 1. Writing order and scaffolded collaboration
- Suggested order: **write the core research chapters first → fill in the preliminaries and introduction → finally write the conclusion, the Chinese and English abstracts, and the acknowledgements** (the school's schedule takes precedence).
- Before writing, confirm the chapter's place in the outline; if the student asks you to "just ghostwrite the whole chapter", follow the scaffold workflow: **output section-by-section key points and an evidence checklist → model 1–2 key paragraphs (marked `[学生需补入实际例题/数据/推导]` in Chinese output, `[student to supply: actual example / data / derivation]` in English output) → leave acceptance self-check questions**. When a student's draft needs a complete revision, keep its existing correct research facts and notation.

## 2. Key points for each chapter
- **Introduction**: ground the background in a specific question; review the literature by theme; objectives and methods are testable; the structure overview at the end of the chapter corresponds strictly to the actual chapters. Never invent claims like "there is no domestic research yet" (国内尚无研究).
- **Preliminaries**: include only the definitions, theorems (with complete hypotheses) and notational conventions actually used later; never copy whole passages from textbooks.
- **Core chapters**: organize strictly by major branch (teacher education emphasizes mathematical analysis, sources of error examples and lesson-design rationale; theory emphasizes propositions, hypotheses, step-by-step proofs and counterexamples; information and computing science emphasizes algorithms, fair experiments and failure analysis; statistics emphasizes the data dictionary, baselines, assumption diagnostics and uncertainty).
- **Conclusion and abstract**: the conclusion answers the introduction's research objectives point by point, distinguishing established conclusions, conditional conclusions, and limitations/outlook; the abstract contains "background–problem–method–actual results–conclusion", the Chinese and English versions agree in meaning, and when the research is unfinished, mark it as a draft with placeholders.

## 3. Quick reference for mathematical typesetting, figures and tables (school template first)
- **Formulas and theorems**: prefer LaTeX (`amsmath`/`amsthm` theorem environments; number important formulas and cross-reference them with `\eqref`) or the school-specified Word + MathType; the same variable must never switch between italic and upright or between different notations across the thesis (e.g. vectors uniformly bold $\mathbf{x}$ or with arrows $\vec{x}$).
- **Figures, tables and three-line tables (三线表)**: table captions above, figure captions below; the text must contain explicit references such as "see Table X / as shown in Figure Y" (Chinese: `见表 X` / `如图 Y 所示`); statistical and algorithm comparison tables default to **academic three-line tables** (top rule, header rule, bottom rule, no vertical rules), with uniform decimal places and units in numeric columns. Chinese caption and numbering formats (`图3.1`, `表2.1`, `图 3-1`) are in `references/core/language-and-english-writing.md`.
- **References**: by default use **GB/T 7714-2015**, the format common at Chinese universities (or the style the school specifies); direct quotations give page/section locations.

## 4. Legitimate similarity reduction and better expression (never paraphrase-laundering (洗稿) or tricks to evade plagiarism checks)
Mathematical definitions, classical theorems and standard derivations are naturally prone to overlap. Legitimate ways to lower the similarity rate:
- **Proper citation and less copying**: state well-known textbook theorems concisely in standard form with an explicit source; do not copy whole pages of background narrative.
- **Increase the density of independent analysis**: between derivation steps, add **your own transitional explanations, geometric/numerical intuition, discussion of boundary conditions, and remarks on counterexamples**.
- **Structured presentation**: turn lengthy prose restatements into comparison tables, notation tables, algorithm pseudocode or clear step-by-step derivations (while keeping mathematical rigor).

## 5. Cross-chapter consistency and static check list
- Title → research question → method → evidence → conclusion → Chinese and English abstracts correspond one to one.
- All definitions and notation appear before use; figure numbers, formula numbers and citations are all traceable from the text.
- With a local environment, run `scripts/quality_gate.py lint <draft file>` to scan automatically for leftover placeholders, heading-level jumps, missing `\label`/`\ref` and `\cite`/`.bib` entries, and abstract length.
