# Storytelling & Language Redesign v2 — Review and Rollout Plan (All Projects)

Status: approved by owner (2026-12-17) · Date: 2026-12-17 · Scope: all 14 existing case studies (`01`–`13`, `15`) + upcoming (`14`, `16`), renderer, guide, and linter.

## 1. Diagnosis: why the current case studies feel off

Auditing all 14 committed `projects/*/story.yaml` files against the live showcase layout revealed five structural issues caused directly by the v1 rules in `docs/engineering/storytelling-guide.md`:

| Issue | Measured evidence across `01`–`13`, `15` | Root cause in v1 guide |
|---|---|---|
| **1. `background` opens too specifically — misses the intro** | Every project cold-opens on a micro-anecdote, bug, or rerun quirk (*"Ask my assistant who invented the printing press in Mainz"*, *"The model I would have shipped changed when I ran the experiment again"*, *"pandas silently lost 1,658 taxi trips"*, *"At one cent per email..."*). Readers do not learn what the project is, what dataset it uses, or what problem it solves until paragraphs 2–3 (or `data`). | v1 §6 & Rubric #1 required opening on a "scene, failure, surprise or paradox" and banned overview bullets in `background`. |
| **2. Continuous walls of text (no key-point bullets)** | **11 of 14 projects have `0` bullet points** across all 7 main sections (~2,600–3,500 words of uninterrupted prose). Only `01` (3), `05` (4), and `03` (7) use bullets at all. | v1 Rule 2 discouraged bullet lists and pushed connected essay paragraphs for every mechanism and finding. |
| **3. Key facts aren't scannable (sparse bold)** | `10-uplift-experimentation` has only **9** bold spans in 2,787 words (most of them `**In plain terms:**`); `04` has 14; `05` and `13` have 17. Metrics, decisions, and conclusions blend into paragraph interiors. | v1 Rule 1 capped bold openers and favored plain prose rhythm over visual hierarchy. |
| **4. Overuse of first-person `"I"` / `"my"`** | **12–39** uses of `I`/`my` per article (`01`: 39, `05`: 25, `10`: 24, `07`: 23, `03`/`04`/`15`: 22) — e.g. *"my assistant"*, *"my model"*, *"My first detector"*, *"My rule"*, *"My search"*, *"any model I built"*. Reads overly personal rather than crisp technical engineering prose. | v1 §1 mandated first-person `"I"` throughout and pushed personal narrative framing into every section opening. |
| **5. No inline visual tags in the text** | `apps/showcase-web/src/lib/markdown.tsx` supports only `**bold**`, `*italic*`, `` `code` ``, links, and glossary links. Nothing in the text visually flags `DATA`, `GOAL`, `APPROACH`, `FINDING`, `PASS`, `MISS`, or `CAVEAT`. | Not designed in v1; all visual chips live only in the page header. |

---

## 2. Target Standard: Storytelling v2

**Truth-in-copy is unchanged:** every committed number, confidence interval, caveat, and `check_headline_numbers.py` protected string stays intact, verified by a truth-ledger check on every rewrite.

### 2.1 Proper `background` structure (clear intro first, hook second)

Every `background` section (cap raised from `220` → **`280` words** to fit a clean intro + scan bullets) follows a predictable, welcoming top-down arc:

1. **Project & goal intro (2–3 sentences):** Plainly introduce what the project builds, what real problem it solves, and what dataset/domain it operates on. No cold-open puzzle before context.
2. **At-a-glance key points (3–4 compact bullets with inline tags + bold):**
   - `[[DATA]]` **Dataset & scale:** what data, size, and split/pinning discipline.
   - `[[GOAL]]` **Objective & baseline:** the concrete bar or decision the system must beat.
   - `[[APPROACH]]` **System built:** the core architecture or comparison ladder.
   - `[[RESULT]]` or `[[MISS]]` **Headline outcome + main caveat:** full headline metric with its interval and the single caveat that governs trust.
3. **Architecture diagram** (`NN-…`) with a one-line caption explaining what the diagram shows.
4. **`**In plain terms:**` takeaway card** (1–2 stakeholder sentences).

*(The surprising bug, failure mode, or paradox from v1 is NOT lost — it moves into `eda`, `training`, `evaluation`, or `results` where the reader already understands the system and immediately sees why it matters.)*

### 2.2 Voice: system-led default, sparing first-person

- **Default to crisp, active, subject-led technical prose:**
  - Prefer *"The pipeline indexes 593 Wikipedia articles..."*, *"The verifier drops any unsupported claim"*, *"This benchmark compares four DataFrame engines on 41.2M trips"*, *"The adoption rule requires..."*.
  - Avoid repeating *"my model"*, *"my assistant"*, *"my rule"*, *"I built"*, *"I checked"*, *"I ran"* in every paragraph.
