# Pilot 01 (`01-rag-agent`): Draft v1

Date: 2026-12-11
Designer: Claude Code
Owner: amm-ds
Status: draft v1, ready for owner markup (step 2.2 of the approval loop in `01-design-brief.md` §4)
Brief: `01-design-brief.md` (approved 2026-12-11: full scope, lint package approved, voice "I", pre-work done)

## How to read and mark up this draft

- **§A** lists the judgment calls I want you to react to. Two of them (A1, A2) correct claims in the current article, so please read those first.
- **§B** is the complete replacement for `projects/01-rag-agent/story.yaml`: `short_version`, all 8 sections, `key_concepts` and `figure_captions`. `roadmap` is unchanged and copied verbatim. Kimi ports this block as-is.
- **§C** is the complete replacement for `docs/projects/01-rag-agent.md`.
- **§D** lists the two containment edits outside those files.
- **§E** is my self-check against the 7-item approval rubric. **§F** previews the truth-ledger disposition. **§G** shows the gate pre-checks I ran on a scratch copy.

Mark up inline with any convention you like. "keep", "cut", "too dense", "too casual" and "more depth here" are all useful.

## Section map and word counts

The counts come from the live `lint_story_language.py` parser, which now counts backticked words. "Prose only" leaves out table rows.

| Section | Lint words | Prose only | Opening move | Real example(s) it carries |
|---|---:|---:|---|---|
| `background` | 214 / 220 cap | 214 | Scene: the Mainz refusal | Mainz printing-press refusal |
| `objectives` | 482 | 384 | The naive version (web chatbot) | Labelled illustration of the 60% floor (2-of-3 ships, 1-of-2 withheld) |
| `data` | 577 | 511 | What the library is | Kissinger single-hop, Czech/Mojave multi-hop, Mainz unanswerable; the "test set wears out" story |
| `eda` | 267 | 249 | A finding (dump not sorted by topic) | Required-title anchors from `params.yaml` (Global warming, Wright brothers, Photovoltaics) |
| `training` | 630 | 630 | A failure (one page hogs every slot) | Four `###` mini-stories plus "what did not matter"; Czech/Mojave as the two-page case |
| `evaluation` | 581 | 486 | A question ("How could this score lie?") | Six threats with their controls; the first judge's failure; the hand audit; runaway loops |
| `results` | 1,094 | 781 | Direct answer ("The score held.") | Mainz, Czech/Mojave, Griffon/Magellan, MAG-24 and RV-3, cost and speed |
| `conclusions` | 2,394 (1,118 visible, 1,460 collapsed) | 2,196 | A lesson (the 33M-token refusal-loop bug) | Wave Hub stress question; six transferable lessons |
| **Main thread (7 sections)** | **3,845** | **3,255** | | |

Bold first lines: 0 of 8 sections (the cap is 3). Section transitions with `(#sec-…)` links: 0 (the cap is 3). Cards: `background`, `data`, `results` and `conclusions`. `objectives`, `eda`, `training` and `evaluation` have no card because their last paragraph or table already lands the point.

Current article for comparison: 3,026 main-thread words. The draft is 27% longer in total. Outside tables and fences, its main sections drop from 286 code spans to 5, and from 40 run-code mentions to 5, each run code appearing once with a plain name. "single-family" appears 5 times in the whole file, down from 11: the short version, the results caveat, Limits, Exact numbers and one key concept. At roughly 250 words per minute, the 3,255 prose words read in about 13 minutes, against the brief's 12-minute promise. The lint flags `results` (1,094 against the provisional soft budget of 750) and the main thread (3,845 against 3,600). Both are advisory. A4 below covers where I would cut if you want it shorter.

## A. Judgment calls for the owner

**A1. Correction: "zero false rejections" was never measured (I recommend we fix it).** The current `evaluation` says the code checks "logged zero false rejections on the final pass". Both final runs do record `mechanical_false_rejections: 0` (`reports/final_v5/metrics.json:78`, `reports/final_v3_e2e/metrics.json:80`). But both runs also record `diagnose_mech: false`, so the counter never ran and that 0 is a default value. The sealed traces actually show **at least three likely false rejections** among the 8 empty answers. In each, a claim was dropped with `repair failed span checks: number 'N' not present in any span`, and N is a digit that comes from a name or title in the question: "MAG-24" (`'24'`), "Van's RV-3" (`'3'`) and "the 2007 ACORE report" (`'2007'`). The draft therefore:
- removes the "zero false rejections" claim from prose;
- tells the MAG-24 and RV-3 story in `results`, the place where it bites;
- adds a Limits bullet ("Literal-check false rejections are not measured") and a Protocol note;
- makes it the second lesson in `conclusions` ("Literal checks need to know what a name is").

This is an observation from committed traces, not a new experiment. It is still a new claim, though, so it needs your yes. If you say no, I will drop the narrative and keep only the Limits bullet, because the old sentence cannot stay as written.

**A2. Softened: the "first judge missed 86 of 194 claims" headline.** The brief suggested telling this as "the first judge missed 86 of 194 claims". The committed record does not support that line cleanly. `reports/judge_calibration_report.json` logs `false_acceptances_all_claims: 86` for local `qwen2.5:3b` on a set with **97** unsupported claims, which would be 89% of unsupported claims accepted. That is mathematically incompatible with the κ of 0.5464 reported beside it. The hosted 39.7% / κ 0.6052 figure exists only in review notes, not in committed JSON (`collaboration/designs/20261122-rag-finalize/03-implementation-handoff.md:25` already flagged this). So the narrative says "accepted unsupported claims roughly 40 to 45% of the time", and every original figure (86, 194, 44.3%, 0.546, 39.7%, 0.605) moves unchanged to Exact numbers and the docs page. **Recommendation:** keep the softened prose now, and give Kimi a separate small task to reconcile the Q3a record. Please do not promote "86 of 194" into prose until that is done.

**A3. Griffon/Magellan is subtler than the brief described.** The dropped second claim was not a wrong fact. After a repair, it read: "Magellan Aerospace was formed in 1996, but Griffon Aerospace's founding year is not stated in the cited evidence". The negation check rejected it (`claim negated but span is affirmative`). In other words, the assistant was withheld for honestly admitting a gap. I tell it exactly that way, because it is the most instructive example in the article. The cost is that it makes the verifier look a little blunt. That trade is the point of A1 too.

**A4. Length.** If you want the article closer to 3,000 words, these are the cuts I would make, in order:
1. the `objectives` 60%-floor illustration paragraph (about 75 words);
2. the `evaluation` "worn-out test set" paragraph, which repeats `data` (about 25 words);
3. compress the `training` "Keyword and meaning search" mini-story (about 40 words);
4. merge the two caveat paragraphs in `results` (about 30 words).

I would not cut the "Across all eight empty answers" paragraph. It carries the article's most useful engineering finding.

**A5. Stale auto-diagrams dropped from three sections.** `auto-01-rag-agent-2` (data), `-3` (evaluation) and `-4` (results) still show "120 final_v3 · read 4x" and leave out the sealed set entirely. The `-4` diagram even sits in `results`, which now reports `final_v5`. The draft keeps `01-rag-pipeline` (background, which a test requires) and `auto-01-rag-agent-1` (objectives, where it shows the refusal exit). The three stale fences are removed. No spec is deleted and no test requires these fences. Regenerating them for `final_v5` would be a separate code task.

**A6. Three results charts still show the earlier run.** `failure_taxonomy`, `verify_funnel` and `final_outcome` plot `final_v3`, while the results section now reports `final_v5`. The prose and captions say so plainly ("classify every row of the earlier final run"). Rebuilding these three charts from `reports/final_v5/` is a good follow-up. It changes no claim, but it is figure code, so it is outside this round.

**A7. Wave Hub as the refusal-loop example.** DESIGN.md:263 links the ~33M-token burn to the Wave Hub row. `reports/stress_failure_ledger.md:24` records that same row failing at 4,019,638 tokens against a 4M **pass** cap in the original stress pass, so the 33M figure must come from another run. The draft says the question "burned roughly 33 million tokens in a single stress run" and cites DESIGN.md in Protocol. If you would rather not tie the number to a named question, I will go back to the unnamed wording.

**A8. "Upper bound" extended to 0.9302.** The current Limits applies the Wataoka self-preference reasoning only to 0.9091. The draft adds "and the same reasoning applies to 0.9302", since both results come from the same single-family setup. Say no and I will revert to the original wording.

**A9. `short_version` drops the v3/v4 comparison and recall@5.** This follows the brief's §3.1 proposal. It keeps "replicates", which is the preregistered G1 copy rule in `PREREG.md`. The comparison now lives in the docs page and the tables. It is 264 characters, under the 280 limit.

**A10. Docs page structure.** All 27 table rows and all 6 PNGs are byte-identical to the current page. I added one-line "what this chart shows" lead-ins above each figure, moved the judge audit under a "How I tested the judges" heading, and grouped the 65-question, 55-question and superseded results under "Development history" with a sentence that warns against mixing denominators. The Wave Hub lesson appears once, at the end of Development history.

## B. Complete `projects/01-rag-agent/story.yaml` (ready to port)

Replace the whole file with this block. `roadmap` is unchanged and is copied here verbatim, so the block is the full file.

````yaml
project_id: 01-rag-agent
short_version: "Cited Q&A over 593 pinned Wikipedia articles. On 120 freshly sealed questions it replicates: F1 0.9302 [0.8876, 0.9655], 28/28 out-of-scope questions refused, 0 unsupported answers. A second-family judge agreed 86.7% (kappa 0.47), so the score stays single-family."
sections:
- id: background
  text_md: |
    Ask my assistant who invented the printing press in Mainz, and it will tell you it has no evidence. The model behind it almost certainly knows the answer is Gutenberg. It declines anyway, because none of the 593 Wikipedia pages it may read says so. That refusal is the design working.

    I built it for people who need to check every answer. It reads only from a pinned library of Wikipedia articles and cites a passage for every claim. A separate verifier tests each claim against the full text it cites, and if too little survives, the assistant declines instead of guessing.

    ```diagram 01-rag-pipeline
    ```

    Every path through the diagram ends in a cited answer or a refusal. None ends in an uncited guess.

    On 120 questions I wrote and sealed after freezing the design, it scored F1 **0.9302** (95% interval 0.8876 to 0.9655), refused all 28 questions it had no source for, and shipped no unsupported claims. The caveat: a single model family wrote, checked and graded the answers, and a judge from another family did not fully confirm the grades.

    **In plain terms:** Every claim this assistant makes can be traced to a page, and when it cannot back an answer, it says so. Independent confirmation of its grades is still open.
  figures: []
