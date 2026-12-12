# Deployment Report — alejandromerida.dev

**2026-12-12 — Storytelling redesign Deploy #2 (Batch 2 `03, 04, 05, 06, 15` + Batch 3 `08, 10, 11, 12, 13` — all 14 case studies live).**

- Deployed `f384f1a` (`ed2b9a58..f384f1a0`): Batch 2 (`867b6869`: `03-anomaly-detection`, `04-nlp-classification`, `05-ml-pipeline-churn`, `06-routing-optimization`, `15-dynamic-pricing-rl`, plus diagram label fixes in `churnCycle.ts`, `solverLadder.ts`, `detectionPipeline.ts`) and Batch 3 (`f384f1a0`: `08-inference-serving`, `10-uplift-experimentation`, `11-data-engineering`, `12-tabular-ml-lifecycle`, `13-model-serving`, plus diagram label fixes in `upliftJudging.ts`, `servingBenchmark.ts`). Repo-wide `lint_story_language.py` advisories dropped from `191` to `7` (`0` errors; `10/14` stories at `0` warnings).
- Pre-build disk maintenance per `HETZNER.md`: `df -h /` showed `72%` (`11G` free), so pruned `7.949 GB` of Docker build cache (`docker builder prune -af`) and removed oldest non-running tag `003c061` (`7.19 GB`, keeping running `ed2b9a5` for rollback); disk moved `72% → 38%` (`23G` free) pre-build and settled at `72%` (`11G` free, `amm-ds-portfolio:f384f1a` + rollback `amm-ds-portfolio:ed2b9a5`) post-rollout.
- Live verification on `f384f1a0`: `/health` reports `f384f1a0f737bbe874f1e9f56c808a2466de0734` and `ready: true`; HTTP 200 on `/`, `/projects`, and all 10 Batch 2 + Batch 3 project routes (`03, 04, 05, 06, 08, 10, 11, 12, 13, 15`).
- Memory: api `63.83 MiB / 1 GiB` (`6.23%`), caddy `21.92 MiB / 256 MiB` (`8.56%`) — co-tenant headroom healthy.
- Host cron verification (`F1` closure): `crontab -l` for `amm` confirmed `case "$img" in *":<none>") continue ;; esac;` (quoted `<none>` pattern, valid under `/bin/sh`) ahead of Monday `2026-12-14 04:32`.

---

**2026-12-11 — Storytelling redesign Deploy #1 (Pilot `01` + Batch 0 + Batch 1 `02, 07, 09`).**

- Deployed `ed2b9a5` (`003c0612..ed2b9a58`): F1 image-retention cron quote fix (`37215c6a`), Opus post-exec review record (`5134db8a`), storytelling lint & calibrated editorial budgets (`5ee9d55b`, `3d122b58`), `docs/engineering/storytelling-guide.md` + 13-project rollout plan (`1077e816`), 5 refreshed background diagram specs (`22a008cd` + `F-07e` in `mobilityPipeline.ts`), headline-checker cleanups (`9ec43f09`), Pilot `01-rag-agent` (`31fb55d5`), and Batch 1 `02-demand-forecasting`, `07-open-data-mobility`, and `09-agentic-workflows` (`ed2b9a58`).
- Pre-build disk maintenance per `HETZNER.md`: `df -h /` showed `72%` (`11G` free), so pruned `7.949 GB` of Docker build cache (`docker builder prune -af`) and removed oldest non-running tag `a2719cd` (`7.18 GB`, keeping running `003c061` for rollback); disk moved `72% → 38%` (`23G` free) pre-build and settled at `72%` (`11G` free, `amm-ds-portfolio:ed2b9a5` + rollback `amm-ds-portfolio:003c061`) post-rollout.
- Live verification on `ed2b9a58`: `/health` reports `ed2b9a58a8ba26fd31700322ef2201d010139a00` and `ready: true`; HTTP 200 on `/`, `/projects`, `/projects/01-rag-agent`, `/projects/02-demand-forecasting`, `/projects/07-open-data-mobility`, and `/projects/09-agentic-workflows`.
- Memory: api `66.18 MiB / 1 GiB` (`6.46%`), caddy `13.16 MiB / 256 MiB` (`5.14%`) — co-tenant headroom healthy.

---