- **Keep first-person (`I` / `my`) sparse and intentional (~3–8 uses per article, ≤ 0.35% of main prose):**
  - Use `"I"` only for genuine personal judgment calls, honest admissions of a bug or design mistake, and transferable lessons in `conclusions` (`## What to reuse` / `## Engineering takeaways`).
- **Still forbidden:** `"we"`, `"our"`, `"the author"`, `"the owner"`.

### 2.3 Scannability: bold emphasis + structured key points + inline tags

- **Key-point bullets in every major section:** Use 3–5 concise bullets whenever presenting parallel targets (`objectives`), data splits/properties (`data`), actionable EDA findings (`eda`), model/ablation ladder (`training`), validation controls (`evaluation`), or outcome takeaways (`results`). Every bullet follows **`[[TAG]]` **Bold lead:** concise explanation with concrete evidence.**
- **Intentional **bold** inside paragraphs:** Highlight key metrics, turning points, and takeaways (not whole sentences — 2–6 word phrases) so a 90-second skim captures the full story.
- **Inline semantic tags (`[[TAG]]`):**
  - **Syntax:** `[[TAG]]` in `story.yaml` prose and bullets (zero raw HTML, zero collision with `[links](url)` or confidence intervals `[0.88, 0.96]`).
  - **Renderer (`apps/showcase-web/src/lib/markdown.tsx` + `story.css`):** Tokenizes `[[TAG]]` into `<span className="prose-tag prose-tag--<tone>">TAG</span>` styled with existing dark/light AA tokens from `tokens-base.css`:

| Tone | Allowed tags | Palette tokens (dark & light AA-safe) |
|---|---|---|
| `blue` (context/scope) | `DATA`, `DATASET`, `SPLIT`, `BASELINE`, `SCOPE`, `METRIC` | `--chip-blue-text` / `--chip-blue-bg` / `--chip-blue-border` |
| `teal` (design/action) | `GOAL`, `APPROACH`, `METHOD`, `FIX`, `DESIGN`, `CONTROL`, `DECISION` | `--accent-bright` / `--chip-green-bg` / `--chip-green-border` |
| `green` (positive outcome) | `RESULT`, `PASS`, `WIN`, `GAIN`, `KEPT` | `--ok` / subtle green tint & border |
| `amber` (nuance/warning) | `FINDING`, `CAVEAT`, `LIMIT`, `TRADE-OFF`, `NOTE`, `RISK` | `--warning` / subtle amber tint & border |
| `red` (failure/rejection) | `FAILURE`, `MISS`, `BUG`, `STOP`, `DROP` | `--danger` / subtle red tint & border |

  - **Restraint rule:** **2–5 tags per section**, used to anchor key points, verdicts, and findings — never stacked two in a row and never decorating ordinary prose.
  - **Docs alignment (`docs/projects/*.md`):** Render cleanly in MkDocs without broken brackets (either as `**TAG**` badge prefix or clean bold label in `docs/projects/*.md`, while `story.yaml` uses `[[TAG]]`).

---

## 3. Concrete Before / After Example (`04-nlp-classification` — `background`)

