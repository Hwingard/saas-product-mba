#!/usr/bin/env python3
"""Build a standalone offline interactive HTML Product MBA Portal from docs/saas-product-mba-*/00..05.md.

Features:
  - Auto-discovers 01..05*.md + 00-PRODUCT-AUDIT.md
  - Dashboard KPI tiles (docs, roles/flows, 5-state screens, backlog tasks, open hypotheses, audit status)
  - Color-coded pills for [ФАКТ], [ГИПОТЕЗА], and 5-State SaaS badges ([EMPTY], [LOADING], [POPULATED], [ERROR], [GATED])
  - Semantic Before -> After / Stop-List / 5-State responsive @container tables
  - Collapsible accordions for Roles, Flows, and Audit entries
  - Mermaid flow blocks with one-click "Скопировать Mermaid" button (100% offline, zero CDN)
  - Interactive ICE/RICE backlog checkboxes persisted in localStorage
  - Instant Cmd/Ctrl+K search, All-in-One view, Print/PDF stylesheet, 0-overflow mobile drawer

Usage:
  python3 build_saas_portal.py --docs-dir docs/saas-product-mba-2026-12 --title "MySaaS"
"""

from __future__ import annotations

import argparse
import html
import json
import pathlib
import re
import sys
from typing import Any


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def slugify(text: str, prefix: str = "sec") -> str:
    trans = {
        "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e", "ё": "e",
        "ж": "zh", "з": "z", "и": "i", "й": "y", "к": "k", "л": "l", "м": "m",
        "н": "n", "о": "o", "п": "p", "р": "r", "с": "s", "т": "t", "у": "u",
        "ф": "f", "х": "h", "ц": "ts", "ч": "ch", "ш": "sh", "щ": "sch",
        "ъ": "", "ы": "y", "ь": "", "э": "e", "ю": "yu", "я": "ya",
    }
    out = []
    for ch in text.lower():
        if ch in trans:
            out.append(trans[ch])
        elif ch.isascii() and ch.isalnum():
            out.append(ch)
        else:
            out.append("-")
    slug = re.sub(r"-+", "-", "".join(out)).strip("-")
    return f"{prefix}-{slug[:48]}" if slug else prefix


STATE_BADGE_MAP = {
    "[EMPTY]": ("st-empty", "EMPTY"),
    "[LOADING]": ("st-loading", "LOADING"),
    "[POPULATED]": ("st-ok", "POPULATED"),
    "[ERROR]": ("st-err", "ERROR"),
    "[GATED]": ("st-gated", "GATED"),
}


