#!/usr/bin/env python3
"""Static SaaS Frontend UX, IA, Microcopy & Accessibility Linter.

Scans frontend source files (.tsx, .jsx, .vue, .svelte, .astro, .html) for common SaaS UX defects:
  1. Generic weak button labels ("Отправить", "Сохранить", "Подробнее", "Далее", "Ок", "Submit", "Click here")
  2. Dead empty states ("Нет данных", "Список пуст", "No data") without a nearby CTA button/link
  3. Raw technical error leaks ("Ошибка 500", "Ошибка 403", "Internal Server Error", "Something went wrong")
  4. Icon-only buttons missing aria-label / title / sr-only
  5. Dead placeholder links (href="#" or javascript:void(0))
  6. Bloated sidebar/navigation configs exceeding --max-nav-items (default 7)
  7. Em-dashes in UI copy strings

Usage:
  python3 audit_saas_ux.py --src src --max-nav-items 7
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys
from typing import Any


SKIP_DIRS = {
    "node_modules", "dist", "build", ".next", ".nuxt", ".astro", ".svelte-kit",
    ".git", "coverage", "__pycache__", ".cache", "out", "vendor",
}

WEAK_CTA_LABELS = {
    "отправить", "сохранить", "далее", "подробнее", "ок", "ok", "нажать",
    "перейти", "готово", "submit", "click here", "learn more", "send", "save",
}

BUTTON_TEXT_RE = re.compile(
    r"<(?:button|Button|a|Link)\b[^>]*>\s*([^<{]+?)\s*</(?:button|Button|a|Link)>",
    re.S,
)

ICON_ONLY_BTN_RE = re.compile(
    r"<button\b(?P<attrs>[^>]*)>\s*(?:<(?:svg|img|i|span|Icon|[A-Z][A-Za-z0-9]*Icon)\b[^>]*>(?:.*?</(?:svg|i|span|Icon|[A-Z][A-Za-z0-9]*Icon)>)?\s*)+</button>",
    re.S,
)

DEAD_EMPTY_RE = re.compile(
    r"(?:Нет данных|Список пуст|Пока пусто|Ничего не найдено|Записей нет|No data|Empty list|Nothing here)",
    re.I,
)

RAW_ERROR_RE = re.compile(
    r"(?:Ошибка\s*(?:400|403|404|500|502|503)|Ошибка сервера|Internal Server Error|Something went wrong|Request failed with status)",
    re.I,
)

DEAD_HREF_RE = re.compile(r'href\s*=\s*["\'](?:#|javascript:void\(0\))["\']', re.I)

NAV_FILENAME_RE = re.compile(r"(?:sidebar|nav|menu|navigation|shell)", re.I)

CTA_NEARBY_RE = re.compile(r"(?:<button|<Button|<a\s|<Link\s|onClick|@click|on:click|href=)", re.I)


def line_number_at(text: str, pos: int) -> int:
    return text.count("\n", 0, pos) + 1


def scan_file(
    root: pathlib.Path,
    path: pathlib.Path,
    max_nav_items: int,
) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    rel = path.relative_to(root).as_posix()
    try:
        content = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return findings

    lines = content.splitlines()

    # 1. Generic weak button / CTA labels
    for m in BUTTON_TEXT_RE.finditer(content):
        label = re.sub(r"\s+", " ", m.group(1)).strip().rstrip(".!:")
        if label.lower() in WEAK_CTA_LABELS:
            ln = line_number_at(content, m.start())
            findings.append({
                "severity": "WARN",
                "rule": "weak-cta-label",
                "file": rel,
                "line": ln,
                "message": f'Weak generic CTA "{label}" (use Verb + Object, e.g. "Сформировать отчёт")',
            })

    # 2. Icon-only <button> missing aria-label / title / sr-only
    for m in ICON_ONLY_BTN_RE.finditer(content):
        attrs = m.group("attrs")
        block = m.group(0)
        has_a11y = bool(
            re.search(r"\b(?:aria-label|aria-labelledby|title)\s*=", attrs, re.I)
            or "sr-only" in block
            or "visually-hidden" in block
        )
        if not has_a11y:
            ln = line_number_at(content, m.start())
            findings.append({
                "severity": "BLOCKER",
                "rule": "icon-button-no-label",
                "file": rel,
                "line": ln,
                "message": "Icon-only <button> has no aria-label, title, or sr-only label",
            })

    # 3. Dead empty state strings without nearby CTA
    for idx, line in enumerate(lines):
        if DEAD_EMPTY_RE.search(line):
            window = "\n".join(lines[max(0, idx - 8) : min(len(lines), idx + 15)])
            if not CTA_NEARBY_RE.search(window):
                findings.append({
                    "severity": "WARN",
                    "rule": "dead-empty-state",
                    "file": rel,
                    "line": idx + 1,
                    "message": f"Possible dead empty state without action CTA: {line.strip()[:80]}",
                })

    # 4. Raw technical error messages
    for m in RAW_ERROR_RE.finditer(content):
        ln = line_number_at(content, m.start())
        findings.append({
            "severity": "BLOCKER",
            "rule": "raw-tech-error",
            "file": rel,
            "line": ln,
            "message": f'Raw technical error exposed to user: "{m.group(0)}" (replace with human cause + recovery button)',
        })

    # 5. Dead placeholder href="#" or javascript:void(0)
    for m in DEAD_HREF_RE.finditer(content):
        ln = line_number_at(content, m.start())
        findings.append({
            "severity": "BLOCKER",
            "rule": "dead-placeholder-href",
            "file": rel,
            "line": ln,
            "message": f"Placeholder link {m.group(0)} (use <button type='button'> for actions or real route)",
        })

    # 6. Bloated navigation config check (heuristic on sidebar/nav/menu files)
    if NAV_FILENAME_RE.search(path.name):
        # Count distinct route links declared inside nav arrays (href/to/path properties)
        nav_entries = re.findall(r"""(?:href|to|path)\s*:\s*['"`]/[^'"`]*['"`]""", content)
        if len(nav_entries) > max_nav_items:
            findings.append({
                "severity": "WARN",
                "rule": "bloated-nav-config",
                "file": rel,
                "line": 1,
                "message": f"Navigation file declares {len(nav_entries)} routes (target <= {max_nav_items} primary items per role; verify role filtering & utility split)",
            })

    # 7. Em-dash in UI Cyrillic copy
    for idx, line in enumerate(lines):
        if "—" in line and re.search(r"[А-Яа-яЁё]", line):
            stripped = line.strip()
            if not stripped.startswith(("//", "/*", "*", "#")):
                findings.append({
                    "severity": "WARN",
                    "rule": "em-dash-ui-copy",
                    "file": rel,
                    "line": idx + 1,
                    "message": f"Em-dash in Russian UI text: {stripped[:80]}",
                })

    return findings


def main() -> int:
    ap = argparse.ArgumentParser(description="Static SaaS UX, IA, Microcopy & A11y linter for frontend code.")
    ap.add_argument("--src", required=True, help="Frontend source directory (e.g. src)")
    ap.add_argument(
        "--ext",
        default="tsx,jsx,vue,svelte,astro,html,ts,js",
        help="Comma-separated file extensions to scan",
    )
    ap.add_argument("--max-nav-items", type=int, default=7, help="Max primary nav routes threshold (default 7)")
    ap.add_argument("--strict", action="store_true", help="Exit 1 on warnings as well as blockers")
    ap.add_argument("--json-out", default="", help="Optional JSON report path")
    args = ap.parse_args()

    root = pathlib.Path(args.src).resolve()
    if not root.is_dir():
        print(f"ERROR: src directory not found: {root}", file=sys.stderr)
        return 1

    exts = {"." + e.strip().lstrip(".").lower() for e in args.ext.split(",") if e.strip()}
    files: list[pathlib.Path] = []
    for p in root.rglob("*"):
        if not p.is_file():
            continue
        if any(part in SKIP_DIRS for part in p.parts):
            continue
        if p.suffix.lower() not in exts:
            continue
        if re.search(r"\.(?:test|spec|stories)\.", p.name, re.I):
            continue
        files.append(p)
    files.sort()

    all_findings: list[dict[str, Any]] = []
    for f in files:
        all_findings.extend(scan_file(root, f, args.max_nav_items))

    blockers = [x for x in all_findings if x["severity"] == "BLOCKER"]
    warns = [x for x in all_findings if x["severity"] == "WARN"]

    by_rule: dict[str, int] = {}
    for x in all_findings:
        by_rule[x["rule"]] = by_rule.get(x["rule"], 0) + 1

    print(f"=== SaaS Frontend UX Audit: {root} ===")
    print(f"Files scanned: {len(files)}")
    print(f"Blockers:      {len(blockers)}")
    print(f"Warnings:      {len(warns)}")
    if by_rule:
        print("Breakdown:     " + ", ".join(f"{k}={v}" for k, v in sorted(by_rule.items())))

    if blockers:
        print("\n--- BLOCKERS ---")
        for b in blockers[:30]:
            print(f"  [FAIL] {b['file']}:{b['line']} ({b['rule']}): {b['message']}")
        if len(blockers) > 30:
            print(f"  ... and {len(blockers) - 30} more blockers")

    if warns:
        print("\n--- WARNINGS (showing up to 25) ---")
        for w in warns[:25]:
            print(f"  [WARN] {w['file']}:{w['line']} ({w['rule']}): {w['message']}")
        if len(warns) > 25:
            print(f"  ... and {len(warns) - 25} more warnings")

    if args.json_out:
        out_p = pathlib.Path(args.json_out)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(json.dumps(all_findings, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"\nJSON report written to {out_p}")

    if blockers or (args.strict and warns):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
