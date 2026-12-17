import { AppArticleSection, AppScreenshot, ProseTag } from "../components/AppArticle";
import { Card } from "../components/Card";
import { LazyFlowDiagram } from "../components/diagrams/LazyFlowDiagram";
import { useScrollSpy } from "../hooks/useScrollSpy";
import { renderMarkdown } from "../lib/markdown";
import { usePageMeta } from "../seo";

const REPO = "https://github.com/amm-ds/portfolio/tree/main/apps/document-intelligence";

const CONTRACT_SNIPPET = `\`\`\`python
class PageAnalysis(StrictModel):
    summary: Summary
    entities: list[Entity]
    topics: list[Topic]

# One coherent model call per page; every factual element carries source evidence.
# Chat is a separate, page-scoped read-only conversation contract.
\`\`\``;

const AGENT_SNIPPET = `\`\`\`python
result = await self.agent.run(
    "<untrusted_document_page>\\n" + page.text + "\\n</untrusted_document_page>",
    usage_limits=self.usage_limits,
    timeout=self.timeout_seconds,
)
return result.output

# No tools, repository, blob store, queue, or mutation capability.
\`\`\``;

const EVIDENCE_SNIPPET = `\`\`\`python
# Unicode-folded match inside one parser passage; disjoint regions never join.
resolved = resolve_quote(quote, page)
if not resolved.resolved:
    issues.append(ValidationIssue(
        code="unresolved_evidence",  # severity "error": the quote matched nothing
        path=path,
        message="Quote must resolve to one passage on this page",
    ))
elif _resolve(quote, page)[1]:
    issues.append(ValidationIssue(
        code="ambiguous_evidence",  # severity "warning": first whole-passage match wins
        path=path,
        message="Quote matches multiple passages; coordinates point to the first match",
    ))

# Incoming model coordinates are discarded; PyMuPDF-owned geometry wins.
\`\`\``;

const EVAL_SNIPPET = `\`\`\`bash
cd apps/document-intelligence
uv run document-intelligence-eval --output reports/offline-metrics.json
# Explicit opt-in after configuring a provider and reviewing cost:
uv run document-intelligence-eval --live --output reports/live-metrics.json
\`\`\``;

// Committed live result (2026-11-08, kimi:kimi-for-coding) as a pipe table so
// it renders through the shared markdown table path (data-table + scroll
// wrapper), not a raw <table> in prose. Numbers are the committed report's.
const LIVE_RESULT_TABLE = `**Committed live result — 2026-11-08, \`kimi:kimi-for-coding\`**

| measure | result | interpretation |
|---|---|---|
| corpus | 7 documents / 8 reference pages | synthetic, born-digital regression fixtures |
| summary coverage / citation support | 0.818 / 0.818 | both leave unsupported or uncovered reference points |
| entity F1 / topic F1 | 0.677 / 0.500 | compact references expose entity/topic over-extraction |
| chat correctness / reference citations | 1.00 / 1.00 | perfect on these scripted questions, not general chat quality |
| evidence resolvability / unsupported citations | 1.00 / 0.00 | source matching succeeds; semantic support remains separate |
| page failure rate / analysis miss rate | 0.00 / 1.00 | no page crashed, but every reference page had at least one strict miss |
| median case latency | 38.5 s | 31.9 s analysis plus 6.6 s chat medians, not an SLO |`;

const SECTIONS = [
  { id: "background", title: "Background" },
  { id: "contract", title: "Page analysis contract" },
  { id: "modes", title: "Four modes" },
  { id: "evidence", title: "Evidence & performance" },
  { id: "interface", title: "Interface" },
  { id: "downloads", title: "Downloads & exports" },
  { id: "evaluation", title: "Evaluation" },
  { id: "specs", title: "Specs & limits" },
] as const;

