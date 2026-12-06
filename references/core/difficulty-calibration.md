# Difficulty Calibration and Hard Feasibility (heuristic, not a school standard)

Give the concrete research plan an integer score of 1–5 on each dimension (1 easiest, 5 hardest). **Note**: `independence` measures the **ability gap** (a higher score means the student is currently less able to complete the work independently, i.e. higher risk). When assessing, always check hard feasibility first, then compute the five-dimension score, and give a difficulty-reduction explanation for every dimension scored $\ge 4$.

## 1. Five-dimension scoring anchors
| Dimension | key | Weight | 1 (easy) | 3 (medium) | 5 (high risk) |
|---|---|---:|---|---|---|
| Knowledge threshold | `knowledge` | 25% | Core textbooks already studied | Must self-study one special topic/tool | Depends on graduate-level theory |
| Materials access | `materials` | 20% | Public materials already available / purely theoretical | Needs organizing, applying for, or cleaning | No reliable, lawful way to obtain |
| Method complexity | `methods` | 20% | Direct derivation or a single basic method | Multi-method comparison or standard modeling | Complex methods not yet mastered |
| Time and workload | `workload` | 20% | Core work can be done within 1 week | Can be done in stages over 3–6 weeks | Exceeds the time left before the defense |
| Independence gap | `independence` | 15% | Can reproduce independently and explain the principles | Needs step-by-step coaching to progress | Currently hard to complete independently |

Weighted formula:
$$D = 0.25k + 0.20m + 0.20a + 0.20w + 0.15i$$

- **L1 `[1.00, 1.80)`**: basic, on the easy side (add analytical depth or comparison dimensions; avoid ending up as a mere lesson plan or a compilation of textbook exercises).
- **L2 `[1.80, 3.00)`**: **balanced default for ordinary undergraduates** (most students should aim for this range first).
- **L3 `[3.00, 4.00)`**: challenging (recommend only when the student has a solid foundation, ample time, and has passed a minimal validation task).
- **L4 `[4.00, 5.00]`**: high-risk research level (not recommended by default for an undergraduate thesis; the scope must be narrowed).
- Boundary values go to the higher level; when key inputs are unknown, label the **provisional score and assumptions** and do not give a falsely precise score. Recompute with `scripts/quality_gate.py difficulty`.

## 2. Hard feasibility gate (takes precedence over the weighted score)
Any one of the following triggers `blocked` (or `unknown` while materials are awaiting confirmation); **no matter how low the five-dimension average, it cannot override a hard block**:
- The core data cannot be obtained lawfully, or the work involves unauthorized experiments on minors / students in class.
- The core proposition cannot be proved within the remaining time, and there is no special case to fall back on.
- The required computing environment, software or original literature is completely unobtainable.

## 3. Difficulty reduction and upgrade strategies
- **When ability/time is insufficient**: prefer ① narrowing the object's scope (e.g. general dimension → 2–3 dimensions, general interval → closed interval); ② reducing data dependence (real survey → public data or a simulation comparison); ③ a clear comparison using mature methods, without chasing an original theorem.
- **When ability is ample**: on top of the L2 minimum deliverable, attach **1 optional upgrade point** (e.g. add a family of boundary counterexamples, add one comparison algorithm, add a robustness check).
