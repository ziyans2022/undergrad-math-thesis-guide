# Literature Search, Review, and Close Reading and Replication of a Single Paper

## 1. Literature search and thematic review
1. **Distill a search strategy**: break down the research question and give core terms in Chinese and English, synonyms, Boolean queries and suitable databases (the school library, CNKI (知网), Wanfang (万方), MathSciNet, zbMATH, Google Scholar, arXiv); state inclusion/exclusion criteria and the time window (do not impose a number of references; follow the school's requirements).
2. **Verify evidence**: follow the evidence protocol in `references/core/quality-and-methods.md` strictly. Without a search tool, or without having seen the original, provide only search queries, a table frame and `[待核验]` placeholders (English output: `[pending verification]`); never invent titles, authors or DOIs.
3. **Duplicate-topic scan at the topic-selection stage**: the 30-minute search procedure before fixing a topic, the tier criteria and the point-of-difference requirement are in §5 of `references/workflows/topic-selection.md`; the scan results directly form the skeleton of the "state of research in China and abroad" (国内外研究现状) section of the opening report, so no separate round of searching is needed.
4. **Synthesize by theme (not a chronological paper-by-paper list)**: identify 2–4 research threads, compare the assumptions and limitations of different methods, and lead naturally to the specific question this thesis can complete (never assert "there is no domestic research yet" just because nothing was found).

### Literature evidence matrix template
| No. | Metadata (author / year / title / venue) | Verification status | Theme | Core method and assumptions | Main conclusions and limitations | Relation to this thesis |
|---|---|---|---|---|---|---|
| L1 | `[待核验] item matched by the search query` | `pending` | Method comparison | … | … | Provides baseline / counterexample |

---

## 2. Close reading and replication of one core mathematical paper (common in theory / information and computing science / statistics)
Undergraduate mathematics theses often follow the line "close reading of 1–2 core papers + filling in proof details / replicating experiments + a small comparison or boundary extension". When guiding a student through a single paper, output these four steps:

1. **Break down the core theorem and its dependency tree**: list the paper's Main Theorem, draw which Lemmas it depends on, and mark explicitly:
   - **basic theorems that can be cited as black boxes** (known from undergraduate textbooks; only check that their hypotheses are satisfied);
   - **key steps that must be expanded and completed by the student** (the jumps where the paper says "obviously / easily seen / computation omitted");
   - **a checklist of key hypotheses** (which conditions prevent degeneracy or guarantee convergence).
2. **Test with a toy example**: first plug a low-dimensional / small-parameter case into the main theorem or algorithm, to confirm the notation has been read correctly.
3. **Replication checkpoints**:
   - Theory: independently rewrite the proof of the core lemma, and try dropping 1 hypothesis to see whether a counterexample can be constructed.
   - Information and computing science / statistics: replicate 1 core table or figure from the paper, and check whether parameters, stopping criteria or random seeds are missing.
4. **Turning it into an undergraduate thesis (avoid copying)**: state the boundary of this thesis's independent contribution explicitly (e.g. completing omitted details, adding counterexamples and boundaries of applicability, adding a fair comparison with a basic baseline, testing robustness on another public dataset).