### Before (current v1)
> The model I would have shipped changed when I ran the experiment again.
>
> I built a news sorter for the four AG News topics. A transformer labels every article, and the few it doubts go to a hosted language model for a second opinion. My rule adopts that review step only if it improves one test set without lowering a second, fresh one.
> *(...dense paragraph with no bullets, 5× "I/my", reader doesn't know dataset size or ladder until later...)*

### After (proposed v2)
> This project evaluates a **hybrid text-classification pipeline** on news headlines and descriptions: a fast local transformer handles routine articles, and only low-confidence edge cases escalate to a hosted LLM reviewer. The goal is to measure whether each step up in model complexity and cost — from simple baselines to a fine-tuned transformer and an LLM cascade — earns a statistically reliable gain.
>
> - [[DATA]] **Dataset:** **127,600 AG News articles** across four balanced topics (World, Sports, Business, Sci/Tech; research-only licence), split into a laptop-sized sample, a full 108k training split, a shared 1,000-item bounded test, and a disjoint 1,000-item fresh holdout.
> - [[APPROACH]] **Model ladder:** Majority/random floors → TF-IDF + logistic regression → fine-tuned DistilBERT → confidence-gated LLM review on the **22 least-confident articles per 1,000**.
> - [[RESULT]] **Transformer alone:** Scaling DistilBERT to the full training split lifts bounded-test macro-F1 to **0.9460** and fresh-holdout macro-F1 to **0.9529**.
> - [[CAVEAT]] **LLM cascade inconclusive:** In the committed run, LLM review nudged fresh macro-F1 from **0.9529 to 0.9539** ($0.023671 cloud-equivalent), but a logged replication fell to **0.9519** (fixed 6, broke 7; 95% CI −0.0081 to +0.0060, McNemar p = 1.000) — flipping the adoption rule back to the **plain transformer**.
>
> ```diagram auto-04-nlp-classification-3
> ```
> Only articles below the confidence gate reach the reviewer, so the LLM can change only predictions the transformer already doubted.
>
> **In plain terms:** The local transformer alone classifies roughly 19 in 20 fresh news articles accurately. Escalating borderline cases to an LLM costs pennies, but on 1,000 test items there is no measurable proof that it improves accuracy.

---

## 4. Phased Rollout Plan

### Phase 0 — Contract, Showcase Renderer, and Linter
1. **Showcase renderer (`apps/showcase-web`):**
   - Extend `INLINE_RE` and `inlineToken()` in `src/lib/markdown.tsx` to parse `[[TAG]]` into `<span className="prose-tag prose-tag--<tone>">` (allowlisted vocabulary; unknown tags fall back safely to `blue` or plain text; never breaks glossary auto-linking).
   - Add `.prose-tag` styles in `src/styles/story.css` for dark and light themes (AA contrast verified).
   - Add unit tests in `src/lib/markdown.test.ts` covering inline tags, bold + tags inside bullets, and non-collision with `[0.88, 0.96]` intervals and Markdown links.
2. **Editorial contract:**
   - Update `docs/engineering/storytelling-guide.md` and `docs/engineering/repo-conventions.md` to Storytelling v2.
3. **Linter (`scripts/lint_story_language.py`):**
   - Strip `[[TAG]]` tokens in `strip_markdown()` so tags do not skew word counts or Flesch scores.
   - Raise `FIRST_SECTION_WORD_CAP` from `220` → **`280`** words.
   - Replace `plural-voice` blind first-person push with an advisory `first-person-overuse` warning (e.g., warns when `I`/`my`/`me` exceeds **0.5%** of main-thread prose words or appears > 12 times, while still flagging `"we"`/`"our"`/`"the author"`/`"the owner"`).
   - Relax `bold-openers` (bold bullet leads and structured takeaways are now encouraged).
   - Keep every truth-in-copy gate (`check_headline_numbers.py`, `check_short_copy.py`, `check_docs.py`, `check_diagram_fences.py`) untouched and strictly enforced.

### Phase 1 — Two-Project Pilot (Owner Review Gate)
- Rewrite **`01-rag-agent`** and **`04-nlp-classification`** (`story.yaml` + `docs/projects/*.md` + `short_version` alignment if improved).
- Run truth-ledger diff (0 unexplained dropped numbers) + all repo & web gates.
- Pause for owner review on the rendered pages before scaling to the remaining 12 projects.

### Phase 2 — Full Rollout Across Remaining 12 Projects (3 Batches of 4)
- **Batch A:** `02-demand-forecasting`, `03-anomaly-detection`, `05-ml-pipeline-churn`, `06-routing-optimization`
- **Batch B:** `07-open-data-mobility`, `08-inference-serving`, `09-agentic-workflows`, `10-uplift-experimentation`
- **Batch C:** `11-data-engineering`, `12-tabular-ml-lifecycle`, `13-model-serving`, `15-dynamic-pricing-rl`
- After every batch: truth-ledger audit + `lint_story_language.py`, `check_headline_numbers.py --check`, `gen_story_short.py`, `check_short_copy.py --check`, `check_diagram_fences.py`, `check_docs.py`, `mkdocs build --strict`, `cd apps/showcase-web && npm test && npm run lint && npm run build`.
- Also align standalone app articles (`AgentChatArticle.tsx`, `DocumentIntelligenceArticle.tsx`) if desired (optional check).

### Phase 3 — Upcoming Projects (`14-llm-finetuning`, `16-agent-routing`)
- Write both directly to the Storytelling v2 standard during WP-6 — zero rework.

---

## 5. Open Decisions for Owner Sign-Off

1. **Tag syntax & style:** Happy with `[[DATA]]`, `[[GOAL]]`, `[[APPROACH]]`, `[[RESULT]]`, `[[FINDING]]`, `[[CAVEAT]]`, `[[MISS]]`, `[[FIX]]` rendered as small monospace pills in the showcase UI (and clean bold labels in MkDocs)?
2. **First-person balance:** Target system-led prose by default, reserving `"I"` only for deliberate engineering judgment calls / `conclusions` takeaways (~3–8 uses per article)?
3. **Standalone app articles (`AgentChatArticle.tsx`, `DocumentIntelligenceArticle.tsx`):** Include them in Phase 2, or keep this pass strictly to the 14 `projects/*/story.yaml` + `docs/projects/*.md` case studies?
4. **Execution order:** Start Phase 0 (renderer + guide + linter) + Phase 1 pilot (`01` & `04`) now while Project 14's `train_sft` (`R2`–`R4`) trains in the background?
