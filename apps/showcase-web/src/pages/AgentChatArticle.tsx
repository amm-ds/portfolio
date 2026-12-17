import type { ReactNode } from "react";
import { AppArticleSection, AppScreenshot as Screenshot, ProseTag } from "../components/AppArticle";
import { Card } from "../components/Card";
import { LazyFlowDiagram } from "../components/diagrams/LazyFlowDiagram";
import { DataTable } from "../components/DataTable";
import { useScrollSpy } from "../hooks/useScrollSpy";
import { AGENT_EVAL_SUMMARY } from "../lib/agentChatEvalSummary";
import { renderMarkdown } from "../lib/markdown";
import { usePageMeta } from "../seo";

const REPO = "https://github.com/amm-ds/portfolio/tree/main/apps/agent-chat";

const TOOL_SNIPPET = `\`\`\`python
async def send_message(ctx: RunContext[ChatDeps], channel: str, text: str) -> str:
    """Demonstrate an approval-gated action. No external provider is called."""
    summary = f"post to #{channel}: {text[:120]}"
    approved = await ctx.deps.approvals.request(
        "send_message", summary, {"channel": channel, "text": text}
    )
    if not approved:
        return f"Message to #{channel} NOT sent: denied by operator."
    # In-memory HITL simulation: record the approved message in run state.
    ctx.deps.sent.append(SentMessage(channel=channel, text=text))
    return f"Message sent to #{channel}."
\`\`\``;

const PROVIDER_SNIPPET = `\`\`\`bash
export AGENT_CHAT_PROVIDER=kimi
export AGENT_CHAT_KIMI_BASE_URL=https://api.kimi.com/coding/v1
export AGENT_CHAT_KIMI_API_KEY=<secret>
export AGENT_CHAT_KIMI_MODEL=kimi-for-coding
# No agent, tool, API, or UI changes are required.
\`\`\``;

const SSE_SNIPPET = `\`\`\`json
{"type":"approval_request","approval_id":"9f2c71ab05d3","tool":"send_message","summary":"Weekly report"}
{"type":"approval_response","approval_id":"9f2c71ab05d3","approved":true}
{"type":"done","answer":{"text":"…","citations":[],"uncertainty":"low"},"usage":{"input_tokens":842,"output_tokens":117,"requests":3},"conversation_id":"0192f8d4-a7b2-7c1e-8f3a-2d9c6b1a4e55"}
\`\`\``;

const EVAL_SNIPPET = `\`\`\`bash
cd apps/agent-chat
uv run pytest -q
uv run python -m agent_chat.evals.runner
uv run python -m agent_chat.evals.runner --model real
\`\`\``;

const SKILL_SNIPPET = `\`\`\`text
src/agent_chat/skills/
└── handbook/
    ├── SKILL.md          # first paragraph = model-facing description
    └── resources/
        └── policies.md   # deterministic search_handbook tool
\`\`\``;

const SPECS = [
  {
    title: "architecture",
    text: "Component boundaries, request lifecycle, provider/store protocols, and deployment topology.",
    href: `${REPO}/specs/architecture.md`,
  },
  {
    title: "operations",
    text: "Configuration, health checks, failure modes, and the commands needed to operate the stack.",
    href: `${REPO}/specs/operations.md`,
  },
  {
    title: "adapting",
    text: "Concrete swap points for providers, tools, skills, retrieval, storage, UI styling, and deployment.",
    href: `${REPO}/specs/adapting.md`,
  },
  {
    title: "decision records",
    text: "Six ADRs covering the agent, approval, session memory, retrieval, and frontend choices and their limits.",
    href: `${REPO}/specs/decisions`,
  },
];

const SECTIONS = [
  { id: "background", title: "Background" },
  { id: "objectives", title: "Objectives" },
  { id: "architecture", title: "Architecture" },
  { id: "interface", title: "Interface" },
  { id: "memory", title: "Memory" },
  { id: "evaluation", title: "Evaluation" },
  { id: "specs", title: "Specs" },
  { id: "adapt", title: "Adapt & limits" },
] as const;

function ArticleSection(props: {
  id: string;
  index: number;
  subtitle: string;
  takeaway: string;
  children: ReactNode;
}) {
  return <AppArticleSection {...props} title={SECTIONS[props.index - 1].title} />;
}