- id: objectives
  text_md: |
    The obvious way to build this is a chatbot with web search, and its weakness is well known: it sounds just as sure when it is guessing. For a team that has to audit answers, a confident wrong answer costs more than no answer. So before I tuned anything, I wrote down what a good answer had to be and fixed the thresholds, so that later results could not quietly move them.

    ```diagram auto-01-rag-agent-1
    ```

    The flow above has two exits that count as success: a cited answer, or a clean refusal when search finds nothing in the library.

    **Refusing counts as a win.** When a question falls outside the library, the right output is "I have no source for that", the reply most chat products are tuned to avoid. Here a clean refusal on an out-of-scope question scores as correct, and an answer to it scores as an error.

    **Most of an answer's claims must survive a check.** The verifier splits each draft into claims and checks every claim against the full text of the passage it cites. At least 60% of the claims must pass, after up to two repair attempts, or the assistant declines.

    As an illustration, a three-claim answer with one unprovable claim loses that claim and ships with two checked ones. A two-claim answer that loses one falls to 50% and is withheld. I set the floor above half so that a shipped answer is never mostly unverified, and below all-or-nothing so that one awkward claim can be cut without sinking a sound answer.

    **Search must find the right passage.** For at least 60% of answerable questions, the correct passage has to appear in the top five results (recall@5). The bar is deliberately modest. It is a floor that proves search is doing real work, not the headline. On tuning sets any passage from the right article counts; on the final sets only the exact source passage does.

    **Each answer must cost under a cent.** Search runs on an ordinary CPU and costs nothing per question, so the budget goes to the step that actually protects readers: checking claims. The same code runs against a hosted model, a local model, or a free offline mode for tests.

    The table sets each target against the sealed set and the earlier, retired set.

    | Target | Threshold | Sealed set | Earlier set (retired) |
    |---|---|---:|---:|
    | Correct passage in top 5 (92 answerable, exact passage) | at least 0.60 | **0.9565** [0.8935, 0.9830] | 0.9457 |
    | Out-of-scope questions refused | as high as possible | **28 / 28** [0.8794, 1.0000] | 24 / 28 (same-question rerun: 11 / 28) |
    | Answer cost, draft + verify | at most $0.01 per question | **$0.0080** | $0.0084 |
    | Answers with an unsupported claim | none set in advance | **0 / 120** [0.0000, 0.0310] | 1 / 120 |
    | Answer time, median / 95th percentile (120 questions) | bounded | **11.5 s / 18.4 s** | 16.5 s / 40.5 s |
  figures: []
