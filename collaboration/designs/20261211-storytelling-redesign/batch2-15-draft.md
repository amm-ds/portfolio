# Batch 2 · Project 15 (`15-dynamic-pricing-rl`): Draft v1

Date: 2026-12-12
Designer: Claude Code (editorial owner)
Owner: amm-ds
Status: draft v1, ready for owner markup
Inputs: `docs/engineering/storytelling-guide.md`; `02-rollout-plan.md` §4 (Batch 2 → 15) and §6 (F-15a); exemplars `projects/01-rag-agent/story.yaml` and `projects/09-agentic-workflows/story.yaml`; base commit `eae3d596`

## How to read and mark up this draft

- **§A** lists the fact flags and judgment calls. A2 and A3 need a yes or no.
- **§B** is the complete replacement for `projects/15-dynamic-pricing-rl/story.yaml`. `roadmap`, `key_concepts` and `figure_captions` are copied byte-identical (diffed), so the block is the full file.
- **§C** is the complete replacement for `docs/projects/15-dynamic-pricing-rl.md`.
- **§D** gives the new `short_version` and its containment edits.
- **§E** is the rubric self-check, the scratch gate results and the truth ledger.

## Section map and word counts

Counts come from the live `lint_story_language.py` parser (backticked words counted). "Prose only" leaves out table rows.

