# Design brief: Case-study storytelling, language quality, and explanation structure

Date: 2026-12-11
Designer: Claude Code (design and editorial owner)
Owner: amm-ds
Status: approved (2026-12-11)
Related artifacts: `projects/*/story.yaml` (14 articles), `scripts/lint_story_language.py`, `docs/engineering/repo-conventions.md`, `apps/showcase-web/src/components/StorySection.tsx`, `collaboration/designs/20261124-wave66-articles-and-roadmaps-rollout/03-implementation-handoff.md` (the rollout that set today's template)

## Owner decisions (2026-12-11)

The owner approved §2 and §3.1 and answered the four open questions in §5:

| Question | Decision | Effect on this round |
|---|---|---|
| Q1. Scope | **(b) Full scope.** Rewrite `story.yaml` **and** `docs/projects/*.md` in the same voice, plus the forced `short_version` containment edits in root `README.md`, `docs/projects/index.md` and `docs/projects/<id>.md`. | The non-goal "No README or docs rewrite beyond the `short_version` containment edits" no longer applies to `docs/projects/*.md`. Each pilot draft and batch includes the docs page. Root `README.md` still changes only in its projects row. |
| Q2. Lint package | **Approved.** The owner is landing the §2.6 `lint_story_language.py` changes and the `repo-conventions.md` edits before pilot iteration 1. | Drafts are written against the new budgets (first section ≤ 220 words, backticked words counted, advisory warnings). |
| Q3. Voice | **(a) First person "I".** | No "we", "our", "the owner" or "the author" in public prose. |
| Q4. Pre-work | **Done.** `37215c6a` (F1 image-retention cron fix, Hetzner verified) and `5134db8a` (Opus post-exec review and `CONSOLIDATED.md`) are committed and pushed. | The round starts from a clean tree. |

Next step: Step 2.1, the Project 01 pilot draft (`pilot-01-draft-v1.md` in this folder).

## Problem

The owner's verdict on the 14 case studies: they feel robotic, they are not engaging, and they do not explain each section in enough depth to carry the message. Every gate is green (`lint_story_language.py`: 14 stories, 0 errors, 0 warnings; the headline and short-copy checks pass), so this is not a compliance problem. **The gates measure the wrong things.** Several of them, together with a template I set in the 2026-11-24 rollout, actively pushed the prose toward the style the owner now rejects.

The articles are accurate. Accuracy is not the issue. The issue is that the truth arrives as an audit log. Every number, interval, version ID and caveat is packed inline into the sentence that first needs it, so a visitor has to parse the evidence before they can follow the story. This round separates the **story** (what happened, why it matters, how it works) from the **evidence ledger** (every committed number, CI and caveat). The evidence stays: none of it is deleted, and some of it moves.

## Context and evidence

### What the reader sees

| Surface | Renderer behavior | Consequence for writing |
|---|---|---|
| Page lead | `ProjectDetail.tsx:235-236` prints `short_version` under the H1 | The first thing a visitor reads is today's 01 short_version: `"final_v5 (120q) replicates on a fresh sealed set: F1 0.9302 [0.8876, 0.9655] (v3 0.9091; v4 rerun 0.8466)…"`. That is a lab notebook line, not a lede. |
| Section heading + subtitle | `StorySection.tsx` h2 + `sectionMeta.ts` subtitle | A title and subtitle already frame each section, so the bold opener under them often repeats it. |
| Prose | `lib/markdown.tsx`: paragraphs, bold/italic, code spans, lists, pipe tables, `##`→h3, `###`→h4, diagram fences. No blockquote, no HTML. | Tables and h3/h4 subheads are available and underused. Every backticked number renders as a monospace chip. |
| Takeaway card | `StorySection.tsx:19-33`: the last `**In plain terms:**` / `**Business summary:**` paragraph becomes a card | This is a good device. Today it mostly re-lists the paragraph's numbers. |
| Collapsed evidence | Only conclusions: everything from `## Exact numbers` onward goes into `<details>`, and `## Limits` is lifted back into view (`StorySection.tsx:35-63`) | The only built-in home for the audit ledger. It already exists and is underused by the other sections. |
| Figures | Up to 3 per section, each with a `figure_captions` footer | Captions are a second, legitimate home for exact numbers. |
| Rail | `CaseStudy.tsx`: a sticky scroll-spy rail handles navigation | The `Next, we … ([X →](#sec-x))` sentence that closes every section repeats what the rail already does. |

### Quantitative profile of the sampled articles

These counts come from the lint's own parser. "Code spans" counts backticked spans in a section's prose, outside fences. The lint strips code spans before it counts words or scores Flesch.

| Story · section | Counted words | Code spans | `(` count | Flesch |
|---|---:|---:|---:|---:|
| 01 background | 136 | 22 | 7 | 63.4 |
| 01 training | 412 | 33 | 43 | 45.8 |
| 01 evaluation | 425 | 44 | 23 | 47.4 |
| **01 results** | **543** | **176** | **65** | 47.0 |
| 01 conclusions | 863 | 162 | 55 | 33.0 |
| 07 training | 448 | 66 | 33 | 52.6 |
| 02 training | 323 | 28 | 19 | 48.7 |
| 09 results | 546 | 31 | 8 | 55.7 |

Main-thread words for 01: **2,429 counted, 3,026 once backticked tokens are included**. About 600 words of 01's main thread are invisible to the budgets. For 07, 09 and 02 the gap is 238, 176 and 225 words.

Other 01 counts: "single-family" appears **11 times**. Internal run codes (`final_vN`, `R0`, `S3`, `G1`, `G2`, `Q3a`) appear **84 times**.

## 1. Diagnosis: why the articles feel robotic

### D1. One template stamped on every section of every article

The 2026-11-24 rollout handoff (mine) mandated a fixed rhythm for all 12 projects: `[Reinforced descriptive intro -> diagram -> core walkthrough paragraph + varied bullets -> closing transition naming tables/figures & next-section link -> table -> **In plain terms:** -> figures]` (`20261124-wave66-…/03-implementation-handoff.md:14`). Kimi applied it faithfully, and now every section of every article has the same shape:

- **A bold aphorism opener on every section.** All 7 main sections of 01 open with one (`01/story.yaml:6, 24, 50, 75, 96, 144, 171`). Across the repo, 11 of 14 backgrounds open with a bold question or slogan, and most other sections open with `**The goal is…**` or `**X makes Y checkable.**`. Each one reads as a tweet-sized thesis, then the paragraph under it restates it.
- **A diagram, then three bold-label bullets** (`**Hybrid search (S3):** …`, `**Draft & verify:** …`, `**Outcome (n = 120):** …`, at `01:14-16`). The bullets name components. They do not explain them.
- **A formulaic closing transition** in 7 of 8 sections: "Next, we set the rules each answer must clear ([Objectives →](#sec-objectives))" (`01:18`). Similar sentences appear at `01:36, 62, 84, 138, 186`. 07 has "The bars set the contract. The two public feeds behind the panel are described next" (`07:95-96`), and 09 has "The targets need fixed corpora…" (`09:66-67`). The rail already provides navigation, so these sentences are filler with a link attached.
- **A takeaway card that repeats the numbers above it.** `01:200` restates `0.9302 vs 0.9091`, `28/28`, `0`, `86.7%`, `κ = 0.47` and `0.60`, all of which appear in the paragraph above and in the table.

### D2. Audit detail inside narrative sentences

Each review wave (truthfulness, grade review, fresh-sealed pass) fixed a fact by patching it into the sentence where the fact first appeared. Over time the prose turned into a ledger:

- `01:172` is a single paragraph of about 300 words with **more than 60 code spans**. It holds F1, its bootstrap CI, Δ vs v3, gate G1, precision with its CI, TP/FP, recall with its CI, the FN breakdown, strict accuracy with a Wilson CI, faithfulness with its CI, recall@5, article-level recall, refusals with a Wilson CI, the overlap with v3, the separation from v4, budget stops with a CI, unsupported answers with a CI, and a four-part cost breakdown. No reader can carry that.
- Find-and-replace scars show up in the copy. The results headline reads "Fresh sealed `final_v5` replicates on a fresh sealed set" (`01:171`).
- **Version archaeology lives in the main thread.** Prose carries three test sets (`v3`, `v4` rerun, `v5`), run codes (`R0`, `S3`, `G1`, `G2`, `Q3a`, `judge_v2`) and file paths (`data/golden_final_v5.json`, `reports/final_v3_e2e/`). `repo-conventions.md:35` already says "Present last results only: development history belongs in DESIGN.md". The rule exists, but the patch habit overrode it.
- **Caveats repeat instead of landing once.** The single-family caveat appears 11 times in 01: in background, evaluation (twice), results (three times), conclusions, Limits, key concepts, the card and the short_version. Repeating a caveat does not make it more honest. It makes it noise, and readers learn to skip it.
- **Figure IDs and internal names appear in prose**, for example "The headline table and three charts below (`rerun_comparison`, `failure_taxonomy`, `verify_funnel`)…" (`01:186`) and "`eda_corpus_composition` chart" (`01:84`). Readers see chart titles, not file stems.

### D3. Bullet dumps instead of explanations

The mechanism sections compress cause and effect into labelled bullets. `01:101-104` (training) packs four mechanisms into four bullets. Each bullet then carries its own ablation numbers, so no mechanism gets the "here is the failure, here is the fix, here is how we know" arc that makes an engineering story readable. The real failure stories exist in the repo but sit as asides or in conclusions:

- the citation schema made refusal an invalid output, so unanswerable questions looped to about 33M tokens (`01:208`);
- the first judge missed 86 of 194 claims (`01:154`);
- the test set was read four times and had to be retired (`01:158`).

These are the most engaging material in the article.

### D4. Concrete examples are scarce, and the best ones are unused

01 quotes one real trace, the LM Wind Power question (`01:179`), and it is a trivially easy single-hop success. The sealed `final_v5` traces (`reports/final_v5/question_traces_heldout.json`, committed) contain far better anchors, and the article quotes none of them:

- **Honest refusal:** *"Who is credited with inventing the movable metal type printing press in Mainz during the 15th century?"* The answer is Gutenberg, and the model almost certainly knows it. The page is not in the corpus, so the assistant declined (`verdict: correct`, `abstained: true`).
- **Multi-hop success:** Czech solar feed-in tariffs vs Mojave solar power-purchase agreements. Gold passage at rank 1, one claim accepted unchanged, "both run 20 years", `verdict: correct`.
- **The characteristic miss:** Griffon Aerospace vs Magellan Aerospace. Gold passage at rank 1, but one of two claims was dropped after repair. Support of 1/2 = 0.5 is below `min_support = 0.6` (`verify.py:618-620`), so the assistant abstained and the row counts as an empty answer. This one example explains the 8 empty answers, the recall of 0.8696 and the design philosophy at once.

### D5. Two opposite kinds of robotic prose elsewhere in the portfolio

- **Staccato from writing to the Flesch score (02).** "A replenishment planner must be able to defend the forecast. The model must beat a simple seasonal rule across the full panel. The test must be repeatable. One lucky split is not enough." (`02:26`). Short sentences raise Flesch and drop the connective tissue (because, so, which means) that carries reasoning. Readability research flags exactly this. Formulas reward short sentences even when they lose meaning, and they should be used as a diagnostic, not a target ([AHRQ, Tip 6](https://www.ahrq.gov/talkingquality/resources/writing/tip6.html); [UXmatters](https://www.uxmatters.com/mt/archives/2019/07/readability-formulas-7-reasons-to-avoid-them-and-what-to-do-instead.php)).
- **Dictionary sentences and diagram tours (07, 09).** "RAM is the computer's working memory, and GB means gigabytes." (`07:71`). "Deterministic code gives the same output for the same input." (`09:43`). "A corpus is a document collection." (`09:75`). "Follow both feeds into the row-check box… The next box… The next box…" (`07:115-122`). A first-use definition rule (`repo-conventions.md:38-39`) applied with no judgement produces condescending interruptions. The "every section should carry a visual" warning produces box-by-box narration of diagrams the reader can already see.

### D6. Where the rules encouraged mechanical prose

| Source | Rule | Unintended effect |
|---|---|---|
| `lint_story_language.py:131` | Code spans are stripped before word counts and Flesch | Wrapping numbers and names in backticks hides them from both budgets. The densest paragraphs score as short and readable. |
| `lint_story_language.py:63` | `FIRST_SECTION_WORD_CAP = 150` (hard error) | The hook has no room for a scene, so background becomes diagram + 3 bullets + numbers. 01 background has 22 code spans in 136 counted words. |
| `lint_story_language.py:67` | `FLESCH_MIN = 45` (warning) | Treated as a hard gate (see the next row), which led to staccato splitting. |
| Wave-6.6 handoff §3, §4 | "`lint_story_language.py` 0 errors, **0 warnings**" as acceptance criteria | Soft budgets became hard caps. Writers optimized the number, not the reader. |
| Wave-6.6 handoff §1 | Fixed 8-step rhythm for every section | Copy-pasted feel (D1). |
| `lint_story_language.py` `no-visual` warning | Every section needs a figure or diagram | Diagram tours (D5) and auto-generated diagrams that sections then have to narrate. |
| `repo-conventions.md:89` | "Metrics include units, baseline, and split" | Correct for README tables. Applied to every number in prose, it creates the parenthetical clusters in D2. |
| `repo-conventions.md:38-39` | Define terms at first use | Correct intent. Without a "skip common terms, prefer the glossary link" clause, it produces D5's dictionary sentences. |
| `repo-conventions.md:91` | Avoid em-dash clause joining | Fine in itself. Read as "split into two sentences", it compounds the staccato. A comma, colon or "because" usually works better. |
| `sectionMeta.ts` background subtitle | "why this exists and the headline numbers" | Invites number-loading in the hook. (Nit. No change proposed this round.) |

## 2. Proposed editorial and storytelling standard

### 2.1 Voice and reader promise

**Reader promise:** a curious engineer or hiring manager can read the main thread straight through in about 12 minutes. They come away knowing what problem was solved, how the system works and why it is built that way, what the result is and how far to trust it, and what it would take to use it. A skeptic who opens the tables, captions and collapsed technical details finds every committed number.

**Voice:** a senior engineer explaining their own work to a smart colleague over coffee. The tone is confident, specific and candid about failure. That means:

- **First person, active, past tense for what happened, present tense for what is true.** "I sealed 120 new questions and scored them once." "The verifier drops any claim it cannot trace." (Whether to use "I" or "we" is open question Q3. Today's mix of "we", "our", "the author" and "the owner" is the worst option, and "the owner" leaks repo process.)
- **Plain words first, the technical term second.** "It blends keyword and meaning search (hybrid retrieval)…". Never the reverse.
- **Show the failure that motivated each design choice.** Engineering stories are interesting because something broke.
- **No slogans.** If a sentence would work on a motivational poster ("A score earns trust only when you can inspect the text behind it."), rewrite it as a specific claim or delete it.

### 2.2 Narrative vs. audit detail: two layers, one truth

Every committed number keeps a home in `story.yaml`. What changes is where it lives.

| Layer | Holds | Format rules |
|---|---|---|
| **Narrative prose** (main sections) | The story, mechanisms, worked examples, the headline result, and the 2–4 numbers each section needs to make its point | Round for people (0.93, 87%, 28 of 28) except the headline metric, which appears at full precision with its CI **once** in background and **once** in results. At most one parenthetical per sentence, never nested, never holding more than one number. No run codes after first use (§2.3 rule 4). No file paths, no figure IDs. |
| **Tables** (in-section) | Full-precision values, CIs, comparisons to prior runs, n's | Plain column headers. This is where "units, baseline, and split" apply. |
| **Figure captions** | The exact numbers the chart shows | Already convention (`story.py:121-129`). |
| **Conclusions → `## Limits`** (visible) | Each caveat stated once, completely, with its numbers | One bullet per caveat. No repetition elsewhere beyond a short pointer. |
| **Conclusions → `## Exact numbers`, `## Measured alternatives`, `## Protocol`** (collapsed) | Prior and consumed runs, tuning sweeps, full ledgers, file paths, judge configurations, version history the reader might audit | Dense is fine here. This is the ledger. |
| README / DESIGN.md / full evaluation report | Reproduction, history, alternatives | Unchanged this round. |

**Truth-preservation mechanism (the truth ledger).** Before rewriting, Kimi extracts every numeric token and every backticked identifier from the old `story.yaml`. After rewriting, a scratch script lists any token that no longer appears anywhere in the new `story.yaml`. Each missing token gets a one-line disposition in the execution note: *duplicate*, *moved to README:L*, or *history, already in DESIGN.md:L*. No token disappears without a disposition. `check_headline_numbers.py --check` and `check_short_copy.py --check` must stay green. They check substrings across the whole file, so moving a value from prose into a table or into Exact numbers satisfies them. The script is a scratch tool, not a new repo gate (see Q2 for the advisory lint additions).

### 2.3 Global writing rules (actionable, checkable in review)

1. **Opening sentence.** It is the sentence a person would say first, and it is never a restatement of the section title or subtitle. A bold first line is allowed in **at most 3 of 8 sections** per article, and only when it is a genuine claim the section then earns. Vary the openings across: a concrete scene, a question the reader is already asking, a surprising fact, a failure, a direct answer.
2. **One idea per paragraph, explained in full.** The default shape for a mechanism is **problem → mechanism → example → evidence → consequence**, written as connected sentences. Use bullets only for genuinely parallel items (a list of checks, a list of splits), and give each bullet a *why*, not only a *what*.
3. **Number budget.** A narrative paragraph carries **at most 4 numbers**. If it needs more, it needs a table.
4. **Internal names.** Introduce a run code or version ID **at most once** in the main thread, with a plain name ("the sealed set (`final_v5`)"), and use the plain name after that. Figure IDs and file paths never appear in narrative prose. Refer to a chart by what it shows ("the chart beside this paragraph compares all three runs").
5. **Backticks are for code.** Use them for identifiers, commands, config keys and file names, not for numbers, metric names or emphasis. This follows the Google developer style guide's use of code font for code elements, with emphasis carried by the words themselves ([Code in text](https://developers.google.com/style/code-in-text), [Text formatting](https://developers.google.com/style/text-formatting)). It also lets glossary terms auto-link, which `markdown.tsx` skips inside code spans.
6. **Sentence rhythm.** Mix lengths. Typical sentences run 12–25 words, and a mechanism sentence may run to 35 when the clauses carry causation. Do not split a *because* into two sentences to satisfy a score.
7. **Definitions.** Define a project-specific term once, in a clause, where it is first needed ("recall@5, the share of questions whose correct passage lands in the top five results"). Do not define common computing words (RAM, GB, JSON, schema, corpus). Link the glossary for standard ML terms instead of writing dictionary sentences.
8. **Diagrams and figures.** Introduce each one with a single sentence that says **what it proves**, not where the boxes are. The reader can see the boxes.
9. **Transitions.** Write one only when it carries a reason (a question this section raises that the next one answers). At most 3 per article. Drop "Next, we… ([X →])".
10. **Caveats.** State each caveat **once, fully, where it bites** (usually results), and again in Limits. Anywhere else, use at most a five-word pointer ("single-family, see Limits").
11. **Worked examples.** Every section from `data` onward anchors its point with **at least one real example** quoted from a committed artifact (a trace, a row, a chunk, a config line). The artifact path goes in Exact numbers or Protocol, not in the sentence. Label invented illustrations as illustrations.
12. **History.** Main prose describes the final system and the final result. A prior run appears only when it changes how the reader should interpret the result (for example, "it replicated a score from an older test set"). The old run's numbers go in the table.

### 2.4 Section-by-section narrative jobs (the 8 fixed IDs)

| Section | Reader's question | Narrative job | Recommended shape (vary it) | What does *not* belong |
|---|---|---|---|---|
| `background` | Why should I care, and what happened? | The hook, the stakes and the result in one breath | A concrete scene or failure (2–3 sentences) → what was built (1–2 sentences) → diagram with a one-line caption → the headline result with one CI and the one caveat that matters | Pipeline bullets with numbers, prior runs, run codes |
| `objectives` | What did success mean, and who decided it before looking? | The contract | The naive version and how it fails → each target with *why that threshold* → target-vs-result table | Restating the pipeline; result commentary (save it for results) |
| `data` | What is it made of, and why can I trust it will not drift? | Provenance and splits | What the data is, with a real example item → how it is pinned → the splits and *why there are several* → table | Box-by-box lineage tours |
| `eda` | What did looking at the data change? | Findings that became decisions | Two or three *observation → consequence* paragraphs, at least one of them a surprise | Stats with no consequence attached |
| `training` | How does it work, and why this design and not the obvious one? | The mechanism story | One subsection (`###`) or paragraph per mechanism: problem → fix → example → evidence. Then one paragraph on what did not matter. Then a short code excerpt introduced by a sentence. | Ablation numbers inside every bullet (they go to figure captions and the table) |
| `evaluation` | Why should I believe the score? | The threat model | "Ways this score could lie" → the control for each, with one failure that actually happened → judge table | Results numbers beyond what each control needs |
| `results` | What happened, and how far should I trust it? | The verdict | The direct answer first → behaviours grouped by meaning, each with a real example → the one caveat, stated fully → cost and speed in a sentence → table | Every CI inline; the v3/v4/v5 ledger in prose |
| `conclusions` | What would I reuse, and what is still unproven? | Lessons and honesty | Lessons written as transferable advice ("If you build X, do Y, because Z") → Limits (visible) → Exact numbers / Measured alternatives / Protocol (collapsed) | New results; re-litigating caveats already stated |

### 2.5 The takeaway card

Keep the card. It is a good device, and the renderer already treats it well. Its job changes:

- **Job:** the one or two sentences a non-technical stakeholder would repeat in a meeting. It states the **consequence or decision**, not the measurement.
- **Rules:** at most 2 numbers, no CIs, no version IDs or run codes, no new facts. It must not restate the section's first sentence.
- **Label:** standardize on `**In plain terms:**` (the renderer prefers it, at `StorySection.tsx:22-25`). `**Business summary:**` stays supported for legacy text only.
- **Where:** required in `background`, `results` and `conclusions`. Optional elsewhere. Omit it when the section's final paragraph already lands the point; a card that only echoes is worse than no card. (This needs the lint change in Q2.)

### 2.6 Lint and documentation alignment

**`docs/engineering/repo-conventions.md`** (edits for the pilot handoff):

1. Add a `## Storytelling` subsection after `## Story contract`. It summarizes §2.1–2.5 in about 25 lines and links the full guide `docs/engineering/storytelling-guide.md`, which is written in Step 3 from the approved exemplar.
2. Scope line 89 ("Metrics include units, baseline, and split") explicitly to **tables and README results**, and add: "In story prose, round for people and let the table carry precision."
3. Line 38-39 (first-use definitions): add "Skip common computing terms. Prefer a glossary link to an inline definition. Define project-specific terms in a clause, not a standalone sentence."
4. Line 91 (em-dash): add "Prefer a comma, colon or connective ('because', 'so') to splitting into two sentences."
5. New rule: **lint warnings are advisory and must not appear as acceptance criteria** ("0 warnings") in handoffs. Editorial review by the designer is the quality gate for prose.

**`scripts/lint_story_language.py`** (recommended package, decision Q2):

| Change | From → to | Why |
|---|---|---|
| `FIRST_SECTION_WORD_CAP` (error) | 150 → **220** | Room for a scene, a mechanism sentence and the headline, once numbers stop hiding in backticks |
| `SECTION_WORD_BUDGET` (warning) | 550 → **750 provisional** | Deeper explanations. Backticked tokens now count. |
| `MAIN_THREAD_WORD_BUDGET` (warning) | 2,600 → **3,600 provisional** | About a 12–15 minute read for the flagship |
| Final budgets | — | Set to the approved 01 exemplar's measured values + 10% at Step 3 |
| `FLESCH_MIN` | 45 → **keep 45, advisory only**; skip it for `training` and `evaluation` | It is a diagnostic, not a target (D5). Technical sections legitimately score lower. |
| `no-summary-card` warning | All sections → **only `background`, `results`, `conclusions`** | Cards become optional elsewhere (§2.5) |
| `no-visual` warning | All sections → **remove** | It produced diagram tours. Visuals are an editorial choice. |
| **New** warning `numeric-density` | — | More than 8 numeric tokens per 100 prose words in a main section (counting inside code spans) |
| **New** warning `figure-id-in-prose` | — | A name from the story's `figures:` lists appears in narrative prose outside conclusions' collapsed part |
| **New** warning `long-sentence` | — | A sentence over 45 words, or a sentence with more than 2 parentheticals |
| **New** warning `formulaic-transition` | — | More than 3 `(#sec-…)` links in main-section prose |
| Code-span handling for word counts | Strip → **count backticked words** | Removes the incentive to hide numbers in code spans |

All new checks are **warnings**. Errors stay structural (duplicate keys, card placement, figure cap, changelog phrases, bare "pp", first-section cap). That keeps the lint honest without returning to writing for the formula.

## 3. Project 01 pilot plan and Before → After sample

### 3.1 Section-by-section outline for `projects/01-rag-agent/story.yaml`

| Section | Opening (varied) | Keep | Move out of prose | Deepen with | Real anchor |
|---|---|---|---|---|---|
| `short_version` | — | The headline, refusals, unsupported answers, the cross-family caveat | v3/v4 comparison (to the docs page body and the table) | — | Proposed (250 chars, keeps the strings `0.9302`, `28/28`, `86.7`, `0.47`): *"Cited Q&A over 593 pinned Wikipedia articles. On 120 freshly sealed questions: F1 0.9302 [0.8876, 0.9655], 28/28 out-of-scope questions refused, 0 unsupported answers. A second-family judge agreed 86.7% (kappa 0.47), so the score stays single-family."* |
| `background` | **Scene:** "Ask it who invented the printing press in Mainz, and it will tell you it doesn't know." Then why that is the point. | Pipeline diagram; headline F1 + CI; 28/28; 0 unsupported | v3/v4 numbers, `S3`, `n = 120` label, κ details | One sentence on the core idea: answer only from a fixed library, prove every claim, otherwise decline | Mainz refusal (`final_v5` traces) |
| `objectives` | **The naive version:** an open-web chatbot that sounds sure when it guesses | The targets table (simplify headers: "Sealed set" / "Earlier set") | Prior-run values in cells → keep v3 only where it aids reading | *Why* each threshold: why 60% claim support (with a 2-of-3-claims illustration, labelled as an illustration), why refusal counts as a win, why a 1-cent cap | — |
| `data` | **What's in the library:** five contrasting subjects and why they were chosen to be different | Data registry link; splits table | SHA-256 detail → Protocol | **Why there are four question sets:** the test set "wearing out" story (read four times → retired → a new sealed set). This is the most engaging honesty beat in the article, and today it is buried in evaluation. | One question of each type from the traces: single-hop, multi-hop (Czech/Mojave), unanswerable (Mainz) |
| `eda` | **A finding:** the raw dump is not sorted by topic, so "take the first N pages" would have built the wrong library | Corpus table; figure | `eda_corpus_composition` ID | Observation → consequence for the missing flagship titles (Kimi checks DESIGN.md for a named title; if there is none, keep it general) | — |
| `training` | **A failure:** multi-hop questions failed when one long page took every top slot | Code excerpt (trimmed to the fusion + cap path); three figures | All ablation decimals → figure captions and Exact numbers. `R0`/`S3` named once. | Four `###` mini-stories (title-anchored chunks, keyword + meaning fusion, reranking "buys order, not new hits", the per-page cap), each told as problem → fix → evidence in 2 sentences. Then one paragraph on "what didn't matter": chunk size, larger embedders. | "Boeing 737 MAX" vs "wind turbine capacity factor" (already in the text); Czech/Mojave as the two-page case the cap protects |
| `evaluation` | **A question:** "How could this score lie?" | Judge table; diagram | κ breakdowns, parse-failure counts → Limits. Wilson CIs → table. | Five threats, each with its control: an easy task → chance floors; a sloppy verifier → code checks + the 30/30 hand audit; self-grading → the cross-family judge; a worn-out test set → sealing; runaway loops → budget rails. Tell the **first judge's failure** (missed 86 of 194 claims) as a story. | The 30-claim hand audit; the `judge_v2` rebuild |
| `results` | **The direct answer:** "It held." | Results table (plainer headers); three figures | Per the sample below | Three behaviours, each with a real example; one caveat paragraph; cost and speed in one sentence | Mainz, Czech/Mojave, Griffon/Magellan |
| `conclusions` | **A lesson, not a heading slogan** | Limits (de-duplicated); Exact numbers; Measured alternatives; Protocol; method-comparison links | — (this section *receives* everything moved) | Lessons rewritten as transferable advice. The 33M-token refusal-loop bug becomes the lead lesson ("schema bugs look like reasoning failures"). | The refusal-loop stress run |
| `key_concepts` | — | Six concepts | Version IDs out of the concept text | Rewrite each as one plain sentence in the new voice | — |
| `roadmap`, `figure_captions` | — | Unchanged, except: caption sentences that reference figure IDs or run codes get plain names | — | — | — |

Outside `story.yaml`: changing `short_version` forces `gen_story_short.py`, and `check_short_copy.py --check` requires the new string to appear verbatim in the `README.md` projects row, `docs/projects/index.md`, and the opening blockquote of `docs/projects/01-rag-agent.md`. Those three containment edits are in scope. Any other rewriting of README or docs depends on Q1.

### 3.2 Before → After: `results` (prose only)

**Before** (`01/story.yaml:171-172`, first ~110 of ~300 words in the paragraph):

> **Fresh sealed `final_v5` replicates on a fresh sealed set: F1 `0.9302` (`[0.8876, 0.9655]`), `28/28` refusals, `0` unsupported answers (single-family judge).**
> Scored once on `120` newly sealed questions (`data/golden_final_v5.json`, zero sealed-title overlap), `final_v5` reaches answerable-positive **F1 `0.9302`** (`2,000`-resample bootstrap 95% CI `[0.8876, 0.9655]`, `Δ = +0.0211` vs `final_v3`'s `0.9091`, clearing the pre-set `±0.03` gate G1), precision **`1.0000`** (`[1.0000, 1.0000]`, `TP = 80, FP = 0`), recall **`0.8696`** (`[0.7979, 0.9333]`, `FN = 12`: `8` empty answers, `1` budget stop, `3` correct answers missing a gold-article citation), strict accuracy **`0.9000`** (`108/120`, Wilson `[0.8333, 0.9419]`)… *(continues for ~190 more words, then a second paragraph on `final_v3`, a trace, four dense bullets, a figure-ID transition, the table and a card that repeats six of the numbers)*

**After** (written in "I", pending Q3; the results table stays, with plainer headers; every number removed from prose is already in the table, a caption, Limits or Exact numbers):

> The real test came last. After every design choice was frozen, I wrote 120 new questions, sealed them, checked that none reused an article title from the earlier sets, and ran the assistant on them exactly once. If the earlier score had been an artefact of tuning against a familiar test set, this is where it would have fallen apart.
>
> It held. F1 on the sealed set is **0.9302** (95% bootstrap interval 0.8876 to 0.9655), against 0.9091 on the earlier, now-retired set. Before the run I had written down that anything within 0.03 of the old score would count as a replication, and the gap is 0.021. F1 here treats answerable questions as the positive class. It rewards answering what the library can support and penalises anything other than a clean refusal on what it cannot.
>
> Three behaviours sit behind that single number, and each is worth looking at on its own.
>
> **It refused everything it had no source for.** All 28 out-of-scope questions were declined. One of them shows why this matters: *"Who is credited with inventing the movable metal type printing press in Mainz during the 15th century?"* The underlying model almost certainly knows the answer is Gutenberg. No page among the 593 says so, and the assistant replied that the library held no evidence. An answer you cannot trace to a source is exactly what this system exists to prevent. The earlier set gave 24 of 28. The intervals overlap, so I read the new result as "no worse", not as a proven improvement.
>
> **Nothing it shipped was unsupported.** None of the 120 answers contained a claim the verifier could not trace to a cited passage. Here is a typical multi-hop success. Asked how the contract length of Czech solar feed-in tariffs compares with the power-purchase agreements of Mojave Desert solar plants, search ranked the right passage first, the draft's one claim ("both run for 20 years") passed verification on the first try, and the answer shipped with no repairs.
>
> **When it missed, it missed by staying quiet.** Recall is 0.87: 80 of the 92 answerable questions got a credited answer. In eight of the 12 misses, the assistant declined even though the evidence was there. *"Both Griffon Aerospace and Magellan Aerospace have operational ties to which country, and how many years apart were they founded?"* is typical. Search ranked the right passage first, but one of the draft's two claims failed verification even after a repair. With half its claims supported, below the 60% floor, the assistant declined rather than ship a half-checked answer. One more miss hit the tool budget, and three gave a correct answer that cited the wrong article. None of the twelve was a wrong answer.
>
> **One caveat travels with all of these numbers.** The same model family drafted, verified and graded every answer, and LLM judges are known to favour output that resembles their own. To check this, a model from a different family, run locally, re-graded the sealed run. It matched my hand labels 30 out of 30 during calibration, then agreed with the primary judge on 86.7% of verdicts. Chance-adjusted agreement (Cohen's κ) came out at 0.47, short of the 0.60 bar I set in advance, and 12 of its 16 disagreements were on multi-hop questions. Until a cross-family judge clears that bar, 0.9302 stands as a single-family result.
>
> The run was also cheap and quick: $1.39 in total at public rates, under a cent per question for answering and verifying, with a median answer time of 11.5 seconds.
>
> The table sets the sealed run beside the retired one. The charts alongside compare all three 120-question runs, classify every row of the earlier run, and follow each claim through the verification funnel.
>
> *[results table]*
>
> **In plain terms:** On questions written after the design was frozen, the assistant got 80 of 92 answerable questions right, turned down every question it had no source for, and never shipped an unchecked claim. What is still open is independence, not accuracy: a judge from a different model family still has to confirm the score.

**Where each removed number goes:**

- **Results table:** precision, its CI and TP/FP; recall's CI; strict accuracy and its Wilson CI; faithfulness; gold-chunk and article recall@5; refusal and unsupported Wilson CIs; the cost split; p95 latency.
- **`## Limits`:** κ on the answered subset (0.00); the 6 parse failures across 5 rows; cross-family F1 0.8205.
- **`## Exact numbers`:** v3 TP/FP/FN/TN; the full v3 and v5 claim funnels; slice counts; the v4-rerun ledger; file paths.
- **`rerun_comparison` caption:** v4-rerun F1 and its stops, which the caption already carries.

All three traces are verified against `reports/final_v5/question_traces_heldout.json`. The Griffon abstention mechanism is verified against `verify.py:614-620`, where the support fraction of 1/2 is below 0.6 and the answer abstains. "LLM judges favour their own family" is the Wataoka et al. reference already cited in Limits.

## 4. Iterative approval loop and rollout plan (1 → 14)

**Step 0: housekeeping (owner, before the pilot; Q4).** Land the 1-line image-retention cron fix (POST-EXEC-REVIEW F1; deadline Monday 2026-12-14, 04:32 host time), the uncommitted `POST-EXEC-REVIEW.md`, and the `CONSOLIDATED.md` edit as their own commits. This round then starts from a clean tree.

**Step 1: approve the standard.** The owner approves §2 and §3.1 (status → `approved`) and answers Q1–Q4. I then write `03-implementation-handoff.md` covering:

- (a) the lint package and `repo-conventions.md` edits;
- (b) the truth-ledger scratch procedure;
- (c) the 01 port and the gates.

**Step 2: pilot iterations on 01, until the owner explicitly approves.**

1. **Draft.** I write the full 01 prose, all 8 sections plus `short_version` and `key_concepts`, as `pilot-01-draft-vN.md` in this folder. Writing the prose is the editorial work, and keeping it in a design file stays inside my lane.
2. **Owner read.** The owner marks the draft up: keep, cut, too dense, too casual, more depth here.
3. **Revise.** I revise and bump to vN+1. The owner and I repeat steps 2–3 until the prose is approved.
4. **Port and gate.** Kimi ports the approved draft into `story.yaml`. Kimi then runs the truth ledger and the gates (below), and posts rendered screenshots (desktop and mobile).
5. **Review.** I review the port against the draft and the ledger in `collaboration/reviews/…/04-review-response.md`. The owner gives final approval on the rendered page, not the YAML.

**Approval rubric** (pass/fail per item, used by the owner and by my review):

1. The opening makes you want to read on.
2. Each mechanism is explained as problem → fix → evidence.
3. Each section from `data` onward has a real example.
4. No narrative paragraph has more than 4 numbers.
5. Each caveat is stated once, fully, where it bites.
6. Each card adds a consequence rather than repeating the paragraph.
7. Every number is accounted for in the truth ledger.

**Step 3: codify and roll out.**

1. **Codify.** I write `docs/engineering/storytelling-guide.md` from the approved exemplar: the rules in §2, quoted good and bad pairs from 01, and per-section templates shown as *options*, not one mandated rhythm. Kimi sets the final lint budgets from 01's measured values + 10%.
2. **Roll out in three batches,** each with the same draft → owner skim → port → gate → my editorial review loop:

| Batch | Projects | Why this grouping |
|---|---|---|
| B1 | **02, 07, 09** | One article per failure mode outside 01: staccato (02), dictionary sentences and diagram tours (07), headline-stuffed openers (09). This stress-tests the guide before scale. Guide adjustments land after B1. |
| B2 | 03, 04, 05, 06, 15 | Classical ML and decision-making stories |
| B3 | 08, 10, 11, 12, 13 | Systems and infrastructure stories |

For the batches, Kimi drafts directly in `story.yaml` from the guide and I do a line-level editorial review. The owner skims each batch on the rendered site. If B1 drafts from Kimi need heavy rewriting, I switch to drafting B2/B3 in design files, as in the pilot.

**Gates per iteration and batch** (all must pass; lint warnings are read, not treated as failures):

```bash
uv run python scripts/lint_story_language.py        # 0 errors
uv run python scripts/check_headline_numbers.py --check
uv run python scripts/gen_story_short.py && uv run python scripts/gen_story_short.py --check
uv run python scripts/check_short_copy.py --check
uv run python scripts/check_diagram_fences.py
uv run python scripts/check_docs.py
uv run mkdocs build --strict
(cd apps/showcase-web && npm test && npm run build)
```

Plus the truth-ledger disposition list, rendered screenshots, and my editorial review against the rubric.

## Goals and non-goals

Goals:

- Articles that read as engaging, human engineering stories with deeper explanations and real examples.
- 100% of committed numbers and caveats preserved, relocated to tables, captions, Limits or collapsed Exact numbers.
- Lint and conventions that reward clarity instead of formula-fitting.

Non-goals:

- No new experiments, metrics or claims.
- No renderer or schema changes. The 8 section IDs, the card mechanics and the conclusions split all stay. A per-section collapsed "evidence drawer" in `StorySection.tsx` is a deliberate deferred option, revisited only if the pilot shows that tables, captions and Exact numbers cannot hold the ledger.
- No roadmap rewrite.
- No root `README.md` rewrite beyond the `short_version` containment edit. (Q1 resolved as full scope: `docs/projects/*.md` pages are rewritten in the same voice.)

## Constraints

- **Repository conventions:** truth in copy (`repo-conventions.md:31-40`); generated copy only via `gen_story_short.py`; `check_headline_numbers.py` substring claims on `story.yaml` for 01 (`0.9091`, `0.946`, `28/30`, `95.9`, `0.92`, `0.9302`, `28/28`, `86.7`, `0.47`); `short_version` ≤ 280 characters.
- **Compatibility:** the card marker must open the final paragraph, at most one marker per section, and `## Exact numbers` / `## Limits` keep their exact spelling. The renderer depends on all of these.
- **Process:** no git mutations by agents; no paid calls; Claude writes only under `collaboration/` (and `docs/engineering/storytelling-guide.md` only if the owner assigns it in Step 3).

## Acceptance criteria (for the round)

- [ ] The owner explicitly approves the rendered 01 page as the gold-standard exemplar.
- [ ] All 14 `story.yaml` files pass the gates above. Each has a truth-ledger disposition list with zero unexplained drops.
- [ ] Each article meets the approval rubric in my review, and the owner signs off per batch.
- [ ] `repo-conventions.md` and `storytelling-guide.md` describe the standard. The lint carries the approved budgets and advisory checks.

## Rollback and failure behavior

- **Failure modes:**
  - A number is silently lost. Guarded by the truth ledger and `check_headline_numbers`.
  - Prose drifts casual or imprecise. Guarded by the rubric and the owner read.
  - A batch regresses on rendered layout. Guarded by screenshot review and `npm test/build`.
- **Rollback:** each project's rewrite is one file plus its generated copy, committed per batch, so `git revert` of a batch commit restores it. The lint package is a separate commit.

## 5. Open questions for the owner

1. **Q1. Scope.**
   - **(a, recommended)** `story.yaml` only, plus the forced `short_version` containment edits in `README.md`, `docs/projects/index.md` and `docs/projects/NN.md`.
   - **(b)** Also rewrite the `docs/projects/*.md` opening paragraphs in the same voice.

   Option (b) roughly doubles the per-batch surface. I recommend (a) now and (b) as a follow-up round.
2. **Q2. Lint package.** Do you approve the §2.6 changes? In summary: first-section cap 150 → 220, provisional soft budgets 750/3,600 (finalized from the 01 exemplar), Flesch advisory only, cards required only in 3 sections, the `no-visual` warning removed, backticked words counted, and four new advisory warnings. **Recommended: yes, landed before pilot iteration 1**, so the 01 draft is not written against the old incentives.
3. **Q3. Voice.**
   - **(a, recommended)** "I": honest for a single-author portfolio, more engaging, and consistent with the app's own "I couldn't find…" copy.
   - **(b)** "we": conventional engineering-blog voice.

   Either way, "the owner" and "the author" leave public prose.
4. **Q4. Sequencing.** Land the F1 cron fix and the pending review files (`POST-EXEC-REVIEW.md`, `CONSOLIDATED.md`) as separate commits **before** the pilot starts? **Recommended: yes.** The cron deadline is Monday 2026-12-14, 04:32 host time, and a clean tree keeps the storytelling diffs reviewable.

## Sources

- AHRQ, *Tip 6. Use Caution With Readability Formulas for Quality Reports*: https://www.ahrq.gov/talkingquality/resources/writing/tip6.html
- UXmatters, *Readability Formulas: 7 Reasons to Avoid Them and What to Do Instead* (2019): https://www.uxmatters.com/mt/archives/2019/07/readability-formulas-7-reasons-to-avoid-them-and-what-to-do-instead.php
- Google developer documentation style guide, *Code in text*: https://developers.google.com/style/code-in-text, and *Text-formatting summary*: https://developers.google.com/style/text-formatting