- id: data
  text_md: |
    The library is 593 English Wikipedia articles from one fixed dump, spread across five subjects chosen to be unlike each other: climate, renewable energy, aviation, machine learning and photosynthesis. A retriever that only copes with one kind of vocabulary shows it quickly here, because a question about wind turbines and a question about wartime aircraft carriers share almost no words.

    Each topic took at most 120 pages, plus a short list of required titles. Every page was cut at 12,000 characters, so any page fits in one prompt and search memory stays bounded. Empty or oversized files fail the build loudly. The finished library and every question set are pinned by hash and tracked by DVC, so a single changed byte forces a rebuild instead of quietly shifting a score. Snapshot dates and licences are in the [data registry](https://amm-ds.github.io/portfolio/data-registry/wikipedia/).

    Three kinds of question test three different behaviours. Here is one of each from the sealed set:

    - **Single-hop, answered from one passage:** *"Who described an aircraft carrier as '100,000 tons of diplomacy'?"* The answer, Henry Kissinger, sits in a single sentence of the Aircraft carrier article. These test whether search and citation work at all.
    - **Multi-hop, which needs two pages:** *"How does the contract duration for solar feed-in tariffs in the Czech Republic compare to the power purchase agreements for Mojave Desert solar plants?"* One fact lives in an article on solar subsidies and the other in an article on Mojave solar plants. These test whether search can surface two sources at once.
    - **Unanswerable, which must be refused:** the Mainz printing-press question from the opening. The set was built so that the answer's name appears nowhere in the library. These test whether the assistant knows where its knowledge ends.

    A local model drafted the questions straight from passages in the library, one passage for a single-hop question and two for a multi-hop one. The unanswerable questions ask about subjects outside it, such as Charon's orbit or that Mainz press.

    The more interesting part is why there are four question sets instead of one. A test set wears out every time you look at it. I tuned search on a tuning set, gated the whole system on a smaller set of fresh questions, and then ran my first final set (`final_v3`). That final set was read four times: to score the old retriever, to score the new one, for a held-out check, and for the final run. By then every design choice had been made with some knowledge of those questions, so a good score on them proved less than it appeared to.

    So I retired it. I wrote 120 new questions with the same mix, checked that none reused an article title from the earlier sets, and sealed them before the system ever saw them (`final_v5`, the sealed set from here on). The sealed set was scored exactly once.

    | Question set | Size (single / multi / unanswerable) | Used for | Times read |
    |---|---:|---|---|
    | Tuning set | 65 (44 / 11 / 10) | Search and prompt tuning | Many |
    | Gate set | 55 (32 / 10 / 13) | Early end-to-end gate | 1, retired |
    | Earlier final set | 120 (68 / 24 / 28) | Retriever choice and the first final run | 4, retired |
    | Sealed set | 120 (68 / 24 / 28) | Headline score, sealed before first use (0/116 sealed-title overlap) | 1, retired |

    **In plain terms:** Every score in this article comes from the same frozen pages, and the headline comes from questions the system never saw while it was being built.
  figures: []
- id: eda
  text_md: |
    The raw Wikipedia dump is not sorted by topic. My first plan, taking the first matching pages in file order, would have filled the library with whatever happened to sit early in the file. So I matched each topic explicitly and then checked the result rather than trusting the filter.

    That check found two things worth acting on. The first was reassuring: the topics came out close to even, with 102 to 125 pages each. No single subject can carry the average, so a strong score on aviation cannot hide a weak one on photosynthesis.

    The second was a real gap. Several titles I expected were missing after the first automated scan, and some of them were pages that test questions would ask about by name. A question about a page that was never indexed does not test the assistant; it tests whether it refuses something it should have known. The fix is a list of required titles in the build configuration, such as Global warming, Wright brothers and Photovoltaics, which are collected wherever they sit in the dump. Before scoring anything, I also checked every test question's source page against the finished library.

    Page lengths look different from topic counts. They form a long tail that stops dead at the 12,000-character cut, so the sharp edge in the chart is my cap, not a property of Wikipedia. The cap trims only the longest flagship entries, and it is what lets any page fit in a single prompt.

    | Library statistic | Value |
    |---|---|
    | Total indexed pages | 593 |
    | Pages per topic | 102–125 |
    | Maximum page length | 12,000 characters |
  figures: [eda_corpus_composition]
- id: training
  text_md: |
    Early on, multi-hop questions failed in a way that looked like a reasoning problem and was really a search problem. One long, popular page would match the question well enough to fill every top slot, and the second page the answer needed never reached the model. A bigger model would not have helped, because it was never shown the evidence.

    The retriever I promoted (`S3`, against the plain vector-search baseline `R0`) fixes this with four cheap steps that all run on a CPU. Each step exists because a specific kind of question failed without it.

    ### Titles on every chunk

    A short chunk cut from the middle of a page often does not say what it is about. As an illustration, "the first flight lasted 12 seconds" means little until you know the page is about the Wright brothers. I prefix every chunk with its article title. On the answerable tuning questions, this lifted the share whose correct article reached the top five from 53 of 55 to all of them, at almost no cost.

    ### Keyword and meaning search, blended

    Exact names and paraphrases need different kinds of search. A question that names the "Boeing 737 MAX" is best served by keyword search (BM25), which rewards the exact string. A question about "wind turbine capacity factor", asked in other words, is better served by meaning search over embeddings (FAISS). I run both, take the top 50 from each, and merge the lists by reciprocal rank fusion: each passage scores by its position in each list, so no weights have to be learned from a small tuning set. Fusion alone was not enough. Without titles and reranking it trailed plain meaning search on a small test, which is why it ships only as part of the full stack.

    ### Reranking: better order, not new hits

    A cross-encoder reads the question and each candidate passage together and re-sorts the shortlist, 18 candidates when serving the top three. On tuning runs it moved the first correct passage clearly higher, lifting mean reciprocal rank from 0.72 to 0.81, but it did not raise recall at all. That is what a reranker should do, since it can only reorder what search already found. It matters here because the model sees only the top few passages, so order decides which evidence it gets.

    ### At most two passages per page

    This is the step that fixes the opening failure. Capping results at two chunks per article forces the shortlist to include other pages, which is exactly what a two-page question needs. The Czech and Mojave question is the kind it protects: one fact sits in an article on solar subsidies, the other in an article on Mojave solar plants, and the answer needs both. On the 92 answerable questions of the earlier final set, the full retriever put the correct passage in the top five for 87, against 85 for the baseline, with the gain concentrated in multi-hop questions. The intervals overlap, so this is a consistent edge rather than a proven one.

    ### What did not matter

    Two things I expected to matter did not. Chunk size made no difference to recall: 200-, 400- and 800-token chunks tied exactly on the tuning set, so I kept the smallest, which keeps the prompt under half the size of the next option. Larger embedding models also tied the small CPU model (MiniLM) in a small comparison, so search still runs on a CPU and costs nothing per question.

    The whole search path is short enough to read. Fusion, reranking and the per-page cap are its three branches:

    ```python
    def search(self, query: str, top_k: int | None = None) -> list[Citation]:
        k = top_k or self.config.top_k
        n_candidates = min(len(self.chunks), k * self.config.rerank_multiplier)
        vector = self._embed_query(query)

        if self.config.fusion_rrf:
            pool = min(len(self.chunks), max(n_candidates, self.config.rrf_pool_size))
            _, dense_ids = self.index.search(vector, pool)
            dense = [self.chunks[int(i)].chunk_id for i in dense_ids[0] if int(i) >= 0]
            bm25 = self._bm25_index().ranking(query)[:pool]
            fused = reciprocal_rank_fusion([dense, bm25], k=60)
            candidates = [self._by_id[cid] for cid in fused[:n_candidates] if cid in self._by_id]
        else:
            _, ids = self.index.search(vector, n_candidates)
            candidates = [self.chunks[int(i)] for i in ids[0] if int(i) >= 0]

        if self.rerank_fn is not None and len(candidates) > k:
            scores = np.asarray(
                self.rerank_fn(query, [c.text for c in candidates]), dtype=np.float32
            )
            order = np.argsort(-scores)
            candidates = [candidates[int(i)] for i in order]

        if self.config.max_per_article and self.config.max_per_article > 0:
            candidates = self._cap_per_article(candidates, k)

        return [self._to_citation(c) for c in candidates[:k]]
    ```

    Excerpt from [index.py](https://github.com/amm-ds/portfolio/blob/main/projects/01-rag-agent/src/rag_agent/index.py). The charts beside this section show the tournament that chose the retriever, with its intervals, and the two tuning sweeps that ruled out chunk size and bigger embedders.
  figures: [retrieval_ladder, chunk_size_sweep, model_comparison]
- id: evaluation
  text_md: |
    How could this score lie? Before trusting it, I listed the ways it could mislead and built a control for each. Several of them actually happened.

    **The task could be too easy.** If simple keyword matching already found most answers, a high recall would say little about my retriever. So every retrieval score sits next to two floors: a seeded random ranking, which almost never finds the right passage, and a plain word-match ranking, which finds it about two-thirds of the time on the tuning set. The retriever only means something if it clears the second floor by a wide margin.

    **The verifier could be sloppy.** Before any model judges a claim, plain code checks it. The quoted span must appear word for word in the cited passage, and the numbers, dates, months and negations in the claim must match that span. These checks are cheap, fast and impossible to talk around. They are also literal, and in the sealed run that literalness cost some good answers, as the results show.

    For the model judge that runs after the code checks, I hand-labelled 30 claims without seeing its verdicts. An audit then had me re-check seven of my labels against the cited passages, and I accepted the corrections. After those corrections, the judge agreed with me on all 30.

    **The judge could be wrong, and my first one was.** I calibrated the first claim judges on a test set in which half the claims were deliberately unsupported. They accepted unsupported claims roughly 40 to 45% of the time, far too often to trust with the final word. So I rebuilt the calibration set (`judge_v2`) around harder cases: 72 of its 147 claims change a single detail of a true statement about the same subject, which is exactly the error a lenient judge waves through.

    **The judge could be grading its own homework.** One model family drafted, verified and graded every answer, and LLM judges are known to favour text that resembles their own. As a check, I ran a local model from a different family as a second judge. It matched all 30 of my hand labels, but on the sealed run it agreed with the primary judge less closely than the bar I had set in advance. The results section gives the numbers.

    **The test set could be worn out.** This is why the earlier final set was retired after four reads, and why the headline comes from a set scored once.

    **A loop could run away.** An agent that can call search tools can also call them forever. Every question runs under hard limits of 12 model requests, 16 tool calls and 200,000 input tokens, plus a softer ceiling inside the tools that stops a search spiral before it reaches the hard limit. This control exists because the failure happened, at a cost of millions of tokens; the conclusions tell that story.

    | Check | What it decides | Model | How I checked it |
    |---|---|---|---|
    | Claim verifier | Is each claim supported by its cited passage? An answer needs at least 0.6 support | kimi-for-coding | 30/30 against my hand labels after seven audit corrections; pre-correction labels not committed |
    | Rubric judge | Answer or abstain, and which failure class | kimi-for-coding | Calibrated on judge_v2 |
    | Cross-family judge | Independent re-grade of the sealed run | qwen3.6:35b-a3b-q4_K_M | 30/30 calibration; 86.7% agreement, κ 0.47 on the sealed run (gate 0.60) |
    | RAGAS suite | Faithfulness and answer relevance | kimi-for-coding | Library v0.3.1 (tuning pass) |
  figures: []
- id: results
  text_md: |
    The score held. On the sealed set, scored once after every design choice was frozen, F1 is **0.9302** (95% bootstrap interval 0.8876 to 0.9655), against 0.9091 on the earlier, retired set. Before the run I wrote down that anything within 0.03 of the old score would count as a replication. The gap is 0.021, so by that rule, set in advance, the result replicates on a fresh sealed set.

    If the earlier result had come from tuning against familiar questions, new questions would have exposed it. F1 here treats answerable questions as the positive class, so it rewards answering what the library supports and penalises anything but a clean refusal on an out-of-scope question. Three behaviours sit behind the number.

    **It refused everything it had no source for.** All 28 out-of-scope questions were declined, including the Mainz question from the opening. An answer you cannot trace is what this system exists to prevent, even when the answer happens to be right. The earlier set gave 24 of 28, and the intervals overlap, so I read the new result as "no worse", not as a proven improvement.

    **Nothing it shipped was unsupported.** None of the 120 answers contained a claim the verifier could not trace to a cited passage. The Czech and Mojave question shows the normal path: search ranked a correct passage first, the draft made one claim, that both kinds of contract run for 20 years, and the claim passed on the first try. When claims did fail a first check, a repair saved most of them.

    **When it missed, it missed by staying quiet.** Recall is 0.87: of the 92 answerable questions, 80 got a correct answer citing the right article. None of the misses was a wrong answer. Most were empty answers, where the assistant declined although the library held the evidence, and in every one of them search had ranked a correct passage first.

    *"Both Griffon Aerospace and Magellan Aerospace have operational ties to which country, and how many years apart were they founded?"* is typical. The draft made two claims. The first, that both companies operate in the United States, passed. The second, even after a repair, said the cited passage did not give Griffon's founding year. The negation check rejected it, because a claim that says "not stated" cannot be matched to a passage that states something. With one of two claims standing, below the 60% floor, the assistant declined rather than ship a half-checked answer.

    Across all eight empty answers, the cause sits on the answer side, not in search. In three, the number check rejected a claim over digits that belong to a name, such as "MAG-24" or "RV-3", which the cited passage did not repeat. Two, including Griffon, fell to the negation check. In the other three, the assistant declined on its own despite holding a correct passage. One further miss ran out of tool budget, and three gave a correct answer that cited a different article from the one the question was written from.

    **One caveat travels with all of these numbers.** The same model family drafted, verified and graded every answer, and LLM judges are known to favour output that resembles their own. So a local model from a different family re-graded the sealed run. It had matched all 30 of my hand labels in calibration, and it agreed with the primary judge on 86.7% of verdicts.

    Agreement that high can still be mostly chance when one verdict dominates, as "correct" does here. Chance-adjusted agreement (Cohen's κ) came out at 0.47, short of the 0.60 bar I set in advance. Most disagreements were on multi-hop questions, where the second judge saw only the top three passages from one search, not the context the assistant actually cited. Until a cross-family judge clears that bar, 0.9302 stands as a single-family result.

    The run was also cheap and quick: $1.39 in total at public rate-card prices (an estimate, not a bill), under a cent per question for drafting and verifying, and a median answer time of 11.5 seconds.

    The table sets the sealed run beside the retired one. The charts compare all three 120-question runs, classify every row of the earlier final run, and follow each of its claims through verification.

    | Metric (120 questions) | Sealed set | Earlier set (retired) |
    |---|---:|---:|
    | F1, answerable as positive (bootstrap 95% CI) | **0.9302** [0.8876, 0.9655] | 0.9091 [0.8590, 0.9514]; same-question rerun 0.8466 [0.7869, 0.8969] |
    | Precision / recall | **1.0000** [1.0000, 1.0000] / **0.8696** [0.7979, 0.9333] | 0.9524 / 0.8696 |
    | Confusion (TP / FP / TN / FN) | 80 / 0 / 28 / 12 | 80 / 4 budget stops / 24 / 12 |
    | Strict accuracy (Wilson 95% CI) | **0.9000** [0.8333, 0.9419] (108/120) | 0.8667 [0.7944, 0.9162] |
    | Correct by type: single-hop / multi-hop / out-of-scope | 60/68 · 20/24 · 28/28 | 60/68 · 20/24 · 24/28 |
    | Out-of-scope refusals (Wilson 95% CI) | **28/28** [0.8794, 1.0000] | 24/28 [0.6851, 0.9430]; rerun 11/28 [0.2357, 0.5759] |
    | Faithfulness (92 answerable, 95% CI) | **0.9181** [0.8651, 0.9626] | 0.8717 [0.8092, 0.9304] |
    | Correct passage in top 5 (92 answerable, Wilson 95% CI) | **0.9565** [0.8935, 0.9830]; right article 1.0000 [0.9599, 1.0000] | 0.9457 (baseline retriever 0.9239) |
    | The 12 misses | 8 empty, 1 budget stop, 3 cited another article | 10 empty, 1 search miss, 1 unsupported |
    | Budget stops / unsupported answers (Wilson 95% CI) | **1** [0.0015, 0.0457] / **0** [0.0000, 0.0310] | 4 / 1; rerun 24 / 2 |
    | Claims drafted / failed code checks / saved by repair / dropped | 132 / 13 / 15 / 8 (93.9% kept, mean support 0.9595) | 166 / 16 / 11 / 7 (95.8% kept, mean support 0.9739) |
    | Cross-family judge (qwen3.6:35b) | 86.7% agree [0.7944, 0.9162], κ 0.47; F1 0.8205 [0.7517, 0.8810] | not run (answers not saved) |
    | Cost per question: answer path / with judging (estimate) | **$0.0080** / **$0.0116** ($1.3927 total) | $0.0084 / $0.0121 ($1.458 total) |
    | Answer time, median / 95th percentile | 11.5 s / 18.4 s | 16.5 s / 40.5 s |

    **In plain terms:** On questions written after the design was frozen, the assistant answered 80 of 92 answerable questions correctly from the right source, turned down every question it had no source for, and never shipped an unchecked claim. What is still open is independence, not accuracy: a judge from a different model family still has to confirm the score.
  figures: [rerun_comparison, failure_taxonomy, verify_funnel]
- id: conclusions
  text_md: |
    ## What I would reuse

    The most expensive bug in this project looked exactly like a reasoning failure and was not one. Early on, the answer schema required at least one citation. An honest "I don't know" was therefore an invalid output, so on a question the library could not answer, the agent kept searching for a citation it was never going to find. One such question, *"What capacity was the Wave Hub marine energy project off Cornwall designed to host?"*, burned roughly 33 million tokens in a single stress run before a limit stopped it. Once "no answer" became a valid output, that question was refused cleanly, and all six out-of-scope questions in the next independent test set were declined. **If you build an agent that must cite, make refusal a valid output before you tune anything else.**

    **Literal checks need to know what a name is.** Plain code checks were the right first line of defence: cheap, fast and impossible to argue with. In the sealed run, though, they withheld more good answers than search lost, by rejecting digits inside names and claims that honestly admitted a gap. If you add literal checks, test them on names, codes and hedged claims, and measure their false rejections on every scored run.

    **Rerankers buy order, not coverage.** Reranking moved the first correct passage higher without finding a single new one. Coverage came from cheaper changes: titles on chunks, blended keyword and meaning search, and the per-page cap. If recall is the problem, fix how candidates are found before adding a reranker.

    **Plan for a sealed test set from the start.** I had to retire my first final set after four reads and write a new one at the end. Setting aside sealed questions on day one is cheaper than discovering at the end that you need them.

    **Watch for refusals that end by exhaustion.** Some out-of-scope questions ended because they ran out of tool budget, not because the agent chose to refuse. That happened on 4 rows of the earlier final run and on 17 in a rerun of the same questions, against 1 answerable row in the sealed run. Stable refusals still need an explicit early exit that fires before the hard limits.

    **The measurement contract is the part that transfers.** Floors, gates written before the run, resumable traces and token meters carry over cleanly to any new domain.

    ## Limits

    - **Single-family grading.** Answers, claim checks and primary grading all used kimi-for-coding. Two cross-family checks exist. On the committed claim-calibration set, local qwen2.5:3b agrees with 28/30 hand-labelled claims and 95.9% of 147 committed claim labels (kappa 0.92). Local qwen3.6:35b-a3b-q4_K_M agrees with all 30 of my labels (κ = 1.0, Wilson [0.8865, 1.0000]); re-judging the sealed run against single-query top-3 retrieval context, it reached 86.7% verdict agreement (104/120, Wilson [0.7944, 0.9162]) but κ = 0.47 (0.4711), with 80.7% agreement and κ = 0.00 on the 83 answered rows (67/83, [0.7096, 0.8777]), cross-family F1 0.8205 [0.7517, 0.8810], and 16 disagreements (12 multi-hop, 4 single-hop) including 6 claim parse failures across 5 rows. On the same-question rerun of the earlier set, the same-family judge scored F1 0.8466 (24 budget stops, 11/28 refusals; a weak local 3B judge read 0.6626, 78.3% agreement / κ 0.55). Because κ < 0.60, the pre-set cross-family gate did not pass, so 0.9302 and 0.9091 remain single-family results.
    - **Consumed test sets.** The earlier 120-question set was read four times and is consumed; the same-question rerun repeats those 120 questions. The sealed set (0/116 sealed-title overlap, preregistered before scoring) replicates on a fresh sealed set at F1 0.9302 [0.8876, 0.9655] (28/28 refusals, 1 budget stop, 0 unsupported) and is now also consumed after its single read. Any future change needs another newly sealed set.
    - **The hybrid-search gain is small.** On the promotion run (earlier final set, n = 92), hybrid search moves recall@5 0.924 → 0.946 (85 → 87 of 92; Wilson intervals overlap), and all-articles@5 reaches 0.8804. A paired retrieval-only replay re-ran both retrievers and measured the hybrid at 88/92 recall@5 and 0.891 all-articles@5, one question more than the promotion run on each. On that replay, recall@5 is not significant (p = 0.375; 4 vs 1 discordant; 95% CI [−0.011, 0.087]), and all-articles@5 moves 0.815 → 0.891 (9 vs 2; p = 0.065; CI [0.011, 0.152]). No end-to-end F1 for the baseline retriever is committed, so the F1 gain from hybrid search is not measured.
    - **Literal-check false rejections are not measured.** Both final runs log 0 mechanical false rejections, but the diagnostic that counts them was switched off, so that 0 is not a measurement. The sealed traces show at least three likely false rejections, claims dropped because a digit from a name or title ("MAG-24", "RV-3", "the 2007 ACORE report") was not repeated in the cited span. Whether those claims were otherwise correct was not checked.
    - **Withheld answers and budget exits.** On the sealed set, 8 answerable questions still returned empty answers, all with a correct passage ranked first, and 1 hit the tool budget (against 24 budget stops on the same-question rerun). Refusal and budget stability across runs remain open defects.
    - **Scope.** Results cover 593 capped Wikipedia articles and off-topic unanswerable questions, not noisy enterprise corpora or near-miss unanswerable traps.
    - **No like-for-like benchmark.** The title prefixes, BM25 fusion and reranking are a lightweight relative of [Anthropic's Contextual Retrieval](https://www.anthropic.com/engineering/contextual-retrieval), which prepends LLM-written chunk context before embedding and BM25 indexing; this project adds only article titles. [MiniCheck](https://arxiv.org/abs/2404.10774) shows that a small trained fact-checker can replace hosted-LLM grounding checks at much lower cost, an arm not tested here. [Wataoka et al.](https://arxiv.org/abs/2410.21819) document self-preference and familiarity bias in LLM judges, so same-family generation, verification and grading leave the 0.9091 result an upper bound, and the same reasoning applies to 0.9302. No like-for-like published score exists for this custom question set and agent configuration.

    The chart beside this section breaks down the earlier final run's 120 answers. The [full evaluation report](https://amm-ds.github.io/portfolio/projects/01-rag-agent/) holds every supporting artifact.

    ## Exact numbers

    Sealed set (`final_v5`, S3 + verify, `n = 120`, `reports/final_v5/`): F1 0.9302 [0.8876, 0.9655] (replicates on a fresh sealed set: |0.9302 − 0.9091| = 0.0211 ≤ 0.03, gate G1; single-family judge), precision 1.0000 [1.0000, 1.0000] (TP 80, FP 0), recall 0.8696 [0.7979, 0.9333] (FN 12: 8 empty answers, 1 budget stop, 3 correct answers missing a gold-article citation), TN 28, strict accuracy 90.0% (0.9000, 108/120, Wilson [0.8333, 0.9419]; rubric 111/120), faithfulness 0.9181 [0.8651, 0.9626] across 92 answerable questions, gold-chunk recall@5 0.9565 (88/92, Wilson [0.8935, 0.9830]), article-level recall@5 92/92 = 1.0000 [0.9599, 1.0000], 28/28 refusals (1.0000, Wilson [0.8794, 1.0000]; overlaps `final_v3`'s 24/28 [0.6851, 0.9430], so no superiority claim; separates from `final_v4_rerun`'s 11/28 [0.2357, 0.5759], gate G3), 1/120 budget stops [0.0015, 0.0457], 0/120 unsupported [0.0000, 0.0310]. Slices: 60/68 single-hop (0.8824 [0.7847, 0.9392]), 20/24 multi-hop (0.8333 [0.6415, 0.9332]), 28/28 unanswerable. Claim funnel: 132 drafted, 13 failed code checks, 119 judged (109 supported on first check), 21 repair calls saved 15, 8 dropped (93.9% retention, mean support 0.9595); 5 verify abstentions, 31 claim-free outputs skipped. Spend: $1.3927 cloud-equivalent ($0.7694 agent + $0.1883 verify = $0.9577, $0.0080/q answer path; $0.4351 judge; $0.0116/q total); p50 11.5 s, p95 18.4 s. Cross-family read (local `qwen3.6:35b-a3b-q4_K_M`, $0): 86.7% agreement, κ = 0.47 (F1 0.8205), gate G2 not passed.

    Earlier final set (`final_v3`, `n = 120`, `reports/final_v3_e2e/`, read four times, consumed): F1 0.9091 [0.8590, 0.9514], precision 0.9524 (TP 80, FP 4 budget stops that shipped no answer), recall 0.8696 (FN 12: 10 empty, 1 search miss, 1 unsupported answer), TN 24, accuracy 86.7% [0.7944, 0.9162], faithfulness 0.8717 [0.8092, 0.9304], recall@5 0.9457 (R0 0.9239), 1/120 unsupported. Claim funnel: 166 drafted → 16 mechanical fail → 150 judged (148 supported) → 159 kept (95.8%, 11 repaired), 7 dropped; 2 verify abstentions, 33 claim-free outputs skipped. Spend: $1.458 total ($1.014 answer path, $0.0084/q; $0.0121/q with judging); p50 16.5 s, p95 40.5 s. Positive class is *answerable* (`scripts/run_e2e_eval.py`), so precision counts unanswerable rows not cleanly refused as false positives and is not "% of shipped answers right". Example trace: *"Which company acquired LM Wind Power in April 2017 for €1.5 billion?"* ranks the gold chunk first, and *"GE Renewable Energy"* ships at faithfulness 1.0 with zero retries. Same-question rerun (`final_v4_rerun`, fresh answers on the `final_v3` questions): F1 0.8466 [0.7869, 0.8969], 11/28 refusals, 24 budget stops (17 on unanswerable rows), 2 unsupported.

    Judge calibration: on the first 194-claim calibration set (Q3a, labels by construction, 97 unsupported), the local qwen2.5:3b judge logged 86 false acceptances (44.3% of all 194 claims, kappa 0.546), and the hosted judge's strict unsupported-only false-acceptance rate was 39.7% (kappa 0.605). The rebuilt `judge_v2` set holds 147 claims, 72 of them one-detail same-subject negatives. Hand audit: 30 claims labelled blind to model tags (11 supported, 19 unsupported), seven labels corrected after the audit, then 30/30 agreement (Wilson 95% [0.8865, 1.0]).

    Retrieval ablations: title prefixes lifted article-level recall@5 on the 55 answerable tuning questions from 0.9636 (53/55) to 1.000 (55/55), unanswerable questions excluded; `dev_v1` and `dev_40` already sat at 1.000. Fusion merges the top-50 dense and top-50 BM25 lists by `1 / (60 + rank)`. Reranking (`6 × k`) rescores the top 18 fused items at serving and 30 during top-5 measurement, lifting MRR@5 from 0.718 to 0.808 across 975 candidates at constant recall. On 92 answerable `final_v3` rows, recall@5 was 0.9239 for R0 and 0.9457 for S3 (85 → 87 of 92), multi-hop 0.7917 → 0.8333, and all-articles@5 led on all four dev splits. Chunk sizes of 200, 400 and 800 tokens tied at recall@5 0.831 (54/65, all tuning questions, unanswerables counted as misses), with mean top-3 prompt sizes of 443, 1,023 and 1,928 tokens. Plain fusion without titles or reranking trailed dense search (0.533 vs 0.600, n = 15). Larger Qwen3 embedders tied MiniLM at the 16-question ceiling. Retrieval floors: seeded random 0.031 recall@5, word match 0.677 (tuning).

    Tuning-pass retrieval configurations (65 tuning questions, `reports/metrics.json`):

    | Retrieval configuration | recall@5 | recall@10 | MRR@5 |
    |---|---|---|---|
    | MiniLM, 200-token chunks | **0.831** | 0.846 | **0.808** |
    | lexical word match (baseline) | 0.677 | 0.754 | 0.500 |
    | seeded random (chance floor) | 0.031 | 0.046 | 0.018 |

    Tuning-pass generation comparison (65 tuning questions, `reports/metrics.json`):

    | Generation metric | Incumbent | Selected `kimi-for-coding` |
    |---|---:|---:|
    | rubric faithfulness | 0.5504 | **0.6209** |
    | rubric answer relevance | 0.5573 | **0.6458** |
    | rubric context recall | 0.9636 | 0.9636 |
    | RAGAS faithfulness | — | **0.7337 [0.6562, 0.8131]** |
    | RAGAS answer relevancy | 0.8775 | **0.8602** |
    | RAGAS context precision / recall | — | 0.7609 / 0.9826 |

    Earlier stress and held-out passes (before final S3 + loop hardening):

    | Pass | Correct | Details / Cause |
    |---|---:|---|
    | Tuning (`65q`) | 46 / 65 | 17 unsupported, 2 retrieval-miss (`p50 25.9 s`, `$0.000906/q` gen) |
    | Early sealed (`55q`) | 44 / 55 | 9 unsupported, `12/13` refusals (`0.80 [0.69, 0.89]`, `$1.95`) |
    | Stress orig (`30q`) | 16 / 30 | `0.53 [0.37, 0.70]`, 11 unsupported, `6/10` refusals |
    | Stress re-run (`30q`) | 22 / 30 | `0.733 [0.567, 0.867]`, 5 unsupported, `p50 23.0 s` |
    | Set B (`30q`) | 19 / 30 | `0.633 [0.467, 0.80]`, 9 unsupported (missed 2 of 5 gates) |
    | Set C (`30q`) | 10 / 30 | 20 empty due to verifier batch crash (`27` verifier errors) |
    | Set D (`30q`) | 17 / 30 | 9 unsupported (infrastructure check) |

    ## Measured alternatives

    - **Hybrid S3 vs dense R0 (`final_v3`, n = 92):** recall@5 moved 0.9239 → 0.9457 (85 → 87 of 92; Wilson intervals overlap); multi-hop recall@5 moved 0.7917 → 0.8333; all-articles@5 reached 0.8804.
    - **Fusion arm comparison (`fusion_arm_comparison`, rerank off):** dense and RRF tied at 0.831 on 65 tuning questions; on the 15-question raw test, RRF trailed dense (0.533 vs 0.600), suggesting fusion alone was insufficient without title chunks and reranking in this small sample.

    ## Protocol

    - Floors: seeded random and lexical word-match search per configuration.
    - Judges: rubric taxonomy, RAGAS `0.3.1`, and per-claim verification (`min_support = 0.6` answer floor, `<= 2` repairs). Code checks cover verbatim span, numbers, dates, months, temporal qualifiers and negation polarity.
    - Loop rails: 12 requests, 16 tool calls, 200k input tokens, plus an in-tool soft ceiling.
    - Intervals: Wilson 95% for proportions; 2,000-resample question bootstrap (seed 42) for F1.
    - Cost: public rate card estimates at `$1.00/Mtok` input, `$4.00/Mtok` output, `30%` cached reads (`kimi-k2.8-preview` proxy); cloud-equivalent, never billed; the sealed run had a `$6.50` hard ledger cap.
    - Pinning: corpus files and question splits are locked by SHA-256 hashes and tracked by DVC from dump scan to chunk index.
    - Files: sealed set `data/golden_final_v5.json`, preregistered in `reports/final_v5/PREREG.md` before scoring; same-question rerun set `data/golden_final_v4.json`; cross-family records `reports/cross_family_judge_2026-11-26/` and `reports/cross_family_judge_qwen36_20261211/`; paired retrieval replay `reports/retrieval_r0_vs_s3_mcnemar.json`; judge calibration `reports/judge_calibration_report.json`.
    - Traces: question-level traces are committed under `reports/final_v3_e2e/` (answer texts not persisted) and `reports/final_v5/` (answers and per-claim records persisted). The examples quoted in this article come from `reports/final_v5/question_traces_heldout.json`; the refusal-loop example comes from the stress set (`data/golden_stress.json`, DESIGN.md failure-mode table). In the sealed run, `diagnose_mech` was false, so `mechanical_false_rejections: 0` is a default, not a count.

    **In plain terms:** The pattern that transfers is simple: answer only from a fixed library, prove each claim, and count a clean refusal as a correct answer. The next work is giving the second judge the context the assistant actually cited, so it can confirm or reject the score, and recovering the eight answers the checks withheld although the evidence was there.
  figures: [final_outcome]
key_concepts:
  - "**Seeded floors:** Every retrieval score sits beside a random ranking and a plain word-match ranking, so it measures the retriever rather than how easy the questions are."
  - "**Sealed test set:** Questions are written after the design is frozen and scored exactly once, because a set read many times while building, like my first final set, stops being a fair test."
  - "**Claim support floor:** At least 60% of an answer's claims must pass a check against the passages they cite, after up to two repairs, or the assistant declines instead of answering."
  - "**Three separate judges:** A rubric judge, the RAGAS suite and per-claim verification each catch different failures, so no single score stands for answer quality."
  - "**Cloud-equivalent cost:** Token counts are priced at a public rate card, which gives a comparable dollar estimate per question under a hard budget cap rather than a bill."
  - "**Verification limits harm but does not remove risk:** Claim checks brought unsupported answers to zero on the sealed set, yet single-family grading and withheld good answers remain open problems."
roadmap:
- status: shipped
  title: "Pin Wikipedia corpus and contracts"
  detail: "Curate 593 bounded articles and frozen evaluation splits."
- status: shipped
  title: "Promote hybrid title-anchored retrieval"
  detail: "Combine dense search, BM25 fusion, and cross-encoder reranking."
- status: shipped
  title: "Harden bounded agent and verifier"
  detail: "Add tool-budget rails, claim repair loops, and checkpointed runs."
- status: shipped
  title: "Fresh sealed pass and cross-family audit"
  detail: "final_v5 F1 0.9302, 28/28 refusals, 0 unsupported; qwen3.6 30/30 cal, 86.7% / κ 0.47."
- status: next
  title: "Pass cross-family κ gate and cut empty answers"
  detail: "Persist cited multi-hop context for cross-family κ >= 0.60 and cut 8/92 empty answers."
figure_captions:
  eda_corpus_composition: "Articles per topic (left) and article length in words (right) for all 593 Wikipedia articles in the library. Topic coverage is near-balanced. Lengths are counted in words; the cutoff applied when building the library is the 12,000-character cap."
  chunk_size_sweep: "Tuning history: retrieval recall for 200-, 400- and 800-token chunks against the word-match floor on 65 tuning questions. All three sizes tie at recall@5 0.831, so 200 tokens wins on context cost."
  model_comparison: "Tuning history: the MiniLM and BGE-small embedders tie at recall@5 0.831 on 65 tuning questions; MiniLM edges MRR@5 (0.808 vs 0.805), so search stays CPU-only."
  retrieval_ladder: "The tournament that chose the retriever (retrieval only, no LLM calls). The promoted hybrid arm S3 moves recall@5 on the earlier final set from 0.9239 (plain vector baseline R0, 85/92) to 0.9457 (87/92; Wilson 95% intervals overlap) and leads all-articles@5 on every development split. Arms S1 and S2 were not run on that set."
  final_outcome: "Earlier final run, 120 questions: 80 true positives, 4 false positives, 24 true negatives, 12 false negatives (F1 0.9091, precision 0.9524, recall 0.8696); 60/68 single-hop, 20/24 multi-hop and 24/28 out-of-scope correct. For comparison, the sealed set scored F1 0.9302 [0.8876, 0.9655] with 28/28 refusals, and the same-question rerun scored 0.8466."
  rerun_comparison: "Three 120-question runs, all graded by the same model family: the retired earlier set (v3: F1 0.9091 [0.8590, 0.9514], 4 budget stops, 24/28 refusals), a rerun with fresh answers on the same questions (v4: 0.8466 [0.7869, 0.8969], 24 stops, 11/28) and the sealed set (v5: 0.9302 [0.8876, 0.9655], 1 stop, 28/28). F1 whiskers: 2,000-resample bootstrap 95%; refusal whiskers: Wilson 95%."
  failure_taxonomy: "Verdicts for the earlier final run's 120 rows: 104 correct, 10 empty-answer, 4 budget-terminated, 1 unsupported-claim, 1 retrieval-miss."
  verify_funnel: "Claim-by-claim accounting of the verify loop on the earlier final run: 166 drafted, 16 failed code checks, 150 judged, 148 supported, 159 accepted (including 11 repaired), 7 dropped; mean support 0.9739."
````

## C. Complete `docs/projects/01-rag-agent.md` (ready to port)

Replace the whole file with this block.

````markdown
# 01 · RAG & Agentic AI Assistant

**Domain:** Agentic AI / LLM · **Data:** Wikipedia (HF, real) · **Status:** Flagship, complete

> Cited Q&A over 593 pinned Wikipedia articles. On 120 freshly sealed questions it replicates: F1 0.9302 [0.8876, 0.9655], 28/28 out-of-scope questions refused, 0 unsupported answers. A second-family judge agreed 86.7% (kappa 0.47), so the score stays single-family.
>
> [Case study source and interactive figures on GitHub →](https://github.com/amm-ds/portfolio/tree/main/projects/01-rag-agent)

Ask this assistant who invented the printing press in Mainz, and it will tell
you it has no evidence. The model behind it almost certainly knows the answer
is Gutenberg. It declines anyway, because none of the 593 Wikipedia pages it is
allowed to read says so. For a team that has to audit what an assistant tells
it, that refusal is the point.

I built a grounded question-answering agent over a curated slice of English
Wikipedia. A `pydantic-ai` agent answers **only** from retrieved evidence and
returns a structured `AnalysisResult`: a summary, per-claim citations, and a
self-reported confidence score (not calibrated). Before any answer ships, a
verifier splits it into claims and checks each one against the full text of
the passage it cites. If too few claims survive, the agent declines instead of
guessing. The agent calls an env-configured OpenAI-compatible endpoint first
and local Ollama second (default `qwen3.6:35b-a3b-q4_K_M`). There is no LLM SDK
in the project and no runtime mock, and `--offline` keeps a retrieval-only CI
path ([ADR-0004, amended](../architecture/adr/0004-llm-provider-abstraction.md)).

## How it works

The graph shows the full runtime path. The dotted seam is the only LLM boundary
(ADR-0004), and the verify loop is a hard gate in code, not an instruction in a
prompt:

```mermaid
flowchart LR
    Q[Question] --> E[Embed MiniLM]
    E --> F[FAISS top-50 + BM25 top-50]
    F --> R[RRF fuse k=60]
    R --> X[Cross-encoder rerank]
    X --> A[Agent loop]
    A --> D[Draft AnalysisResult]
    D --> S[Claim split]
    S --> N[Entailment check]
    N --> P[Repair ≤2 / drop]
    P --> O[Support floor 0.6]
    O -->|below floor| B[Abstain]
    O --> C[Cited answer]
    A -.-> T{{Corpus access}}
    A <-.->|ADR-0004 env-hosted ⇄ local| L{{Provider seam}}
```

Search runs CPU-only and unmetered. A question is embedded, matched by dense
FAISS search and BM25 keyword search, fused by reciprocal rank fusion,
reranked by a cross-encoder, and capped at 2 chunks per article so a two-page
question can see both pages. The agent's only corpus access is
`search_documents` / `read_excerpt`. Each drafted answer is claim-split,
entailment-checked, and repaired (at most 2 calls) or dropped before it ships;
below the 0.6 support floor the agent abstains. A bounded loop (12 requests, 16
tool calls, 200,000 input tokens) with a soft in-tool ceiling stops runaway
searches before they reach the hard rails.

## Pipeline

1. **Corpus**: a bounded stream of `wikimedia/wikipedia` (`20231101.en`) over
   five topics (Climate, Renewable energy, Aviation, Machine learning,
   Photosynthesis), at most 120 articles each plus exact-title anchors, with
   data-quality gates and a sha256-pinned dataset contract. Result: 593
   articles.
2. **Index**: paragraph-aware, title-prefixed chunking at 200 tokens →
   MiniLM-L6-v2 embeddings (L2-normalized) → FAISS `IndexFlatIP`. The top-50
   dense candidates fuse with the top-50 BM25 candidates by reciprocal rank
   fusion (k=60), the cross-encoder (`ms-marco-MiniLM-L-6-v2`) reranks, and the
   top-k keeps at most 2 chunks per article.
3. **Agent**: the tools `search_documents` / `read_excerpt` are the only corpus
   access, and the output schema is validated on every run and fails loudly.
4. **Evaluation**: 65 tuning questions, then 55 gate questions, then the first
   120-question final set (`final_v3`: 68 single-hop, 24 multi-hop, 28
   unanswerable), and finally a newly sealed 120-question set (`final_v5`, same
   mix) scored once. Recall@5/10 + MRR@5 sweeps, RAGAS + rubric-judge runs, a
   verify-then-answer A/B, per-query latency and estimated cost are all written
   to `reports/`.

## Key results

**The score held on questions the system had never seen.** My first final set
(`final_v3`) ended up being read four times while I chose and checked the
retriever, so a good score on it proved less than it seemed. I retired it and
wrote `data/golden_final_v5.json` (`68` single-hop, `24` multi-hop, `28`
unanswerable; `0/116` sealed-title overlap vs `sealed_v2` and `final_v3`),
preregistered the evaluation in `reports/final_v5/PREREG.md`, and scored it
once with the promoted S3 retriever, verify loop and bounded agent loop
(`reports/final_v5/`). Before the run I wrote down that a result within 0.03 of
the old F1 would count as a replication. It **replicates on a fresh sealed
set** (`|0.9302 − 0.9091| = 0.0211 <= 0.03`, gate G1).

Three behaviours sit behind that number. **It refused every question it had no
source for** (28 of 28), including the Mainz question above. **Nothing it
shipped was unsupported**: in the Czech feed-in tariff vs Mojave solar
question, for example, search ranked a correct passage first and the draft's
single claim, that both contracts run 20 years, passed on the first try. **When
it missed, it missed by staying quiet.** All 8 empty answers had a correct
passage ranked first. In the Griffon Aerospace vs Magellan Aerospace question,
one of the draft's two claims failed a literal negation check even after a
repair, so with 1 of 2 claims standing (below the 0.6 floor) the agent declined
rather than ship a half-checked answer.

**One caveat travels with all of these numbers.** The same model family
drafted, verified and graded every answer. A local model from a different
family, `qwen3.6:35b-a3b-q4_K_M` (`$0`), matched my labels `30/30` (`κ = 1.0`)
in calibration and agreed with **86.7%** of `final_v5` verdicts. But Cohen's
**`κ = 0.47`** misses the pre-set `0.60` gate (G2; `F1 0.8205 [0.7517,
0.8810]`, `16` disagreements: `12` multi-hop and `4` single-hop, including `6`
claim parse failures across `5` rows), so the **single-family** caveat stays.
The earlier `final_v3` pass (`reports/final_v3_e2e/`, checkpoint
`reports/runs/final_v3-432d6b705715/`) was read four times and is consumed.

| Metric (`n = 120`) | `final_v5` (fresh sealed, single-family) | `final_v3` (prior, consumed) |
|---|---:|---:|
| F1 (bootstrap 95% CI, 2,000 resamples, seed 42) | **0.9302 [0.8876, 0.9655]** | **0.9091 [0.8590, 0.9514]** (`final_v4_rerun`: `0.8466 [0.7869, 0.8969]`) |
| Precision / recall (answerable-positive) | **1.0000 / 0.8696** (TP 80, FP 0, TN 28, FN 12) | 0.9524 / 0.8696 (TP 80, FP 4 budget stops, TN 24, FN 12) |
| Strict accuracy (Wilson 95% CI) | **0.9000 [0.8333, 0.9419]** (`108/120`; rubric `111/120`) | **0.8667 [0.7944, 0.9162]** |
| Faithfulness (`n = 92`, 95% CI) | **0.9181 [0.8651, 0.9626]** | **0.8717 [0.8092, 0.9304]** |
| Gold-chunk recall@5 (`n = 92`) | **0.9565 [0.8935, 0.9830]** (article `1.0000`) | **0.9457** (`87/92`; R0 `0.9239`) |
| Unanswerable refusals (Wilson 95% CI) | **28/28 [0.8794, 1.0000]** | 24/28 [0.6851, 0.9430] (`v4`: 11/28 [0.2357, 0.5759]) |
| Budget stops / unsupported answers | **1/120** / **0/120** | 4/120 / 1/120 (`v4`: 24/120 / 2/120) |
| single_hop / multi_hop / unanswerable strict | 60/68 / 20/24 / 28/28 | 60/68 / 20/24 / 24/28 |
| Cross-family check (`qwen3.6:35b-a3b-q4_K_M`, `$0`) | 30/30 cal; **86.7%** [0.7944, 0.9162], **κ 0.47**, F1 0.8205 | — (v3 answers not persisted) |
| Final pass meter (answer path / incl. judging, cloud-equiv.) | **$0.9577 ($0.0080/q) / $1.3927 ($0.0116/q)** | $1.014 ($0.0084/q) / $1.458 ($0.0121/q) |

How to read the comparison (gate G3): the `final_v5` refusals (`28/28`, Wilson
`[0.8794, 1.0000]`) overlap `final_v3` (`24/28`, `[0.6851, 0.9430]`), so I
make no claim of improvement over `v3`, while both separate from
`final_v4_rerun` (`11/28`, `[0.2357, 0.5759]`). Precision uses *answerable* as
the positive class (actual positives = 92), so it is not "% of shipped answers
right". Both `final_v3` and `final_v5` are now consumed after scoring; any
future change needs another newly sealed set.

How this compares: S3's title prefixes, BM25 fusion, and reranking are a
lightweight relative of [Anthropic's Contextual
Retrieval](https://www.anthropic.com/engineering/contextual-retrieval), which
prepends LLM-written chunk context before embedding and BM25 indexing; this
project adds only article titles. [MiniCheck](https://arxiv.org/abs/2404.10774)
shows that a small trained fact-checker can replace hosted-LLM grounding checks
at much lower cost, an arm not tested here. [Wataoka et
al.](https://arxiv.org/abs/2410.21819) document self-preference and familiarity
bias in LLM judges, so same-family generation, verification, and grading leave
the 0.9091 result an upper bound. No like-for-like published score exists for
this custom question set and agent configuration.

The five figures below are rebuilt from the committed final artifacts
(`reports/final_v3_e2e/`, `reports/retrieval_baseline/`,
`reports/retrieval_sweeps/`); regenerate them with
`uv run python scripts/build_final_figures.py`.

The tournament that chose the retriever: hybrid search edges the plain-vector
baseline, with overlapping intervals.

![Retrieval tournament ladder: final_v3 recall@5 moves from 0.9239 (R0) to 0.9457 (S3), 85→87 of 92 with overlapping Wilson 95% intervals](../assets/projects/01-rag-agent/retrieval_ladder.png){ width="100%" }

The earlier final run, row by row: what it answered, what it refused, and
where each question type landed.

![Final-pass outcome: answer-versus-abstain confusion (80/4/24/12) and per-slice correctness on 120 final_v3 questions](../assets/projects/01-rag-agent/final_outcome.png){ width="100%" }

All three 120-question runs side by side. The sealed run matches the original
score; the same-question rerun shows how much refusals can swing when
questions end in budget stops.

![Comparison across v3, v4 fresh-answer rerun, and fresh sealed v5: F1 0.9091 / 0.8466 / 0.9302 with bootstrap 95% CIs, budget stops 4 / 24 / 1, and unanswerable refusals 24/28 / 11/28 / 28/28 with Wilson 95% CIs](../assets/projects/01-rag-agent/rerun_comparison.png){ width="100%" }

Every row of the earlier final run, classified. Misses are mostly empty
answers, not wrong ones.

![Failure taxonomy of the 120 final rows: 104 correct, 10 empty-answer, 4 budget-terminated, 1 unsupported-claim, 1 retrieval-miss](../assets/projects/01-rag-agent/failure_taxonomy.png){ width="100%" }

Each claim's path through verification: most pass on the first check, a repair
saves some, and the rest are dropped before the answer ships.

![Verify-loop claim accounting: 166 drafted, 16 mechanical fails, 150 judged, 148 supported, 159 accepted, 7 dropped](../assets/projects/01-rag-agent/verify_funnel.png){ width="100%" }

## How I tested the judges

A score is only as good as the judge that produces it, and my first judges were
not good enough. On the 194-label calibration set (Q3a, offline, labels by
construction), the local judge accepted 44.3% of all 194 claims (kappa 0.5464)
and the hosted judge accepted 39.7% of the unsupported claims it saw (kappa
0.6052). I rebuilt the calibration set (`judge_v2`) around one-detail changes
to true claims, the error a lenient judge waves through.

I then hand-labelled 30 judged claims without seeing the judge's labels, and
accepted seven corrections after an audit checked my labels against the cited
passages. After those corrections the judge agreed on all 30 (Wilson 95%
[0.887, 1.0]). The pre-correction labels are not committed. On the committed
147-claim audit, local `qwen2.5:3b` matched 28 of 30 hand labels and agreed
with 95.9% of committed claim labels (kappa 0.92). On `final_v4_rerun` (fresh
answers on the consumed `v3` questions), the same-family replication judge
scored F1 0.8466 vs 0.9091 (`24` budget stops, `11/28` refusals; weak local-3B
read 0.6626, 78.3% agreement / kappa 0.55).

For `final_v5` (120 newly sealed questions, `0/116` sealed-title overlap),
local `qwen3.6:35b-a3b-q4_K_M` (`$0`) first passed calibration against my
labels at 30/30 (`κ = 1.0`, Wilson `[0.8865, 1.0000]`), then re-judged all `83`
answered `final_v5` rows against single-query top-3 retrieval context. Overall
verdict agreement is **86.7%** (`104/120`, Wilson `[0.7944, 0.9162]`) and
answered agreement is **80.7%** (`67/83`, `[0.7096, 0.8777]`, `κ = 0.00`), but
overall Cohen's **`κ = 0.47`** (`0.4711`) misses the pre-set `0.60` gate
(`F1 0.8205 [0.7517, 0.8810]`, `16` disagreements: `12` multi-hop and `4`
single-hop, including `6` claim JSON parse failures across `5` rows). High raw
agreement with a low κ means much of the agreement could be chance when most
verdicts are "correct". Most disagreements are multi-hop, where the second
judge saw a single search's top three passages rather than the context the
agent cited. So while `final_v5` replicates `v3` F1 on a fresh sealed set
(`0.9302` vs `0.9091`), the missed `κ` gate keeps the single-family caveat on
both headlines. The revision history is in DESIGN.md.

## Development history

The numbers in this section come from earlier question sets and configurations.
They explain how the final design was chosen, and they must not be combined
with the final-pass denominators above.

**Tuning baseline (65 questions):** 44 single-hop, 11 multi-hop, 10
unanswerable (expected behavior: abstain). Retrieval is provider-independent
(embeddings only): recall@5 **0.831 (54/65, all tuning questions;
unanswerables counted as misses)** / recall@10 0.846, MRR@5 0.808, against a
0.031 random floor and a **0.677 word-match (lexical) floor**. Word matching is
the fair naive comparator: it uses no model, yet it finds two-thirds of the
answers. Embeddings beat it by **+0.154 recall@5**, which is the measured value
of the index. The chosen configuration (MiniLM, chunks=200, top_k=3, rerank ON)
holds full recall at −65% context cost.

Chunk size turned out not to matter for recall, so the smallest chunks won on
cost:

![Chunk-size sweep on 65 tuning questions: 200/400/800-token chunks tie at recall@5 0.831, so 200 tokens won on context cost](../assets/projects/01-rag-agent/chunk_size_sweep.png){ width="100%" }

**Selected provider:** hosted `kimi-for-coding` wins the 65-question
comparison. Costs are **cloud-equivalent estimates** at the public kimi-k2.8
reference card ($1/Mtok in, $4/Mtok out, cached reads 30%). The key is
membership quota, so these are rate-card equivalents, **never billed amounts**.

| Metric | Selected `kimi-for-coding` (n=65) |
|---|---|
| Failure taxonomy | 46 correct / 17 unsupported-claim / 2 retrieval-miss / 0 format-failure |
| Rubric faithfulness / answer relevance | **0.6209 / 0.6458** (incumbent 0.5504 / 0.5573) |
| Rubric context recall | 0.9636 |
| RAGAS faithfulness (95% CI) | **0.7337 [0.6562, 0.8131]** |
| RAGAS answer relevancy | **0.8602** (small regression from 0.8775) |
| RAGAS context precision / recall | 0.7609 / 0.9826 |
| Refusal accuracy / false abstention / cite-when-expected | 1.0 / 0.0545 / 0.9636 |
| Answer latency p50 / p95 | 25.888 s / 108.836 s |
| Answer-generation cost | $0.000906/query before judge/verify costs |

At this stage retrieval was already comparatively strong on the tuning corpus
(recall@5 0.831 vs 0.031 random), and **generation grounding was the dominant
measured failure mode**. That does not mean retrieval is solved in general. The
selected provider improves rubric faithfulness, answer relevance, and RAGAS
faithfulness; the small RAGAS answer-relevancy regression stays on the record.
Judge and verify costs are additional, and I claim no replacement total
tuning-suite cost. Figures and run records are in
`projects/01-rag-agent/reports/`.

### Earlier gate set

All tuning numbers above come from the 65 tuning questions. An earlier
55-question gate set was written fresh after tuning froze (32 single-hop, 10
multi-hop, 13 unanswerable: the original 15 questions plus 40 gated
expansions, each checked for corpus support, absent terms, and Jaccard
separation). It is scored separately by `evaluate --heldout` without RAGAS and
reported under `metrics.json → detail.heldout`. The selected `kimi-for-coding`
pass keeps 44 of 55 answers correct (0.80, CI [0.69, 0.89]). Operational
retrieval reads recall@5 **0.745**, recall@10 0.764, and MRR@5 0.718 (random
0.055). On the 42 answerable questions, rubric faithfulness is 0.6338 [0.5726,
0.7021], answer relevance 0.7114, and context recall 0.9762; 12 of 13 required
refusals succeed (accuracy 0.92, CI [0.77, 1.0]). The pass meters **241 calls
and $1.950667 cloud-equivalent** under the $3.00 cap, with p50 24.443 s and p95
126.811 s.

The failure taxonomy was the honest headline. Of the 11 failures, 9 retrieved
the relevant article at rank 1 (fetched and cited) yet kept unsupported claims,
one was a top-k demotion (relevant at rank 7, outside the fetch), and none was
a raw retrieval miss. The expansion questions passed an answerability gate, so
their retrieval reads are consistency checks, not stress tests. Generation
grounding, not retrieval, was the bottleneck.

A citation-correctness pass re-answered the sealed set once with claim-level
verify records persisted (`evaluate --citations`, `metrics.json →
detail.heldout_citations`; the headline `detail.heldout` is untouched): 258
claims over 42 verified answers, first-check support 0.903 CI [0.868, 0.938],
16 repaired / 11 dropped. The five unsupported-claim answers were drafted at
0.74 first-check support vs 0.93 for correct ones: the verifier bounds and
repairs, but it does not ground weak drafts. That pass meters 236 calls /
$1.583466 cloud-equivalent.

### Superseded grounding configuration

This pre-S3 configuration added verbatim evidence spans, deterministic
number/date/negation checks, bounded repair, and an evidence gate. Its results
use different question sets and must not be combined with the 65- or
55-question denominators above:

| evaluation | correct | unsupported-claim outcomes | decision |
|---|---:|---:|---|
| frozen 30-question stress re-run | 0.733 [0.567, 0.867] | 5, down from 11 | all no-regression gates passed |
| independent sealed set B (30 questions) | 0.633 [0.467, 0.80] | 9 | overall target passed; unsupported ≤6 and answer-expected ≥0.70 gates failed |

Set C failed because the verifier crashed, not because of answer quality.

The most expensive bug of this phase looked like a reasoning failure. The
answer schema required a citation, so an honest refusal was invalid output, and
on unanswerable questions such as *"What capacity was the Wave Hub marine
energy project off Cornwall designed to host?"* the agent kept searching for a
citation it could never find (about 33M tokens in one stress run). Making "no
answer" a valid output fixed it: all six unanswerable rows in set B were
refused correctly.

## Limits

Results cover 593 capped Wikipedia articles, not noisy enterprise corpora. Both
`final_v3` (read four times) and `final_v5` (read once) are now consumed.

The hybrid-search gain is small. On the promotion run (92 answerable `final_v3`
questions), `S3` moved `recall@5` `0.924` → `0.946` (`85` → `87` of 92) and `all-articles@5`
reached `0.8804`. A paired retrieval-only replay re-ran both retrievers
(`reports/retrieval_r0_vs_s3_mcnemar.json`). It measured S3 at 88/92 recall@5
and 0.891 all-articles@5, one question more than the promotion run on each. On
that replay, recall@5 is not significant (`p = 0.375`; 4 vs 1 discordant; 95%
CI `[−0.011, 0.087]`), and all-articles@5 moves `0.815` → `0.891` (9 vs 2;
`p = 0.065`; CI `[0.011, 0.152]`).

Generation, verification, and primary grading used one model family; the local
`qwen3.6:35b-a3b-q4_K_M` cross-family check reached `86.7%` agreement on
`final_v5` but missed the `κ >= 0.60` gate (`κ = 0.47`), so the single-family
caveat remains.

On `final_v5`, `8` answerable rows still returned empty answers and `1` hit the
tool budget (vs `24` budget stops on `final_v4_rerun`), so refusal and budget
stability across runs remains an open defect. The literal span checks
contributed: in three of those empty answers a claim was dropped because a
digit from a name or title (for example "MAG-24" or "RV-3") was not repeated in
the cited span. The scored runs did not enable the false-rejection diagnostic,
so the logged `0` mechanical false rejections is not a measurement.

## Reproduce

Follow the [Project README](https://github.com/amm-ds/portfolio/tree/main/projects/01-rag-agent)
for provider setup and commands. DVC covers corpus preparation, indexing, and
provider-backed evaluation; the original end-to-end pass and fresh-answer rerun
use committed scripts outside DVC.

## Links

- [Project README](https://github.com/amm-ds/portfolio/tree/main/projects/01-rag-agent/README.md): results, reproduce instructions, client-facing summary
- [DESIGN.md](https://github.com/amm-ds/portfolio/tree/main/projects/01-rag-agent/DESIGN.md): requirements, options considered (ChromaDB vs FAISS, reranking, provider abstraction), SLOs, failure modes
- Interactive report: `projects/01-rag-agent/reports/report.html`

## Data attribution

Corpus text is from Wikipedia (`wikimedia/wikipedia`, dump `20231101.en`),
licensed under
[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) and
[GFDL](https://www.gnu.org/licenses/fdl-1.3.html); content remains the property
of its authors. Corpus preparation is reproducible via
`dvc repro prepare_corpus` in the project directory.
````

## D. Containment edits outside the two files

The new `short_version` has to replace the old one word for word in two more places. Nothing else in those files changes.

1. **Root `README.md`**, Projects table row 01 (`README.md:50`): in the Highlights cell, replace the old `short_version` text, everything before `<br>Stack:`, with the new string. Keep `<br>Stack: …` and the rest of the row.
2. **`docs/projects/index.md`**, row 01 (`docs/projects/index.md:13`): in the "Impact in one line" cell, replace the old `short_version` text, everything before `<br>Pinned:`, with the new string. Keep `<br>Pinned: …` unchanged.
3. Then run `uv run python scripts/gen_story_short.py` to regenerate `apps/showcase-web/src/lib/storyShort.ts`.

## E. Self-check against the 7-item approval rubric

| # | Rubric item | Verdict | Evidence in the draft |
|---|---|---|---|
| 1 | The opening makes you want to read on | **Pass** (yours to judge) | `background` opens on a concrete, slightly paradoxical scene: the assistant refuses a question its model can answer, and the refusal is the feature. No bold slogan, no numbers in the first paragraph except the library size. |
| 2 | Each mechanism is explained as problem → fix → evidence | **Pass** | `training` has four `###` mini-stories, each in the order failure → fix → example → evidence, plus "What did not matter". `evaluation` frames six threats, each with its control and, where it happened, the real failure. `conclusions` leads with the schema bug as failure → fix → evidence → advice. |
| 3 | Each section from `data` onward has a real example | **Pass** | `data`: Kissinger, Czech/Mojave, Mainz (traces, `golden_final_v5.json`). `eda`: the anchor titles in `params.yaml`. `training`: Czech/Mojave as the two-page case. The "Boeing 737 MAX" and "Wright Flyer" lines are labelled illustrations. `evaluation`: the 30-claim audit and the `judge_v2` rebuild. `results`: Mainz, Czech/Mojave, Griffon/Magellan, MAG-24, RV-3. `conclusions`: the Wave Hub stress question. |
| 4 | No narrative paragraph has more than 4 numbers | **Pass, with the brief's one exception** | A scripted count over every narrative paragraph finds two paragraphs over 4 digit tokens. Both are the headline-with-CI sentences, which §2.2 allows once in `background` and once in `results`. Counting F1 and its interval as one figure, they hold 3 and 4. Digits inside quoted names ("MAG-24", "Boeing 737 MAX") are not quantities. |
| 5 | Each caveat is stated once, fully, where it bites | **Pass** | Single-family: stated fully in `results` and in Limits. `background` carries a one-sentence version, `evaluation` a pointer ("The results section gives the numbers"). Consumed test sets: told as a story in `data`, stated in Limits. Small hybrid gain: in `training` as "a consistent edge rather than a proven one", in full in Limits. Literal-check rejections: `results` and Limits. |
| 6 | Each card adds a consequence rather than repeating the paragraph | **Pass** | `background`: you can trace every claim, and independence is open. `data`: the headline comes from questions the system never saw. `results`: 80 of 92 answered correctly, every unsourced question refused, nothing unchecked shipped; what is open is independence, not accuracy. `conclusions`: the transferable pattern plus the two next steps. Each card has at most 2 numbers, no CIs and no run codes. |
| 7 | Every number is accounted for in the truth ledger | **Pass (preview in §F)** | A scripted diff of numeric tokens, old `story.yaml` against the draft, leaves 1 unaccounted token, `95,`, a punctuation artifact of the tokenizer: every 95% value is still present. The code-span diff leaves only formatting variants (`->` became `→`, spacing changes, de-backticked topic names). The docs page keeps every numeric token, all 27 table rows byte-identical, and all 6 image lines byte-identical. |

## F. Truth-ledger disposition preview

Method: I extracted every numeric token (`\d[\d,]*(\.\d+)?`) and every backticked span from the current `projects/01-rag-agent/story.yaml`, then checked each one against the draft in §B. The same numeric check ran on `docs/projects/01-rag-agent.md` against §C. Kimi re-runs this on the ported files as the formal ledger.

**Numeric tokens absent from the new `story.yaml`: none that carry a value.**

| Old token | Disposition |
|---|---|
| `256` (from `SHA-256`) | Kept: Protocol, "locked by SHA-256 hashes" |
| `95,` | Tokenizer artifact of "95%," followed by a comma; every 95% interval is present |

**Backticked spans whose exact text changed (the value is kept in each case):**

| Old span | Where the value lives now |
|---|---|
| `Δ = +0.0211`, `±0.03` | Exact numbers: "\|0.9302 − 0.9091\| = 0.0211 ≤ 0.03, gate G1"; prose: "within 0.03 … gap is 0.021" |
| `TP = 80, FP = 0`, `TP = 80, FP = 4`, `TN = 24`, `FN = 12` | Results table "Confusion" row; Exact numbers |
| `90.0% [0.8333, 0.9419]` | Exact numbers: "strict accuracy 90.0% (0.9000, 108/120, Wilson [0.8333, 0.9419])" |
| `recall@5 0.9565 [0.8935, 0.9830]` | Objectives and results tables; Exact numbers |
| `1.0000 [0.8794, 1.0000]` | Exact numbers: "28/28 refusals (1.0000, Wilson [0.8794, 1.0000])" |
| `0.9239 -> 0.9457`, `0.7917 -> 0.8333`, `85→87 of 92` | Measured alternatives and Exact numbers, written with "→" |
| `κ 0.47 < 0.60` | Limits: "Because κ < 0.60"; evaluation table "κ 0.47 … (gate 0.60)" |
| `recall@5 >= 0.60` | Objectives table "at least 0.60" |
| `86 of 194` | Exact numbers: "86 false acceptances … 194-claim" (see A2) |
| `top_rank 1` | Exact numbers trace line: "ranks the gold chunk first" |
| `fusion_arm_comparison` | Measured alternatives, kept as a code span |
| `Climate`, `Renewable energy`, `Aviation`, `Machine learning`, `Photosynthesis` | `data` prose, as plain words (topic names, not code) |

**Claims and caveats, checked one by one (all kept):** pre-correction labels not committed; Wilson intervals overlap (S3 vs R0); no superiority claim over v3 refusals; v3 answer texts not persisted; no end-to-end F1 for R0; same-family results are upper bounds (Wataoka); no like-for-like published score; scope (593 capped articles, off-topic unanswerables, no near-miss traps); budget-exit variance as an open defect; cloud-equivalent and never billed; precision is answerable-positive, not "% of shipped answers right"; v4 repeats the v3 questions; both final sets consumed.

**Claims changed on purpose:**

- "zero false rejections": replaced (A1).
- "missed 86 of 194" in prose: softened, with the numbers kept (A2).
- The LM Wind Power trace: moved from `results` prose to the Exact numbers trace line, and replaced in prose by stronger sealed-set examples.
- "Next, we … ([X →])" transitions: removed, all 7 of them.
- Figure IDs in prose: removed. They stay as `figures:` keys and caption keys.

**Values added from committed artifacts (new to the story, not new measurements):**

- `final_v5` verify ops: 5 verify abstentions and 31 claim-free outputs skipped (`reports/final_v5/metrics.json:56-57`).
- Claim funnel `132 / 13 / 15 / 8` in the results table (`metrics.json:64-75`).
- `rubric 111/120` (already on the docs page).
- `17` of `24` v4 budget stops on unanswerable rows (already in the old conclusions).
- `$6.50` hard cap and the bootstrap seed (`PREREG.md`).
- `diagnose_mech` false (A1).

**Docs page:** no numeric token is lost. `0.946` moved from the old blockquote into Limits ("`0.924` → `0.946`"). The 4 strings `check_headline_numbers.py` requires on this surface (`0.9302`, `28/28`, `86.7`, `0.47`) are all present.

## G. Gate pre-checks run on a scratch copy

I assembled §B into a scratch `projects/01-rag-agent/story.yaml` outside the repo and ran:

- `uv run python scripts/lint_story_language.py --projects-root <scratch>`: **0 errors, 3 advisory warnings.**
  - `results` section budget: 1,094 against 750.
  - Main-thread budget: 3,845 against 3,600.
  - `data` long sentence: the 48-word quoted Czech/Mojave question. I left it as is because it is a verbatim quote.
- `portfolio_core.story.load_story` on the scratch copy: schema valid. `short_version` is 264 characters (≤ 280).
- Substring check for every `check_headline_numbers.py` claim on `story.yaml`: `0.9091`, `0.946`, `28/30`, `95.9`, `0.92`, `0.9302`, `28/28`, `86.7` and `0.47` are all present.
- `check_short_copy` containment on §C's opening blockquote: passes, using the script's own `docs_opening_blockquote` and `norm`.
- Diagram fences: `01-rag-pipeline` and `auto-01-rag-agent-1` are both registered. `01-rag-pipeline` stays in `background`, as `diagramSpecs.test.ts` requires.
- No "we", "our", "the owner" or "the author" in either file. No em dashes in prose. The 2 that remain are "—" placeholders in table cells.

Not run, because they need the real files in place: `gen_story_short.py --check`, `check_docs.py`, `mkdocs build --strict`, `npm test` / `npm run build`. Those are Kimi's port gates (brief §4).