| Section | Lint words (old) | Lint words (new) | Prose only | Opening move | Real example(s) |
|---|---:|---:|---:|---|---|
| `background` | 155 | 214 / 220 cap | 214 | Failure, as a direct answer: "The learned pricing policy lost." | — (scene; the fixed rule's climb to the top step) |
| `objectives` | 228 | 449 | 368 | The naive approach (pick a weak opponent, fine violations in the reward) | The P1/P2/P3 contract table |
| `data` | 209 | 394 | 349 | The one property that makes the data hard (M5 shows sales, not price response) | `FOODS_3_252_TX_2` (24–47 units a day), `FOODS_2_128_TX_2` (109 units per episode), episode 89's spec |
| `eda` | 201 | 256 | 208 | A finding ("there is no average product") | Episode 89's identical first three days (45, 24, 30 units) proving common random numbers |
| `training` | 318 | 556 | 527 | The obvious design and why it fails (fines instead of masks) | Episode 773's weekly price changes; the mask code; the B1 tuning grid |
| `evaluation` | 278 | 351 | 351 | A failure of the measurement itself (per-policy intervals overlap) | The access log's three reads; B1 above the bound on 350 of 1,000; episodes 89, 654, 773 drawn by seed |
| `results` | 450 | 760 | 617 | The surprise ("The policy that beat my learner barely does anything.") | Episode 773 (the learner's win), the post-hoc slice, stress means |
| `conclusions` | 705 | 1,628 (708 visible) | 1,405 | A lesson led by its story (the tuning grid already named the winner) | Five transferable lessons |
| **Main thread (7 sections)** | **1,839** | **2,980** | **2,634** | | |

At about 250 words per minute, the 2,634 prose words read in roughly 10.5 minutes, well inside the guide's 12–15 minute promise and well under 01's 3,845 ceiling. Bold openers: 0 of 8 (was 8). Old lint on this story: 0 errors, 16 warnings; new: 0 errors, 0 warnings. `(#sec-…)` links: 0 (was 7). "we"/"us"/"our": 0 in both files (was 12 in the story). Figure IDs in prose: 0 (was `calibration_overview`, `profit_vs_baselines`, `price_traces`, `bound_share_by_rho`, `gap_by_slice`). Cards: `background`, `results`, `conclusions` (each 0 digits). Code spans in main-section prose: 7 (`PricingEnv`, `MaskablePPO`, the two series IDs, and `k`, `p_ref`, `action_masks` in table cells).

## A. Fact flags & notes

**A1. F-15a honoured: ASCII `-1.86` on all three surfaces, and ASCII minus throughout 15.** The protected strings are `0.5120` and `-1.86` with a hyphen-minus (U+002D). Counts in the drafts: `story.yaml` 6× `0.5120` and 7× `-1.86`; docs page 2× and 2×; `short_version` 1× and 1×. U+2212 `−1.86` occurs 0 times anywhere. For consistency inside the article I kept every negative number in 15's prose and tables as ASCII (the existing files are ASCII throughout), so the ledger has no sign-format variants. The unchanged captions keep their U+2212 *operator* in "RL − B1"; that is not a number.

**A2. The surprise is told as a simulator property (needs a yes).** The story says the top price wins "because of what the simulator assumes", and the `short_version` ends "the simulator's assumed elasticity rewards the top price". Evidence, all committed:
- B1's training grid rises at every one of the seven ladder steps, 0.1410 → 0.5238, peaking at the cap (`reports/baselines_val.json` `train.b1_grid`).
- The gap moves monotonically with the assumed elasticity mean: -3.52% at -1.5, -1.86% at -2.5, -0.40% at -3.5 (`reports/metrics.json`).
- The post-hoc slice points the same way (most sensitive third: interval includes zero).
- DESIGN.md §6 already rejects M5 price variation as a causal elasticity estimate.

The mechanism sentence ("the margin a higher price adds outweighs the sales it loses, all the way to the cap") is a restatement of the rising grid in words, not a separate measurement, and the next sentence says it "is a property of the simulator's prior, not a finding about shoppers". If you prefer a softer `short_version`, the fallback is "…; under the simulator's assumptions the top price step pays best." (278 characters).

**A3. Values added from committed artifacts (needs a yes).** None is a new experiment. All come from files the sealed run already wrote:
- **Trace episodes** (`reports/test_episodes.json` `price_traces`, `sets.test`): series IDs, elasticities, stock pressure, per-episode B1/RL profit (89: 0.3719/0.3646; 654: 0.5643/0.5472; 773: 0.4192/0.4261) and units sold (2,044/2,323; 109/107; 636/742). Episode 773 is the one traced episode the learner won. That is mildly *flattering* to the learner, which is why the story says right after it that it lost the other two, and gives the 35.1% overall win rate.
- **First-week sales** of `FOODS_3_252_TX_2` (24–47 units a day; days 0–2 sold 45, 24, 30 under both policies, which is the common-random-numbers demonstration in `eda`).
- **The learner's price pattern** (it mostly steps between 1.20× and 1.30× every 7–12 days after copying B1's opening climb; episode 773 changed price on days 7, 14, 21, 28). I derived this from the traces; one dip to 1.10× in episode 89 is why the text says "mostly".
- **B1 grid values** (0.14 at 0.70× to 0.52 at 1.30× in prose; all seven values in Measured alternatives).
- **Calibration**: `k` third quartile 2.88 and `p_ref` minimum 0.2 ("about 20 cents") from `reports/experiment_log.json` / `data/calibration.json`.
- **Access log**: three reads within four minutes on 25 November 2026 (`reports/sealed_access.json`, 19:00:30 → 19:04:16 UTC).
- **Training time**: "about an hour" per seed on CPU (`reports/ppo_val.json` `wall_clock_s` 3,696–3,773 s).
- **Slice sizes** 334/333/333 (`reports/gap_by_slice.json`).
- **Stock pressure definition**: starting stock = expected demand at the usual price over the episode ÷ rho (`src/dynamic_pricing/env.py`, `reset`).

**A4. A claim of absence, checked.** `training` says "I did not test the learner without this history encoder, so I claim nothing about how much it helped." DESIGN.md §6 lists a dense-only encoder as "viable" but records no run, and no report file holds an ablation.

**A5. `evaluation` opens on the overlap of the per-policy intervals.** B1 [0.5160, 0.5277] and RL [0.5065, 0.5177] overlap, while the paired interval is entirely below zero. This is arithmetic on the committed table, and it turns the old figure tour into the threat "unpaired intervals hide a real gap".

**A6. Structure moves.**
- The six-row policy table moved from `evaluation` to `results`, where the verdict lives. Rows are byte-identical. The comparison table gained two stress rows (values already in the old prose).
- The old `results` interval ledger (slices by elasticity and rho) became two prose sentences plus a slice table in Exact numbers. The post-hoc, uncorrected caveat is stated once in `results` and once in Limits (new bullet), as the brief asks.
- The UB / 350-of-1,000 caveat is stated fully in `evaluation` (where the bound is introduced as a threat) and in Limits. `objectives` and `results` carry short pointers only.
- Old `conclusions` sub-sections "Results summary" and "What the experiment taught" merged into `## What I would reuse`. Every number from "Results summary" is in Exact numbers.
- Two new Limits bullets: **Grid edges** (moved from old `training` prose) and **Post-hoc slices**. One more: **Consumed test sets** (from the project README's Limits; not new).

**A7. Diagram fences: all 5 kept, none stale.** I checked every node label against `reports/metrics.json` and `params.yaml`:
- `15-pricing-pipeline` stays in `background` (required by `diagramSpecs.test.ts`). Its "−1.86%" uses U+2212, but the checker does not read diagram specs, so F-15a is unaffected.
- `auto-15-dynamic-pricing-rl-1` stays in `objectives`, `-2` in `data`, `-3` in `training` (moved below the code excerpt) and `-4` in `conclusions`. Each fence now has a one-line "what it proves" sentence. None is reused.

**A8. Unchanged blocks.** `roadmap` (required), `key_concepts` and `figure_captions` are byte-identical to the current file. None contains "we" or "us". The captions keep their exact numbers, and the prose refers to each chart by what it shows.

**A9. Docs page.**
- The blockquote is replaced with the new `short_version`. The TL;DR is replaced by two first-person paragraphs that retell the `background` scene with no code spans or paths.
- `## Sealed results` now opens with the loss and the 1.30× surprise. All 8 table lines and all 5 image lines are byte-identical, and each image has a one-line lead-in.
- `## Limits and next step` became a short paragraph plus bullets that mirror the story's Limits.
- No heading was renamed. The inbound-anchor grep found 0 links to this page's anchors.

**A10. Shared fact with 02.** Both pages now say the M5 files are pinned by checksum and come from project 02. 15 says "three files from project 02's pinned copy of the Walmart M5 data … refuses to run if a file's checksum changes". 02 says "pinned by checksum". This is consistent. The exact date window and "SHA-256" moved to Protocol.

## B. Full `story.yaml`

Target: `projects/15-dynamic-pricing-rl/story.yaml` (complete file).

````yaml
project_id: 15-dynamic-pricing-rl
short_version: "A masked PPO pricing policy lost to a tuned fixed price on 600 M5-calibrated series: 0.5120 vs 0.5217 sealed mean profit, -1.86% (paired 95% CI [-0.0114, -0.0080]). It beat three simpler rules with zero violations; the simulator's assumed elasticity rewards the top price."
sections:
- id: background
  text_md: |
    The learned pricing policy lost. I gave a reinforcement-learning agent 91 days to price each product in a shop simulator calibrated from Walmart's M5 sales data. It had to obey hard rules: one price step at a time, at most one change a week, and no selling stock it did not have. It learned well enough to beat three simple pricing rules. It did not beat the fourth, a rule that walks the price up to the top of the ladder and holds it there.

    ```diagram 15-pricing-pipeline
    ```

    The fixed-price rival is locked before the learner trains, and the test set is read exactly once, so nothing could be tuned toward a win.

    On 1,000 sealed test episodes, the learner averaged 0.5120 normalised profit against 0.5217 for the fixed price, a relative lift of -1.86% (paired 95% interval -0.0114 to -0.0080). None of the five pricing policies broke a rule. The caveat: these are simulator results, and the top price wins under a shopper response to price that I assumed rather than measured from M5.

    **In plain terms:** A simple fixed price beat the learning system in this simulation, so I would not deploy the learner. What I would keep is the test bench, which made the loss impossible to miss.
  figures: []
- id: objectives
  text_md: |
    The easy way to make a pricing agent look good is to choose its opponent and its safety rule after the fact. Pit it against a weak baseline, such as never changing the price, and almost any learner wins. Fold rule-breaking into the reward as a fine, and the agent can quietly trade a violation for extra profit. So I fixed three tests before training started, and wrote down which of them could decide the verdict.

    ```diagram auto-15-dynamic-pricing-rl-1
    ```

    Only the first two tests can produce the verdict; the third explains it and cannot rescue a failure.

    **Beat the best tuned rule, by a margin.** The primary test (P1) compares the learner with the strongest fixed rule, B1, which was tuned and locked before the learner was trained. The learner must earn at least 1.0% more on average, and the paired 95% interval for the difference must sit above zero. A win inside the noise does not count.

    **Break no rules, and count violations outside the reward.** The hard gate (P2) requires zero violations from every executable policy on every test episode. The learner never sees an illegal price, because a mask removes illegal moves during both learning and prediction, and violations are counted separately from profit, so a fine can never hide one.

    **Explain, never rescue.** The third test (P3) reports how close each policy gets to a theoretical bound at each stock level, and repeats the test with shoppers assumed more and less sensitive to price. These checks can explain a result. They cannot turn a failed P1 into a pass.

    Profit here means normalised profit: each day's margin, plus the value of any stock left at the end, divided by the revenue the product would earn at its usual price. That puts a slow seller and a best seller on one scale. The bound comes from a relaxed plan that knows the true price response and ignores the step and cooldown rules. No real policy can follow it, which is why the evaluation treats it with care.

    Looking back, the bar was steeper than it sounded. The bound sits only 1.42% above B1, so a 1.0% lift meant capturing about 70% of the remaining headroom.

    | Test | Threshold, fixed before training | Sealed result | Verdict |
    |---|---|---:|---|
    | P1, primary | Lift over locked B1 of at least +1.0%, paired 95% interval above zero | -1.86%, interval entirely below zero | **Fail** |
    | P2, hard gate | 0 violations for B0, B1, B2, B3 and RL on all 1,000 test episodes; `action_masks` on every learned prediction | 0 for all five | **Pass** |
    | P3, context only | Bound share by stock pressure; elasticity means -1.5 and -3.5 | Reported in results | Cannot rescue P1 |
  figures: []
- id: data
  text_md: |
    M5 can tell a simulator how much a product sells, but not what a price change would do to those sales. That gap shaped the data design. Calibration reads three files from project 02's pinned copy of the [Walmart M5 data](https://amm-ds.github.io/portfolio/data-registry/m5-nixtla-mirror/), uses a fixed window of sales history, and refuses to run if a file's checksum changes.

    ```diagram auto-15-dynamic-pricing-rl-2
    ```

    Real sales history and the assumed price response enter on separate paths, and both are frozen before any policy is scored.

    From each of 600 store-item series, calibration takes four things: average daily sales, how a week's sales divide across its seven days, how bursty sales are (the spread of a negative-binomial model), and the usual price. The series differ enormously. A Texas food item, `FOODS_3_252_TX_2`, sold 24 to 47 units a day in the first week of its test episode; another, `FOODS_2_128_TX_2`, sold 109 units in its whole test episode under the fixed rule.

    I split by product, not by series, so the test never prices a product the learner already saw in another store. A fixed seed assigns each product to one split, and products outside the three splits are left out.

    Price response is an assumption, and I treat it as one. Each episode draws an elasticity, the percentage change in sales for a one-percent change in price, from a truncated normal prior centred on -2.5 with standard deviation 0.8. The prior is anchored to the Bijmolt et al. (2005) meta-analysis. M5 records what sold at the prices Walmart chose; it cannot show what a different price would have caused.

    An episode pairs one series with one drawn elasticity and one level of stock pressure. Starting stock is the product's expected demand at its usual price over the episode, divided by 0.7, 1.0 or 1.3, so higher pressure means a thinner shelf.

    Before the sealed read, I froze and hashed every episode specification for the test and both stress settings. Episode 89 of the test set, for example, prices the first Texas item with an elasticity of about -3.9 under the tightest stock.

    | Split | Products | Store-item series | Used for |
    |---|---:|---:|---|
    | Train | 140 | 267 | Learner training; 2,000 episodes to tune the rule baselines |
    | Validation | 30 | 57 | Choosing the learner seed and locking B1 (300 episodes) |
    | Test | 30 | 58 | One sealed read: 1,000 episodes, plus 2 × 500 stress episodes |
  figures: []
- id: eda
  text_md: |
    The first look at the calibrated panel showed that there is no average product. A typical series sells about 7 units a day and the busiest about 97. A quarter of the series sit at the floor of the burstiness parameter, and the usual price runs from about 20 cents to about 15 dollars.

    | Quantity, 600 series | Median | Middle half | Maximum |
    |---|---:|---:|---:|
    | Recent demand, units a day | 7.13 | 4.73 to 11.01 | 96.54 |
    | Spread `k` (negative binomial) | 1.29 | 0.5 (floor) to 2.88 | 32.45 |
    | Usual price `p_ref` | 1.64 | 0.97 to 2.50 | 14.97 |

    I kept the long tails rather than trimming them. A pricing rule tested only on mid-volume products would say little about a shelf that holds both a slow seller and a best seller. The calibration chart beside this section shows how far those right tails run.

    That spread forced a second decision. With products this different, two policies scored on different random demand could differ by luck alone. So each episode carries its own fixed stream of random draws, and every policy prices against the same draws. The traced episodes show it working: on the first three days of episode 89, the learner and the fixed rule set the same price and sold the same 45, 24 and 30 units.

    The spread also meant one total could hide a weak case. A policy could do well on generous stock and badly on a thin shelf, so the results also report each stock-pressure level separately.
  figures: [calibration_overview]
- id: training
  text_md: |
    The obvious way to teach an agent pricing rules is to fine it whenever it breaks one. That fails in two ways. The agent can learn that a violation is worth its fine, and a violation count buried in the reward is no longer an independent safety check. So the rules live in the environment, and the learner never gets the chance to break them.

    ### Masks instead of fines

    The simulator (`PricingEnv`) runs a 91-day episode on a seven-step price ladder from 0.70× to 1.30× the usual price. Before every decision, it hands the learner a mask of the legal moves: at most one step from the current price, and no change within seven days of the last one. Sales can never exceed stock, and a fixed random stream drives each day's demand.

    The traces show the mask at work. In episode 773, the learner changed price on every seventh day for its first month, each time on the earliest day the wait allowed. Every learner seed recorded zero violations on validation, and the kept seed recorded zero across all 1,000 sealed test episodes.

    The mask is short enough to read. Look at how the one-step and cooldown rules combine into a single legal-move flag:

    ```python
    def action_masks(self) -> NDArray[np.bool_]:
        """Mask C1-C3: ladder band, one-step changes, seven-day cooldown."""
        if self._spec is None:
            raise RuntimeError("reset with an EpisodeSpec first")
        mask = np.zeros(len(MULTIPLIERS), dtype=np.bool_)
        for action in range(len(MULTIPLIERS)):
            change = action - self._current_action
            one_step = abs(change) <= 1
            cooldown = (
                change == 0
                or self._last_change_day is None
                or self._day - self._last_change_day >= 7
            )
            mask[action] = one_step and cooldown
        return mask
    ```

    Excerpt from [env.py](https://github.com/amm-ds/portfolio/blob/main/projects/15-dynamic-pricing-rl/src/dynamic_pricing/env.py). A move is legal only if it is one step or less and, when it changes the price, the last change was at least seven days ago.

    ```diagram auto-15-dynamic-pricing-rl-3
    ```

    Every stage of the learner sits behind that mask, from the simulator through to the seed that was kept.

    ### What the learner sees

    The learner reads the last 14 days of its own prices and sales through two small convolution layers, and joins those features with the current stock and time features. A masked policy-gradient learner (`MaskablePPO`) uses separate policy and value networks of two 64-unit layers each. I did not test the learner without this history encoder, so I claim nothing about how much it helped.

    ### Choosing the learner on validation only

    A single training run can be lucky, so I trained three seeds of 3,000,000 steps each and kept the one with the best mean over 300 validation episodes. Seed 1 won by a hair, and only its checkpoint was kept. No test episode helped choose it.

    | Seed | Validation mean normalised profit (300 episodes) | Violations |
    |---|---:|---:|
    | 0 | 0.512536 | 0 |
    | **1 (kept)** | **0.514370** | 0 |
    | 2 | 0.514288 | 0 |
    | B1, the locked fixed rule | 0.5225 | 0 |

    The last row matters. The fixed rule already beat every seed on validation, so the test loss was visible before the sealed read.

    ### Tuning the rules gave the first warning

    A learner should face rules tuned as carefully as it was. I tuned each rule baseline on its own batch of training episodes. For B1, I tried every fixed step of the ladder, and the score rose at every one, from 0.14 at 0.70× to 0.52 at 1.30×.

    So the best fixed price is simply the highest one allowed, and the cap binds: a higher step, had the ladder offered one, might have scored more. The markdown rule (B2) has the opposite problem. Its best setting, cutting price when sales fall 20% behind plan and holding when they run 5% ahead, sits at a corner of its grid, so B2 may be under-tuned.
  figures: []
- id: evaluation
  text_md: |
    Looked at one policy at a time, the learner and the fixed rule are not clearly different. Their 95% intervals on the sealed test overlap, and a reader of the profit chart beside this section could call it a tie. It is not one, and the reason is the first of five ways this comparison could have misled.

    **Unpaired intervals hide a real gap.** Most of the noise in a single policy's average comes from the episodes themselves: some products sell more, some shelves run out. Because every policy faced the same random draws, I compare the two policies episode by episode and resample those paired differences 2,000 times. Shared noise cancels, and the paired interval sits wholly below zero. The chart's overlapping intervals are shared demand noise, not a tie.

    **The test could be read twice.** One command scored all five policies and the bound on the test set and both stress sets. An append-only access log records exactly three reads, in order, all within four minutes on 25 November 2026, and the evaluator refuses to run a second time.

    **The rival could be picked after the fact.** B1 was tuned on training episodes and locked on validation before the learner trained. The verdicts are computed in code from a pre-registration whose hash was fixed before the sealed read.

    **The bound could be mistaken for a ceiling.** The relaxed bound caps expected profit, not each noisy episode. B1 beats it on 350 of the 1,000 test episodes, because a lucky run of demand can lift one episode above an average-case plan. So bound share, a policy's mean profit as a share of the bound's mean, means something only as a ratio of means, never for a single episode.

    **The traces could be cherry-picked.** The three price paths shown in the results, episodes 89, 654 and 773, were drawn by a fixed seed before any outcome was seen, and traced during the single sealed pass.

    One threat has no control. Only one learner seed reached the test, so its run-to-run variance on the test is not measured (see Limits).
  figures: [profit_vs_baselines]
- id: results
  text_md: |
    The policy that beat my learner barely does anything. It steps the price up once a week, from 1.10× on the first day to 1.30× on day 14, the top of the ladder, and holds it there for the rest of the episode.

    On the sealed test of 1,000 episodes, the learner averaged 0.5120 normalised profit and that fixed rule 0.5217. The relative lift is -1.86%, well short of the margin the primary test required. The paired 95% interval for the difference runs from -0.0114 to -0.0080, and the difference stayed below zero in all 2,000 bootstrap resamples. P1 fails. All five executable policies finished every test episode with zero rule violations, so P2 passes.

    **It beat every rule that discounts or adapts.** Against the usual-price rule B0, the markdown rule B2 and B3, an adaptive rule that keeps testing prices and shifts toward the ones that pay (Thompson sampling), the learner earned 24.72%, 28.69% and 1.82% more. The narrow margin over B3 is the honest one: both learn from sales, and the learner is only slightly better at it.

    **The top price wins because of what the simulator assumes.** The tuning curve from the training section gives the reason. Under the price response I assumed, the margin a higher price adds outweighs the sales it loses, all the way to the cap, so the best fixed rule is the highest price allowed. That is a property of the simulator's prior, not a finding about shoppers. The stress tests point the same way. When I assumed shoppers less sensitive to price, the learner fell further behind, by 3.52%. When I assumed them more sensitive, the gap narrowed to 0.40%.

    **The learner keeps testing a lower price.** In all three traced episodes, it copies the fixed rule's opening climb within a few days, then mostly steps between 1.20× and 1.30× every seven to twelve days, about as often as the cooldown allows. The price-path chart beside this section shows that pattern against the fixed rule's flat line.

    Episode 773 is where the pattern paid: the learner sold about a sixth more units than the fixed rule and finished slightly ahead. In the other two traced episodes, it finished behind.

    **The gap closes where shoppers are most price-sensitive.** After the sealed read, I split the paired test episodes into thirds by the elasticity each one drew. This analysis is post-hoc and its intervals are not corrected for multiple comparisons, so I read it as a pattern, not a finding. In the least sensitive third, the learner trails by about 0.017. In the most sensitive third, the gap shrinks to about 0.001 and its interval includes zero. The learner wins 35.1% of all paired episodes, and the gap stays negative at every stock-pressure level. The slice chart shows each interval.

    **Both policies get close to the bound.** The learner reaches 96.76% of the relaxed bound overall and the fixed rule 98.60%, a ratio of means (see Evaluation). The learner's share slips a little as stock tightens, as the bound chart shows.

    Each of the three training runs took about an hour on a CPU, and the sealed evaluation was a single command. The first table gives every policy on the sealed test, with per-policy bootstrap intervals. The second gives the comparisons behind the verdict.

    | Policy | Mean normalised profit | 95% mean CI | Bound share | Violations |
    |---|---:|---:|---:|---:|
    | B0 reference | 0.4105 | [0.4052, 0.4160] | 77.59% | 0 |
    | B1 static 1.30× | **0.5217** | [0.5160, 0.5277] | **98.60%** | 0 |
    | B2 markdown | 0.3978 | [0.3933, 0.4022] | 75.19% | 0 |
    | B3 Thompson | 0.5028 | [0.4970, 0.5090] | 95.03% | 0 |
    | RL masked PPO | 0.5120 | [0.5065, 0.5177] | 96.76% | 0 |
    | UB — expected-profit bound | 0.5291 | [0.5237, 0.5348] | 100.00% | n/a |

    | Comparison on sealed test | Result |
    |---|---:|
    | RL versus locked B1 | **-1.86%; P1 fail** |
    | RL versus B0 / B2 / B3 | +24.72% / +28.69% / +1.82% |
    | Executable-policy violations | **0; P2 pass** |
    | Stress, elasticity mean -1.5: RL versus B1 / B3 | -3.52% / +1.75% |
    | Stress, elasticity mean -3.5: RL versus B1 / B3 | -0.40% / +1.34% |
    | P3 stress and bound analysis | Context only |

    **In plain terms:** The learner priced competently and never broke a rule, but a fixed top price made more money, and how much more depends on how strongly the simulator assumes shoppers react to price. Before building a better learner, I would test that assumption.
  figures: [price_traces, bound_share_by_rho, gap_by_slice]
- id: conclusions
  text_md: |
    ## What I would reuse

    The contest was settled before the sealed read, and the signs were in the tuning results. The fixed rule's score rose at every step of the price ladder and peaked at the cap, and on validation it already beat every learner seed. Both said that the simulator's assumed price response, not the learning method, would pick the winner. **If your best simple rule lands on the edge of its search grid, test the simulator's assumptions before you train anything, because the edge means the assumptions are choosing the winner.**

    **Mask illegal actions instead of fining them.** Every executable policy finished the sealed test with zero violations, and the safety gate was scored apart from profit. If the rules are hard, put them in the environment, where the learner cannot weigh them against reward.

    **Pair every comparison.** The learner's and the fixed rule's own intervals overlap, yet the paired gap was below zero in every resample. If you compare policies in a simulator, give them the same random draws and bootstrap the differences.

    **Lock the rival and read the test once.** B1 was locked before the learner trained, and the evaluator refuses a second read of the test. That is what makes -1.86% a result rather than the start of a tuning loop.

    **Expect a fixed price to be hard to beat.** Gallego and van Ryzin ([1994](https://doi.org/10.1287/mnsc.40.8.999)) establish conditions where a fixed price is asymptotically optimal under known stochastic demand and finite inventory, which explains why a strong fixed rule can leave little headroom.

    ```diagram auto-15-dynamic-pricing-rl-4
    ```

    The reusable part is the test bench: the calibrated environment, common-random-number pairing, action masks, the fluid expected-profit bound, the baseline tournament and the one-read audit trail. Future work should test richer demand, such as price memory or substitution, or different training objectives on development splits, then open a fresh sealed protocol. This consumed test set must not become a tuning loop.

    ## Limits

    - **Simulator results only:** no real prices were changed and no actual revenue was measured. Normalised profit is a simulation score, not a financial forecast.
    - **Assumed elasticity:** price response is a prior anchored to Bijmolt et al. (2005), not causal M5 elasticity, and the winning top price depends on it. Under stress means -1.5 and -3.5, the learner trails B1 by 3.52% and 0.40%.
    - **No price memory or substitution:** the simulator omits reference-price and substitution effects; shoppers neither remember earlier prices nor switch products.
    - **One retained seed:** test-set seed variance is not measured. On validation the three seeds span 0.5125–0.5144, all below B1's 0.5225; only seed 1's checkpoint was kept.
    - **Grid edges:** B1's train grid rises at every step and 1.30× is the top ladder price, so the cap binds. B2's tuned optimum (20% behind, 5% ahead) also sits at a grid corner, so B2 may be under-tuned.
    - **Post-hoc slices:** the elasticity and stock-pressure slices were computed after the sealed read, and their intervals are uncorrected for multiple comparisons. The most-sensitive third's interval, [-0.0033, +0.0010], includes zero; this is a pattern, not a pre-registered finding.
    - **The bound is not a ceiling:** UB is a relaxed known-elasticity bound on **expected** profit, not a per-episode ceiling or achievable service level (B1 exceeds UB on 350 of 1,000 stochastic test episodes, so bound share is meaningful only as a ratio of means).
    - **No matched external benchmark:** published RL-pricing studies compare PPO mainly with dynamic programming or heuristic policies (for example [Nomura et al., 2025](https://www.mdpi.com/2076-3417/15/5/2421) and [Jiang et al., 2024](https://arxiv.org/abs/2403.00318)), not with a tuned static price under matched constraints. No external number is directly comparable to this PPO-versus-tuned-static result.
    - **Consumed test sets:** the test and stress sets have been read. Any changed policy or hypothesis needs a fresh pre-registered sealed set.

    The charts in the results section and the [standalone report](reports/report.html) hold every supporting number.

    ## Exact numbers

    Sealed test, 1,000 episodes (`reports/metrics.json`):

    | Quantity | Value |
    |---|---:|
    | RL / B1 / UB mean normalised profit | 0.5120 / 0.5217 / 0.5291 |
    | RL − B1 paired difference | -0.009696, 95% CI [-0.011437, -0.007998] |
    | Relative lift versus B1 (P1 needs +1.0%) | -1.86% |
    | Bound share, RL / B1 | 96.76% / 98.60% |
    | RL bound share at `rho` 0.7 / 1.0 / 1.3 | 97.36% / 96.90% / 95.74% |
    | Stress mean -1.5, RL / B1 / B3 | 0.5450 / 0.5649 / 0.5356 |
    | Stress mean -3.5, RL / B1 / B3 | 0.4817 / 0.4837 / 0.4753 |
    | Violations, executable policies | 0 |

    Headroom: UB sits 1.42% above B1 (0.5291 versus 0.5217), so P1's +1.0% bar required RL to capture about 70% of the remaining headroom. Primary contrast: 2,000 resamples, seed 42, all 2,000 below zero (`reports/gap_by_slice.json` `resamples_below_zero`).

    Post-hoc paired `RL - B1` gap (`reports/gap_by_slice.json` `gap_by_slice`, computed after the sealed read by `src/dynamic_pricing/analyse_gap_by_slice.py`; episode bootstrap, 2,000 resamples, seed 42; no multiple-comparison correction):

    | Slice | Episodes | Mean gap | 95% CI |
    |---|---:|---:|---|
    | Least price-sensitive third (absolute elasticity below 2.178) | 334 | -0.0174 | [-0.0205, -0.0143] |
    | Middle third (2.178 to 2.878) | 333 | -0.0105 | [-0.0138, -0.0073] |
    | Most price-sensitive third (above 2.878) | 333 | -0.0012 | [-0.0033, +0.0010] |
    | Stock pressure `rho` 0.7 | 334 | -0.0082 | [-0.0107, -0.0055] |
    | Stock pressure `rho` 1.0 | 333 | -0.0107 | [-0.0137, -0.0080] |
    | Stock pressure `rho` 1.3 | 333 | -0.0102 | [-0.0139, -0.0070] |

    RL wins 35.1% of the 1,000 paired episodes; RL's relative gains over `B0`, `B2` and `B3` are 24.72%, 28.69% and 1.82%, and B1's mean advantage is 0.009696.

    Fixed-seed traces (`reports/test_episodes.json` `price_traces`, selection seed 42, "fixed-seed uniform choice without replacement; outcomes unseen"), each 91 days, normalised profit B1 / RL:

    | Episode | Series | Elasticity | `rho` | B1 | RL | Units sold, B1 / RL |
    |---:|---|---:|---:|---:|---:|---:|
    | 89 | `FOODS_3_252_TX_2` | -3.89 | 1.3 | 0.3719 | 0.3646 | 2,044 / 2,323 |
    | 654 | `FOODS_2_128_TX_2` | -3.69 | 0.7 | 0.5643 | 0.5472 | 109 / 107 |
    | 773 | `FOODS_3_319_CA_3` | -2.66 | 1.3 | 0.4192 | 0.4261 | 636 / 742 |

    Under this simulator, B1 climbs from 1.10× to 1.30× over the first 14 days, then holds 1.30× for the rest of the episode.

    Calibration panel (`data/calibration.json`, 600 series): demand median 7.13, middle half 4.73 to 11.01, maximum 96.54; spread `k` median 1.29, floor 0.5 (a quarter of series), third quartile 2.88, maximum 32.45; `p_ref` median 1.64, middle half 0.97 to 2.50, maximum 14.97. Weekday shares sum to 7 for each series.

    ## Measured alternatives

    - **B1 fixed-price grid** (2,000 train episodes, `reports/baselines_val.json`): mean normalised profit 0.1410, 0.2241, 0.3198, 0.4108, 0.4737, 0.5074, 0.5238 at 0.70× through 1.30×; `B1` picks 1.30×, the top of the ladder.
    - **B2 markdown grid:** the tuned optimum is 20% behind and 5% ahead, a grid corner.
    - **Learner seeds:** seeds 0, 1 and 2 each request 3,000,000 steps; validation means over 300 episodes are 0.512536, 0.514370 and 0.514288, all with 0 violations. B1 scored 0.5225 against seed 1's 0.5144 on the same validation episodes (`reports/baselines_val.json`, `reports/ppo_val.json`).
    - **Vector environments:** `SubprocVecEnv(8)` reached 57,543 steps/s in a 10,000-step test; `DummyVecEnv(8)` reached 47,352. Training used `SubprocVecEnv(8)`, about an hour per seed on CPU (`reports/ppo_val.json` `wall_clock_s`).

    ## Protocol

    - **Data:** three pinned M5 files from project 02, 2011-01-29 through 2016-04-24, SHA-256 checked.
    - **Splits:** `item_id` split with seed 42: 140 / 30 / 30 items, holding 267 / 57 / 58 series. No item crosses a split, and unused items stay out.
    - **Elasticity prior:** truncated normal, mean -2.5, standard deviation 0.8, range [-5.0, -0.8], anchored to Bijmolt et al. (2005). Stress priors use means -1.5 and -3.5.
    - **Environment:** `PricingEnv`, 91 days, seven price steps from 0.70× to 1.30×, one-step moves and a seven-day cooldown, sales capped by stock, demand from a fixed uniform stream through an inverse-CDF negative-binomial model. Starting stock is expected demand at the usual price divided by `rho ∈ {0.7, 1.0, 1.3}`.
    - **Learner:** `HistoryEncoder` reads 14 days of price and demand through two one-dimensional convolution layers (16 channels, kernel 3), joined with current scalars; `MaskablePPO` with separate `[64, 64]` policy and value networks. Every learned prediction receives `action_masks`. The excerpt is `src/dynamic_pricing/env.py:183-197`.
    - **Selection:** seeds 0, 1 and 2 each request 3,000,000 steps; seed 1 wins on 300 validation episodes. 2,000 train episodes tune the rule baselines.
    - **Gates:** P1 and P2 are fixed before the sealed read; P3 is context only and cannot rescue P1.
    - **Sealed read:** one `seal-read` invocation scores `B0`–`B3`, the selected seed, and `UB` on 1,000 test and 2 × 500 stress specs; `reports/sealed_access.json` records three ordered reads, and a second invocation hard-fails.
    - **Uncertainty:** the primary interval resamples paired `RL - B1` episode differences 2,000 times with seed 42; per-policy mean intervals use an episode bootstrap.
    - **Quoted examples:** first-week sales, episode prices and units from `reports/test_episodes.json` `price_traces` (episodes 89, 654, 773); per-episode scores from `reports/test_episodes.json` `sets.test`; B1 exceeding `UB` counted from the same file; the B1 grid from `reports/baselines_val.json`; access-log times from `reports/sealed_access.json`.

    Full evidence lives in `reports/metrics.json`, `reports/gap_by_slice.json`, `reports/test_episodes.json` (1.2 MiB), `reports/sealed_access.json`, and the [standalone report](reports/report.html). Rebuild the presentation without another policy evaluation ([Reproduce →](README.md#reproduce)).

    **In plain terms:** A simple fixed price won this simulation, so I would not deploy the learner. The test bench is the part to keep: it showed zero rule breaks across every simulated test and made the loss clear instead of hiding it.
key_concepts:
- "**M5:** Walmart's daily sales panel. Here it calibrates demand levels, weekday shapes, and reference prices; it does not prove how price changes cause demand to move."
- "**MaskablePPO:** a policy-gradient learner that receives an action mask on every step, so illegal price moves are blocked before they happen rather than penalised afterwards."
- "**Common random numbers:** Every policy receives the same episode uniform stream, so demand randomness cannot explain paired profit differences."
- "**Action masking:** Legal price actions are supplied during learning and prediction; P2 measures violations separately rather than hiding them in reward penalties."
- "**Fluid upper bound:** A known-elasticity linear program provides a relaxed expected-profit bound for context, not an executable comparator."
- "**Locked comparator:** B1 was selected on validation before PPO training and sealed evaluation; test results cannot redefine the primary opponent."
- "**Single sealed read:** Frozen hashes and an append-only access log protect 1,000 test and two 500-episode stress sets from repeated tuning."
- "**Negative result:** RL trails B1 by 1.86% with a negative paired interval; beating weaker baselines does not satisfy P1."
roadmap:
- status: shipped
  title: Calibrate and split M5
  detail: Pin demand summaries and keep every item within one split.
- status: shipped
  title: Train masked pricing policies
  detail: Compare three seeds on validation and retain only the winner.
- status: shipped
  title: Evaluate the frozen protocol
  detail: Read each sealed set once and compute both verdicts in code.
- status: shipped
  title: Publish the negative result
  detail: Ship traces, figures, report, and honest simulator limits.
- status: next
  title: Test richer demand mechanisms
  detail: Add price memory or substitution before a fresh sealed study.
figure_captions:
  calibration_overview: "Distributions for all 600 calibrated M5 series: recent mean daily demand, negative-binomial dispersion, and modal reference price. Median base demand is 7.13 units/day; long tails are retained."
  profit_vs_baselines: "Mean normalised profit on 1,000 sealed test episodes with per-policy episode-bootstrap 95% intervals. RL reaches 0.5120 and trails locked B1 at 0.5217; UB is a relaxed expected-profit bound."
  price_traces: "B1 and RL price multipliers over 91 days for fixed-seed test episodes 89, 654, and 773. Episodes were selected before outcomes were inspected and traced during the single sealed pass."
  bound_share_by_rho: "Ratio of mean policy profit to mean relaxed fluid upper bound by inventory pressure rho. RL reaches 96.76% overall versus 98.60% for B1; UB is not executable."
  gap_by_slice: "Post-hoc paired RL − B1 normalised-profit gaps by elasticity tercile and stock pressure rho, with uncorrected episode-bootstrap 95% intervals. The most-sensitive tercile interval crosses zero; all other slice intervals are negative."
````

## C. Full `docs/projects/15-dynamic-pricing-rl.md`

Target: `docs/projects/15-dynamic-pricing-rl.md` (complete file).

````markdown
# 15 · Dynamic Pricing with RL

**Domain:** reinforcement learning & pricing simulation ·
**Data:** 600 M5 store-item series with an explicit elasticity assumption ·
**Status:** working showcase; pre-registered primary hypothesis failed —
[Project README](https://github.com/amm-ds/portfolio/tree/main/projects/15-dynamic-pricing-rl) ·
[DESIGN.md](https://github.com/amm-ds/portfolio/tree/main/projects/15-dynamic-pricing-rl/DESIGN.md) ·
[Dataset card](../data-registry/m5-nixtla-mirror.md)

> A masked PPO pricing policy lost to a tuned fixed price on 600 M5-calibrated series: 0.5120 vs 0.5217 sealed mean profit, -1.86% (paired 95% CI [-0.0114, -0.0080]). It beat three simpler rules with zero violations; the simulator's assumed elasticity rewards the top price.

The learned pricing policy lost. I gave a reinforcement-learning agent 91 days
to price each product in a shop simulator calibrated from Walmart's M5 sales
data, under hard rules: one price step at a time, at most one change a week,
and no selling stock it did not have. It learned well enough to beat the
reference, markdown and adaptive Thompson baselines. It did not beat a fixed
rule that walks the price up to the top of the ladder, 1.30×, and holds it there.

The primary test fails: on 1,000 sealed test episodes the learner trails that
fixed rule. The safety gate passes: every executable policy finished every test
episode with zero rule violations. These are simulator results, and the top
price wins under a shopper response to price that I assumed rather than
measured. I would not deploy the learner; what I would keep is the test bench
that made the loss impossible to miss.

[Case study source and interactive figures on GitHub →](https://github.com/amm-ds/portfolio/tree/main/projects/15-dynamic-pricing-rl)

## Experiment design

The environment runs 91-day episodes on a seven-step price ladder from 0.70×
to 1.30×, with one-step moves, a seven-day cooldown, inventory limits, and
common random demand streams, so every policy faces the same draws. Action
masks remove illegal moves during both learning and prediction, and violations
are counted outside the reward. I calibrated demand scale, weekday seasonality,
negative-binomial dispersion, and reference price from 600 M5 series, read
from three files pinned by project 02. Item-level splitting yields 140/30/30
train/validation/test items with seed 42, so no product appears in two splits.

M5 does not identify causal elasticity: it records what sold at the prices
Walmart chose. The simulator instead declares a truncated normal prior with
mean -2.5 and standard deviation 0.8, anchored to Bijmolt et al. (2005), plus
stress means -1.5 and -3.5. No reference-price or substitution effects are
modelled.

The calibrated panel has long tails: a typical series sells about 7 units a
day and the busiest about 97. I kept the tails rather than trimming them.

![Distributions of recent demand, dispersion, and modal reference price for 600 M5-calibrated series.](../assets/projects/15-dynamic-pricing-rl/calibration_overview.png){ width="100%" }

I trained three PPO seeds of 3,000,000 requested steps each through
SubprocVecEnv(8). A custom encoder combines two convolution layers over 14 days
of price/demand history with current inventory and time features. Seed 1 wins
validation at 0.514370 mean normalised profit; only that checkpoint is
retained. I tuned B1 on 2,000 train episodes and locked it as comparator on 300
validation episodes before PPO selection.

Tuning gave the first warning. B1's train grid rises at every step and 1.30× is
the top ladder price, so the cap binds. B2's tuned optimum (20% behind, 5%
ahead) also sits at a grid corner, so B2 may be under-tuned. UB sits only 1.42%
above B1 (0.5291 versus 0.5217), so P1's +1.0% bar required RL to capture about
70% of the remaining headroom. B1 also beat the learner on validation (0.5225
against seed 1's 0.5144, from `reports/baselines_val.json` and
`reports/ppo_val.json`), so the test loss was visible before the sealed read.
The story quotes the action-mask implementation from
`src/dynamic_pricing/env.py:183-197`.

## Sealed results

The learner lost to the simplest strong rule I tested. B1 steps the price up
once a week, from 1.10× on the first day to 1.30× on day 14, the top of the
ladder, and holds it for the rest of the episode. That rule wins because of
what the simulator assumes: under the elasticity prior, the margin a higher
price adds outweighs the sales it loses all the way to the cap.

One invocation evaluated B0–B3, selected masked PPO seed 1, and the relaxed
fluid upper bound on 1,000 test specs and two 500-spec stress sets. The access
log contains exactly one read per set; the evaluator permanently refuses a
second read. Verdicts are code-computed from the frozen pre-registration.

| Policy | Mean normalised profit | 95% mean CI | Bound share | Violations |
|---|---:|---:|---:|---:|
| B0 reference | 0.4105 | [0.4052, 0.4160] | 77.59% | 0 |
| B1 static 1.30× | **0.5217** | [0.5160, 0.5277] | **98.60%** | 0 |
| B2 markdown | 0.3978 | [0.3933, 0.4022] | 75.19% | 0 |
| B3 Thompson | 0.5028 | [0.4970, 0.5090] | 95.03% | 0 |
| RL masked PPO | 0.5120 | [0.5065, 0.5177] | 96.76% | 0 |
| UB — expected-profit bound | 0.5291 | [0.5237, 0.5348] | 100.00% | n/a |

The profit chart shows each policy's own interval. RL's and B1's overlap, but
because both faced the same demand draws, the paired comparison below separates
them.

![Sealed mean normalised profit with episode-bootstrap intervals; RL remains behind B1.](../assets/projects/15-dynamic-pricing-rl/profit_vs_baselines.png){ width="100%" }

P1 requires at least +1.0% relative lift over B1 and a paired 95% bootstrap CI
above zero. Measured lift is **-1.86%**; the paired difference is -0.009696
with CI [-0.011437, -0.007998], using 2,000 resamples and seed 42, and all
2,000 resamples fall below zero. **P1 fails.** All executable policies have
zero test violations, so **P2 passes**. RL beats B0 by 24.72%, B2 by 28.69%,
and B3 by 1.82%, but those secondary comparisons do not change the primary
verdict.

The stress tests point the same way as the elasticity explanation. Under stress
means -1.5 and -3.5, RL trails B1 by 3.52% and 0.40%, while beating B3 by 1.75%
and 1.34%: the less price-sensitive the assumed shoppers, the more the fixed
top price is worth.

After the sealed read, I broke the paired gap down by demand sensitivity
(`gap_by_slice` in `reports/gap_by_slice.json`, computed by
`src/dynamic_pricing/analyse_gap_by_slice.py`). This slice analysis is
post-hoc, and its intervals are uncorrected for multiple comparisons. From
least to most price-sensitive (|epsilon| terciles, cuts 2.178 and 2.878), the
mean RL - B1 gap is -0.0174 [-0.0205, -0.0143], -0.0105 [-0.0138, -0.0073], and
-0.0012 [-0.0033, +0.0010]. The RL - B1 gap is **not distinguishable from zero
in the most-sensitive third** because that CI includes zero; the other two
intervals are negative. RL wins 35.1% of the 1,000 paired episodes. By stock
pressure rho, the mean gap is -0.0082 [-0.0107, -0.0055] at 0.7, -0.0107
[-0.0137, -0.0080] at 1.0, and -0.0102 [-0.0139, -0.0070] at 1.3.

The slice chart shows the gap shrinking toward zero as shoppers become more
price-sensitive, and staying negative at every stock level.

![Post-hoc paired RL minus B1 gap by elasticity tercile and stock-pressure bucket with 95% episode-bootstrap intervals.](../assets/projects/15-dynamic-pricing-rl/gap_by_slice.png){ width="100%" }

The three traced episodes, 89, 654 and 773, were drawn by a fixed seed before
any outcome was seen and traced during the single sealed pass. In all three,
RL copies B1's opening climb within a few days, then mostly steps between 1.20×
and 1.30× every seven to twelve days, about as often as the cooldown allows.
Episode 773 is where that paid: RL sold 742 units to B1's 636 and finished
ahead, 0.4261 to 0.4192. In episodes 89 and 654, RL finished behind.

![B1 and RL price paths for three fixed-seed sealed test episodes, each covering 91 days.](../assets/projects/15-dynamic-pricing-rl/price_traces.png){ width="100%" }

The bound view makes the remaining gap concrete: RL reaches 96.76% of the fluid
upper bound overall and B1 reaches 98.60%. UB bounds expected profit rather than
individual stochastic episodes (B1 exceeds UB on 350 of 1,000 test episodes), so
bound share is meaningful only as a ratio of means. Stress and bound share are
P3 context only. The bound chart shows RL's share slipping slightly as stock
tightens.

![Fluid-bound attainment by inventory pressure for every policy.](../assets/projects/15-dynamic-pricing-rl/bound_share_by_rho.png){ width="100%" }

## Limits and next step

I would not deploy the learned policy from this evidence. B1 climbs from
1.10× to 1.30× over the first 14 days, then holds 1.30× for the rest of the
episode, capturing margin under the assumed demand response, while PPO's
adaptive paths do not outperform it. Gallego and van Ryzin
([1994](https://doi.org/10.1287/mnsc.40.8.999)) establish conditions where a
fixed price is asymptotically optimal under known stochastic demand and finite
inventory, explaining why this strong fixed rule is hard to beat.

- **Simulator only.** Elasticity is not causal M5 elasticity, no real prices
  changed, and customer memory and product substitution are absent.
- **One retained seed.** Test-set seed variance is not measured; on validation
  the three seeds span 0.5125–0.5144, all below B1's 0.5225, and only seed 1's
  checkpoint was retained.
- **Grid edges.** B1's optimum is the top ladder price, so the cap binds, and
  B2's optimum sits at a grid corner, so B2 may be under-tuned.
- **Post-hoc slices.** The elasticity and stock-pressure slices are post-hoc
  and uncorrected; they describe a pattern, not a pre-registered finding.
- **The bound is not a ceiling.** UB bounds expected profit, and B1 exceeds it
  on 350 of 1,000 test episodes.
- **No matched external benchmark.** Published RL-pricing studies compare PPO
  mainly with dynamic programming or heuristic policies
  ([Nomura et al., 2025](https://www.mdpi.com/2076-3417/15/5/2421);
  [Jiang et al., 2024](https://arxiv.org/abs/2403.00318)), not with a tuned
  static price under matched constraints.

Future mechanisms need development-split work followed by a fresh sealed
protocol; the consumed test sets cannot become tuning data.

## Artifacts and reproduction

- Sealed metrics & gap-by-slice analysis: `reports/metrics.json`, `reports/gap_by_slice.json`, `reports/sealed_access.json`, and `reports/figures/gap_by_slice.{html,json}`.
- Reproduce offline tests: `OMP_NUM_THREADS=1 uv run pytest -o addopts="" projects/15-dynamic-pricing-rl/tests`.
````

## D. `short_version` (README & index sync)

New `short_version` (272 characters, ≤ 280; keeps the negative framing, `0.5120` and ASCII `-1.86%`):

```text
A masked PPO pricing policy lost to a tuned fixed price on 600 M5-calibrated series: 0.5120 vs 0.5217 sealed mean profit, -1.86% (paired 95% CI [-0.0114, -0.0080]). It beat three simpler rules with zero violations; the simulator's assumed elasticity rewards the top price.
```

Old text, to be replaced (it appears once in each surface below):

```text
Masked PPO for constrained pricing on 600 M5-calibrated series reaches 0.5120 sealed mean profit, but trails tuned static B1 by -1.86% (paired 95% CI [-0.0114, -0.0080]); zero violations across all executable policies.
```

Containment edits (replace only the old text; everything else on the row stays):

1. **Root `README.md`, line 63 (projects row 15):** replace the old text with the new one, and keep the `<br>Stack: masked PPO with history encoder, action masks, common random numbers, fluid LP ceiling, four tuned baselines, single sealed evaluation |` tail.
2. **`docs/projects/index.md`, line 26:** replace the old text with the new one, and keep the `<br>Pinned: P1 fails; P2 passes on 1,000 sealed test episodes; one read per test/stress set; simulator-only results with assumed, not causal M5, elasticity | Working showcase |` tail.
3. **`docs/projects/15-dynamic-pricing-rl.md` blockquote:** already in §C.
4. Run `uv run python scripts/gen_story_short.py` to regenerate `storyShort.ts`.

`projects/15-dynamic-pricing-rl/README.md` does not carry `short_version` and needs no edit. It is a headline surface and still holds `0.5120` and `-1.86`.

Fallback if A2 is a no (278 characters): "…It beat three simpler rules with zero violations; under the simulator's assumptions the top price step pays best."

## E. Rubric, lint & truth ledger

### E.1 Rubric (guide § 10.1)

| # | Item | Verdict | Evidence |
|---|---|---|---|
| 1 | The opening makes you want to read on | **Pass** (yours to judge) | `background` opens on the plan's direct-answer failure, "The learned pricing policy lost.", then the paradox (it beat three rules but lost to the one that does almost nothing). The first sentence has no number. |
| 2 | Each mechanism is problem → fix → evidence | **Pass** | `training`: fines fail (the agent prices the fine, and the count stops being independent), masks fix it, episode 773 and the code are the example, and zero violations is the evidence. The seed choice: one run can be lucky, so three seeds are scored on validation, shown in a table, and B1 already wins there. The encoder is described with an explicit "no ablation, no claim". `evaluation`: five threats, each with its control; one threat (seed variance) is stated as uncontrolled. |
| 3 | Each section from `data` onward has a real example | **Pass** | `data`: two series IDs with real volumes, plus episode 89's spec. `eda`: episode 89's identical first days. `training`: episode 773, the B1 grid, the seed table. `evaluation`: access-log times, 350 of 1,000, the three seed-drawn episodes. `results`: episode 773, slices, stress. `conclusions`: the grid and validation warning. Protocol's "Quoted examples" bullet names every source file. No invented illustrations. |
| 4 | ≤ 4 numbers per narrative paragraph | **Pass** | A scripted per-paragraph count finds two paragraphs over 4, both headline-with-interval paragraphs (background 7, results 8), as § 3 allows. Episode IDs (89, 654, 773) are counted as numbers in this check. Limits and the collapsed ledger are exempt. |
| 5 | Each caveat once, fully, where it bites | **Pass** | Assumed elasticity: `background` (headline caveat), fully in `results` ("a property of the simulator's prior"), Limits. Post-hoc slices: `results` + Limits only. UB not a ceiling: `evaluation` + Limits, with pointers "(see Evaluation)" and "No real policy can follow it". One seed: `evaluation` "(see Limits)" + Limits. Grid edges: `training` + Limits. |
| 6 | Each card adds a consequence | **Pass** | Background: do not deploy, keep the bench. Results: test the assumption before building a better learner. Conclusions: fixed price won; the bench is the part to keep. 0 digits in each card; none restates its section's opener. Old cards in `objectives`, `data`, `eda`, `training` and `evaluation` were removed (two of them broke the card-number advisory). |
| 7 | Every number accounted for | **Pass** | See E.3. |

### E.2 Scratch gate results

Scratch copy: the §B file at `<scratchpad>/p15/projects/15-dynamic-pricing-rl/story.yaml`, outside the repo.

- `uv run python scripts/lint_story_language.py --projects-root <scratchpad>/p15/projects`: **0 errors, 0 warnings.** The old story gave 0 errors and 16 warnings. Earlier iterations of this draft raised numeric-density warnings in `data` and `results` and one >2-parenthetical sentence. I fixed them by moving digits to tables and Exact numbers, and by replacing "742 to 636" with "about a sixth more units" (exact values in Exact numbers).
- `portfolio_core.story.load_story` on the scratch copy: schema valid, 8 sections, `short_version` 272 characters.
- Protected strings (`_m15` = `0.5120`, `-1.86`): `story.yaml` 6× / 7×, docs page 2× / 2×, `short_version` 1× / 1×. U+2212 form: 0 everywhere.
- `roadmap`, `key_concepts` and `figure_captions` diffed against the current file: identical.
- `check_short_copy.docs_opening_blockquote(...).contains(short_version)` on §C: **True**.
- Docs table lines (8) and image lines (5): 13 of 13 present byte-identical (script).
- "we"/"us"/"our"/"the owner"/"the author": 0 in both files (regex, whole words).
- Diagram fences: 5 kept, each used once, `15-pricing-pipeline` still in `background`.

Not run, because they need the real files in place: `check_headline_numbers.py --check`, `gen_story_short.py --check`, `check_short_copy.py --check`, `check_diagram_fences.py`, `check_docs.py`, `mkdocs build --strict`, `npm test` and `npm run build`. Those are Kimi's port gates.

### E.3 Truth ledger (guide § 10.2)

Method: extract every numeric token (`[−+-]?\d+(,\d{3})*(\.\d+)?`) and every backticked span from the current `story.yaml` and docs page, then search the matching new file.

**Docs page:** 0 numeric misses. 0 backtick misses (every old code span is kept).

**`story.yaml` numeric misses (1):**

| Old token | Disposition |
|---|---|
| `29` (old `results` card: "by up to 29%") | Rounding variant: the exact 28.69% is in `results` prose, the comparison table and Exact numbers. |

**`story.yaml` backtick misses (121), all formatting variants:**

| Old span(s) | Disposition |
|---|---|
| 114 numeric spans (`0.5120`, `-1.86%`, `` `2,000` ``, `[-5.0, -0.8]`, the dates, `1.2 MiB`, …) | Formatting variant (rule 5, backticks are for code): each value is present as plain text, either in prose, a table, Exact numbers, Measured alternatives or Protocol. |
| `calibration_overview`, `profit_vs_baselines`, `bound_share_by_rho` (and `price_traces`, `gap_by_slice`, which remain only as data keys in Exact numbers and Protocol) | Figure IDs removed from prose (rule 4). They stay as `figures:` entries and caption keys. |
| `EpisodeSpec` | Now "episode specification" in prose. The identifier is still in the code excerpt. |
| `RL` | Plain "RL" and "the learner". |
| `267/57/58` | Formatting variant: 267, 57 and 58 appear in the `data` split table and in Protocol. |
| `\|epsilon\|` | Now "absolute elasticity" in the slice table. The cut values 2.178 and 2.878 are kept. |

**Claims changed on purpose:**
- All 12 "we"/"us" removed. Everything is now in "I".
- All 7 "Next, … ([X →](#sec-…))" transitions removed.
- All 8 bold openers removed, including the `conclusions` slogan "A negative primary result is still a useful engineering result."
- `background`'s "Follow three steps" bullet tour is replaced by a one-sentence "what the diagram proves".
- The old `evaluation` sentence "the interval excludes zero in the wrong direction" became "the paired interval sits wholly below zero". Same claim, plainer wording.
- "Training uses masked actions; validation alone picks the model" became the fines-vs-masks story. The claim that unmasked PPO was rejected is backed by DESIGN.md §6.
- "Seeds `0`, `1`, `2` … Seed `1` wins" became a seed table, with "won by a hair" (0.514370 vs 0.514288).

**Values added from committed artifacts:** see A3. The new tokens are the trace values (the 0.3646 to 0.5643 per-episode scores; units 107, 109, 636, 742, 2,044, 2,323; elasticities -2.66, -3.69, -3.89 / -3.9), first-week sales (24, 30, 45, 47), the B1 grid (0.1410 to 0.5238; 0.14 and 0.52 in prose), `k` p75 2.88, `p_ref` minimum about 20 cents, slice sizes 333 and 334, the access-log date (25 November 2026), and the rounded calibration figures 7 and 97 in prose.

**Diagram fences:** 5 kept, 0 dropped, 0 stale (A7).

**Protected-string check (§ 10.2 step 5):** `0.5120` and ASCII `-1.86` are present on `story.yaml`, the docs page and `short_version`. The project README is unchanged.
