/* eslint-disable jsx-a11y/no-noninteractive-tabindex -- Focusable code regions allow keyboard scrolling. */
import { createElement, Fragment, type ReactNode } from "react";
import { Link } from "react-router-dom";
import hljs from "highlight.js/lib/core";
import bash from "highlight.js/lib/languages/bash";
import json from "highlight.js/lib/languages/json";
import python from "highlight.js/lib/languages/python";
import { LazyFlowDiagram } from "../components/diagrams/LazyFlowDiagram";
import { glossaryEntries } from "./glossary";

// Minimal, safe markdown → React renderer. Supports what story.yaml prose
// uses: paragraphs, **bold**, *emphasis*, `code`, [links](https://…) (https:,
// http:, mailto: only; anything else drops the URL and keeps the text), -/* /
// N. / N) lists (with GFM-style indented continuation lines for wrapped
// items), pipe tables, ATX headings (## → h3, ### → h4, capped so the outline
// never jumps above the section h2), thematic breaks (---/***/___), and fenced
// code blocks (```lang; ```diagram <spec-id> renders a React Flow diagram).
// Everything is rendered as React text nodes — no HTML injection surface.
// highlight.js returns its own sanitized span markup for these three opt-in
// grammars.
hljs.registerLanguage("python", python);
hljs.registerLanguage("json", json);
hljs.registerLanguage("bash", bash);

const CODE_LANGUAGES: Record<string, string> = {
  py: "python",
  python: "python",
  json: "json",
  bash: "bash",
  sh: "bash",
  shell: "bash",
  zsh: "bash",
};

export const PROSE_TAG_TONE: Record<string, "blue" | "teal" | "green" | "amber" | "red"> = {
  DATA: "blue",
  DATASET: "blue",
  SPLIT: "blue",
  BASELINE: "blue",
  SCOPE: "blue",
  METRIC: "blue",
  GOAL: "teal",
  APPROACH: "teal",
  METHOD: "teal",
  FIX: "teal",
  DESIGN: "teal",
  CONTROL: "teal",
  DECISION: "teal",
  RESULT: "green",
  PASS: "green",
  WIN: "green",
  GAIN: "green",
  KEPT: "green",
  FINDING: "amber",
  CAVEAT: "amber",
  LIMIT: "amber",
  "TRADE-OFF": "amber",
  NOTE: "amber",
  RISK: "amber",
  FAILURE: "red",
  MISS: "red",
  BUG: "red",
  STOP: "red",
  DROP: "red",
};

const PROSE_TAG_RE = /^\[\[([A-Z][A-Z0-9 -]{1,18})\]\]$/;

