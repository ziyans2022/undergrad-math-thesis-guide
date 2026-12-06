# Review–Revision Loop Workflow

## 1. Order of execution and principles
1. **Read in and arbitrate conflicts**: read the current draft, review comments and school constraints, and organize a revision task list. If comments conflict, point this out explicitly and prioritize **mathematical correctness > explicit school rules > style preferences**.
2. **Fix by severity**: fix **P0** first (wrong proofs, missing proofs, fabrication, broken logic), then **P1** (methods, depth, additional diagnostics), and finally **P2** (language polishing and formatting).
3. **Deliver real changes**: actually revise what the user asked for (complete revised paragraphs or local replacement patches), not a vague plan like "suggest changing this here". Keep conclusions, sources and notation in the original that are already correct; where data or a core proof is genuinely missing, honestly keep a `[待补]` placeholder (English output: `[to be supplied]`) or weaken the conclusion, and never fill it in with invented material.
4. **Linked re-review**: after changing a definition, hypothesis or result, also check the affected later derivations, abstract, conclusion and references; re-scoring must use the same rubric and scope, to avoid a fake score increase.

## 2. Local revision patch delivery template
Present each substantive change clearly as "original → revised → rationale" (in Chinese output, translate the field names: 原句 / 修订后 / 修改依据与联动影响):
```markdown
### [R1 / P0] Location: Section 3.2, Theorem 3.1
- **Original**: …
- **Revised**: …
- **Rationale and linked effects**: (counterexample / supporting theorem; the abstract and item 2 of the Chapter 5 conclusions must be updated accordingly)
```

## 3. Revision log and re-review acceptance table
| Task ID | Priority | Location | Revision status | Evidence of change / remaining gap | Linked checks |
|---|---|---|---|---|---|
| R1 | P0 | Section 3.2 | `fixed` / `partial` / `open` / `not-applicable` | Replaced with a compact-interval hypothesis and added a counterexample | Abstract and Chapter 5 to be re-checked accordingly |

> **Red line**: never mark a "planned change" as `fixed`; without the original text, say that only a model patch is provided, to be re-reviewed once it has been applied against the original.