**2026-12-11 — Kimi paid round (P1/P2/P3) + DVC/02/Hetzner cleanup release.**

- Deployed `003c061` (`a2719cdb..003c0612`, commits C1–C8): WP-C1 repo-wide DVC cleanup (`64 → 10` known-stale stages, `cache: false` on all tracked outs), WP-C2 Project 02 module split + N1/N2 figure fixes + `figures_m5_full` stage, WP-C3 `MAINTENANCE.md` + `amm` crontab, P3 Project 04 full-test cascade (`$0.037022`), P2 Project 09 plain baseline vs graph (`$0.603036`), P1 Project 01 fresh sealed `final_v5` (`$1.392747`) + local `qwen3.6:35b` cross-family judge (`$0.00`), and single `_meta` restamp across all 17 `metrics.json` artifacts (`003c0612`). Total cloud-equivalent ledger spend: `$2.032805` of `$13.00` cap (`$3.00` reserve untouched).
- Pre-build disk maintenance per `HETZNER.md`: `df -h /` showed `72%` (`11G` free, `< 12 GB`), so pruned `7.93 GB` of Docker build cache (`docker builder prune -af`) and removed oldest non-running tag `c74cc70` (`7.18 GB`, keeping running `a2719cd` for rollback); disk moved `72% → 38%` (`23G` free) pre-build and settled at `72%` (`11G` free, 4 images `14.22 GB`, build cache `7.949 GB`) post-rollout.
- Live verification on `003c0612`: `/health` reports `003c061240a03901721a383470af9dffcdf21854` and `ready: true`; HTTP 200 on `/`, `/projects`, `/projects/01-rag-agent`, `/projects/02-demand-forecasting`, `/projects/04-nlp-classification`, and `/projects/09-agentic-workflows`; live `/projects/01-rag-agent/figures/rerun_comparison.json` serves `[0.9091, 0.8466, 0.9302]` (`24/28`, `11/28`, `28/28`) and live `/projects/02-demand-forecasting/figures/m5_full_candidate_ranking.json` serves the two-trace N1 fix (`error_y: [True, False]`).
- Memory: api `92.25 MiB / 1 GiB` (`9.01%`), caddy `24.58 MiB / 256 MiB` (`9.60%`) — co-tenant headroom healthy.

---

**2026-12-10 — post-Wave-3 fixes, follow-up round, and Track 1/2 release.**

- Deployed `c74cc70` (`2c23aa2..c74cc70`, covering payload `20501844`, `_meta` + `dvc.lock` restamp `ff4a5e49`, and Track 1 `c74cc70`) followed by the Track 2 `02` M5 figure & `02`/`05` DVC lock release.
- Pre-build disk maintenance per `HETZNER.md`: pruned 7.935 GB of Docker build cache (`docker builder prune -af`) and removed oldest tagged image `afe67bc` (7.19 GB) before building; disk moved 72% → 38% (23 GB free) pre-build and settled at 72% (11 GB free) post-rollout with `2c23aa2` kept for rollback during the first rollout.
- Live verification on `c74cc70`: `/health` reported `c74cc7020e6909856ebe234fd20783944bcc6f5e` and `ready: true`; `/`, `/projects`, `/projects/02-demand-forecasting`, `/projects/07-open-data-mobility`, `/projects/05-ml-pipeline-churn`, and `/metrics` / figure JSON endpoints all returned 200; live `07` metrics served `gbm_lgbm_tuned` (`mae 4.5069`, `p90_cov 0.9095`) and live `05` `fairness_slices.json` served all 7 served-vs-raw traces.
- Memory: api 65.43 MiB/1 GiB, caddy 13.59 MiB/256 MiB — co-tenant headroom healthy.

---

**2026-11-19 — overnight review-queue release.**

- SHA `e9a770b` (2 commits: queue implementation + collaboration records)
  deployed via the established pattern. `/health` reports the exact SHA and
  ready.