const INLINE_RE =
  /(`[^`\n]+`|\[\[[A-Z][A-Z0-9 -]{1,18}\]\]|\*\*[^*]+\*\*|\*[^*\n]+\*|\[[^\]\n]+\]\((?:https?:\/\/|mailto:|#)[^)\s]+\))/gi;

// Story links are public-facing references (docs, datasets, source files) or
// in-page section anchors (#sec-*). Only http(s)/mailto/#fragment URLs ever
// tokenize as links — other schemes and relative paths render as literal text,
// so there is no anchor surface at all (no javascript:, no scheme confusion).
// URLs containing parentheses are not supported; use encoded forms.
const LINK_TOKEN_RE = /^\[([^\]\n]+)\]\(([^)\n]+)\)$/i;
const ALLOWED_LINK_SCHEMES = /^(?:https?:|mailto:|#[a-z0-9-]+$)/i;

//
// Glossary auto-linking: the first occurrence of each glossary term (per call,
// or page-wide when the caller threads a shared Set) becomes a link to
// /glossary#<slug>, case-insensitive with word boundaries, longest term first,
// never inside code or link text/URLs. No popups anywhere: definitions live in
// the per-project glossary card (Background section) and on the /glossary page.
//
// --- auto-linking internals -------------------------------------------------
// One shared matcher for all terms: longest first so multi-word terms win,
// case-insensitive, word boundaries via lookarounds (letters/digits/hyphen
// disallowed on both sides, so "macro-F1" links but "macro-F1-style" does not
// match at its hyphen edge and "MASE" does not match inside "MASEs").
const GLOSSARY_BY_LOWER = new Map(glossaryEntries.map((e) => [e.term.toLowerCase(), e]));
const GLOSSARY_RE = new RegExp(
  `(?<![A-Za-z0-9-])(${[...glossaryEntries]
    .sort((a, b) => b.term.length - a.term.length)
    .map((e) => e.term.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"))
    .join("|")})(?![A-Za-z0-9-])`,
  "gi",
);

/** Link state is render-safe: external sets are precomputed and never mutated. */
interface GlossaryLinkState {
  linked: Set<string>;
  /** Local calls record their own first occurrences; external sets only check. */
  record: boolean;
}

const FENCED_CODE_RE = /```[\s\S]*?(?:```|$)/g;
const INLINE_CODE_ONLY_RE = /`[^`\n]+`/g;
const INLINE_TAG_ONLY_RE = /\[\[[A-Z][A-Z0-9 -]{1,18}\]\]/g;

/**
 * Return glossary slugs present in prose, in first-occurrence order, excluding
 * fenced/inline code and inline semantic tags. CaseStudy uses this to
 * precompute which section owns each term's first link without mutating React
 * state during render.
 */
export function glossaryTermsInMarkdown(md: string): string[] {
  const text = md
    .replace(FENCED_CODE_RE, " ")
    .replace(INLINE_CODE_ONLY_RE, " ")
    .replace(INLINE_TAG_ONLY_RE, " ");
  const slugs: string[] = [];
  for (const match of text.matchAll(GLOSSARY_RE)) {
    const entry = GLOSSARY_BY_LOWER.get(match[1].toLowerCase());
    if (entry && !slugs.includes(entry.slug)) slugs.push(entry.slug);
  }
  return slugs;
}

/**
 * Link terms allowed by `state` to their /glossary#slug anchors. Local state
 * records first occurrences; external precomputed state is read-only.
 */
function linkGlossaryTerms(text: string, keyPrefix: string, state: GlossaryLinkState): ReactNode {
  const segments = text.split(GLOSSARY_RE);
  if (segments.length === 1) return text;
  const out: ReactNode[] = [];
  segments.forEach((seg, i) => {
    if (i % 2 === 0) {
      if (seg) out.push(seg);
      return;
    }
    const entry = GLOSSARY_BY_LOWER.get(seg.toLowerCase());
    const skip = entry ? (state.record ? state.linked.has(entry.slug) : !state.linked.has(entry.slug)) : true;
    if (!entry || skip) {
      out.push(seg);
      return;
    }
    if (state.record) state.linked.add(entry.slug);
    // No tooltip: the term links to /glossary#slug; definitions also appear in
    // the project's Background glossary card.
    out.push(
      <Link key={`${keyPrefix}-g${i}`} className="glossary-term" to={`/glossary#${entry.slug}`}>
        {seg}
      </Link>,
    );
  });
  return out.length === 1 ? out[0] : <Fragment key={keyPrefix}>{out}</Fragment>;
}

/** Map one inline token (code/link/bold/emphasis) to an element. Plain text
    is glossary-linked when a link state is threaded; without one it returns
    as-is (card copy renders inline markdown without glossary auto-linking). */
function inlineToken(part: string, key: string, state: GlossaryLinkState | null): ReactNode {
  if (part.startsWith("`") && part.endsWith("`") && part.length > 1) {
    return <code key={key}>{part.slice(1, -1)}</code>;
  }
  const tag = PROSE_TAG_RE.exec(part);
  if (tag) {
    const label = tag[1];
    const tone = PROSE_TAG_TONE[label] ?? "blue";
    return (
      <span key={key} className={`prose-tag prose-tag--${tone}`}>
        {label}
      </span>
    );
  }
  const link = LINK_TOKEN_RE.exec(part);
  if (link) {
    const href = link[2].trim();
    // Allowed schemes become anchors; in-page #anchors stay in the same tab,
    // external http(s)/mailto links open safely; anything else drops the URL.
    if (ALLOWED_LINK_SCHEMES.test(href)) {
      if (href.startsWith("#")) {
        return (
          <a key={key} href={href}>
            {link[1]}
          </a>
        );
      }
      return (
        <a key={key} href={href} target="_blank" rel="noopener noreferrer">
          {link[1]}
        </a>
      );
    }
    return <span key={key}>{link[1]}</span>;
  }
  if (part.startsWith("**") && part.endsWith("**") && part.length > 3) {
    const inner = state ? linkGlossaryTerms(part.slice(2, -2), key, state) : part.slice(2, -2);
    return <strong key={key}>{inner}</strong>;
  }
  if (part.startsWith("*") && part.endsWith("*") && part.length > 1) {
    const inner = state ? linkGlossaryTerms(part.slice(1, -1), key, state) : part.slice(1, -1);
    return <em key={key}>{inner}</em>;
  }
  return state ? linkGlossaryTerms(part, key, state) : part;
}

function renderInline(text: string, keyPrefix: string, state: GlossaryLinkState): ReactNode[] {
  const parts = text.split(INLINE_RE);
  return parts.map((part, i) => inlineToken(part, `${keyPrefix}-${i}`, state));
}

/** Render inline markdown (`code`, **bold**, *emphasis*, [links](https://…))
 *  without block wrappers and without glossary auto-linking — for short card
 *  copy where a **bold** key fact should stand out inside a muted paragraph.
 *  Everything still renders as React text nodes — no HTML injection surface. */
export function renderInlineMarkdown(text: string): ReactNode {
  const parts = text.split(INLINE_RE);
  if (parts.length === 1) return text;
  return parts.map((part, i) => inlineToken(part, `i${i}`, null));
}

const UL_ITEM_RE = /^\s*[-*]\s+/;
const OL_ITEM_RE = /^\s*\d+[.)]\s+/;
// ATX heading: # … ###### (optional closing hashes). Story prose is a section
// body under the section h2, so `#`/`##` map to h3, `###` to h4, and deeper
// levels keep sliding — the outline can never jump above its parent.
const HEADING_RE = /^\s*(#{1,6})\s+(.+?)\s*#*\s*$/;
function headingLevel(markers: string): number {
  return Math.min(Math.max(markers.length + 1, 3), 6);
}
// GFM separator row: only pipes, dashes, colons and whitespace; needs a dash.
const TABLE_SEP_RE = /^\s*\|?[\s:|-]+\|?\s*$/;
const FENCE_RE = /^\s*```/;
// Thematic break: --- / *** / ___ (surrounding whitespace allowed).
const HR_RE = /^\s*(?:-{3}|\*{3}|_{3})\s*$/;
// Indented (2+ spaces) non-item line: continuation of the preceding list item.
const CONTINUATION_RE = /^\s{2,}\S/;

function isTableSeparator(line: string): boolean {
  return line.includes("-") && TABLE_SEP_RE.test(line);
}

/** Split a pipe row into trimmed cells, dropping outer-pipe empty cells. */
export function splitTableCells(line: string): string[] {
  const raw = line
    .trim()
    .split("|")
    .map((c) => c.trim());
  const cells = raw[0] === "" ? raw.slice(1) : raw;
  return cells.length > 0 && cells[cells.length - 1] === "" ? cells.slice(0, -1) : cells;
}

/** Plain text of an inline-markdown cell, for accessible names. */
function stripInlineMarkdown(cell: string): string {
  return cell
    .replace(/\[\[([A-Z][A-Z0-9 -]{1,18})\]\]/g, "$1")
    .replace(/\[([^\]]*)\]\([^)]*\)/g, "$1")
    .replace(/[*_`]/g, "");
}

