# Language Protocol and English Thesis Writing / 语言协议与英文论文写作

Load this file whenever the user writes in English, asks for an English thesis or English abstract, or asks for a bilingual deliverable.
用户用英文提问、要求英文论文/英文摘要、或要求中英双语交付时加载本文件。

## 1. The input language decides / 按用户输入语言决定
- **Reply language and thesis output language both follow the language of the user's input.** Chinese input → Chinese replies and Chinese thesis content; English input → English replies and English thesis content. 中文输入 → 中文回复与中文论文内容；英文输入 → 英文回复与英文论文内容。
- If the user switches language, switch with them from that message on. 用户切换语言即随之切换。
- Explicit instructions win: "write the thesis in English" in a Chinese conversation produces English thesis text while replies stay in Chinese. 用户明确指定时以指定为准。
- An English abstract for a Chinese thesis (and a Chinese abstract for an English one) is produced when the user or school template asks for it.
- Mathematical statements may be given in both languages on request; keep notation identical across both.
- Code comments, variable names, `results/` file names and table column keys stay ASCII/English in both modes so `scripts/quality_gate.py audit --keyed` works.

## 2. Same rules, either language / 质量门槛与语言无关
Everything in `SKILL.md` §4 applies unchanged in English: no fabricated references, data, proofs or run logs; the anti-ghostwriting scaffold; `[unrun]` / `[未运行]` labels; separation of stopping criterion and acceptance condition. In English output use these placeholder and status labels:

| 中文 | English |
|---|---|
| `[未运行]` | `[not run]` |
| `[学生需补入实际例题/数据/推导]` | `[student to supply: actual example / data / derivation]` |
| `待核验` / `pending` | `pending verification` |
| 草稿 | `DRAFT` |

## 3. English thesis conventions / 英文论文写作规范 (school template first)
- **Structure**: Title page → Abstract (150–300 words unless the school says otherwise) → Keywords → Contents → Introduction → Preliminaries → Main results / Methods → Experiments or Applications → Conclusion → References → Appendices.
- **Theorem environments**: `\begin{theorem}...\end{theorem}` with `amsthm`; state all hypotheses in the theorem, not in the surrounding prose. Proofs end with `\qed`. Number theorems by section (Theorem 3.2).
- **Cross-references**: always `Figure~\ref{fig:...}`, `Table~\ref{tab:...}`, `\eqref{eq:...}`; never hand-typed numbers. Tables: caption above; figures: caption below; three-line tables (`booktabs`: `\toprule`, `\midrule`, `\bottomrule`, no vertical rules).
- **Citations**: the school's style; if none is given for an English thesis, AMS style (`amsplain`/`amsalpha`) for pure mathematics, APA or the department's numeric style for statistics and education. Chinese theses stay on GB/T 7714-2015.
- **Mathematical English**:
  - "Let … be …", "Suppose that …", "Then …", "It follows that …", "Hence"; avoid "obviously/clearly" unless the step is genuinely one line.
  - Quantifiers in words at the start of sentences ("For every $\varepsilon>0$ there exists …"), not symbols.
  - Do not start a sentence with a formula or a symbol.
  - Use "we" for the author's reasoning; avoid overclaiming ("we prove" only for complete proofs; "we observe numerically" for experiments).
- **Statistics wording**: report estimate, standard error / confidence interval and sample size together; use "is associated with" unless the design identifies a causal effect.
- **Math education wording**: "lesson design", "design rationale", "pre-test / post-test"; never claim measured classroom effects without real, authorized data.

## 4. Bilingual deliverables / 双语交付
- **English abstract of a Chinese thesis**: translate meaning, not word order; keep background → problem → method → actual results → conclusion; the numbers must match the Chinese abstract and `results/`.
- **Term consistency**: keep a two-column glossary (中文术语 | English term) in the handoff card when a thesis uses both languages; pick one English term per concept and keep it.
- **Defense**: if the defense is in English, run `references/workflows/defense-simulator.md` in English, including the follow-up questions.

## 5. Tooling / 工具
`scripts/quality_gate.py lint` handles both languages: Chinese `图/表 X` and English `Figure/Table X` captions and references, `## 摘要` and `## Abstract` / `\begin{abstract}` sections, and advisories printed in the draft's language. `audit` skips numbers that follow structural words in either language (`图/表/第` and `Figure/Table/Section/Eq./Theorem`).
