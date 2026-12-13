# saas-product-mba

**An open-source AI Agent Skill for Claude Code, Antigravity (Gemini CLI), OpenAI Codex, and Cursor** that brings SaaS Product Management, OOUX Information Architecture, PLG Activation & Retention Loops, Button/State UX Engineering, and SaaS Unit Economics (NRR, Value Metrics, Paywalls) into one strict, executable pipeline.

Built as the product-inside sister skill to [`mba-business-audit`](https://github.com/Hwingard/mba-business-audit): while `mba-business-audit` overhauls business strategy, positioning, and public marketing websites, **`saas-product-mba` overhauls the SaaS application itself** (menus, role-based navigation, buttons, tables, drawers, dashboards, empty/error/paywall states, onboarding to Aha-moment, event telemetry, and recurring pricing).

---

## What It Fixes (Why Standard LLM Redesigns Break SaaS Products)

| Default LLM Redesign Mistake | How `saas-product-mba` Prevents It |
|---|---|
| Mirrors 20+ SQL database tables directly in the sidebar | **Feature Audit 2x2 + OOUX ORCA:** Kills dead features first, models real-world Objects/Relationships/CTAs, caps primary navigation at `5–7` job hubs per role |
| Puts "Settings & Billing" in a non-admin operator's primary menu | **Strict RBAC & Progressive Disclosure:** Utility controls live in profile/footer ONLY for authorized admin roles |
| Proposes a 10-step tooltip tour to fix Day-2 churn | **Bowling Alley Straight-Line Onboarding:** Interactive Demo Sandbox + 1-click import + 3–4 step checklist straight to a measurable **Aha-moment** |
| Designs only the populated screen (leaving `"Нет данных"` & `"Ошибка 500"`) | **Mandatory 5-State Completeness Matrix:** Every core screen specifies `[EMPTY]`, `[LOADING]`, `[POPULATED]`, `[ERROR]`, and `[GATED]` + `<= 1` Primary CTA + Verb+Object microcopy |
| Hides paid modules only in sidebar CSS, breaking billing & security | **Phase 4 Entitlement & Redirect Locks:** Server-side `402/403` enforcement, contextual soft paywalls, grandfathering rules, and 301 legacy URL redirects |
| Ships without measuring TTV, Activation, or NRR | **Ready-to-Implement Telemetry + Executable QA:** Generates a 10-event `object_action` schema and verifies the app with static UX linting + live 2-engine Playwright (Chromium + WebKit iPhone) |

---

## 6-Phase Gated Pipeline

```text
Phase 0: Product & Code Grounding (routes, RBAC, billing/limits, usage logs) -> [ФАКТ] vs [ГИПОТЕЗА]
   |
Phase 1: SaaS Product MBA Package (01..05) -> Metrics/Pricing, Feature Audit & OOUX/IA, 5 PLG Flows, Buttons/Patterns/5-States, Backlog/Events
   |
Phase 2: Independent Adversarial Audit (00-PRODUCT-AUDIT.md) -> fresh subagent vs routes/API/billing/laws -> 0 P0
   |
Phase 3: Offline HTML Product Portal (scripts/build_saas_portal.py) -> Owner sign-off on IA, pricing & all [ГИПОТЕЗА]
   |
Phase 4: Telemetry, Redirect & Entitlement Locks -> lock redirects, server RBAC/limits, grandfathering, event names
   |
Phase 5: Disjoint Parallel Waves -> Build -> Static UX Lint (audit_saas_ux.py) + Live 2-Engine QA (playwright_saas_audit.mjs) -> Owner "yes" -> Release
```

---

## Installation (1 Command)

Follows the cross-runtime Agent Skills (`SKILL.md`) standard for **Claude Code**, **Antigravity (Gemini CLI)**, **OpenAI Codex CLI**, and **Cursor**.

### Claude Code (Canonical)
```bash
git clone https://github.com/Hwingard/saas-product-mba.git ~/.claude/skills/saas-product-mba
```

### Antigravity (Gemini CLI) & OpenAI Codex (Symlink to Same Copy)
```bash
mkdir -p ~/.gemini/skills ~/.codex/skills
ln -sfn ~/.claude/skills/saas-product-mba ~/.gemini/skills/saas-product-mba
ln -sfn ~/.claude/skills/saas-product-mba ~/.codex/skills/saas-product-mba
```

### Project-Local Installation (Cursor / Team Repo)
```bash
git clone https://github.com/Hwingard/saas-product-mba.git .claude/skills/saas-product-mba
```

**Requirements:** Python 3.9+ (standard library only, zero `pip install` required) for portal & static UX linting; Node.js 18+ with `playwright` or `playwright-core` for live 2-engine role QA.

---

## Example Prompts

**English:**
> "Audit our SaaS product using `saas-product-mba`: diagnose our value metric and NRR, run a Feature Audit 2x2 and OOUX menu redesign per role (`<= 7` items), map all 5 PLG lifecycle flows to our Aha-moment, build the 5-state screen matrix and button microcopy dictionary, verify with an independent audit, compile the offline HTML product portal, and run static + Playwright UX QA."

**По-русски:**
> «Прогони этот SaaS-проект через `saas-product-mba`: проверь Value Metric, COGS и NRR, проведи Feature Audit 2x2 и пересобери меню по ролям через OOUX (до 5–7 пунктов), распиши 5 жизненных флоу до Aha-moment, проверь кнопки, таблицы, модалки/драверы и матрицу 5 состояний экранов, собери офлайн HTML-портал продукта и проверь интерфейс линтером и Playwright».

---

## 3 Bundled Executable Tools

### 1. Offline Interactive HTML Product Portal (`scripts/build_saas_portal.py`)
Compiles `docs/saas-product-mba-*/00..05.md` into a standalone offline `index.html` (zero external CDN):
```bash
python3 ~/.claude/skills/saas-product-mba/scripts/build_saas_portal.py \
  --docs-dir docs/saas-product-mba-2026-12 \
  --title "Acme SaaS" \
  --subtitle "app.acme.example · 2026-12"
```
- **Pure-Python Visual Flowchart Renderer:** Renders ` ```mermaid ` `flowchart LR/TD` blocks into clean interactive visual step/decision cards offline (plus raw Mermaid toggle & copy button).
- **Color-coded badges:** `[EMPTY]`, `[LOADING]`, `[POPULATED]`, `[ERROR]`, `[GATED]`, `[ФАКТ]`, `[ГИПОТЕЗА]`.
- **Interactive workspace:** Sidebar navigation, `⌘K` instant live search, responsive `@container` Before/After tables, collapsible Role/Flow accordions, `localStorage` wave backlog checkboxes, and mobile 393px drawer (`0` overflow).

### 2. Static Frontend SaaS UX & Microcopy Linter (`scripts/audit_saas_ux.py`)
Scans React/Vue/Svelte/Astro/HTML codebases in milliseconds:
```bash
python3 ~/.claude/skills/saas-product-mba/scripts/audit_saas_ux.py \
  --src src \
  --max-nav-items 7
```
Catches weak generic CTAs (`Отправить`, `Сохранить`, `Подробнее`, `Submit`), dead empty states (`Нет данных` with no nearby CTA), raw technical error leaks (`Ошибка 500`, `Internal Server Error`), icon-only `<button>` elements missing `aria-label`, dead `href="#"` placeholders, bloated nav configs (`> 7` routes), and em-dashes in UI copy.

### 3. Live 2-Engine Playwright Role QA (`scripts/playwright_saas_audit.mjs`)
Audits a running local or staging SaaS app across **Desktop Chromium (`1440x900`)** and **Mobile WebKit iPhone (`393x852`)** (supports `--storage-state` for authenticated roles!):
```bash
node ~/.claude/skills/saas-product-mba/scripts/playwright_saas_audit.mjs \
  --base-url http://localhost:3000 \
  --routes /,/dashboard,/groups \
  --storage-state auth-operator.json \
  --max-nav 7 \
  --shots-dir /tmp/saas-qa-shots
```
Verifies visible nav counts, `0` horizontal overflow, mobile touch target sizes (`>= 36–44px`), zero dead empty screens, zero raw errors, zero broken images, zero console/4xx/5xx failures, and captures screenshots for visual review.

---

## Repository Contents

```text
saas-product-mba/
├── SKILL.md                                         # 6-phase pipeline, Iron Gates, Anti-Rationalization table
├── README.md                                        # Documentation & installation guide
├── LICENSE                                          # MIT License
├── references/
│   ├── ia-navigation-and-ooux.md                    # OOUX ORCA, role-based IA (<=7 items), CTA budget, Verb+Object, 5-State Matrix
│   ├── screen-patterns-and-components.md            # Nav topology, B2B tables, Modals vs Drawers, Dashboards, Toasts/Banners, Mobile
│   ├── plg-flows-and-retention.md                   # Aha-moment, Bowling Alley onboarding, all 5 SaaS lifecycle flows + Mermaid
│   ├── saas-metrics-and-pricing.md                  # MRR/ARPA/COGS/NRR, Value Metrics, Good/Better/Best, Trial vs Sandbox, RF Billing
│   ├── discovery-telemetry-and-experiments.md       # Intercom Feature Audit 2x2, OST/RICE, 10-event object_action schema, Rollout
│   └── saas-deliverables-and-qa.md                  # 00..05 doc schema, adversarial auditor prompt, static + Playwright QA gates
└── scripts/
    ├── build_saas_portal.py                         # Offline HTML Product Portal + pure-Python visual flowchart renderer
    ├── audit_saas_ux.py                             # Static frontend UX, microcopy, empty-state & a11y linter
    └── playwright_saas_audit.mjs                    # Live 2-engine Chromium + WebKit iPhone role & screenshot QA runner
```

---

## О скилле по-русски

**`saas-product-mba`:** прикладной скилл для AI-агентов (**Claude Code, Antigravity, Codex, Cursor**), который наводит порядок внутри самого SaaS-продукта по стандартам Reforge PLG, OOUX, NN/g, Baymard и SaaS-экономики.

Что делает скилл на любом B2B / B2C SaaS:
- **Вычищает раздутые меню (из 22 таблиц БД в 5–7 ролевых хабов):** сначала проводит Intercom Feature Audit 2x2 (вырезает мёртвые функции), строит OOUX ORCA, разводит права по ролям и убирает настройки/биллинг из основного меню не-админов.
- **Проектирует экраны без дыр:** задаёт жёсткий бюджет кнопок (до 1 Primary CTA на экран, формула «Глагол + Объект»), правила контейнеров (Inline / Slide-Over Drawer / Modal / Full Page без вложенных модалок), рабочие таблицы, дашборды без «12 графиков» и обязательную матрицу **5 состояний** (`[EMPTY]`, `[LOADING]`, `[POPULATED]`, `[ERROR]`, `[GATED]`).
- **Выстраивает все 5 клиентских путей:** онбординг к измеримому Aha-moment за минуты (Bowling Alley без 10-шаговых туров), Core Habit Loop, мягкие контекстные Paywall для роста NRR, командный вирусный цикл приглашений и перехват оттока (Churn Prevention).
- **Чинит SaaS-экономику и телеметрию:** пересматривает Value Metric, Gross Margin с учётом серверов/LLM/поддержки, дедушкину оговорку, биллинг РФ (карта/СБП 54-ФЗ + счёт по ЭДО) и выдаёт готовую схему 10 продуктовых событий `object_action`.
- **Проверяет код и живое приложение автоматически:** собирает офлайн HTML-портал с визуальными схемами флоу (`build_saas_portal.py`), прогоняет фронтенд через статический линтер (`audit_saas_ux.py`) и двухдвижковый Playwright (`playwright_saas_audit.mjs`).

Парный скилл для стратегии, юнит-экономики бизнеса и публичного сайта: [`mba-business-audit`](https://github.com/Hwingard/mba-business-audit).

---

## License

[MIT](LICENSE)