function renderTable(
  headerLine: string,
  rowLines: string[],
  keyPrefix: string,
  state: GlossaryLinkState,
): ReactNode {
  const header = splitTableCells(headerLine);
  const rows = rowLines.map(splitTableCells);
  const label = `Table: ${header.map(stripInlineMarkdown).join(", ")}`.slice(0, 80);
  return (
    <div className="table-scroll" key={keyPrefix} role="region" aria-label={label} tabIndex={0}>
      <table className="data-table">
        <thead>
          <tr>
            {header.map((c, ci) => (
              <th key={ci}>{renderInline(c, `${keyPrefix}h${ci}`, state)}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((r, ri) => (
            <tr key={ri}>
              {r.map((c, ci) => (
                <td key={ci}>{renderInline(c, `${keyPrefix}r${ri}c${ci}`, state)}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

/** Render one blank-line-separated block of lines (no fences). */
function renderBlock(lines: string[], keyPrefix: string, state: GlossaryLinkState): ReactNode {
  const sepIdx = lines.findIndex((l, i) => i >= 1 && isTableSeparator(l));
  if (sepIdx > 0 && lines[sepIdx - 1].includes("|")) {
    const rowLines = lines.slice(sepIdx + 1).filter((l) => l.includes("|"));
    return renderTable(lines[sepIdx - 1], rowLines, keyPrefix, state);
  }
  // A list starts when the block's FIRST line is an item. Later lines either
  // match the item pattern (new item), are indented 2+ spaces (continuation
  // of the previous item, joined with a space), or end the list and begin a
  // new paragraph block.
  const ordered = lines.length > 0 && OL_ITEM_RE.test(lines[0]);
  const unordered = !ordered && lines.length > 0 && UL_ITEM_RE.test(lines[0]);
  if (ordered || unordered) {
    const itemRe = unordered ? UL_ITEM_RE : OL_ITEM_RE;
    const items: string[] = [];
    let rest: string[] | null = null;
    for (const l of lines) {
      if (rest) {
        rest.push(l);
      } else if (itemRe.test(l)) {
        items.push(l.replace(itemRe, "").trim());
      } else if (items.length > 0 && CONTINUATION_RE.test(l)) {
        items[items.length - 1] += ` ${l.trim()}`;
      } else {
        rest = [l];
      }
    }
    const list = ordered ? (
      <ol key={keyPrefix}>
        {items.map((text, li) => (
          <li key={li}>{renderInline(text, `${keyPrefix}i${li}`, state)}</li>
        ))}
      </ol>
    ) : (
      <ul key={keyPrefix}>
        {items.map((text, li) => (
          <li key={li}>{renderInline(text, `${keyPrefix}i${li}`, state)}</li>
        ))}
      </ul>
    );
    if (rest) {
      return (
        <Fragment key={keyPrefix}>
          {list}
          {renderBlock(rest, `${keyPrefix}x`, state)}
        </Fragment>
      );
    }
    return list;
  }
  return <p key={keyPrefix}>{renderInline(lines.join(" "), keyPrefix, state)}</p>;
}

function renderCodeBlock(code: string, lang: string, keyPrefix: string): ReactNode {
  const diagram = /^diagram\s+(\S+)$/.exec(lang);
  if (diagram) {
    return <LazyFlowDiagram key={keyPrefix} specId={diagram[1]} />;
  }
  const language = CODE_LANGUAGES[lang];
  const html = language ? hljs.highlight(code, { language }).value : null;
  const firstLine = code.trim().split("\n")[0].trim().slice(0, 60);
  const label = `${language ?? "plain text"} code block${firstLine ? `: ${firstLine}` : ""}`;
  return (
    <pre
      key={keyPrefix}
      className={`code-block code-block--${language ?? "text"}`}
      role="region"
      aria-label={label}
      tabIndex={0}
    >
      {html ? (
        <code className="hljs" dangerouslySetInnerHTML={{ __html: html }} />
      ) : (
        <code>{code}</code>
      )}
    </pre>
  );
}

export function renderMarkdown(md: string, linkedTerms?: Set<string>): ReactNode[] {
  const out: ReactNode[] = [];
  const lines = md.split("\n");
  // External sets are precomputed by the case study and read-only. Without one,
  // this call owns a local set and records first occurrences within the call.
  const state: GlossaryLinkState = { linked: linkedTerms ?? new Set<string>(), record: !linkedTerms };
  let block: string[] = [];
  let key = 0;

  const flushBlock = () => {
    if (block.length > 0) {
      out.push(renderBlock(block, `b${key++}`, state));
      block = [];
    }
  };

  for (let i = 0; i < lines.length; i++) {
    const line = lines[i];
    if (FENCE_RE.test(line)) {
      // Fenced code is atomic: swallow blank lines inside the fence.
      flushBlock();
      const lang = line.trim().replace(/^```/, "").trim();
      const codeLines: string[] = [];
      i++;
      while (i < lines.length && !/^\s*```\s*$/.test(lines[i])) {
        codeLines.push(lines[i]);
        i++;
      }
      out.push(renderCodeBlock(codeLines.join("\n"), lang, `b${key++}`));
    } else if (HR_RE.test(line)) {
      flushBlock();
      out.push(<hr key={`b${key++}`} className="md-break" />);
    } else if (HEADING_RE.test(line)) {
      flushBlock();
      const hm = HEADING_RE.exec(line)!;
      const level = headingLevel(hm[1]);
      out.push(
        createElement(
          `h${level}`,
          { key: `b${key++}`, className: "md-heading" },
          hm[2],
        ),
      );
    } else if (line.trim() === "") {
      flushBlock();
    } else {
      block.push(line);
    }
  }
  flushBlock();
  return out;
}
