# Language Protocol: Chinese and English Output

The skill's own files are written in English. That never decides the output language: **the user's input language does**. Load this file whenever the output language is not obvious, whenever thesis text is produced in Chinese or English, and whenever a bilingual deliverable (e.g. an English abstract for a Chinese thesis) is requested.

## 1. The input language decides
- **Detect the language of the user's latest message. Reply, and write all thesis content, in that language unless the user explicitly asks for another.** Chinese input → Chinese replies and Chinese thesis content; English input → English replies and English thesis content.
- Mixed input: follow the language of the user's own sentences, not of pasted material (a Chinese question about an English paper gets a Chinese reply; an English question about a Chinese draft gets an English reply).
- If the user switches language, switch with them from that message on.
- Explicit instructions win: "write the thesis in English" (论文用英文写) in a Chinese conversation produces English thesis text while replies stay in Chinese, and vice versa.
- An English abstract for a Chinese thesis (and a Chinese abstract for an English one) is produced when the user or the school template asks for it.
- Mathematical statements may be given in both languages on request; keep the notation identical across both.
- Code comments, variable names, `results/` file names and table column keys stay ASCII/English in both modes so `scripts/quality_gate.py audit --keyed` works.
- Translate the English working vocabulary of these reference files into proper Chinese when replying in Chinese. Never paste English template headings, field names or labels into Chinese output (e.g. the handoff card heading becomes `### 项目交接卡`), except for the machine-readable status labels in §2.

## 2. Same rules in either language
Everything in `SKILL.md` §4 applies unchanged in both languages: no fabricated references, data, proofs or run logs; the anti-ghostwriting scaffold; not-run labels; separation of stopping criterion and acceptance condition. Use these placeholder and status labels for the output language (the Chinese placeholders are literal strings that `scripts/quality_gate.py lint` detects, so write them exactly):

| Chinese output | English output | Meaning |
|---|---|---|
| `[未运行]` | `[not run]` | Code or experiment provided but not executed |
| `[待核验]` | `[pending verification]` | Source or fact not yet verified |
| `[待补…]` / `[待核对…]` (e.g. `[待补数据]`) | `[to be supplied: …]` | Material still missing |
| `[学生需补入实际例题/数据/推导]` | `[student to supply: actual example / data / derivation]` | Gap the student must fill in scaffolded writing |
| `草稿` | `DRAFT` | Unfinished text |

The status labels `proved`, `conditional`, `counterexample`, `symbolically-checked`, `numerically-checked`, `unverified`, `verified`, `pending`, `unsupported`, `fabricated`, `blocked` stay in English (in backticks) in both languages; in Chinese output a Chinese gloss may follow, e.g. `conditional`（条件成立）. `TODO`/`TBD`/`FIXME` are also detected by `lint` in either language.

## 3. Chinese thesis conventions (Chinese output; school template first)
- **Structure**: 封面 (cover) → 中文摘要 + 关键词 → Abstract + Keywords → 目录 (contents) → 第1章 绪论 (introduction) → 预备知识 (preliminaries) → core chapters → 结论与展望 (conclusion and outlook) → 参考文献 (references) → 附录 (appendices) → 致谢 (acknowledgements).
- **Abstract length**: a Chinese abstract is typically 300–500 characters (`300–500 字`); keywords are 3–5 terms (`关键词：…；…；…`). Count Chinese characters, not words. In Markdown drafts use the heading `## 摘要` so `lint` can count it (it reports `zh_chars`).
- **Chapter and section numbering**: `第1章`, `1.1`, `1.1.1`; theorem environments numbered by chapter: `定理3.2`, `引理2.1`, `定义1.3`, `例3.1`, `注2.4`, `推论3.3`; proofs open with `证明` and end with `□` (or `\qed`).
- **Figure and table captions**: table caption above the table, figure caption below the figure, numbered by chapter: `表2.1 算法对比` / `图3.1 误差收敛曲线` (or the hyphen style `图 3-1`, `表 3-2` if the school uses it; never mix the two styles). Every figure/table must be referenced explicitly in the text with phrases such as `见表2.1`, `如图3.1所示`, `由表2.1可见`; `lint` matches these Chinese reference phrases against the captions and reports `undefined_zh_fig_tabs` / `unused_zh_fig_tabs`. In LaTeX, prefer `图~\ref{fig:...}` over hand-typed numbers.
- **Three-line tables (三线表)**: top rule, header rule, bottom rule, no vertical rules; consistent decimals and units per column.
- **Citations**: GB/T 7714-2015 (numeric `[1]`, `[2-4]`, or author-year if the school requires), unless the school specifies another style; direct quotations give page or section.
- **Chinese mathematical terminology (中文数学术语)**: use standard textbook terms from the 全国科学技术名词审定委员会 (CNTERM) / mainstream Chinese textbooks, e.g. 一致收敛 (uniform convergence), 紧集 (compact set), 下确界 (infimum), 同余方程 (congruence), 不动点 (fixed point), 收敛阶 (order of convergence), 条件数 (condition number), 置信区间 (confidence interval), 标准误 (standard error), 效应量 (effect size), 异方差 (heteroskedasticity), 数据泄漏 (data leakage), 课程标准/课标 (curriculum standard), 教学设计 (lesson design), 设计意图 (design rationale), 前测/后测 (pre-test/post-test). Give the English term in parentheses on first use only if the school asks or the term is a recent loanword (e.g. 自助法 (bootstrap)).
- **Chinese mathematical prose**: "设…为…" (Let … be …), "假设…" (Suppose …), "则…" (Then …), "由此可得…" (It follows that …), "故/因此" (Hence); avoid "显然/易见" (obviously/easily seen) unless the step really is one line; state quantifiers in words ("对任意 $\varepsilon>0$，存在…"); use full-width Chinese punctuation in prose (，。；：) and half-width symbols inside formulas; put a space or nothing between Chinese text and inline formulas consistently.
- **Statistics wording**: report estimate, standard error / confidence interval and sample size together; write "与…相关" / "存在关联" (is associated with) rather than "导致" (causes) unless the design identifies a causal effect. `lint --major statistics` flags unnegated causal words such as `导致`, `因果`, `造成`.
- **Math education wording**: 教学设计 (lesson design) must state 设计意图 (design rationale) for each key step; never write "教学效果显著提升" / "教学效果已证实" (teaching effect significantly improved / confirmed) without real, authorized data and a stated sample size (样本量).