export function AgentChatArticle() {
  usePageMeta({
    title: "Chatbot agent — production template",
    description:
      "A lift-out agent chassis with typed tools, disk-loaded skills, pgvector retrieval, durable memory, human approvals, deterministic evaluation, and a streaming React UI.",
    canonical: "/apps/agent-chat",
  });
  const active = useScrollSpy(SECTIONS.map((section) => section.id));

  return (
    <>
      <header className="detail-header">
        <p className="kicker">&gt; apps / agent-chat</p>
        <h1>Chatbot agent — production template</h1>
        <p className="detail-lead">
          A lift-out agent chassis with typed tools, retrieval, durable memory, human approvals,
          and a streaming UI. The committed Kimi evaluation repeats one 16-case suite three times:
          all 108 grader assertions pass in total. The messaging action is an in-memory simulation,
          and this provider-specific suite is not a deployment gate.
        </p>
        <div className="chips" aria-label="Technology stack">
          {["Agentic AI", "FastAPI", "Postgres + pgvector", "React + TypeScript"].map((tech) => (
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
          <ArticleSection
            id="background"
            index={1}
            subtitle="a lift-out chassis for real assistants, not a chat screenshot"
            takeaway="One repository carries the agent, streaming API, React UI, Postgres storage, eval suite, and deployment files — adapt behind five explicit seams: provider, embedder, vector store, notebook, approval gate."
          >
            <div className="prose">
              <p>
                <strong>Agent Chat</strong> packages the full path from a user message to a cited,
                persisted answer inside one standalone repository — combining a Pydantic AI agent,
                FastAPI streaming backend, Postgres/pgvector storage, React chat surface, and
                deterministic eval suite behind <strong>five explicit swap seams</strong> (model
                provider, embedder, vector store, notebook, and approval gate).
              </p>
              <ul>
                <li>
                  <ProseTag tag="DESIGN" />
                  <strong>Single assembly point:</strong> one <code>build_agent</code> factory
                  enforces structured <code>Answer</code> outputs and per-run usage budgets.
                </li>
                <li>
                  <ProseTag tag="APPROACH" />
                  <strong>Modular capabilities:</strong> typed toolsets and deferred skills load
                  from disk folders instead of one monolithic system prompt.
                </li>
                <li>
                  <ProseTag tag="CONTROL" />
                  <strong>Production HTTP/UI surface:</strong> FastAPI SSE streaming, request IDs,
                  structured errors, health/readiness probes, and a React workspace showing tool
                  traces, citations, and approval cards.
                </li>
                <li>
                  <ProseTag tag="CAVEAT" />
                  <strong>Deliberate handoff boundary:</strong> the repo ships the chassis, sample
                  tools/docs, and executable contracts; adopters supply the domain corpus,
                  credentials, identity provider, production SLOs, retention policy, and acceptance
                  thresholds.
                </li>
              </ul>
            </div>
          </ArticleSection>

          <ArticleSection
            id="objectives"
            index={2}
            subtitle="typed tools, bounded runs, and explicit side effects"
            takeaway="The model proposes actions; the runtime gates them. The shipped send_message tool demonstrates that gate by recording an approved message in memory — it never contacts a messaging provider."
          >
            <div className="prose">
              <p>
                Typed Python signatures and docstrings govern every tool argument, while
                consequential actions must clear an explicit human approval gate before executing.
              </p>
              <ul>
                <li>
                  <ProseTag tag="CONTROL" />
                  <strong>Simulated approval boundary:</strong> in <code>send_message</code>,
                  approval appends a <code>SentMessage</code> to in-memory run state; denial or
                  timeout records nothing. <strong>No external message is sent.</strong> Adopters
                  wire a real messaging client strictly after the same gate.
                </li>
                <li>
                  <ProseTag tag="DESIGN" />
                  <strong>Validated outputs &amp; hard ceilings:</strong> every run ends with a
                  typed <code>Answer</code> (text, citations, uncertainty) constrained by request
                  and token budgets; output-validation retries stay separate from provider fallback.
                </li>
                <li>
                  <ProseTag tag="SCOPE" />
                  <strong>Right-sized single-agent fit:</strong> designed for support copilots,
                  internal knowledge assistants, and operator-approved workflows with bounded tools
                  — not multi-hour durable workflows or multi-agent failure domains.
                </li>
              </ul>
            </div>
            {renderMarkdown(TOOL_SNIPPET)}
          </ArticleSection>

          <ArticleSection
            id="architecture"
            index={3}
            subtitle="provider, retrieval, memory, and approval boundaries stay independent"
            takeaway="Swap the model with four environment variables — Kimi, local Ollama, or any OpenAI-compatible API. Fallback covers provider failures, retries cover schema failures, and browser sessions are isolated by construction."
          >
            <LazyFlowDiagram specId="app-agent-chat-architecture" />
            <div className="prose">
              <p>
                The <strong>architecture diagram</strong> separates browser, FastAPI, agent,
                provider, retrieval, and stores as replaceable seams (structural boundaries, not
                measured quality or scale). One factory switches between Kimi, local Ollama, any
                OpenAI-compatible endpoint, and optional fallback chains via environment variables.
              </p>
              <ul>
                <li>
                  <ProseTag tag="DESIGN" />
                  <strong>Owned execution:</strong> the API creates one bounded{" "}
                  <code>UseThreadExecutor</code> for synchronous agent callbacks and shuts it down
                  cleanly during FastAPI lifespan teardown alongside the stores.
                </li>
                <li>
                  <ProseTag tag="CONTROL" />
                  <strong>Distinct failure policies:</strong> fallback chains handle provider API
                  outages; <code>model_retries</code> handle output-validation errors. Neither
                  replaces the other.
                </li>
                <li>
                  <ProseTag tag="CONTROL" />
                  <strong>Isolated browser sessions:</strong> each session owns its conversations,
                  notebook, and pending approvals; cross-session access is blocked by construction.
                </li>
              </ul>
            </div>
            {renderMarkdown(PROVIDER_SNIPPET)}
            <LazyFlowDiagram specId="auto-app-agent-chat-1" />
            <div className="prose">
              <ul>
                <li>
                  <ProseTag tag="TRADE-OFF" />
                  <strong>In-band SSE vs durable execution:</strong> the approval sequence keeps
                  pending decisions in the API process so the live UI can settle approvals on one
                  continuous SSE stream. For cross-process or long-running pauses, Pydantic AI{" "}
                  <a
                    href="https://ai.pydantic.dev/deferred-tools/"
                    target="_blank"
                    rel="noopener noreferrer"
                  >
                    native deferred tools
                  </a>{" "}
                  (<code>DeferredToolRequests</code> / <code>DeferredToolResults</code>) are the
                  better fit.
                </li>
              </ul>
            </div>
          </ArticleSection>

          <ArticleSection
            id="interface"
            index={4}
            subtitle="streamed answers, visible tool work, and an operator decision in-band"
            takeaway="One SSE stream carries the answer, tool traces, citations, and approval cards; /health names the provider and model, /ready probes both stores, and every response carries an X-Request-ID."
          >
            <div className="app-media-grid">
              <Screenshot
                name="agent-chat-ui-v3.png"
                alt="Agent chat interface with conversation sidebar, streamed response, tool calls and citations"
                caption="Streamed answer, tool calls, and citations in the main workspace."
              />
              <Screenshot
                name="agent-chat-approval-v3.png"
                alt="Agent chat waiting for an operator to approve or deny a restart_service action"
                caption="The run pauses for an explicit approve/deny decision."
              />
            </div>
            <div className="prose">
              <ul>
                <li>
                  <ProseTag tag="DESIGN" />
                  <strong>Visible tool &amp; approval evidence:</strong> the workspace exposes tool
                  calls and citations beside streamed prose, while consequential actions pause
                  inline for approve/deny decisions (illustrating UI state, not external delivery).
                </li>
                <li>
                  <ProseTag tag="CONTROL" />
                  <strong>Operational endpoints:</strong> <code>GET /health</code> reports liveness
                  plus the configured provider and primary model; <code>GET /ready</code> probes
                  both stores independently; every response carries <code>X-Request-ID</code> and
                  structured error envelopes (or typed SSE <code>error</code> events).
                </li>
                <li>
                  <ProseTag tag="DECISION" />
                  <strong>Unreliable self-scores hidden:</strong> the API retains{" "}
                  <code>uncertainty</code> for schema compatibility, but the UI omits it — because
                  citations, tool outputs, and measured evals beat uncalibrated LLM confidence.
                </li>
              </ul>
            </div>
            <div className="app-video">
              <video controls preload="metadata" playsInline poster="/apps/agent-chat-ui-v3.png">
                <source src="/apps/agent-chat-demo.webm" type="video/webm" />
                <source src="/apps/agent-chat-demo.mp4" type="video/mp4" />
                <track
                  kind="captions"
                  src="/apps/agent-chat-demo.vtt"
                  srcLang="en"
                  label="English captions"
                  default
                />
                Your browser does not support the video element.
              </video>
              <div className="prose">
                <p>
                  <ProseTag tag="NOTE" />
                  <strong>Mock walkthrough (<code>VITE_MOCK=1</code>):</strong> streams a cited
                  answer, pauses for an in-memory restart approval, and reopens a saved thread over
                  the exact SSE contract below — purely a browser UI walkthrough with no live model
                  or database.
                </p>
              </div>
            </div>
            {renderMarkdown(SSE_SNIPPET)}
          </ArticleSection>

          <ArticleSection
            id="memory"
            index={5}
            subtitle="session-scoped facts without turning every prompt into a transcript"
            takeaway="Notebook facts live in the browser session: new chats in the same tab recall up to five notes (hard cap ten) with atomic replacement; another session's conversations, memory, and approvals return 404."
          >
            <div className="prose">
              <p>
                Conversation history scopes to one <code>conversation_id</code>, while reusable
                notebook facts bind to an anonymous UUID in <code>sessionStorage</code> — shared
                across threads in the same tab and reset when the tab closes.
              </p>
              <ul>
                <li>
                  <ProseTag tag="DESIGN" />
                  <strong>Bounded thread history:</strong> the last 10 user turns remain verbatim by
                  default (including tool legs), with optional overflow summarization.
                </li>
                <li>
                  <ProseTag tag="APPROACH" />
                  <strong>Atomic key-based upserts:</strong> stable keys such as{" "}
                  <code>preferred_cloud</code> replace prior values atomically instead of
                  accumulating duplicate paraphrases.
                </li>
                <li>
                  <ProseTag tag="CONTROL" />
                  <strong>Capped &amp; untrusted recall:</strong> recall returns 5 notes by default
                  (hard cap 10), never dumps the full notebook, and treats recalled text as data
                  rather than instructions.
                </li>
                <li>
                  <ProseTag tag="CAVEAT" />
                  <strong>Isolation label, not authentication:</strong> cross-session conversations,
                  memory, and approvals return <strong>404</strong>, but production deployments must
                  derive tenant identity from the authenticated principal, add concurrent-writer
                  transactions, and schedule retention cleanup.
                </li>
              </ul>
            </div>
            <div className="app-media-grid app-media-grid--single">
              <Screenshot
                name="agent-chat-memory-v3.png"
                alt="Agent chat showing the seeded incident-triage conversation reopened from the list"
                caption="Scripted incident-triage exchange, reopened from the conversation list (mock transport)."
              />
            </div>
            <div className="prose">
              <p>
                <ProseTag tag="NOTE" />
                Recorded on the scripted mock transport to illustrate reopening a saved thread; the
                memory behavior above rests on the implementation and committed eval suite.
              </p>
            </div>
          </ArticleSection>

          <ArticleSection
            id="evaluation"
            index={6}
            subtitle="deterministic graders offline, the same 16 cases against a real provider"
            takeaway="One 16-case suite was repeated three times with kimi-for-coding: all 108 grader assertions across those repetitions passed. This is a provider-specific regression snapshot, not 108 independent cases or a deployment gate."
          >
            <div className="prose">
              <p>
                Scripted fake models keep CI deterministic; <code>--model real</code> runs the
                exact same 16 cases and deterministic code graders (zero LLM judges) against a live
                provider:
              </p>
              <ul>
                <li>
                  <ProseTag tag="CONTROL" />
                  <strong>Tools &amp; refusals:</strong> exact tool sets, required keywords, zero
                  gratuitous tool calls, and clean refusals on prompt leaks, unsupported tasks, and
                  financial requests.
                </li>
                <li>
                  <ProseTag tag="CONTROL" />
                  <strong>Approval paths:</strong> verifies both approved and denied messaging flows
                  plus their expected in-memory records.
                </li>
                <li>
                  <ProseTag tag="CONTROL" />
                  <strong>Grounding &amp; memory:</strong> checks retrieval citations, memory
                  acknowledgement, and recall in a fresh conversation.
                </li>
              </ul>
            </div>
            {renderMarkdown(EVAL_SNIPPET)}
            <div className="prose">
              <p>
                <ProseTag tag="RESULT" />
                <strong>
                  Committed <code>kimi-for-coding</code> snapshot: 108/108 assertions passed across
                  three repetitions of the same 16 cases.
                </strong>{" "}
                That equals <strong>48 executions</strong> (not 108 independent tasks). Two earlier
                single-pass provider snapshots on a slightly different 33-assertion set scored{" "}
                <strong>26/33</strong> (<code>kimi-k3-256k</code>) and <strong>24/33</strong> (
                <code>kimi-k3.1-pro</code>) and are not directly comparable.
              </p>
              <DataTable ariaLabel="Eval summary by case kind">
                <thead>
                  <tr>
                    <th scope="col">case kind</th>
                    <th scope="col">grader assertions</th>
                    <th scope="col">passed</th>
                    <th scope="col">share</th>
                  </tr>
                </thead>
                <tbody>
                  {AGENT_EVAL_SUMMARY.byKind.map((row) => (
                    <tr key={row.kind}>
                      <td>{row.kind}</td>
                      <td>{row.assertions}</td>
                      <td>{row.passed}</td>
                      <td>{Math.round((row.assertions / AGENT_EVAL_SUMMARY.totalAssertions) * 100)}%</td>
                    </tr>
                  ))}
                  <tr>
                    <td>
                      <strong>total ({AGENT_EVAL_SUMMARY.cases} cases × {AGENT_EVAL_SUMMARY.repetitions} repetitions)</strong>
                    </td>
                    <td>
                      <strong>
                        {AGENT_EVAL_SUMMARY.totalPassed}/{AGENT_EVAL_SUMMARY.totalAssertions}
                      </strong>
                    </td>
                    <td>{AGENT_EVAL_SUMMARY.executions} executions</td>
                    <td>100%</td>
                  </tr>
                </tbody>
              </DataTable>
              <p>
                <ProseTag tag="CAVEAT" />
                Repeating a fixed 16-case suite is regression evidence only — it does not prove
                fresh-task generalization, prose quality, external messaging delivery, or readiness
                for another provider.
              </p>
              <p>
                <a href={`${REPO}/reports/evals-kimi-for-coding.md`} target="_blank" rel="noopener noreferrer">
                  read the measured report →
                </a>{" · "}
                <a href={`${REPO}/src/agent_chat/evals`} target="_blank" rel="noopener noreferrer">
                  inspect eval cases and graders →
                </a>
              </p>
            </div>
          </ArticleSection>

          <ArticleSection
            id="specs"
            index={7}
            subtitle="architecture, operations, adaptation, and decisions ready to download"
            takeaway="Four specs and six ADRs document boundaries, operations, swap points, and trade-offs; the handoff checklist puts an authenticated gateway in front before any real tenant."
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
                  <strong>Gateway auth &amp; secrets:</strong> front chat/mutations with an
                  authenticated gateway, derive tenant identity from its principal, keep keys in a
                  secret manager (never <code>VITE_*</code>), and isolate FastAPI + Postgres on a
                  private network behind TLS.
                </li>
                <li>
                  <ProseTag tag="DESIGN" />
                  <strong>Streaming proxy settings:</strong> disable SSE buffering/caching and set
                  read timeouts covering model latency plus the human approval window.
                </li>
                <li>
                  <ProseTag tag="CONTROL" />
                  <strong>Recovery &amp; rollback:</strong> gate rollouts on <code>/ready</code>,
                  run tested Postgres backups, correlate logs via <code>X-Request-ID</code>, and
                  keep the prior container image + compatible DB snapshot for instant rollback.
                </li>
              </ul>
            </div>
          </ArticleSection>

          <ArticleSection
            id="adapt"
            index={8}
            subtitle="change identity, capabilities, and infrastructure in that order"
            takeaway="Adapt instructions first, then add tools or skill folders; provider, embedder, and store swaps stay behind protocols. MCP is optional — every toolset answers to the same approval and refusal policy."
          >
            <div className="prose">
              <p>
                Modify <code>BASE_INSTRUCTIONS</code> first while keeping tool discipline and
                escalation intact, then add typed tools or disk-loaded skill folders; provider,
                embedder, vector store, and database swaps stay cleanly behind protocols.
              </p>
            </div>
            {renderMarkdown(SKILL_SNIPPET)}
            <div className="prose">
              <ul>
                <li>
                  <ProseTag tag="APPROACH" />
                  <strong>Optional MCP integration:</strong> attach an MCP toolset behind the exact
                  same tool boundary and approval/refusal rules when an external server fits —
                  paired with scoped credentials and provider-specific evals.
                </li>
                <li>
                  <ProseTag tag="CONTROL" />
                  <strong>Privacy-aware telemetry:</strong> follow Pydantic AI{" "}
                  <a
                    href="https://ai.pydantic.dev/observability/"
                    target="_blank"
                    rel="noopener noreferrer"
                  >
                    observability guidance
                  </a>{" "}
                  for OpenTelemetry traces; enable <strong>content exclusion</strong> on sensitive
                  deployments so timing/usage log without prompts or tool payloads, and keep raw
                  HTTP capture off.
                </li>
                <li>
                  <ProseTag tag="LIMIT" />
                  <strong>Scope boundary:</strong> this is a single-agent chassis, not multi-agent
                  orchestration, and ships without your domain corpus, credentials, production SLOs,
                  or hosted model.
                </li>
              </ul>
              <p>
                <a href={`${REPO}/README.md`} target="_blank" rel="noopener noreferrer">
                  start with the app README →
                </a>
              </p>
            </div>
          </ArticleSection>
        </div>
      </div>
    </>
  );
}