def inline_md(text: str) -> str:
    placeholders: list[str] = []

    def stash(fragment: str) -> str:
        idx = len(placeholders)
        placeholders.append(fragment)
        return f"\x00PH{idx}\x00"

    def repl_code(m: re.Match[str]) -> str:
        val = m.group(1)
        if val in STATE_BADGE_MAP:
            cls, lbl = STATE_BADGE_MAP[val]
            return stash(f'<span class="state-pill {cls}">{lbl}</span>')
        has_cyr = bool(re.search(r"[А-Яа-яЁё]", val))
        if has_cyr and len(val) >= 14 and not val.startswith(("/", "src/", "app/", "docs/")):
            return stash(f'<span class="copy-quote">{esc(val)}</span>')
        cls = "code-url" if val.startswith("/") else "code-inline"
        return stash(f'<code class="{cls}">{esc(val)}</code>')

    s = re.sub(r"`([^`]+)`", repl_code, text)

    def repl_link(m: re.Match[str]) -> str:
        label, url = m.group(1), m.group(2)
        return stash(f'<a href="{esc(url)}" class="inline-link">{esc(label)}</a>')

    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", repl_link, s)

    # State badges outside backticks
    for token, (cls, lbl) in STATE_BADGE_MAP.items():
        if token in s:
            s = s.replace(token, stash(f'<span class="state-pill {cls}">{lbl}</span>'))

    # Epistemic badges
    s = re.sub(
        r"\[ГИПОТЕЗА[^\]]*\]",
        lambda m: stash(f'<span class="pill-hyp">{esc(m.group(0))}</span>'),
        s,
    )
    s = re.sub(
        r"\[ФАКТ[^\]]*\]",
        lambda m: stash(f'<span class="pill-fact">{esc(m.group(0))}</span>'),
        s,
    )

    s = esc(s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", s)

    for idx, frag in enumerate(placeholders):
        s = s.replace(f"\x00PH{idx}\x00", frag)
    return s


def detect_table_class(headers: list[str]) -> str:
    joined = " ".join(headers).lower()
    if "запрещ" in joined or "стоп" in joined:
        return "stoplist-table"
    if ("было" in joined and "стало" in joined) or ("as-is" in joined and "to-be" in joined):
        return "diff-table"
    if "empty" in joined and "error" in joined:
        return "states-table"
    return ""


def parse_md_table(lines: list[str], caption: str) -> str:
    raw_rows = [ln.strip() for ln in lines if ln.strip().startswith("|")]
    if len(raw_rows) < 2:
        return ""
    headers = [c.strip() for c in raw_rows[0].strip("|").split("|")]
    start_idx = 2 if len(raw_rows) > 1 and re.match(r"^[\|\s:\-]+$", raw_rows[1]) else 1
    body_rows: list[list[str]] = []
    for row in raw_rows[start_idx:]:
        cols = [c.strip() for c in row.strip("|").split("|")]
        if len(cols) < len(headers):
            cols += [""] * (len(headers) - len(cols))
        body_rows.append(cols[: len(headers)])

    def css_str(val: str) -> str:
        clean = re.sub(r"[*`]", "", val).replace("\\", "\\\\").replace("'", "\\'").replace('"', "")
        return f"'{clean}'"

    style_vars = "; ".join(f"--label-{i + 1}: {css_str(h)}" for i, h in enumerate(headers))
    th_html = "".join(f'<th scope="col">{inline_md(h)}</th>' for h in headers)
    tr_html_list: list[str] = []
    for row in body_rows:
        cells = [f'<th scope="row">{inline_md(row[0])}</th>']
        for cell in row[1:]:
            cells.append(f"<td>{inline_md(cell)}</td>")
        tr_html_list.append("<tr>" + "".join(cells) + "</tr>")

    table_cls = detect_table_class(headers)
    cls_attr = f' class="data-table {table_cls}"' if table_cls else ' class="data-table"'
    return (
        f'<div tabindex="0" role="region" aria-label="{esc(caption)}" class="table-wrap">'
        f'<table{cls_attr} style="{style_vars}">'
        f'<caption class="sr-only">{esc(caption)}</caption>'
        f"<thead><tr>{th_html}</tr></thead>"
        f"<tbody>{''.join(tr_html_list)}</tbody>"
        f"</table></div>"
    )


def render_mermaid_visual(code_str: str) -> str:
    """Pure-Python offline visual flowchart renderer for Mermaid flowchart LR/TD blocks."""
    nodes: dict[str, tuple[str, str]] = {}  # id -> (shape, label)
    edges: list[tuple[str, str, str]] = []  # (src, edge_label, dst)

    def parse_node_token(tok: str) -> str:
        t = tok.strip()
        # Match A["Label"], B{"Decision?"}, C(["Pill"]), D("Round")
        m = re.match(r'^([A-Za-z0-9_]+)\s*(\{\s*"?([^"}]+)"?\s*\}|\[\(\s*"?([^"\)\]]+)"?\s*\)\]|\(\[\s*"?([^"\]\)]+)"?\s*\]\)|\[\s*"?([^"\]]+)"?\s*\]|\(\s*"?([^"\)]+)"?\s*\))$', t)
        if m:
            nid = m.group(1)
            raw_wrap = m.group(2)
            label = next(g for g in m.groups()[2:] if g is not None).strip()
            shape = "decision" if raw_wrap.startswith("{") else ("pill" if raw_wrap.startswith("([") else "box")
            nodes[nid] = (shape, label)
            return nid
        nid = re.sub(r"[^A-Za-z0-9_]", "", t)
        if nid and nid not in nodes:
            nodes[nid] = ("box", nid)
        return nid

    for raw_ln in code_str.splitlines():
        ln = raw_ln.strip()
        if not ln or ln.startswith(("flowchart", "graph", "%%", "subgraph", "end", "style", "classDef")):
            continue
        # Parse A -->|label| B or A --> B
        m_edge = re.match(r"^(.+?)\s*--+>\s*(?:\|([^|]+)\|\s*)?(.+)$", ln)
        if m_edge:
            s_id = parse_node_token(m_edge.group(1))
            e_lbl = (m_edge.group(2) or "").strip()
            d_id = parse_node_token(m_edge.group(3))
            if s_id and d_id:
                edges.append((s_id, e_lbl, d_id))

    if not edges:
        return ""

    # Render crisp offline horizontal/vertical step graph with branch badges
    rows_html: list[str] = []
    for s_id, e_lbl, d_id in edges:
        s_shape, s_lbl = nodes.get(s_id, ("box", s_id))
        d_shape, d_lbl = nodes.get(d_id, ("box", d_id))
        lbl_badge = f'<span class="fl-edge-lbl">{esc(e_lbl)}</span>' if e_lbl else ""
        rows_html.append(
            '<div class="fl-row">'
            f'<span class="fl-node fl-{s_shape}">{esc(s_lbl)}</span>'
            f'<span class="fl-arrow" aria-hidden="true">{lbl_badge}→</span>'
            f'<span class="fl-node fl-{d_shape}">{esc(d_lbl)}</span>'
            "</div>"
        )
    return f'<div class="fl-canvas" role="img" aria-label="Схема клиентского пути">{"".join(rows_html)}</div>'


def render_md_blocks(
    md_text: str,
    caption_prefix: str = "Таблица",
    task_counter: list[int] | None = None,
    doc_key: str = "doc",
) -> str:
    lines = md_text.strip().splitlines()
    out: list[str] = []
    i = 0
    tbl_idx = 0

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if not stripped or stripped == "---":
            i += 1
            continue

        if stripped.startswith("```"):
            lang = stripped[3:].strip().lower()
            code_lines: list[str] = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            if i < len(lines):
                i += 1
            code_str = "\n".join(code_lines)
            if lang == "mermaid":
                visual = render_mermaid_visual(code_str)
                raw_block = (
                    f'<details class="mermaid-src"><summary>Показать исходник Mermaid</summary>'
                    f'<pre class="code-block"><code>{esc(code_str)}</code></pre></details>'
                    if visual
                    else f'<pre class="code-block"><code>{esc(code_str)}</code></pre>'
                )
                out.append(
                    '<div class="flow-card">'
                    '<div class="flow-head">'
                    '<span class="flow-tag">USER JOURNEY FLOW</span>'
                    f'<button type="button" class="btn-copy" data-copy="{esc(code_str)}">Скопировать Mermaid</button>'
                    "</div>"
                    f"{visual}"
                    f"{raw_block}"
                    "</div>"
                )
            else:
                out.append(f'<pre class="code-block"><code>{esc(code_str)}</code></pre>')
            continue

        if stripped.startswith("|"):
            tbl_lines: list[str] = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                tbl_lines.append(lines[i])
                i += 1
            tbl_idx += 1
            out.append(parse_md_table(tbl_lines, f"{caption_prefix} {tbl_idx}"))
            continue

        if stripped.startswith("### "):
            out.append(f'<h3 class="sub-h3">{inline_md(stripped[4:])}</h3>')
            i += 1
            continue
        if stripped.startswith("#### "):
            out.append(f'<h4 class="sub-h4">{inline_md(stripped[5:])}</h4>')
            i += 1
            continue

        if stripped.startswith("> "):
            q_lines: list[str] = []
            while i < len(lines) and lines[i].strip().startswith("> "):
                q_lines.append(lines[i].strip()[2:])
                i += 1
            out.append(f'<blockquote class="callout-quote">{inline_md(" ".join(q_lines))}</blockquote>')
            continue

        if re.match(r"^[-*] \[[ xX]\] ", stripped):
            items: list[str] = []
            while i < len(lines):
                st = lines[i].strip()
                m_cb = re.match(r"^[-*] \[([ xX])\] (.+)$", st)
                if not m_cb:
                    break
                checked = m_cb.group(1).lower() == "x"
                body_txt = m_cb.group(2)
                if task_counter is not None:
                    task_counter[0] += 1
                    tid = f"{doc_key}-t{task_counter[0]}"
                else:
                    tid = f"{doc_key}-t{i}"
                chk_attr = " checked" if checked else ""
                items.append(
                    f'<li><label class="task-label">'
                    f'<input type="checkbox" class="task-cb" data-task-id="{esc(tid)}"{chk_attr}>'
                    f'<span class="task-text">{inline_md(body_txt)}</span>'
                    f"</label></li>"
                )
                i += 1
            out.append('<ul class="task-list">' + "".join(items) + "</ul>")
            continue

        if re.match(r"^[-*] ", stripped):
            items = []
            while i < len(lines):
                st = lines[i].strip()
                if re.match(r"^[-*] \[[ xX]\] ", st):
                    break
                if re.match(r"^[-*] ", st):
                    cls = ' class="nested-li"' if lines[i].startswith("  ") else ""
                    items.append(f"<li{cls}>{inline_md(st[2:])}</li>")
                    i += 1
                else:
                    break
            out.append('<ul class="clean-list">' + "".join(items) + "</ul>")
            continue

        if re.match(r"^\d+\. ", stripped):
            items = []
            while i < len(lines):
                st = lines[i].strip()
                m_num = re.match(r"^\d+\. (.+)$", st)
                if m_num:
                    item_html = inline_md(m_num.group(1))
                    i += 1
                    sub_items: list[str] = []
                    while i < len(lines) and lines[i].startswith("  ") and re.match(r"^[-*] ", lines[i].strip()):
                        sub_items.append(f"<li>{inline_md(lines[i].strip()[2:])}</li>")
                        i += 1
                    if sub_items:
                        item_html += '<ul class="sub-list">' + "".join(sub_items) + "</ul>"
                    items.append(f"<li>{item_html}</li>")
                else:
                    break
            out.append('<ol class="clean-olist">' + "".join(items) + "</ol>")
            continue

        p_lines = [stripped]
        i += 1
        while i < len(lines):
            nxt = lines[i].strip()
            if (
                not nxt
                or nxt.startswith(("#", "|", "> ", "- ", "* ", "---", "```"))
                or re.match(r"^\d+\. ", nxt)
            ):
                break
            p_lines.append(nxt)
            i += 1
        out.append(f'<p class="prose">{inline_md(" ".join(p_lines))}</p>')

    return "\n".join(out)


def split_by_heading(md: str, prefix: str = "## ") -> list[tuple[str, str]]:
    sections: list[tuple[str, str]] = []
    current = "_intro"
    buf: list[str] = []
    in_code = False
    for line in md.splitlines():
        if line.strip().startswith("```"):
            in_code = not in_code
        if not in_code and line.startswith(prefix):
            sections.append((current, "\n".join(buf).strip()))
            current = line[len(prefix) :].strip()
            buf = []
        else:
            buf.append(line)
    sections.append((current, "\n".join(buf).strip()))
    return sections


def extract_doc_title(md: str, fallback: str) -> tuple[str, str]:
    title = fallback
    lead = ""
    lines = md.splitlines()
    for idx, ln in enumerate(lines):
        s = ln.strip()
        if s.startswith("# "):
            title = s[2:].strip()
            for nxt in lines[idx + 1 :]:
                ns = nxt.strip()
                if not ns or ns == "---":
                    continue
                if ns.startswith("#"):
                    break
                lead = ns[2:].strip() if ns.startswith("> ") else ns
                break
            break
    lead = re.sub(r"[*_`]", "", lead)
    if len(lead) > 220:
        lead = lead[:217].rstrip() + "..."
    return title, lead


def should_render_accordions(h3_list: list[tuple[str, str]]) -> bool:
    named = [h for h, _ in h3_list if h != "_intro"]
    if len(named) < 2:
        return False
    patterns = (r"^R\d+\b", r"^Роль\b", r"^Flow\s*\d+\b", r"^Флоу\s*\d+\b", r"^Экран\b", r"^P\d+\b")
    return sum(1 for h in named if any(re.match(p, h, re.I) for p in patterns)) >= 2


def render_h2_section(
    doc_key: str,
    sec_idx: int,
    sec_title: str,
    sec_body: str,
    task_counter: list[int],
) -> tuple[str, str]:
    sec_id = slugify(f"{doc_key}-{sec_idx}-{sec_title}", prefix="b")
    h3_parts = split_by_heading(sec_body, "### ")
    has_tasks = bool(re.search(r"(?m)^[-*] \[[ xX]\] ", sec_body))

    if should_render_accordions(h3_parts):
        acc_id = f"acc-{sec_id}"
        intro_html = ""
        cards: list[str] = []
        for h3_title, h3_body in h3_parts:
            if h3_title == "_intro":
                if h3_body:
                    intro_html = render_md_blocks(h3_body, sec_title, task_counter, doc_key)
                continue
            code_m = re.match(r"^([A-Za-zА-Яа-я]+\s*\d+)[.:\s]+(.+)$", h3_title)
            badge = code_m.group(1) if code_m else f"#{len(cards) + 1}"
            label = code_m.group(2) if code_m else h3_title
            open_attr = " open" if len(cards) == 0 else ""
            cards.append(
                f'<details class="acc-card"{open_attr}>'
                f'<summary class="acc-sum">'
                f'<span class="p-code">{esc(badge)}</span>'
                f'<span class="p-title">{inline_md(label)}</span>'
                f"</summary>"
                f'<div class="acc-body">{render_md_blocks(h3_body, h3_title, task_counter, doc_key)}</div>'
                f"</details>"
            )
        body_html = (
            intro_html
            + '<div class="controls-row" style="margin-bottom:12px">'
            + f'<button type="button" class="btn-ghost btn-sm" data-toggle-accordion="{acc_id}" aria-expanded="false">'
            + '<span class="lbl-exp">Раскрыть все</span><span class="lbl-col">Свернуть все</span>'
            + "</button></div>"
            + f'<div class="accordion-stack" id="{acc_id}">{"".join(cards)}</div>'
        )
    elif has_tasks and len([h for h, _ in h3_parts if h != "_intro"]) >= 2:
        intro_html = ""
        sprints: list[str] = []
        for h3_title, h3_body in h3_parts:
            if h3_title == "_intro":
                if h3_body:
                    intro_html = render_md_blocks(h3_body, sec_title, task_counter, doc_key)
                continue
            sprints.append(
                f'<div class="sprint-card">'
                f'<div class="sprint-head"><h3>{inline_md(h3_title)}</h3></div>'
                f"{render_md_blocks(h3_body, h3_title, task_counter, doc_key)}"
                f"</div>"
            )
        body_html = intro_html + f'<div class="sprints-stack">{"".join(sprints)}</div>'
    else:
        body_html = render_md_blocks(sec_body, sec_title, task_counter, doc_key)

    block_html = (
        f'<section class="block" id="{sec_id}">'
        f'<div class="block-head"><h2>{inline_md(sec_title)}</h2></div>'
        f"{body_html}"
        f"</section>"
    )
    return sec_id, block_html


def discover_docs(docs_dir: pathlib.Path) -> list[pathlib.Path]:
    all_md = sorted(docs_dir.glob("*.md"))
    main_md = [p for p in all_md if p.name.lower() != "readme.md"]
    if not main_md and all_md:
        main_md = all_md

    def sort_key(p: pathlib.Path) -> tuple[int, str]:
        if p.name.startswith("00"):
            return (2, p.name)
        if re.match(r"^\d{2}", p.name):
            return (0, p.name)
        return (1, p.name)

    main_md.sort(key=sort_key)
    return main_md


def short_nav_label(path: pathlib.Path, title: str) -> tuple[str, str, str]:
    m = re.match(r"^(\d{2})-", path.name)
    code = m.group(1) if m else "DOC"
    clean_title = re.sub(r"^\d+\.\s*", "", title)
    if len(clean_title) > 36:
        if ":" in clean_title and len(clean_title.split(":")[0]) >= 10:
            clean_title = clean_title.split(":")[0].strip()
        elif len(clean_title) > 38:
            clean_title = clean_title[:35].rstrip() + "..."
    return code, clean_title, path.name


def build_portal(
    docs_dir: pathlib.Path,
    title: str,
    subtitle: str,
    version: str,
    out_path: pathlib.Path,
) -> dict[str, Any]:
    main_md = discover_docs(docs_dir)
    if not main_md:
        raise SystemExit(f"No markdown files found in {docs_dir}")

    meta_path = docs_dir / "portal-meta.json"
    meta: dict[str, Any] = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.is_file() else {}

    docs_data: list[dict[str, Any]] = []
    total_tables = 0
    total_flows = 0
    total_hypotheses = 0
    total_em_dashes = 0
    audit_status = "Нет 00-аудита"

    for p in main_md:
        raw = p.read_text(encoding="utf-8")
        doc_title, doc_lead = extract_doc_title(raw, p.stem)
        total_tables += len(re.findall(r"(?m)^\|.+\|\s*\n\|[\s:\-|]+\|$", raw))
        total_flows += len(re.findall(r"(?m)^```mermaid\b", raw))
        total_hypotheses += len(re.findall(r"\[ГИПОТЕЗА[^\]]*\]", raw))
        total_em_dashes += raw.count("—")
        if p.name.startswith("00"):
            audit_status = "0 P0 · PASS" if re.search(r"\bPASS\b|0\s*P0", raw, re.I) else "Проверьте 00"
        docs_data.append({"path": p, "name": p.name, "raw": raw, "title": doc_title, "lead": doc_lead})

    if not version:
        version = "PASS" if "PASS" in audit_status else "DRAFT"

    task_counter = [0]
    sections_meta: list[tuple[str, str, str, str, str]] = []

    for d in docs_data:
        p = d["path"]
        raw = d["raw"]
        body_no_h1 = re.sub(r"^\s*# [^\n]+\n?", "", raw, count=1)
        h2_parts = split_by_heading(body_no_h1, "## ")
        doc_key = slugify(p.stem, prefix="d")
        panel_id = re.sub(r"[^a-z0-9\-]", "-", f"doc-{p.stem.lower()}")

        toc_links: list[str] = []
        blocks_html: list[str] = []

        for s_idx, (h2_title, h2_body) in enumerate(h2_parts):
            if h2_title == "_intro":
                if h2_body:
                    blocks_html.append(
                        f'<div class="card card-tinted" style="margin-bottom:24px">'
                        f"{render_md_blocks(h2_body, d['title'], task_counter, doc_key)}"
                        f"</div>"
                    )
                continue
            sid, bhtml = render_h2_section(doc_key, s_idx, h2_title, h2_body, task_counter)
            short_toc = re.sub(r"^\d+\.\s*", "", h2_title)
            if len(short_toc) > 42:
                short_toc = short_toc[:39].rstrip() + "..."
            toc_links.append(f'<a href="#{sid}">{esc(short_toc)}</a>')
            blocks_html.append(bhtml)

        has_doc_tasks = bool(re.search(r"(?m)^[-*] \[[ xX]\] ", raw))
        progress_html = ""
        if has_doc_tasks:
            progress_html = (
                '<div class="progress-banner">'
                '<strong id="progress-text">0 из 0 задач отмечено (0 %)</strong>'
                '<div class="progress-track"><div class="progress-fill" id="progress-fill" style="width:0%"></div></div>'
                '<button type="button" class="btn-ghost btn-sm" id="reset-progress">Сбросить</button>'
                "</div>"
            )

        toc_html = f'<div class="toc-pills">{"".join(toc_links)}</div>' if toc_links else ""
        code, nav_title, nav_sub = short_nav_label(p, d["title"])
        lead_html = f'<p class="sec-lead">{esc(d["lead"])}</p>' if d["lead"] else ""
        panel_body = (
            f'<div class="sec-head">'
            f'<div class="sec-kicker">Документ {esc(code)} · {esc(p.name)}</div>'
            f'<h1>{inline_md(d["title"])}</h1>'
            f"{lead_html}"
            f"</div>"
            f"{toc_html}"
            f"{progress_html}"
            f"{''.join(blocks_html)}"
        )
        sections_meta.append((panel_id, nav_title, nav_sub, code, panel_body))

    kpi_tiles = meta.get("kpis")
    if not kpi_tiles:
        kpi_tiles = [
            {"val": str(len(docs_data)), "label": "документов в SaaS Product MBA пакете"},
            {"val": str(total_flows) if total_flows else str(total_tables), "label": "схем клиентских флоу (Mermaid)" if total_flows else "матриц и таблиц UX/IA"},
            {"val": str(task_counter[0]), "label": "задач в волновом бэклоге"},
            {"val": audit_status if total_hypotheses == 0 else f"{total_hypotheses} гип.", "label": "статус независимого аудита 00" if total_hypotheses == 0 else "открытых [ГИПОТЕЗА] к подтверждению"},
        ]
    kpi_html = "".join(
        f'<div class="kpi-tile"><div class="kpi-val">{esc(str(k["val"]))}</div>'
        f'<div class="kpi-label">{esc(str(k["label"]))}</div></div>'
        for k in kpi_tiles[:4]
    )

    quick_cards_html = "".join(
        f'<a href="#{pid}" class="quick-card{" quick-danger" if code in ("04", "00") else ""}">'
        f'<span class="q-num">{esc(code)}</span>'
        f"<strong>{esc(lbl)}</strong>"
        f"<span>{esc(sub)}</span>"
        f"</a>"
        for pid, lbl, sub, code, _ in sections_meta
    )

    dash_lead = meta.get(
        "lead",
        "Офлайн-портал архитектуры SaaS-продукта: юнит-экономика и Value Metric, роли и OOUX-меню, 5 жизненных флоу до Aha-moment, матрица 5 состояний экранов и план волнового внедрения.",
    )
    dashboard_body = f"""
    <div class="hero-banner">
      <div class="hero-kicker">{esc(title)}{f" · {esc(subtitle)}" if subtitle else ""}</div>
      <h1 class="hero-title">SaaS Product MBA: навигация, кнопки, пути клиентов и NRR</h1>
      <p class="hero-lead">{esc(dash_lead)}</p>
      <div class="kpi-strip">{kpi_html}</div>
    </div>
    <section class="block" id="dash-nav">
      <div class="block-head"><h2>Разделы продуктового пакета</h2></div>
      <div class="quick-grid">{quick_cards_html}</div>
    </section>
    """

    all_panels: list[tuple[str, str, str, str]] = [("dashboard", "Дашборд", "Сводка и KPI", dashboard_body)]
    for pid, lbl, sub, _code, pbody in sections_meta:
        all_panels.append((pid, lbl, sub, pbody))

    nav_items_html: list[str] = []
    panels_html: list[str] = []
    for idx, (pid, lbl, sub, body) in enumerate(all_panels):
        is_first = idx == 0
        nav_items_html.append(
            f'<a href="#{pid}" class="nav-link" data-nav="{pid}"{" aria-current=\"page\"" if is_first else ""}>'
            f'<span class="nav-title">{esc(lbl)}</span>'
            f'<span class="nav-sub">{esc(sub)}</span>'
            f"</a>"
        )
        hidden_attr = "" if is_first else ' hidden="until-found"'
        panels_html.append(
            f'<section id="{pid}" class="doc-panel" data-panel="{pid}" data-label="{esc(lbl)}"{hidden_attr}>'
            f'<div class="panel-inner">{body}</div>'
            f"</section>"
        )

    accent = meta.get("accent", "#1e3f66")
    storage_key = slugify(title, prefix="saas-mba-checks")
    col_label_css = "\n".join(
        f"      .data-table tbody td:nth-child({n})::before {{ content: var(--label-{n}); }}"
        for n in range(2, 13)
    )

    html_doc = f"""<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)} · SaaS Product MBA Portal</title>
  <style>
    :root {{
      --bg: #f4f6f9;
      --surface: #ffffff;
      --surface-alt: #edf1f7;
      --ink: #121826;
      --ink-2: #364152;
      --ink-3: #64748b;
      --line: #dde3ec;
      --line-2: #c6d0df;
      --accent: {esc(accent)};
      --accent-2: #2b598f;
      --accent-bg: #eaf1fb;
      --ok: #146c43;
      --ok-bg: #e7f6ee;
      --amber: #8f5400;
      --amber-bg: #fff5e3;
      --danger: #9e2222;
      --danger-bg: #fdeeee;
      --violet: #5b21b6;
      --violet-bg: #f3e8ff;
      --r-s: 8px;
      --r-m: 12px;
      --r-l: 16px;
      --sh-1: 0 1px 2px rgb(18 24 38 / 0.05), 0 4px 16px rgb(18 24 38 / 0.04);
      --sidebar-w: 288px;
      --font-sans: -apple-system, BlinkMacSystemFont, "SF Pro Text", "Inter", "Segoe UI", Roboto, sans-serif;
      --font-mono: ui-monospace, "SF Mono", Menlo, Consolas, monospace;
    }}
    *, *::before, *::after {{ box-sizing: border-box; }}
    html {{ scroll-behavior: smooth; color-scheme: light; }}
    body {{ margin: 0; background: var(--bg); color: var(--ink); font: 400 15px/1.6 var(--font-sans); -webkit-font-smoothing: antialiased; }}
    .sr-only {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }}
    .app-shell {{ display: grid; grid-template-columns: var(--sidebar-w) minmax(0, 1fr); min-height: 100dvh; }}
    .sidebar {{ position: sticky; top: 0; height: 100dvh; display: flex; flex-direction: column; background: var(--surface); border-inline-end: 1px solid var(--line); z-index: 40; }}
    .brand {{ padding: 20px 20px 14px; border-bottom: 1px solid var(--line); }}
    .brand-row {{ display: flex; align-items: center; justify-content: space-between; gap: 8px; }}
    .brand-mark {{ font-weight: 700; font-size: 15.5px; letter-spacing: -0.02em; color: var(--accent); display: flex; align-items: center; gap: 8px; }}
    .brand-dot {{ width: 10px; height: 10px; border-radius: 3px; background: var(--accent); display: inline-block; flex-shrink: 0; }}
    .brand-ver {{ font: 600 11px/1 var(--font-mono); background: var(--ok-bg); color: var(--ok); padding: 4px 7px; border-radius: 99px; white-space: nowrap; }}
    .brand-meta {{ margin-top: 6px; font-size: 12px; color: var(--ink-3); }}
    .search-box {{ padding: 12px 16px; border-bottom: 1px solid var(--line); position: relative; }}
    .search-input {{ width: 100%; padding: 9px 34px 9px 32px; border: 1px solid var(--line-2); border-radius: var(--r-s); background: var(--bg); color: var(--ink); font: 400 13.5px/1.3 var(--font-sans); }}
    .search-input:focus {{ outline: 2px solid var(--accent); outline-offset: 1px; background: var(--surface); border-color: var(--accent); }}
    .search-icon {{ position: absolute; left: 26px; top: 50%; transform: translateY(-50%); color: var(--ink-3); pointer-events: none; font-size: 13px; }}
    .search-clear {{ position: absolute; right: 22px; top: 50%; transform: translateY(-50%); border: 0; background: transparent; color: var(--ink-3); cursor: pointer; font-size: 16px; line-height: 1; padding: 2px 5px; display: none; }}
    .search-clear.visible {{ display: block; }}
    .nav-list {{ flex: 1; overflow-y: auto; padding: 10px 10px 16px; display: flex; flex-direction: column; gap: 3px; }}
    .nav-link {{ display: flex; flex-direction: column; gap: 2px; padding: 9px 12px; border-radius: var(--r-s); text-decoration: none; color: var(--ink-2); border: 1px solid transparent; }}
    .nav-link:hover {{ background: var(--surface-alt); color: var(--ink); }}
    .nav-link[aria-current="page"] {{ background: var(--accent-bg); color: var(--accent); border-color: rgb(30 63 102 / 0.2); }}
    .nav-title {{ font-weight: 600; font-size: 14px; line-height: 1.25; }}
    .nav-sub {{ font-size: 11.5px; color: var(--ink-3); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}
    .sidebar-foot {{ padding: 12px 14px; border-top: 1px solid var(--line); display: flex; flex-direction: column; gap: 8px; background: var(--surface); }}
    .mode-btn {{ width: 100%; padding: 8px 10px; border-radius: var(--r-s); border: 1px solid var(--line-2); background: var(--bg); color: var(--ink); font: 500 12.5px/1.2 var(--font-sans); cursor: pointer; display: flex; align-items: center; justify-content: space-between; }}
    .mode-btn[aria-pressed="true"] {{ background: var(--accent); color: #fff; border-color: var(--accent); }}
    .foot-links {{ display: flex; justify-content: space-between; font-size: 11.5px; color: var(--ink-3); }}
    .foot-links button {{ border: 0; background: none; color: var(--accent); font: 500 11.5px/1 var(--font-sans); cursor: pointer; padding: 0; text-decoration: underline; }}
    .mobile-bar {{ display: none; position: sticky; top: 0; z-index: 35; background: var(--surface); border-bottom: 1px solid var(--line); padding: 10px 16px; align-items: center; justify-content: space-between; gap: 12px; }}
    .menu-toggle {{ border: 1px solid var(--line-2); background: var(--bg); color: var(--ink); border-radius: var(--r-s); padding: 7px 12px; font: 600 13.5px/1 var(--font-sans); cursor: pointer; }}
    .mobile-title {{ font-weight: 600; font-size: 14px; color: var(--accent); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}
    .drawer-backdrop {{ display: none; position: fixed; inset: 0; background: rgb(0 0 0 / 0.35); z-index: 39; }}
    .drawer-backdrop.open {{ display: block; }}
    .main {{ min-width: 0; }}
    .doc-panel {{}}
    .panel-inner {{ max-width: 1080px; margin: 0 auto; padding: 36px 40px 80px; }}
    body.all-mode .doc-panel {{ border-bottom: 2px dashed var(--line-2); }}
    .search-results {{ max-width: 1080px; margin: 20px auto 0; padding: 0 40px; }}
    .search-card {{ background: var(--surface); border: 1px solid var(--accent); border-radius: var(--r-m); padding: 16px 20px; box-shadow: var(--sh-1); }}
    .search-head {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; font-size: 13px; color: var(--ink-2); }}
    .search-hits {{ display: flex; flex-direction: column; gap: 8px; max-height: 360px; overflow-y: auto; }}
    .hit-item {{ display: flex; flex-direction: column; gap: 3px; padding: 10px 12px; border-radius: var(--r-s); background: var(--bg); border: 1px solid var(--line); color: var(--ink); cursor: pointer; text-align: left; }}
    .hit-item:hover {{ border-color: var(--accent); background: var(--accent-bg); }}
    .hit-sec {{ font: 600 11px/1.2 var(--font-mono); color: var(--accent); text-transform: uppercase; }}
    .hit-snip {{ font-size: 13px; color: var(--ink-2); }}
    .hit-snip mark {{ background: #ffe484; color: var(--ink); padding: 0 2px; border-radius: 2px; }}
    .hero-banner {{ background: linear-gradient(135deg, #132842 0%, #20446e 100%); color: #f2f5fa; border-radius: var(--r-l); padding: 32px 34px; box-shadow: var(--sh-1); margin-bottom: 32px; }}
    .hero-kicker {{ font: 600 12px/1.2 var(--font-mono); color: #b9d1ee; letter-spacing: 0.03em; text-transform: uppercase; margin-bottom: 10px; }}
    .hero-title {{ margin: 0 0 12px; font-size: clamp(24px, 3vw, 34px); line-height: 1.15; letter-spacing: -0.025em; }}
    .hero-lead {{ margin: 0 0 24px; max-width: 780px; color: #dbe6f5; font-size: 15.5px; line-height: 1.55; }}
    .kpi-strip {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 12px; }}
    .kpi-tile {{ background: rgb(255 255 255 / 0.1); border: 1px solid rgb(255 255 255 / 0.16); border-radius: var(--r-m); padding: 14px 16px; }}
    .kpi-val {{ font: 700 22px/1.15 var(--font-sans); font-variant-numeric: tabular-nums; margin-bottom: 4px; color: #fff; }}
    .kpi-label {{ font-size: 12.5px; line-height: 1.35; color: #d1e0f2; }}
    .sec-head {{ margin-bottom: 24px; }}
    .sec-kicker {{ font: 600 12px/1.2 var(--font-mono); color: var(--accent); margin-bottom: 6px; }}
    .sec-head h1 {{ margin: 0 0 10px; font-size: clamp(23px, 2.7vw, 31px); line-height: 1.18; letter-spacing: -0.025em; }}
    .sec-lead {{ margin: 0; font-size: 15.5px; color: var(--ink-2); max-width: 820px; }}
    .toc-pills {{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 26px; }}
    .toc-pills a {{ text-decoration: none; font-size: 13px; font-weight: 500; padding: 6px 12px; border-radius: 99px; background: var(--surface); border: 1px solid var(--line-2); color: var(--ink-2); }}
    .toc-pills a:hover {{ border-color: var(--accent); color: var(--accent); background: var(--accent-bg); }}
    .block {{ margin-bottom: 36px; scroll-margin-top: 24px; }}
    .block-head {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px 16px; margin-bottom: 14px; }}
    .block-head h2 {{ margin: 0; font-size: 20px; line-height: 1.25; letter-spacing: -0.015em; }}
    .card {{ background: var(--surface); border: 1px solid var(--line); border-radius: var(--r-m); padding: 20px 22px; box-shadow: var(--sh-1); }}
    .card-tinted {{ background: #f8fafd; }}
    .quick-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px; }}
    .quick-card {{ display: flex; flex-direction: column; gap: 4px; padding: 16px 18px; border-radius: var(--r-m); background: var(--surface); border: 1px solid var(--line); text-decoration: none; color: var(--ink); box-shadow: var(--sh-1); transition: transform .15s, border-color .15s; }}
    .quick-card:hover {{ transform: translateY(-2px); border-color: var(--accent); }}
    .quick-danger {{ border-color: #ebc5c5; background: #fffafa; }}
    .q-num {{ font: 600 11px/1 var(--font-mono); color: var(--accent); }}
    .quick-danger .q-num {{ color: var(--danger); }}
    .quick-card strong {{ font-size: 15px; line-height: 1.25; }}
    .quick-card span:last-child {{ font-size: 12.5px; color: var(--ink-3); line-height: 1.35; }}
    .pill-hyp, .pill-fact, .state-pill {{ display: inline; font: 600 11.5px/1.25 var(--font-mono); padding: 2px 6px; border-radius: 5px; white-space: nowrap; }}
    .pill-hyp {{ background: var(--amber-bg); color: var(--amber); border: 1px solid #f2d59d; }}
    .pill-fact {{ background: var(--ok-bg); color: var(--ok); border: 1px solid #b7dec5; }}
    .st-empty {{ background: var(--violet-bg); color: var(--violet); }}
    .st-loading {{ background: var(--surface-alt); color: var(--ink-2); }}
    .st-ok {{ background: var(--ok-bg); color: var(--ok); }}
    .st-err {{ background: var(--danger-bg); color: var(--danger); }}
    .st-gated {{ background: var(--accent-bg); color: var(--accent); }}
    .sub-h3 {{ margin: 22px 0 10px; font-size: 17px; line-height: 1.3; color: var(--ink); }}
    .sub-h3:first-child {{ margin-top: 0; }}
    .sub-h4 {{ margin: 16px 0 8px; font-size: 15px; line-height: 1.3; color: var(--accent); }}
    .prose {{ margin: 0 0 12px; color: var(--ink-2); }}
    .prose:last-child {{ margin-bottom: 0; }}
    .clean-list, .clean-olist {{ margin: 0 0 12px; padding-inline-start: 20px; color: var(--ink-2); }}
    .clean-list li, .clean-olist li {{ margin-bottom: 6px; }}
    .sub-list {{ margin: 6px 0 4px; padding-inline-start: 18px; list-style: disc; }}
    .nested-li {{ margin-inline-start: 16px; list-style: circle; }}
    .code-inline, .code-url {{ font: 500 12.5px/1.3 var(--font-mono); background: var(--surface-alt); color: var(--ink); padding: 1.5px 5px; border-radius: 5px; border: 1px solid var(--line); word-break: break-word; }}
    .code-url {{ color: var(--accent); background: var(--accent-bg); border-color: rgb(30 63 102 / 0.16); }}
    .code-block {{ margin: 0 0 14px; padding: 14px 16px; border-radius: var(--r-s); background: #141b27; color: #e6eef8; overflow-x: auto; font: 400 12.8px/1.5 var(--font-mono); }}
    .flow-card {{ background: var(--surface); border: 1px solid var(--line); border-radius: var(--r-m); padding: 14px 16px; margin-bottom: 16px; box-shadow: var(--sh-1); }}
    .flow-card .code-block {{ margin-bottom: 0; }}
    .flow-head {{ display: flex; justify-content: space-between; align-items: center; gap: 10px; margin-bottom: 10px; }}
    .flow-tag {{ font: 700 11px/1 var(--font-mono); color: var(--accent); background: var(--accent-bg); padding: 4px 8px; border-radius: 6px; }}
    .fl-canvas {{ display: flex; flex-direction: column; gap: 8px; padding: 12px; background: var(--bg); border: 1px solid var(--line); border-radius: var(--r-s); margin-bottom: 10px; }}
    .fl-row {{ display: flex; flex-wrap: wrap; align-items: center; gap: 8px; }}
    .fl-node {{ display: inline-flex; align-items: center; padding: 6px 11px; border-radius: var(--r-s); font: 500 13px/1.3 var(--font-sans); background: var(--surface); border: 1px solid var(--line-2); color: var(--ink); }}
    .fl-decision {{ background: var(--amber-bg); border-color: #e9c47c; color: var(--amber); font-weight: 600; border-radius: 99px; }}
    .fl-pill {{ background: var(--ok-bg); border-color: #a9d8bc; color: var(--ok); border-radius: 99px; }}
    .fl-arrow {{ display: inline-flex; align-items: center; gap: 6px; font: 600 12px/1 var(--font-mono); color: var(--accent); }}
    .fl-edge-lbl {{ background: var(--accent-bg); color: var(--accent); padding: 2px 7px; border-radius: 99px; font-size: 11px; }}
    .mermaid-src summary {{ cursor: pointer; font-size: 12.5px; color: var(--ink-3); user-select: none; margin-bottom: 6px; }}
    .copy-quote {{ display: inline; font: 500 14.5px/1.55 var(--font-sans); color: var(--ink); background: #eef3fa; padding: 2px 7px; border-radius: 6px; border: 1px solid #d5e1f0; }}
    .inline-link {{ color: var(--accent); text-decoration: underline; text-underline-offset: 2px; }}
    .callout-quote {{ margin: 0 0 14px; padding: 16px 20px; background: var(--accent-bg); border-inline-start: 4px solid var(--accent); border-radius: 0 var(--r-m) var(--r-m) 0; font-size: 15.5px; line-height: 1.6; color: var(--ink); }}
    .table-wrap {{ overflow: auto; max-inline-size: 100%; max-block-size: min(680px, 78vh); container-type: inline-size; background: var(--surface); border: 1px solid var(--line); border-radius: var(--r-m); box-shadow: var(--sh-1); margin-bottom: 16px; }}
    .data-table {{ width: 100%; border-collapse: separate; border-spacing: 0; font-size: 13.6px; line-height: 1.5; font-variant-numeric: tabular-nums; }}
    .data-table thead {{ position: sticky; inset-block-start: 0; z-index: 2; }}
    .data-table thead th {{ background: var(--surface-alt); color: var(--ink); font-weight: 600; text-align: left; padding: 12px 14px; border-bottom: 1px solid var(--line-2); white-space: nowrap; }}
    .data-table tbody th, .data-table tbody td {{ padding: 12px 14px; border-bottom: 1px solid var(--line); vertical-align: top; text-align: left; }}
    .data-table tbody tr:last-child > * {{ border-bottom: 0; }}
    .data-table tbody th {{ position: sticky; inset-inline-start: 0; z-index: 1; background: var(--surface); font-weight: 600; color: var(--ink); min-width: 140px; border-inline-end: 1px solid var(--line); }}
    .stoplist-table tbody th {{ background: #fff7f7; color: var(--danger); }}
    .stoplist-table tbody td {{ background: #f5fbf7; }}
    .diff-table tbody td:nth-child(2) {{ background: #fff8f8; color: #7e1f1f; }}
    .diff-table tbody td:nth-child(3) {{ background: #f4fbf6; color: #154d2b; }}
    @container (width < 600px) {{
      .data-table, .data-table thead, .data-table tbody, .data-table tr, .data-table th, .data-table td {{ display: block; }}
      .data-table thead {{ display: none; }}
      .data-table tr {{ margin-block-end: 12px; border-bottom: 2px solid var(--line-2); }}
      .data-table tbody th {{ position: sticky; inset-block-start: 0; z-index: 2; background: var(--surface-alt); border-inline-end: 0; border-bottom: 1px solid var(--line); }}
      .data-table tbody td {{ padding: 9px 14px; border-bottom: 1px solid var(--line); }}
      .data-table tbody td::before {{ display: block; font: 600 11px/1.2 var(--font-mono); color: var(--ink-3); text-transform: uppercase; margin-bottom: 3px; }}
{col_label_css}
    }}
    .accordion-stack, .sprints-stack {{ display: flex; flex-direction: column; gap: 12px; }}
    .acc-card {{ background: var(--surface); border: 1px solid var(--line); border-inline-start: 4px solid var(--accent); border-radius: var(--r-m); box-shadow: var(--sh-1); }}
    .acc-sum {{ list-style: none; display: flex; align-items: center; gap: 10px; padding: 14px 18px; cursor: pointer; user-select: none; }}
    .acc-sum::-webkit-details-marker {{ display: none; }}
    .p-code {{ font: 700 12px/1 var(--font-mono); color: var(--accent); background: var(--accent-bg); padding: 4px 7px; border-radius: 6px; flex-shrink: 0; }}
    .p-title {{ font-weight: 600; font-size: 15px; line-height: 1.3; flex: 1; }}
    .acc-body {{ padding: 14px 20px 18px 24px; border-top: 1px solid var(--line); }}
    .controls-row {{ display: flex; flex-wrap: wrap; align-items: center; gap: 10px; }}
    .btn-ghost {{ border: 1px solid var(--line-2); background: var(--surface); color: var(--ink); padding: 7px 12px; border-radius: var(--r-s); font: 500 13px/1.2 var(--font-sans); cursor: pointer; }}
    .btn-sm {{ padding: 6px 10px; font-size: 12px; }}
    [data-toggle-accordion][aria-expanded="true"] .lbl-exp, [data-toggle-accordion][aria-expanded="false"] .lbl-col {{ display: none; }}
    .btn-copy {{ border: 1px solid rgb(30 63 102 / 0.25); background: var(--accent-bg); color: var(--accent); padding: 5px 10px; border-radius: var(--r-s); font: 600 12px/1.2 var(--font-sans); cursor: pointer; }}
    .btn-copy.copied {{ background: var(--ok); color: #fff; border-color: var(--ok); }}
    .sprint-card {{ background: var(--surface); border: 1px solid var(--line); border-radius: var(--r-m); padding: 20px 22px; box-shadow: var(--sh-1); }}
    .sprint-head h3 {{ margin: 0 0 12px; font-size: 17px; }}
    .progress-banner {{ display: flex; flex-wrap: wrap; align-items: center; gap: 14px; background: var(--surface); border: 1px solid var(--line); border-radius: var(--r-m); padding: 14px 18px; margin-bottom: 20px; box-shadow: var(--sh-1); }}
    .progress-track {{ flex: 1; min-width: 160px; height: 10px; border-radius: 99px; background: var(--surface-alt); overflow: hidden; }}
    .progress-fill {{ height: 100%; background: var(--ok); transition: width .2s ease; }}
    .task-list {{ list-style: none; margin: 0 0 12px; padding: 0; display: flex; flex-direction: column; gap: 10px; }}
    .task-label {{ display: flex; align-items: flex-start; gap: 10px; cursor: pointer; }}
    .task-cb {{ margin-top: 4px; inline-size: 17px; block-size: 17px; accent-color: var(--accent); flex-shrink: 0; }}
    .task-text {{ flex: 1; color: var(--ink-2); }}
    .task-cb:checked + .task-text {{ opacity: 0.55; text-decoration: line-through; }}
    @media (max-width: 960px) {{
      .app-shell {{ grid-template-columns: 1fr; }}
      .mobile-bar {{ display: flex; }}
      .sidebar {{ position: fixed; inset-block: 0; inset-inline-start: 0; width: min(310px, 86vw); transform: translateX(-105%); transition: transform .22s ease; box-shadow: 0 12px 40px rgb(0 0 0 / 0.22); }}
      .sidebar.open {{ transform: translateX(0); }}
      .panel-inner {{ padding: 22px 18px 60px; }}
      .search-results {{ padding: 0 18px; }}
      .hero-banner {{ padding: 22px 20px; }}
      .acc-body {{ padding: 12px 16px 16px 18px; }}
      .btn-copy, .btn-sm, .btn-ghost {{ min-height: 40px; padding: 9px 14px; }}
    }}
    @media print {{
      .sidebar, .mobile-bar, .drawer-backdrop, .search-results, .btn-copy, .btn-ghost, .toc-pills {{ display: none !important; }}
      .app-shell {{ display: block; }}
      .doc-panel, .doc-panel[hidden] {{ display: block !important; content-visibility: visible !important; page-break-after: always; }}
      .panel-inner {{ max-width: 100%; padding: 0; }}
    }}
  </style>
</head>
<body>
  <div class="drawer-backdrop" id="backdrop"></div>
  <div class="app-shell">
    <aside class="sidebar" id="sidebar" aria-label="Навигация по SaaS MBA">
      <div class="brand">
        <div class="brand-row">
          <div class="brand-mark"><span class="brand-dot"></span>{esc(title)}</div>
          <span class="brand-ver">{esc(version)}</span>
        </div>
        <div class="brand-meta">{esc(subtitle) if subtitle else f"{len(docs_data)} документов"}</div>
      </div>
      <div class="search-box">
        <span class="search-icon" aria-hidden="true">⌕</span>
        <input type="search" id="global-search" class="search-input" placeholder="Поиск по продукту (⌘K)" aria-label="Поиск по всем документам">
        <button type="button" id="search-clear" class="search-clear" aria-label="Очистить поиск">×</button>
      </div>
      <nav class="nav-list" aria-label="Разделы">{"".join(nav_items_html)}</nav>
      <div class="sidebar-foot">
        <button type="button" class="mode-btn" id="all-mode-btn" aria-pressed="false">
          <span>Показать всё одной лентой</span><span id="mode-indicator">OFF</span>
        </button>
        <div class="foot-links">
          <span>{esc(audit_status)}</span>
          <button type="button" onclick="window.print()">Печать / PDF</button>
        </div>
      </div>
    </aside>
    <div class="main">
      <header class="mobile-bar">
        <button type="button" class="menu-toggle" id="menu-open" aria-controls="sidebar" aria-expanded="false">☰ Меню</button>
        <div class="mobile-title" id="mobile-title">Дашборд</div>
        <span class="brand-ver">{esc(version)}</span>
      </header>
      <div class="search-results" id="search-results" hidden></div>
      <main id="workspace">{"".join(panels_html)}</main>
    </div>
  </div>
  <script>
  (() => {{
    const panels = Array.from(document.querySelectorAll('.doc-panel'));
    const navLinks = Array.from(document.querySelectorAll('.nav-link'));
    const sidebar = document.getElementById('sidebar');
    const backdrop = document.getElementById('backdrop');
    const menuBtn = document.getElementById('menu-open');
    const mobileTitle = document.getElementById('mobile-title');
    const allModeBtn = document.getElementById('all-mode-btn');
    const modeInd = document.getElementById('mode-indicator');
    let allMode = false;

    const closeDrawer = () => {{ sidebar.classList.remove('open'); backdrop.classList.remove('open'); menuBtn?.setAttribute('aria-expanded', 'false'); }};
    const openDrawer = () => {{ sidebar.classList.add('open'); backdrop.classList.add('open'); menuBtn?.setAttribute('aria-expanded', 'true'); }};
    menuBtn?.addEventListener('click', () => sidebar.classList.contains('open') ? closeDrawer() : openDrawer());
    backdrop?.addEventListener('click', closeDrawer);
    document.addEventListener('keydown', (e) => {{
      if (e.key === 'Escape') closeDrawer();
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {{
        e.preventDefault(); openDrawer(); document.getElementById('global-search')?.focus();
      }}
    }});

    function activateSection(targetId, scrollToEl = null) {{
      let panel = document.getElementById(targetId);
      if (panel && !panel.classList.contains('doc-panel')) {{ scrollToEl = panel; panel = panel.closest('.doc-panel'); }}
      const sid = panel ? panel.id : panels[0].id;
      if (!allMode) {{
        for (const p of panels) {{
          if (p.id === sid) p.removeAttribute('hidden');
          else p.hidden = 'until-found';
        }}
      }}
      for (const a of navLinks) {{
        const active = a.dataset.nav === sid;
        if (active) {{ a.setAttribute('aria-current', 'page'); if (mobileTitle) mobileTitle.textContent = a.querySelector('.nav-title')?.textContent || ''; }}
        else a.removeAttribute('aria-current');
      }}
      closeDrawer();
      if (scrollToEl) requestAnimationFrame(() => scrollToEl.scrollIntoView({{ behavior: 'smooth', block: 'start' }}));
      else if (!allMode) window.scrollTo({{ top: 0, behavior: 'instant' }});
      else document.getElementById(sid)?.scrollIntoView({{ behavior: 'smooth', block: 'start' }});
    }}

    document.addEventListener('click', (e) => {{
      const a = e.target.closest('a[href^="#"]');
      if (!a) return;
      const id = a.getAttribute('href').slice(1);
      if (!id || !document.getElementById(id)) return;
      e.preventDefault(); history.pushState(null, '', '#' + id); activateSection(id);
    }});
    window.addEventListener('hashchange', () => {{ const id = location.hash.slice(1); if (id) activateSection(id); }});
    document.getElementById('workspace')?.addEventListener('beforematch', (e) => {{
      const panel = e.target.closest('.doc-panel'); if (panel) activateSection(panel.id);
    }});

    allModeBtn?.addEventListener('click', () => {{
      allMode = !allMode; allModeBtn.setAttribute('aria-pressed', String(allMode)); modeInd.textContent = allMode ? 'ON' : 'OFF';
      document.body.classList.toggle('all-mode', allMode);
      if (allMode) panels.forEach((p) => p.removeAttribute('hidden'));
      else activateSection(document.querySelector('.nav-link[aria-current="page"]')?.dataset.nav || 'dashboard');
    }});

    document.querySelectorAll('[data-toggle-accordion]').forEach((btn) => {{
      const container = document.getElementById(btn.dataset.toggleAccordion);
      if (!container) return;
      const syncBtn = () => {{
        const items = Array.from(container.querySelectorAll(':scope > details')).filter((d) => !d.hidden);
        btn.setAttribute('aria-expanded', String(items.length > 0 && items.every((d) => d.open)));
      }};
      btn.addEventListener('click', () => {{
        const expand = btn.getAttribute('aria-expanded') !== 'true';
        container.querySelectorAll(':scope > details').forEach((d) => {{ if (!d.hidden) d.open = expand; }});
        syncBtn();
      }});
      container.addEventListener('toggle', syncBtn, {{ capture: true }});
      syncBtn();
    }});

    document.querySelectorAll('.btn-copy').forEach((btn) => {{
      btn.addEventListener('click', async () => {{
        try {{
          await navigator.clipboard.writeText(btn.dataset.copy || '');
          const orig = btn.textContent; btn.textContent = 'Скопировано ✓'; btn.classList.add('copied');
          setTimeout(() => {{ btn.textContent = orig; btn.classList.remove('copied'); }}, 1600);
        }} catch {{ alert('Скопируйте текст вручную.'); }}
      }});
    }});

    const STORAGE_KEY = {json.dumps(storage_key)};
    const cbs = Array.from(document.querySelectorAll('.task-cb'));
    const progTxt = document.getElementById('progress-text');
    const progFill = document.getElementById('progress-fill');
    function updateProgress() {{
      const done = cbs.filter((cb) => cb.checked).length;
      const pct = cbs.length ? Math.round((done / cbs.length) * 100) : 0;
      if (progTxt) progTxt.textContent = `${{done}} из ${{cbs.length}} задач отмечено (${{pct}} %)`;
      if (progFill) progFill.style.width = `${{pct}}%`;
    }}
    try {{
      const saved = JSON.parse(localStorage.getItem(STORAGE_KEY) || '{{}}');
      cbs.forEach((cb) => {{ if (saved[cb.dataset.taskId] !== undefined) cb.checked = Boolean(saved[cb.dataset.taskId]); }});
    }} catch {{}}
    updateProgress();
    cbs.forEach((cb) => cb.addEventListener('change', () => {{
      const state = {{}}; cbs.forEach((x) => {{ state[x.dataset.taskId] = x.checked; }});
      try {{ localStorage.setItem(STORAGE_KEY, JSON.stringify(state)); }} catch {{}}
      updateProgress();
    }}));
    document.getElementById('reset-progress')?.addEventListener('click', () => {{
      cbs.forEach((cb) => {{ cb.checked = false; }});
      try {{ localStorage.removeItem(STORAGE_KEY); }} catch {{}}
      updateProgress();
    }});

    const searchInput = document.getElementById('global-search');
    const searchClear = document.getElementById('search-clear');
    const searchOut = document.getElementById('search-results');
    const searchIndex = [];
    panels.forEach((panel) => {{
      const secLabel = panel.dataset.label || panel.id;
      panel.querySelectorAll('h2, h3, .acc-card, .sprint-card, tr, .prose, .flow-card').forEach((el) => {{
        const text = (el.innerText || el.textContent || '').replace(/\\s+/g, ' ').trim();
        if (text.length < 18) return;
        searchIndex.push({{ panelId: panel.id, secLabel, el, text, lower: text.toLowerCase() }});
      }});
    }});
    function runSearch() {{
      const q = (searchInput.value || '').trim();
      searchClear.classList.toggle('visible', q.length > 0);
      if (q.length < 2) {{ searchOut.hidden = true; searchOut.innerHTML = ''; return; }}
      const ql = q.toLowerCase();
      const hits = []; const seen = new Set();
      for (const item of searchIndex) {{
        const pos = item.lower.indexOf(ql);
        if (pos === -1) continue;
        const key = item.panelId + ':' + item.text.slice(0, 60);
        if (seen.has(key)) continue; seen.add(key);
        const start = Math.max(0, pos - 55);
        const end = Math.min(item.text.length, pos + q.length + 95);
        const rawSnip = (start > 0 ? '...' : '') + item.text.slice(start, end) + (end < item.text.length ? '...' : '');
        const safeSnip = rawSnip.replace(/[&<>"]/g, (c) => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c]));
        const re = new RegExp('(' + q.replace(/[.*+?^${{}}()|[\\]\\\\]/g, '\\\\$&') + ')', 'gi');
        hits.push({{ ...item, snip: safeSnip.replace(re, '<mark>$1</mark>') }});
        if (hits.length >= 20) break;
      }}
      searchOut.hidden = false;
      if (!hits.length) {{ searchOut.innerHTML = '<div class="search-card"><div class="search-head"><strong>Ничего не найдено</strong></div></div>'; return; }}
      const frag = document.createElement('div');
      frag.className = 'search-card';
      frag.innerHTML = `<div class="search-head"><strong>Найдено совпадений: ${{hits.length}}${{hits.length === 20 ? '+' : ''}}</strong><span>Кликните для перехода</span></div><div class="search-hits"></div>`;
      const list = frag.querySelector('.search-hits');
      hits.forEach((h) => {{
        const btn = document.createElement('button');
        btn.type = 'button'; btn.className = 'hit-item';
        btn.innerHTML = `<span class="hit-sec">${{h.secLabel}}</span><span class="hit-snip">${{h.snip}}</span>`;
        btn.addEventListener('click', () => {{
          const det = h.el.closest('details'); if (det) det.open = true;
          activateSection(h.panelId, h.el);
          h.el.style.outline = '2px solid var(--accent)'; h.el.style.outlineOffset = '3px';
          setTimeout(() => {{ h.el.style.outline = ''; h.el.style.outlineOffset = ''; }}, 2200);
        }});
        list.appendChild(btn);
      }});
      searchOut.innerHTML = ''; searchOut.appendChild(frag);
    }}
    searchInput?.addEventListener('input', runSearch);
    searchClear?.addEventListener('click', () => {{ searchInput.value = ''; runSearch(); searchInput.focus(); }});
    const initHash = location.hash.slice(1);
    activateSection(initHash && document.getElementById(initHash) ? initHash : 'dashboard');
  }})();
  </script>
</body>
</html>
"""

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html_doc, encoding="utf-8")
    return {
        "out_path": str(out_path),
        "bytes": out_path.stat().st_size,
        "docs": len(docs_data),
        "flows": total_flows,
        "tasks": task_counter[0],
        "hypotheses": total_hypotheses,
        "source_em_dashes": total_em_dashes,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Build standalone offline SaaS Product MBA Portal HTML.")
    ap.add_argument("--docs-dir", required=True, help="Directory with 00..05*.md files")
    ap.add_argument("--title", default="", help="SaaS product name")
    ap.add_argument("--subtitle", default="", help="Optional subtitle (domain/version/date)")
    ap.add_argument("--version", default="", help="Status badge (e.g. 'v1.0 PASS')")
    ap.add_argument("--out", default="", help="Output HTML path (default: <docs-dir>/index.html)")
    ap.add_argument("--strict-em-dash", action="store_true", help="Exit 1 if source docs contain em-dashes")
    args = ap.parse_args()

    docs_dir = pathlib.Path(args.docs_dir).resolve()
    if not docs_dir.is_dir():
        print(f"ERROR: docs-dir not found: {docs_dir}", file=sys.stderr)
        return 1

    title = args.title.strip() or docs_dir.name
    out_path = pathlib.Path(args.out).resolve() if args.out else docs_dir / "index.html"
    stats = build_portal(docs_dir, title, args.subtitle.strip(), args.version.strip(), out_path)
    print(
        f"OK: wrote {stats['out_path']} ({stats['bytes']:,} bytes) | "
        f"docs={stats['docs']}, flows={stats['flows']}, tasks={stats['tasks']}, "
        f"hypotheses={stats['hypotheses']}, source_em_dashes={stats['source_em_dashes']}"
    )
    if args.strict_em_dash and stats["source_em_dashes"] > 0:
        print("FAIL: source markdown contains em-dash characters", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