## 4. English thesis conventions (English output; school template first)
- **Structure**: Title page → Abstract (150–300 words unless the school says otherwise) → Keywords → Contents → Introduction → Preliminaries → Main results / Methods → Experiments or Applications → Conclusion → References → Appendices.
- **Theorem environments**: `\begin{theorem}...\end{theorem}` with `amsthm`; state all hypotheses in the theorem, not in the surrounding prose. Proofs end with `\qed`. Number theorems by section (Theorem 3.2).
- **Cross-references**: always `Figure~\ref{fig:...}`, `Table~\ref{tab:...}`, `\eqref{eq:...}`; never hand-typed numbers. Tables: caption above; figures: caption below; three-line tables (`booktabs`: `\toprule`, `\midrule`, `\bottomrule`, no vertical rules). In Markdown drafts write captions as `Figure 3.1: ...` / `Table 2: ...` so `lint` can match them.
- **Citations**: the school's style; if none is given for an English thesis, AMS style (`amsplain`/`amsalpha`) for pure mathematics, APA or the department's numeric style for statistics and education. Chinese theses stay on GB/T 7714-2015.
- **Mathematical English**:
  - "Let … be …", "Suppose that …", "Then …", "It follows that …", "Hence"; avoid "obviously/clearly" unless the step is genuinely one line.
  - Quantifiers in words at the start of sentences ("For every $\varepsilon>0$ there exists …"), not symbols.
  - Do not start a sentence with a formula or a symbol.
  - Use "we" for the author's reasoning; avoid overclaiming ("we prove" only for complete proofs; "we observe numerically" for experiments).
- **Statistics wording**: report estimate, standard error / confidence interval and sample size together; use "is associated with" unless the design identifies a causal effect.
- **Math education wording**: "lesson design", "design rationale", "pre-test / post-test"; never claim measured classroom effects without real, authorized data.

## 5. Bilingual deliverables
- **English abstract of a Chinese thesis**: translate meaning, not word order; keep background → problem → method → actual results → conclusion; the numbers must match the Chinese abstract and `results/`.
- **Chinese abstract of an English thesis**: same rules in reverse; use the Chinese terminology of §3, not literal word-by-word renderings.
- **Term consistency**: keep a two-column glossary (中文术语 | English term) in the handoff card when a thesis uses both languages; pick one term per concept in each language and keep it.
- **Defense**: run `references/workflows/defense-simulator.md` in the language the defense will be held in, including the follow-up questions.

## 6. Tooling
`scripts/quality_gate.py lint` handles both languages: Chinese `图/表 X` and English `Figure/Table X` captions and references, `## 摘要` and `## Abstract` / `\begin{abstract}` sections, and advisories printed in the draft's language. `audit` skips numbers that follow structural words in either language (`第/图/表/式/章/节/页/例` and `Figure/Table/Section/Eq./Theorem`).