- Release content: showcase metrics guard fix (02/08/11 "Metrics could not be
  loaded" resolved — verified in a real browser against prod), mobile figure
  legend relocation below 600px, diagram fit-to-screen by default, pareto
  label collision fix, provenance-stamped regenerated artifacts, intervals and
  isolation tests across 11 projects, judge/RAGAS metadata on the RAG card,
  and the 09 held-out live confirmation ($0.094112 of $5 cap; 13/13 answers,
  6/6 refusals, 19/19 budgets) recorded under `collaboration/`.
- Live verification: full DEPLOY.md smoke suite green, 5 security headers
  present, `/projects/02-demand-forecasting/metrics` serves the full-panel
  payload, and the 02/08/01 pages render with no metrics error box.
- Pre-existing disk incident: the box was at **100%** before the build
  (recurring; the scheduled prune had not run). Freed 14.8GB of Docker build
  cache (`docker builder prune -af`) and removed image `7f7f4c9` (7.13GB,
  older than current+previous). Build then succeeded; disk settled at 89%
  after rollout — install the 85% alert + weekly prune from MAINTENANCE.md.
- Memory: api 69.6MiB/1GiB, caddy 18.4MiB/256MiB — co-tenant headroom fine.

---

**2026-11-08 — CUTOVER COMPLETE.** The supported single-origin topology
(DEPLOY.md) is live: `https://alejandromerida.dev` serves tag `191a4ce`
(full SHA `191a4ce5470f88401637652e0d23ff1a4c8dd911`) from the Hetzner CX23
VPS, DNS `A` record DNS-only, Caddy-provisioned
TLS, uptime workflow enabled. Server-specific operations live in
[`HETZNER.md`](HETZNER.md). The tier evaluation below is retained as history.

Cutover record: image built on the host from the pushed tree; smoke suite
(DEPLOY.md) passed end to end including a live `/score` POST; three latent
bugs surfaced only under a real boot and were fixed in `bd60eed`, `db4fc13`,
`191a4ce` (see HETZNER.md history). Memory footprint on the 4GB shared box:
api ~223MB of a 1G limit, caddy ~25MB of 256M, ≥2.9GB available for the OS
and the co-tenant project. Host hardening (non-root deploy user, root and
password SSH login disabled, fail2ban) was applied at cutover; connection
details were removed from this repository.

---

**Date:** 2026-11-04 · **Status:** dated alternatives evaluation, not the supported runbook.

Use [`DEPLOY.md`](DEPLOY.md) for the current single-origin deployment contract.
The split-origin tiers below are options under evaluation; their configuration
and cost claims are point-in-time notes, not instructions to run production.

**Blocker for every tier:** `alejandromerida.dev` is registered (Cloudflare
NS) but publishes **zero DNS records**. Step one is the registrar/Cloudflare
step: apex + `www` → the chosen origin, plus `api` if Tier 2.

## What the site actually needs (verified against the code)

| Capability | Needs a server? | Evidence |
|---|---|---|
| Home / Projects / experiment pages / glossary / about / services | **No** | the SPA renders from the static registry when the API is down |
| Case-study stories, roadmaps, conclusions | **No** | `staticRegistry` + `storyShort` are generated snapshots |
| Replay demos (workbench, churn sandbox) | **No** | demo payloads are committed JSON; the workbench has a static fallback manifest |
| Interactive figures (Plotly) | **Only as static files** | figure payloads are committed `*.json` under `reports*/figures/` but are *served by the API today* — bake them into the static bundle and charts work without any server |
| Live scoring (churn `/score`, forecast `/forecast`, mobility) | **Yes** | FastAPI POST endpoints with in-process models |
| RAG chat | **Yes, and it stays off** | behind `RAG_CHAT_ENABLED`, disabled by default |

## Recommendation — Tier 2 (Cloudflare Pages + the smallest Hetzner VM)

### Tier 1 — Cloudflare Pages only (free)
The static SPA. Requires one build change first: copy `reports*/figures/*.json`
and demo payloads into `dist/` and make the figure/payload fetchers try the
relative static path before the API (small, reversible front-end change).
Result: every page, chart, and replay demo works at zero cost. Live scoring
is off.

### Tier 2 — Pages + the smallest VM (~€0–5/month) **← recommended**
Tier 1 plus the FastAPI image on `api.alejandromerida.dev` (CORS-restricted
to the site origin) serving **only** the live POST endpoints. This matches
how the portfolio is presented (live demos are part of the pitch), keeps the
expensive part (the always-on site) free, and the VM is the smallest size —
the API is stateless and light. Cloudflare Pages Functions cannot run
FastAPI, and a VM-only deploy would pay for static hosting Pages does better
(CDN, TLS, rollback).

**VM choice:**
- **Oracle Cloud Always Free (Ampere A1 ARM) — $0.** Since August 2026 the
  free allowance is **2 OCPU / 12 GB** (halved from 4/24) + 10 TB egress —
  still generous for this API. Caveats: ARM A1 shows "out of host capacity"
  constantly (provisioning can take days of retries; PAYG unlocks instantly),
  signup rejections are routine, idle free-tier VMs risk reclamation, and the
  image must build for linux/arm64 (verify wheels: sklearn / xgboost /
  polars / duckdb all ship aarch64 — the repo already builds on Apple
  Silicon, so this is a cutover check, not a rewrite).
- **Hetzner CX11/CX22 — ~€4–5/mo.** Always provisionable, x86 or ARM, no
  idle policy, no account roulette. The reliable fallback if Oracle's
  provisioning stalls.

Try Oracle free first; fall back to Hetzner at the cost of a coffee.

### Tier 3 — single VM serves everything (current Dockerfile shape)
Simplest mental model, worst cost/uptime: one origin does static + API.
Only choose this if live endpoints must share the origin (they don't — CORS
is fine).

## Minimal analytics

**Cloudflare Web Analytics**: cookieless, no personal data, free, one
snippet in `index.html`. Consistent with the privacy posture (no visitor
tracking; aggregate page-view insight only). Add at cutover; revisit monthly.
Alternative if even that is unwanted: no analytics (status quo).

## Cutover checklist (Tier 2)

1. DNS: apex + `www` → Cloudflare Pages; `api` → the VM's IP.
2. Build change: bake figures/payloads into `dist` (Tier 1 prerequisite).
3. `VITE_SITE_URL`/`SITE_URL` already default to the domain; set `DOCS_URL`
   if the docs stay on GitHub Pages.
4. Deploy workflow: build SPA → publish to Pages; VM runs compose with
   `DOMAIN` + `IP_HASH_SALT` set (compose already requires them).
5. Cloudflare Web Analytics snippet; verify no cookies are set.
6. Smoke: `/`, `/projects/02-demand-forecasting`, a figure JSON, one replay
   demo (API stopped), then one live POST (API up).
7. Uptime: Cloudflare's free health checks against `/` and `/health`.

## Cost summary

| Tier | Monthly cost | Live demos | Ops surface |
|---|---|---|---|
| 1 | €0 | no | Pages only |
| **2 (Oracle free)** | **€0** | **yes** | Pages + one tiny ARM VM (provisioning patience) |
| 2 (Hetzner) | ~€4–5 | yes | Pages + one tiny VM |
| 3 | ~€4–5 | yes | one VM (you own TLS/CDN/static) |

## Deploy log — 2026-11-13 (R6 grounding-hardening release)

- SHA `ec42efb` (CI green, run 43397307708) deployed via the
  `/tmp/deploy-<sha>.sh` pattern: `git pull --ff-only` on the host, image
  `amm-ds-portfolio:ec42efb`, compose up; API healthy, Caddy untouched.
- `/health` verified: `ready`, sha matches. Home, `/projects/01-rag-agent`,
  and the metrics endpoint (now serving `detail.stress_after_r6` +
  `detail.stress_b`) all 200.
- Incident worth keeping: the metrics-provenance CI gate shipped self-referential
  (a commit can never contain its own `_meta.git_sha`) and failed every main
  push after it landed; fixed in `288897b` with a lineage check + full-history
  checkout. First deploy attempt also aborted on a mistyped pinned SHA — the
  guard did its job; second attempt clean.

## Deploy log — 2026-11-14 (R7 integrity-and-retrieval release)

- SHA `80de095` (CI green, run 43596413706) deployed via the established
  `/tmp/deploy-<sha>.sh` pattern. `/health` verified: ready, sha matches;
  `detail.stress_c` now served by the metrics endpoint.
- Disk incident: the 4GB box hit 97% disk and two builds failed at image
  export ("no space left on device"). Freed 3.8GB of Docker build cache and
  pruned the oldest tagged image (`36fba71`, 7.13GB) — the current and
  previous images stay for rollback. Disk is back to 79%. Add a periodic
  `docker builder prune -f` to the host maintenance runbook; consider a
  disk alert at 85%.

## Deploy log — 2026-11-14 (R8 judge-alignment release)

- SHA `6ec2ca5` (CI green, run 43629157460) deployed via the established
  pattern. `/health` verified; `detail.stress_d` now served.
- Recurring disk-pressure: a second build failed at image export with
  "no space left on device" (97% disk). Remediated by pruning the oldest
  tagged image (`b56fa31`, 7.13GB); disk is at 78%. This is the second
  occurrence in two releases — schedule `docker builder prune -f` weekly
  and prune images older than the current + previous deploys, plus an 85%
  disk alert.

## Deploy log — 2026-11-15 (R8.1 integrity release)

- SHA `8cc2464` (CI green, run 43713429335) deployed via the established
  pattern. `/health` verified; `detail.stress_d` now served.
- Two incidents worth keeping: (a) the static-registry staleness gate was
  caused by uncommitted title-case manifest edits — the registry had been
  regenerated from local titles while the committed manifests were sentence
  case. Fixed by committing the title-case manifests (8cc2464). (b) Another
  disk-full at image export; pruned `ec42efb` (7.13GB) and retried clean.
  The weekly `docker builder prune -f` + image-retention schedule in the
  maintenance runbook is the durable fix.

## Deploy log — 2026-11-15 (repository-wide refinement wave)

- SHA `7f7f4c9` (CI green) deployed via the established pattern; `/health`
  verified, home 200. Content: R5 site polish (skeleton contrast + slash
  redirect), ops hardening (compose-smoke CI job + maintenance runbook +
  rollback), the third production app (eval-workbench), plain-language
  stories across all 13 projects, figure tables in every README, and the
  R8.1 secondary code items (replay accounting, pinned reranker revision,
  tournament slice-audit evidence).
- Disk pressure recurred at image unpack; pruned the oldest tagged image
  (`6ec2ca5`, 7.13GB) and retried clean. The weekly prune + image-retention
  schedule in the maintenance runbook is the durable fix.

## Deploy log — 2026-11-16 (integrity + workbench contract release)

- SHA `f712426` (CI green, run 43789061988) deployed via the established
  pattern. `/health` reports the exact SHA and ready; live `/datasets` (2),
  `/runs` (4), and `/runs/run-routing-a` (12 cases) passed exact-shape smoke
  checks. The workbench article returned 200 with no browser page errors.
- Release fixes: legacy verifier claims are preserved before judge calls;
  repository exports exclude dotenv/key/certificate/database variants; the
  workbench backend and frontend share one contract; the production image
  includes the eval-workbench workspace source.
- Incidents caught before release: the `/projects` HTML route and its two test
  fixtures patched different module globals, fixed by reading
  `spa.WEB_DIST` at request time (`20407c8`); Docker then exposed the missing
  `apps/eval-workbench` source, fixed in `f712426`. Pruned unused rollback
  image `80de095` before the build, leaving 11GB free; no disk failure occurred.

## Deploy log — 2026-11-17 (full portfolio refinement release)

- SHA `aa73924` (CI green, run 43812761848 after rerunning only the Docker job
  that first hit a transient `net::ERR_NETWORK_CHANGED`) deployed via the
  established pattern. `/health` reports the exact SHA and ready.
- Live verification: `/`, `/projects`, `/apps/agent-chat`,
  `/apps/document-intelligence`, and `/projects/06-routing-optimization` all
  returned 200. The removed Eval Workbench routes — `/apps/eval-workbench`,
  its screenshot, `/datasets`, `/runs`, and `/runs/run-routing-a` — all returned
  real 404s.
- Release content: Eval Workbench archived locally; app correctness and
  evaluation work in Agent Chat/Document Intelligence; validation- and
  training-side experiment protocols; React Flow mobile/keyboard fixes; ECharts
  conversion fixes; accessible real-data figure alternatives; refined plots
  and stories across all 13 projects.
- Validation: full repository suite passed with 97.90% coverage, 732 web
  tests passed, all story/artifact/docs gates passed, and the Chromium/WebKit
  diagram browser gate passed across 24 state/route checks.
- Operational note: Caddy was restarted after the API rollout so it loaded the
  new canonical trailing-slash redirects. The smoke suite then verified those
  redirects plus live Plotly report and figure CSP paths. Its optional direct
  API-docs section is CI-only: production intentionally disables docs and does
  not publish the API port.
