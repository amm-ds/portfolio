# Storytelling guide for case studies

This guide covers the prose in `projects/*/story.yaml` and `docs/projects/*.md`.
It turns the approved `01-rag-agent` rewrite (commit `31fb55d5`) into rules that
apply to every case study. `repo-conventions.md` § Storytelling is the short
version. This page is the full standard, and editorial review is checked
against it.

Truth in copy does not change. Every committed number, interval and caveat
stays in the article. What this guide changes is where each one lives and how
the story around it is told.

## 1. Reader promise and voice

**Reader promise.** A curious engineer or hiring manager can read the main
thread straight through in about 12 to 15 minutes. They come away knowing what
problem was solved, how the system works, why it is built this way, what the
result is, how far to trust it, and what it would take to reuse it. A skeptic
who opens the tables, captions, Limits and the collapsed technical details finds
every committed number.

**Voice.** Crisp, active, **system-led technical prose** — a senior engineer
presenting a well-documented system to a smart colleague:

- **System-led default, sparing first-person.** Lead sentences with the system,
  dataset, baseline, or rule ("The pipeline indexes 593 Wikipedia pages…", "The
  verifier drops any claim it cannot trace."). Reserve first-person **"I"** for
  genuine engineering judgment calls, honest bug admissions, and transferable
  lessons in `conclusions` (target **≤ 14 uses** across the 7 main sections;
  never overuse *"my model"*, *"my assistant"*, *"my rule"*). Never use "we",
  "our", "the owner", "the author", or "author-reported".
- **Scannable hierarchy.** Use **bold** on key metrics, design choices, and
  bullet lead-ins, paired with concise key-point bullet lists and **2–5 inline
  semantic tags per section** (`[[DATA]]`, `[[GOAL]]`, `[[APPROACH]]`,
  `[[FINDING]]`, `[[RESULT]]`, `[[PASS]]`, `[[MISS]]`, `[[CAVEAT]]`, `[[FIX]]`,
  `[[CONTROL]]`). Tags render as compact monospace pills in the showcase UI and
  strip cleanly in lint.
- **Plain words first, the term second.** "It blends keyword and meaning
  search (hybrid retrieval)", not the other way round.
- **No slogans.** If a sentence would fit on a poster ("A score earns trust
  only when you can inspect the text behind it"), rewrite it as a specific
  claim or delete it.

## 2. The core rhythm: failure → fix → example → evidence

Engineering stories are interesting because something broke. Every mechanism,
and every design choice that needs a defence, is told in four beats written as
connected sentences:

1. **Failure:** what went wrong, or what the obvious approach gets wrong.
2. **Fix:** what I built, and why it addresses that failure.
3. **Concrete example:** a real item from a committed artifact, such as a
   trace, a row, a series or a config line. Mark an invented illustration as
   one ("As an illustration, …").
4. **Evidence:** the one or two numbers that show it worked, and how sure I am.

From `01-rag-agent` (`training`), with the beats labelled:

> *[Failure]* Early on, multi-hop questions failed in a way that looked like a
> reasoning problem and was really a search problem. One long, popular page
> would match the question well enough to fill every top slot, and the second
> page the answer needed never reached the model. …
>
> *[Fix]* This is the step that fixes the opening failure. Capping results at
> two chunks per article forces the shortlist to include other pages, which is
> exactly what a two-page question needs. *[Example]* The Czech and Mojave
> question is the kind it protects: one fact sits in an article on solar
> subsidies, the other in an article on Mojave solar plants, and the answer
> needs both. *[Evidence]* On the 92 answerable questions of the earlier final
> set, the full retriever put the correct passage in the top five for 87,
> against 85 for the baseline, with the gain concentrated in multi-hop
> questions. The intervals overlap, so this is a consistent edge rather than a
> proven one.

The evidence beat ends by saying how far the reader can trust it. That honesty
is part of the rhythm, not a caveat bolted on later.

## 3. Two layers, one truth

| Layer | Holds | Format rules |
|---|---|---|
| **Narrative prose** (the 7 main sections) | The story, mechanisms, worked examples, the headline result, and the few numbers each paragraph needs to make its point | At most 4 numbers per paragraph, rounded for people (0.87, 87%, 80 of 92). The headline metric appears at full precision with its interval **once in `background` and once in `results`**, and those two paragraphs are the only ones allowed past 4. At most one parenthetical per sentence, never nested. No file paths, no figure IDs, and no run code after its first mention. |
| **In-section tables** | Full-precision values, intervals, n's, comparisons with earlier runs | Plain column headers ("Sealed set", "Earlier set (retired)"). This is where "units, baseline and split" apply. |
| **Figure captions** | The exact numbers each chart shows | One or two sentences. Plain names, not run codes, where possible. |
| **`## Limits`** (visible, in `conclusions`) | Each caveat stated once, completely, with its numbers | One bullet per caveat. Dense is acceptable here. |
| **`## Exact numbers`, `## Measured alternatives`, `## Protocol`** (collapsed) | Superseded and consumed runs, sweeps, full ledgers, file paths, judge configurations, artifact paths for every quoted example | Dense is fine. This is the audit ledger. |
| **`docs/projects/<id>.md`** | The same story at reference depth, all committed tables and figures, and a "Development history" section | See § 8. |

**Truth ledger.** Before a rewrite, extract every numeric token and every
backticked span from the old `story.yaml` and the old docs page. After the
rewrite, list each token that no longer appears anywhere in the new file. Every
missing token gets a one-line disposition: *duplicate*, *moved to
README.md:L*, *history, already in DESIGN.md:L*, or *formatting variant* (for
example `->` became `→`). No token disappears without a disposition. § 10.2
describes the procedure.

## 4. The 12 writing rules

Each rule can be checked in review. "Check" says how.

1. **Openings & framing.** `background` always opens by clearly introducing
   what the project builds, what dataset/domain it tackles, and what it aims to
   prove — never by dropping into a micro-anecdote or rerun quirk before
   context. Follow with 3–4 compact tagged overview bullets (`[[DATA]]`,
   `[[GOAL]]`, `[[APPROACH]]`, `[[RESULT]]` / `[[CAVEAT]]`). Other sections
   open directly on their job without restating the section title.
2. **Scannable structure (bullets, bold, and inline tags).** Break up long
   walls of prose. Use concise **key-point bullet lists** whenever presenting
   parallel targets, splits, EDA findings, model/ablation rungs, controls, or
   verdicts. Give each bullet a **bold lead** (and an inline `[[TAG]]` where it
   clarifies role), plus a *why* as well as a *what*. Use **bold** sparingly
   inside paragraphs on key metrics, turning points, and decisions. Mechanisms
   still follow § 2 (*failure → fix → example → evidence*).
3. **Number budget.** A narrative paragraph carries at most 4 numbers; if it
   needs more, it needs a table. The only exceptions are the two headline
   paragraphs (§ 3). Digits inside names ("MAG-24", "Boeing 737 MAX") are not
   quantities. *Check:* count per paragraph.
4. **Internal names.** Introduce a run code or version ID at most once in the
   main thread, with a plain name ("the sealed set (`final_v5`)"), and use the
   plain name afterwards. Figure IDs and file paths never appear in narrative
   prose. Refer to a chart by what it shows. *Check:* `figure-id-in-prose`
   lint, plus a grep for the story's run codes.
5. **Backticks are for code.** Use them for identifiers, commands, config keys
   and file names, never for numbers, metric names or emphasis. Glossary terms
   do not auto-link inside code spans. *Check:* there are almost no code
   spans in main-section prose (01 has 5 across 7 sections).
6. **Sentence rhythm.** Mix sentence lengths. Most sentences run 12 to 25
   words, and a sentence carrying cause and effect may run to 35. Never split a
   *because* into two sentences to please a readability score. Prefer a comma,
   colon or connective ("because", "so", "which means") to an em dash.
   *Check:* `long-sentence` lint (over 45 words), and read the paragraph aloud
   for staccato.
7. **Definitions.** Define a project-specific term once, in a clause, where it
   is first needed ("recall@5, the share of questions whose correct passage
   lands in the top five results"). Do not define common computing words such
   as RAM, GB, JSON, schema, corpus or Parquet. Link the glossary for standard
   ML terms. *Check:* no standalone "X is Y" or "X means Y" sentence for a
   common term.
8. **Diagrams and figures.** Introduce each one in a single sentence that says
   **what it proves**, not where its boxes are. *Check:* no "follow the arrow",
   "in the next box", "on the left" tours.
9. **Transitions.** Write a transition only when it carries a reason, such as a
   question this section raises that a later one answers. Use at most 3 per
   article. Never close a section with "Next, we…" plus a link to the next
   section's anchor, because the
   rail already handles navigation. *Check:* `formulaic-transition` lint.
10. **Caveats.** State each caveat **once, fully, where it bites** (usually
    `results`), and again in Limits. Anywhere else, use a pointer of five words
    or fewer, such as "single-family, see Limits". *Check:* count each
    caveat's appearances (01's single-family caveat went from 11 to 5).
11. **Worked examples.** Every section from `data` onward anchors its point in
    at least one real example quoted from a committed artifact. The artifact
    path goes in Exact numbers or Protocol, not in the sentence. *Check:* each
    section names its example, and Protocol names its source file.
12. **History.** Main prose describes the final system and the final result. An
    earlier run appears only when it changes how the reader should read the
    result ("it replicated a score from an older test set"). The earlier run's
    numbers go in the table, in Exact numbers, and in the docs page's
    Development history. *Check:* no version ledger in prose.

## 5. Good vs bad, from `01-rag-agent`

Each "Bad" quote comes from the article before the rewrite (`8f5c4539`). Each
"Good" quote comes from the approved rewrite (`31fb55d5`).

**Opening (rules 1, 3, 4, 5).**

> **Bad.** **When every answer carries a citation, what can still go wrong?**
> A model can misread a source or stitch two facts into a false bridge. This
> assistant answers from `593` pinned Wikipedia pages… *(followed by three
> bold-label bullets, one of which reads)* **Outcome (`n = 120`):** `final_v5`
> replicates on a fresh sealed set at `F1 0.9302 [0.8876, 0.9655]` (`28/28`
> refusals, `0` unsupported, `1` budget stop; `v3`: `0.9091`; `v4` rerun:
> `0.8466`)…

> **Good.** Ask my assistant who invented the printing press in Mainz, and it
> will tell you it has no evidence. The model behind it almost certainly knows
> the answer is Gutenberg. It declines anyway, because none of the 593 Wikipedia
> pages it may read says so. That refusal is the design working.

*Why it works:* a concrete scene with a small paradox, no numbers except the
library size, and a last sentence that tells the reader how to read the rest.

**Mechanism (rules 2, 3, 4).**

> **Bad.** **Per-article diversity cap:** Limiting results to 2 chunks per page
> prevents one popular entry from crowding out the second source needed for
> multi-hop synthesis. On 92 answerable final rows, `recall@5` was `0.9239` for
> R0 and `0.9457` for S3 (`85→87 of 92`; Wilson intervals overlap; multi-hop
> `0.7917` to `0.8333`), and `all-articles@5` … led on all four dev splits.

> **Good.** The "At most two passages per page" mini-story quoted in § 2.

*Why it works:* the bad version names the component and dumps its ablation.
The good version tells the failure that made the component necessary, shows the
question it protects, and ends with the evidence and its uncertainty. The exact
decimals moved to Measured alternatives.

**Results (rules 3, 10, 11, 12).**

> **Bad.** Scored once on `120` newly sealed questions
> (`data/golden_final_v5.json`, zero sealed-title overlap), `final_v5` reaches
> answerable-positive **F1 `0.9302`** (`2,000`-resample bootstrap 95% CI
> `[0.8876, 0.9655]`, `Δ = +0.0211` vs `final_v3`'s `0.9091`, clearing the
> pre-set `±0.03` gate G1), precision **`1.0000`** (`[1.0000, 1.0000]`,
> `TP = 80, FP = 0`), recall **`0.8696`** … *(about 190 more words)*

> **Good.** The score held. On the sealed set, scored once after every design
> choice was frozen, F1 is **0.9302** (95% bootstrap interval 0.8876 to
> 0.9655), against 0.9091 on the earlier, retired set. Before the run I wrote
> down that anything within 0.03 of the old score would count as a
> replication. The gap is 0.021, so by that rule, set in advance, the result
> replicates on a fresh sealed set.
>
> … **When it missed, it missed by staying quiet.** Recall is 0.87: of the 92
> answerable questions, 80 got a correct answer citing the right article. None
> of the misses was a wrong answer.

*Why it works:* a direct answer first, then behaviours grouped by meaning, each
with a real trace (the Mainz refusal, Czech/Mojave, Griffon/Magellan). The full
ledger lives in the results table directly below the prose.

**Takeaway card (§ 7).**

> **Bad.** **In plain terms:** The assistant answers from checked Wikipedia
> passages and says "I don't know" when proof is missing: 0 unsupported answers
> in `final_v5` (1 in `v3`, 2 in `v4`).

> **Good.** **In plain terms:** Every claim this assistant makes can be traced
> to a page, and when it cannot back an answer, it says so. Independent
> confirmation of its grades is still open.

*Why it works:* a consequence a stakeholder would repeat in a meeting, plus the
one open question. No version ledger and no run codes.

**Transition (rule 9).**

> **Bad.** Next, we set the rules each answer must clear (Objectives →).
> *(In the source, "Objectives →" was a link to the next section's anchor.)*

> **Good.** This control exists because the failure happened, at a cost of
> millions of tokens; the conclusions tell that story.

*Why it works:* the forward reference gives the reader a reason to keep going.

## 6. Section-by-section narrative jobs

The 8 section IDs are fixed. The shape inside each one is not. Each article
picks its own openings from the options below, and no two adjacent sections
should open with the same move.

| Section | Reader's question | Narrative job | Opening options (vary them) | Keep out |
|---|---|---|---|---|
| `background` (≤ 280 words, hard cap) | What is this project, what data does it use, and what did it achieve? | Clear top-down intro (project, data, goal) + 3–4 tagged key-point bullets + architecture diagram + headline result & main caveat | Plain 2–3 sentence project/problem/dataset framing, followed by `[[DATA]]` / `[[GOAL]]` / `[[APPROACH]]` / `[[RESULT]]` bullets | Cold-open puzzles before context, raw run codes, version ledgers |
| `objectives` | What did success mean, and who fixed it before looking? | The contract | The naive approach and how it fails (01: the confident web chatbot) · the decision the system supports · the threshold that was hardest to choose | Restating the pipeline, commentary on results |
| `data` | What is it made of, and why won't it drift? | Provenance and splits | What the data is, with a real item of each kind · why there are several splits (01: the test set that wore out) · the one property that makes the data hard | Box-by-box lineage tours, defining common words |
| `eda` | What did looking at the data change? | Findings that became decisions | A finding that changed the plan (01: the dump is not sorted by topic) · a surprise · a number that set a design limit | Statistics with no consequence attached |
| `training` | How does it work, and why this design? | The mechanism story | A failure (01: one page hogs every slot) · the obvious design and why it lost · the one trick that mattered | Ablation decimals inside every bullet (they go to captions and Measured alternatives) |
| `evaluation` | Why should I believe the score? | The threat model | A question (01: "How could this score lie?") · a failure of the measurement itself · the control that cost the most | Results numbers beyond what each control needs |
| `results` | What happened, and how far should I trust it? | The verdict | A direct answer (01: "The score held.") · the decision it supports · the surprise in the result | Every interval inline, the version ledger in prose |
| `conclusions` | What would I reuse, and what is still unproven? | Lessons and honesty | A lesson led by its story (01: the 33M-token refusal-loop bug) · the decision I would make again · the mistake I would not repeat | New results, re-arguing caveats already stated |

**Recommended inner shapes.** These are defaults, not templates.

- **`background`:** 2–3 plain sentences introducing the project, dataset/domain,
  and goal; 3–4 tagged, bold-lead overview bullets (`[[DATA]]`, `[[GOAL]]`,
  `[[APPROACH]]`, `[[RESULT]]` / `[[CAVEAT]]`, carrying the headline with its
  interval and main caveat); the diagram with a one-line caption; then the
  `**In plain terms:**` card.
- **`objectives`:** the naive approach, then each target with *why that
  threshold*, then a target-vs-result table.
- **`training`:** one `###` subsection or paragraph per mechanism in the § 2
  rhythm, then "What did not matter", then a short code excerpt introduced by
  a sentence.
- **`evaluation`:** one paragraph per way the score could mislead, each paired
  with its control, telling at least one failure that actually happened.
- **`results`:** the direct answer, two or three behaviours each with a real
  example, the caveat stated fully once, cost and speed in a sentence, a table
  lead-in, the table, then the card.
- **`conclusions`:** `## What I would reuse` (lessons written as transferable
  advice: "If you build X, do Y, because Z"), `## Limits`, a single sentence
  pointing to the chart and the full report, `## Exact numbers`,
  `## Measured alternatives`, `## Protocol`, then the card.

The renderer depends on these headings, and their spelling is fixed: `## Limits`
and `## Exact numbers`. Everything from `## Exact numbers` onward collapses,
and `## Limits` is lifted back into view.

## 7. Takeaway cards

- **Job:** the one or two sentences a non-technical stakeholder would repeat. A
  card states the **consequence or decision**, not the measurement.
- **Rules:** at most 2 numbers. No intervals, run codes or file paths, no new
  facts, and it never restates the section's first sentence.
- **Label:** `**In plain terms:**`. It must open the section's final
  paragraph, and a section has at most one card (lint error otherwise).
- **Where:** required in `background`, `results` and `conclusions`. Elsewhere,
  add one only when it adds something. A card that only echoes the paragraph is
  worse than no card (01 has cards in 4 of 8 sections).

## 8. Aligning `docs/projects/<id>.md`

The docs page tells the same story at reference depth. It is denser than the
story, but it keeps the same voice and opens the same way.

1. **Opening blockquote.** The first blockquote line is the new
   `short_version`, word for word (`check_short_copy.py`). Keep the blockquote's
   "Case study source… on GitHub →" link line, and any extra blockquote lines
   that are still true.
2. **Same opening scene, same voice.** The first prose paragraphs after the
   header retell the `background` scene in "I". Nothing in that opening uses a
   run code, a file path or a code span.
3. **Preserve every committed table row and every figure.** Keep table rows and
   Markdown image lines byte-identical. A row that is factually wrong is
   flagged for an owner decision, never silently edited. Add a one-line "what
   this chart shows" lead-in above each figure.
4. **Results lead.** `## Key results` opens with the direct answer and the
   behaviours behind it, then the table. A caveat appears once in Key results
   and once in Limits.
5. **Development history.** Superseded runs, earlier question sets and older
   configurations go under `## Development history`. Open that section with a
   sentence warning that its numbers use different denominators and must not
   be combined with the final results. Keep those tables intact.
6. **Headings and anchors.** Before renaming a heading, grep the repository
   for inbound `#anchor` links. `check_docs.py` fails on broken anchors.
7. **Limits match.** The docs page's Limits make the same claims as the story's
   Limits. They may be shorter, but they never contradict it.
8. **Headline surfaces.** Where `check_headline_numbers.py` lists the docs page
   as a surface (01, 04 and 15 today), every protected string must still appear
   on it.
9. **Containment edits elsewhere.** If `short_version` changes, replace its text,
   and nothing else, in the root `README.md` projects row (keep the
   `<br>Stack: …` tail) and in `docs/projects/index.md` (keep the
   `<br>Pinned: …` tail). Then run `uv run python scripts/gen_story_short.py`.

## 9. Diagrams, figures and code excerpts

- `background` must keep the project's hand-built React Flow diagram
  (`NN-…` spec). `apps/showcase-web/src/__tests__/diagramSpecs.test.ts`
  enforces this.
- **Fact-check every diagram you keep.** Diagram node labels are copy. An
  `auto-…` fence whose labels describe a superseded run is removed from the
  story (01 precedent: three stale `auto-01-rag-agent-*` fences were dropped).
  A stale hand-built background spec is fixed in code before the story ships,
  because it cannot be dropped.
- Never use the same diagram fence in two sections.
- Code excerpts are short (about 25 lines or fewer), show the decision the
  section explains, and are introduced by a sentence saying what to look for.
  They end with a source link.

## 10. Editorial gate

### 10.1 Approval rubric (pass/fail per item)

| # | Item | Pass when |
|---|---|---|
| 1 | `background` introduces the project clearly and invites scanning | `background` clearly introduces the project, data, and objective in plain prose before any quirk/twist, followed by 3–4 tagged, bold-lead overview bullets. |
| 2 | Scannable formatting with balanced voice | Every major section uses structured key points (bullets + bold highlights + 2–5 `[[TAG]]` pills), and main prose is system-led with sparing first-person (≤ 14 `I`/`my` uses). |
| 3 | Each section from `data` onward has a real example | The example is quoted from a committed artifact, its source is named in Protocol, and invented illustrations are labelled. |
| 4 | No narrative paragraph has more than 4 numbers | The two headline paragraphs are the only exceptions. |
| 5 | Each caveat is stated once, fully, where it bites | The caveat appears fully in `results` (or where it bites) and in Limits, with only short pointers elsewhere. |
| 6 | Each card adds a consequence rather than repeating the paragraph | At most 2 numbers per card, no intervals or run codes, and no restatement of the opening. |
| 7 | Every number is accounted for in the truth ledger | Zero unexplained drops (§ 10.2). |

### 10.2 Truth-ledger check

Run this as a scratch script, not as a repository gate:

1. Extract numeric tokens (`\d[\d,]*(\.\d+)?`, including signed and U+2212
   forms) and backticked spans from the **old** `story.yaml` and the old docs
   page.
2. Search for each one in the **new** file. List the misses.
3. Give each miss a disposition (§ 3).
4. Separately list **claims changed on purpose** (corrections, softened
   wording), **values added from committed artifacts** (with paths), and
   **diagram fences removed or kept**, each with a reason.
5. Confirm that every `check_headline_numbers.py` string for the project is
   present on each surface it lists. Several are format-sensitive, such as
   U+2212 minus signs, ASCII `-1.86`, `×19.2`, and the backticked
   `` `23.6%` to `41.6%` ``.

### 10.3 Gates

```bash
uv run python scripts/lint_story_language.py        # 0 errors; warnings are read, not failed
uv run python scripts/check_headline_numbers.py --check
uv run python scripts/gen_story_short.py && uv run python scripts/gen_story_short.py --check
uv run python scripts/check_short_copy.py --check
uv run python scripts/check_diagram_fences.py
uv run python scripts/check_docs.py
uv run mkdocs build --strict
(cd apps/showcase-web && npm test && npm run build)
```

Lint warnings are advisory. Never make "0 warnings" an acceptance criterion.
Prose is approved by editorial review against § 10.1, on the rendered page.

## 11. Lint budgets (calibrated from `01-rag-agent` + 10%)

Measured on the committed 01 rewrite with the live `lint_story_language.py`
parser (backticked words counted):

| Section | Words | Numeric tokens per 100 prose words | Longest sentence |
|---|---:|---:|---:|
| `background` | 214 | 3.3 | 37 |
| `objectives` | 482 | 1.0 | 31 |
| `data` | 577 | 1.0 | 48 (a quoted question) |
| `eda` | 267 | 1.2 | 37 |
| `training` | 630 | 2.4 | 38 |
| `evaluation` | 581 | 2.1 | 38 |
| `results` | 1,094 | 3.6 | 39 |
| **Main thread** | **3,845** | | |

Recommended final settings:

| Setting | Before | Recommended | Basis |
|---|---|---|---|
| `FIRST_SECTION_WORD_CAP` (error) | 220 | **220, unchanged** | 01 uses 214. A hard cap is not loosened beyond need. |
| `SECTION_WORD_BUDGET` (warning, default) | 750 | **700** | Largest non-results section (`training` 630) + 10% = 693, rounded |
| Per-section override for `results` (new) | — | **1,200** | `results` 1,094 + 10% = 1,203, rounded |
| `MAIN_THREAD_WORD_BUDGET` (warning) | 3,600 | **4,200** | 3,845 + 10% = 4,230, rounded down |
| `NUMERIC_DENSITY_MAX_PER_100` (warning) | 8.0 | **4.0** | Densest 01 section (`results` 3.6) + 10% = 3.96. Matches rule 3. |
| `LONG_SENTENCE_WORDS` (warning) | 45 | **45, unchanged** | 01's longest non-quoted sentence is 39 |
| `MAX_SECTION_LINKS_MAIN` (warning) | 3 | **3, unchanged** | Rule 9. 01 uses 0. |
| `FLESCH_MIN` (advisory) | 45 | **45, unchanged**, still skipped for `training` and `evaluation` | 01 scores 58–75. A diagnostic, not a target. |
| New `bold-openers` warning | — | **More than 3 main sections open with `**`** | Rule 1. 01 has 0. |
| New `plural-voice` warning | — | **"we", "our", "us", "the owner", "the author" or "author-reported" in main-section prose** | § 1 |
| New `card-numbers` warning | — | **A card with more than 2 numeric tokens** | § 7 |

These budgets describe the flagship, which has the most material. They are
ceilings, not targets: a smaller project should come in well under them. All of
these checks are warnings. Errors stay structural.
