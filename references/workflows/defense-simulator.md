# Defense (答辩) Simulation and Independent-Understanding Check

Run the simulation in the language the defense will be held in (by default, the user's input language).

## 1. Template for a 5-minute defense presentation outline (based on the real thesis content)
If the full text has not been read, give a conditional outline based only on the available abstract, and never invent research experiences:
1. **Topic and question (30–45 seconds)**: what specific mathematical / teaching / computational / statistical question is studied, and why it matters.
2. **Core method and premises (60 seconds)**: which method was chosen, why not the most obvious alternative, and what the key assumptions are.
3. **Core results and independent work (120 seconds)**: show the 1–2 most central propositions / counterexamples / experimental comparison tables / lesson-design steps, and explain which parts were independently derived, implemented or analyzed by the student.
4. **Limitations and outlook (45 seconds)**: state honestly the method's boundaries, the sample/condition limitations, and what could be improved next.

## 2. Four-level questioning system and interaction rules
- **L1 (topic and background)**: Why this question? Why is the scope of the topic defined this way?
- **L2 (definitions and principles)**: What are the precise definitions and hypotheses of the core concepts/theorems? What does symbol X stand for?
- **L3 (core argument and comparison)**: Which theorem justifies this step of the key proof? Why are the experimental baseline / teaching step designed this way? How does it differ from alternative methods?
- **L4 (boundaries, counterexamples and stress questions)**: What happens if hypothesis A is dropped? Give a counterexample / failure case. If the sample size is halved or the data violate normality, is the conclusion still robust?

### Interaction mode (default)
- **Ask only 1 question per round**, then explicitly stop and wait for the student to answer in their own words; do not dump a complete script to memorize.
- After the student answers, first give **a judgment + specific correction + 1 short hint**, then follow up or give a reference line of thought as appropriate, and ask the student to restate the key step in their own words.
- Only when the user explicitly asks for a "question bank / preparation checklist" (问题库/准备清单), output 8–12 questions at once, organized by L1–L4.
- Never invent actual surveys, classroom implementation, or experiments the student did not do.

## 3. Independent-understanding status record (output at the end of the rehearsal)
| No. | Level | Point tested | Understanding status | Weakness exposed | Remedial and acceptance task |
|---|---|---|---|---|---|
| Q1 | L3 | Newton's method fails when the derivative is zero | `explains independently` / `explains after a hint` / `cannot yet explain` / `not tested` | … | Demonstrate without notes that $x_0=0$ fails for $f(x)=x^2-2$ |

In Chinese output the four statuses are `独立解释` / `提示后解释` / `尚不能解释` / `未测试`.

At the end of the rehearsal, distill **the 2–3 items most in need of review** and give a specific, checkable small task for each.