const SPECS = [
  {
    title: "architecture",
    text: "Analysis contracts, AI trust boundaries, evidence resolution, queue semantics, tenancy, and evaluation design.",
    href: `${REPO}/specs/architecture.md`,
  },
  {
    title: "operations",
    text: "Local and Compose setup, gateway identity, model limits, worker recovery, retention, and live evaluation.",
    href: `${REPO}/specs/operations.md`,
  },
  {
    title: "application source",
    text: "The independent uv workspace, FastAPI routes, worker, Alembic migrations, tests, fixtures, and reports.",
    href: REPO,
  },
  {
    title: "workbench frontend",
    text: "Typed API client, per-page analysis views, PDF evidence overlays, page-scoped chat, progress, and downloads.",
    href: `${REPO}/web`,
  },
];

export function DocumentIntelligenceArticle() {
  usePageMeta({
    title: "AI Document Intelligence Workbench",
    description:
      "Page-level PDF analysis: one AI call per page produces cited summaries, typed entities, and topics, plus page-scoped cited chat with exact parser-resolved evidence.",
    canonical: "/apps/document-intelligence",
  });
  const active = useScrollSpy(SECTIONS.map((section) => section.id));

  return (
    <>
      <header className="detail-header">
        <p className="kicker">&gt; apps / document-intelligence</p>
        <h1>AI Document Intelligence Workbench</h1>
        <p className="detail-lead">
          One AI call per PDF page produces a summary, entities, and topics; deterministic code
          checks their quotes against parser-owned passages. On seven synthetic documents and
          eight reference pages, the committed Kimi run scored entity F1 0.677, topic F1 0.500,
          summary citation support 0.818, and analysis miss rate 1.00. Perfect chat and citation
          cells do not make this small, single-run evaluation a production accuracy claim.
        </p>
        <div className="chips" aria-label="Technology stack">
          {["Document AI", "page-level analysis", "cited chat", "FastAPI", "Postgres", "React + TypeScript"].map((tech) => (
            <span key={tech} className="chip">{tech}</span>
          ))}
        </div>
        <div className="meta-links">
          <a className="chip-link" href={REPO} target="_blank" rel="noopener noreferrer">[source]</a>
          <a className="chip-link" href={`${REPO}/specs`} target="_blank" rel="noopener noreferrer">[specs]</a>
        </div>
      </header>
      <div className="story-layout">
        <nav className="rail" aria-label="App article sections">
          <span className="rail-label">index</span>
          {SECTIONS.map((section, index) => (
            <a
              key={section.id}
              href={`#${section.id}`}
              className={active === section.id ? "active" : ""}
              aria-current={active === section.id ? "location" : undefined}
            >
              <span className="rail-num">{String(index + 1).padStart(2, "0")}</span>{" "}
              {section.title.toLowerCase()}
            </a>
          ))}
        </nav>
        <div>
          <AppArticleSection
            id="background"
            index={1}
            title="Background"
            subtitle="a document workbench built around inspectable per-page answers, not opaque JSON"
            takeaway="One AI call per page produces the summary, entities, and topics; deterministic code checks every quote against PyMuPDF-owned passages, and partial results stay visible while the worker continues."
          >
            <LazyFlowDiagram specId="app-document-intelligence-architecture" />
            <div className="prose">
              <p>
                This standalone workbench turns born-digital PDFs into <strong>per-page cited
                analysis</strong> with strict schemas, tenant isolation, leased background workers,
                and progressive rendering. In the architecture above, the model proposes content
                while parser and application code own source geometry and persistence.
              </p>
              <ul>
                <li>
                  <ProseTag tag="APPROACH" />
                  <strong>One call per page:</strong> a single structured Pydantic AI call extracts
                  each page&apos;s summary, typed entities, and topics together.
                </li>
                <li>
                  <ProseTag tag="DESIGN" />
                  <strong>Page-scoped read-only chat:</strong> a separate tool-free agent answers
                  questions strictly over the selected page with bounded history.
                </li>
                <li>
                  <ProseTag tag="CONTROL" />
                  <strong>Parser-owned geometry:</strong> PyMuPDF — never the LLM — owns page
                  boundaries, text passages, and highlight bounding boxes.
                </li>
                <li>
                  <ProseTag tag="SCOPE" />
                  <strong>Complete vertical stack:</strong> Postgres, FastAPI, leased worker, React
                  PDF workbench, synthetic fixtures, and offline/live evals ship together.
                </li>
              </ul>
            </div>
          </AppArticleSection>

          <AppArticleSection
            id="contract"
            index={2}
            title="Page analysis contract"
            subtitle="one structured-output call per page over delimited, untrusted text"
            takeaway="Pages are analyzed independently: results stream in page by page, one slow page never blocks the document, and the model has no tools, storage, or path to persistence."
          >
            <div className="prose">
              <ul>
                <li>
                  <ProseTag tag="CONTROL" />
                  <strong>Strict sandboxed input:</strong> each call receives one page wrapped in{" "}
                  <code>&lt;untrusted_document_page&gt;</code> delimiters with zero tools, zero
                  storage/queue access, and hard request/token/timeout limits.
                </li>
                <li>
                  <ProseTag tag="DESIGN" />
                  <strong>Tables, images &amp; honest OCR flags:</strong> extracted table lines
                  enter page context and image regions are counted; pages lacking an embedded text
                  layer are flagged rather than silently claiming raster OCR.
                </li>
                <li>
                  <ProseTag tag="SCOPE" />
                  <strong>Controlled entities, open topics:</strong> entity types match the
                  workbench&apos;s controlled taxonomy, while topic labels remain open and concise.
                </li>
              </ul>
            </div>
            {renderMarkdown(CONTRACT_SNIPPET)}
            {renderMarkdown(AGENT_SNIPPET)}
          </AppArticleSection>

          <AppArticleSection
            id="modes"
            index={3}
            title="Four modes"
            subtitle="three analysis lenses per page plus one page-scoped conversation"
            takeaway="Summary, Entities, and Topics are three views over the same per-page record; Chat answers only about the page in view, with bounded history and source-checked citations."
          >
            <div className="prose">
              <p>
                All three analysis lenses share one persisted per-page record from a single LLM
                call, while Chat stays strictly scoped to the currently viewed page:
              </p>
              <ul>
                <li>
                  <ProseTag tag="DESIGN" />
                  <strong>Summary:</strong> concise page summary plus key points anchored to
                  verbatim quotes.
                </li>
                <li>
                  <ProseTag tag="DESIGN" />
                  <strong>Entities:</strong> literal mentions, normalized names, taxonomy types, and
                  supporting citations.
                </li>
                <li>
                  <ProseTag tag="DESIGN" />
                  <strong>Topics:</strong> concise page-level topic labels tied to source passages.
                </li>
                <li>
                  <ProseTag tag="CONTROL" />
                  <strong>Chat:</strong> read-only conversation over the selected page&apos;s text
                  and bounded history, returning source-checked citations and discussing nothing
                  outside that page.
                </li>
              </ul>
            </div>
            <LazyFlowDiagram specId="auto-app-document-intelligence-1" />
            <div className="prose">
              <p>
                <ProseTag tag="NOTE" />
                The sequence diagram traces one page through structured output, deterministic quote
                validation, persistence, and progressive UI updates (lifecycle only, not a quality
                claim).
              </p>
            </div>
          </AppArticleSection>

          <AppArticleSection
            id="evidence"
            index={4}
            title="Evidence & performance"
            subtitle="parser-resolved citations with page-by-page progress"
            takeaway="Model-supplied coordinates are discarded: each quote must match one contiguous parser passage after a unicode fold. Unmatched or synthetically joined quotes remain errors, never silent guesses."
          >
            <div className="prose">
              <ul>
                <li>
                  <ProseTag tag="CONTROL" />
                  <strong>Exact parser-owned resolution:</strong> incoming model coordinates are
                  discarded. Each verbatim quote matches after a unicode compatibility fold inside
                  one parser-declared text span, table line, or image placeholder.{" "}
                  <strong>Matching never joins disjoint regions.</strong>
                </li>
                <li>
                  <ProseTag tag="CONTROL" />
                  <strong>Explicit warnings &amp; errors:</strong> multi-passage matches pick the
                  first whole passage with an <code>ambiguous_evidence</code> warning; unmatched
                  quotes surface as <code>unresolved_evidence</code> errors, and entity mentions
                  must appear literally inside their cited quote.
                </li>
                <li>
                  <ProseTag tag="CAVEAT" />
                  <strong>Existence vs semantic support:</strong> resolution proves a quote exists
                  on the page — not that it semantically proves the model&apos;s claim or that
                  extraction is complete.
                </li>
              </ul>
            </div>
            {renderMarkdown(EVIDENCE_SNIPPET)}
            <div className="prose">
              <ul>
                <li>
                  <ProseTag tag="DESIGN" />
                  <strong>Progressive delivery:</strong> finished pages render immediately while the
                  worker continues through remaining pages.
                </li>
                <li>
                  <ProseTag tag="CONTROL" />
                  <strong>Resilient worker leasing:</strong> expiring leases, owner-checked
                  heartbeats, bounded retries, and <code>FOR UPDATE SKIP LOCKED</code> prevent
                  double-processing or silent stalls.
                </li>
              </ul>
            </div>
          </AppArticleSection>

          <AppArticleSection
            id="interface"
            index={5}
            title="Interface"
            subtitle="the source PDF and every page result stay in one analysis workspace"
            takeaway="Select a key point, entity, topic, or chat answer and the exact source passage highlights on the page; done, running, and failed states stay explicit per page."
          >
            <div className="app-media-grid">
              <AppScreenshot
                name="document-intelligence-summary.png"
                alt="Per-page cited summary, typed entities, and topics beside the source PDF"
                caption="Summary, Entities, and Topics are three lenses over the same per-page analysis."
              />
              <AppScreenshot
                name="document-intelligence-qa.png"
                alt="Page-scoped cited chat with exact source citations"
                caption="Page chat answers questions about the selected page with parser-resolved highlights."
              />
            </div>
            <div className="prose">
              <ul>
                <li>
                  <ProseTag tag="DESIGN" />
                  <strong>Side-by-side PDF overlays:</strong> the React client renders PDFs via{" "}
                  <code>pdfjs-dist</code> and overlays strictly backend-resolved coordinates when
                  any citation is clicked.
                </li>
                <li>
                  <ProseTag tag="CONTROL" />
                  <strong>Explicit per-page state:</strong> a page progress rail separates done,
                  running, failed, and unresolved-evidence states as pages finish.
                </li>
                <li>
                  <ProseTag tag="CONTROL" />
                  <strong>Page-isolated chat:</strong> conversation history stays bounded per page
                  and never leaks across pages.
                </li>
              </ul>
            </div>
          </AppArticleSection>

          <AppArticleSection
            id="downloads"
            index={6}
            title="Downloads & exports"
            subtitle="full-document and selected-page reports off the server record"
            takeaway="What was analyzed is what downloads: the full document or the selected page as JSON or Markdown, with queued or failed pages listed — never silently omitted."
          >
            <div className="prose">
              <p>
                Exports render directly from the server-side analysis record so downloaded files
                mirror the workbench state verbatim:
              </p>
              <ul>
                <li>
                  <ProseTag tag="DESIGN" />
                  <strong>Full-document export:</strong> every analyzed page bundled into one JSON
                  or Markdown report.
                </li>
                <li>
                  <ProseTag tag="DESIGN" />
                  <strong>Selected-page export:</strong> single-page JSON or Markdown snapshot for
                  the page in view.
                </li>
                <li>
                  <ProseTag tag="CONTROL" />
                  <strong>Honest status reporting:</strong> pages still queued or failed at export
                  time remain listed explicitly instead of silently disappearing.
                </li>
              </ul>
            </div>
          </AppArticleSection>

          <AppArticleSection
            id="evaluation"
            index={7}
            title="Evaluation"
            subtitle="page-level scorecards keep quality, evidence, and failure separate"
            takeaway="The committed kimi-for-coding run covers seven synthetic documents and eight reference pages: summary support 0.818, entity F1 0.677, topic F1 0.500, and analysis miss rate 1.00. Zero page failures does not mean zero quality misses."
          >
            <div className="prose">
              <p>
                Offline fixtures verify the application path without credentials; only the opt-in{" "}
                <code>--live</code> runner scores a real provider against committed page references:
              </p>
              <ul>
                <li>
                  <ProseTag tag="METRIC" />
                  <strong>Summary &amp; chat scoring:</strong> key-point coverage and chat
                  correctness use best-match normalized token F1 (<strong>0.55</strong> threshold),
                  scored separately from citation support.
                </li>
                <li>
                  <ProseTag tag="METRIC" />
                  <strong>Strict entity &amp; topic matching:</strong> entities require exact
                  normalized text/name/type matches; topics require exact canonical labels or
                  declared aliases.
                </li>
                <li>
                  <ProseTag tag="CONTROL" />
                  <strong>Strict page-miss ledger:</strong> any uncovered or unsupported key point,
                  entity/topic F1 &lt; 1.0, wrong/unsupported chat answer, citation error, crash, or
                  table/image count mismatch flags the page as an analysis miss.
                </li>
              </ul>
            </div>
            {renderMarkdown(EVAL_SNIPPET)}
            <div className="prose">
              {renderMarkdown(LIVE_RESULT_TABLE)}
              <p>
                <ProseTag tag="CAVEAT" />
                This is one small single-provider run with <strong>no repeated-run variance
                estimate</strong>. Lexical/exact metrics do not establish semantic accuracy on
                unseen documents, token/cost numbers are character-based estimates rather than
                provider metering, and no human review or correction-rate loop is included.
              </p>
              <p>
                <a href={`${REPO}/reports/live-metrics.json`} target="_blank" rel="noopener noreferrer">inspect the current live report →</a>{" · "}
                <a href={`${REPO}/reports/offline-metrics.json`} target="_blank" rel="noopener noreferrer">offline verification →</a>{" · "}
                <a href={`${REPO}/src/document_intelligence/evals/analysis_runner.py`} target="_blank" rel="noopener noreferrer">read the harness →</a>
              </p>
            </div>
          </AppArticleSection>

          <AppArticleSection
            id="specs"
            index={8}
            title="Specs & limits"
            subtitle="the source, operating contract, and adoption boundaries travel with the application"
            takeaway="Four specs cover architecture, operations, source, and workbench; the limits stay explicit — synthetic born-digital fixtures, no OCR or handwriting claims, and representative validation belongs to each rollout."
          >
            <div className="app-spec-grid">
              {SPECS.map((spec) => (
                <Card key={spec.title} className="app-spec-card">
                  <span className="study-block-label">spec</span>
                  <h3>{spec.title}</h3>
                  <p>{spec.text}</p>
                  <a href={spec.href} target="_blank" rel="noopener noreferrer">open spec →</a>
                </Card>
              ))}
            </div>
            <div className="prose">
              <p><strong>Production handoff checklist</strong></p>
              <ul>
                <li>
                  <ProseTag tag="CONTROL" />
                  <strong>Gateway &amp; secret isolation:</strong> authenticate at the gateway,
                  strip client identity headers, inject secrets via a manager, and store blobs in
                  private encrypted storage with explicit retention/legal-hold rules.
                </li>
                <li>
                  <ProseTag tag="DESIGN" />
                  <strong>Topology &amp; recovery:</strong> run Postgres, migrations, API, and
                  workers separately, and exercise database + blob restores before launch.
                </li>
                <li>
                  <ProseTag tag="CONTROL" />
                  <strong>Population-specific validation:</strong> set provider budgets and
                  acceptance thresholds on representative real documents before rollout.
                </li>
                <li>
                  <ProseTag tag="LIMIT" />
                  <strong>Explicit non-claims:</strong> committed fixtures are synthetic and
                  born-digital; the app claims no raster OCR, handwriting support, straight-through
                  processing, ROI, or unattended accuracy.
                </li>
              </ul>
              <p>
                <a href={`${REPO}/README.md`} target="_blank" rel="noopener noreferrer">start with the app README →</a>
              </p>
            </div>
          </AppArticleSection>
        </div>
      </div>
    </>
  );
}
