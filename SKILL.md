---
name: saas-product-mba
description: Use when designing, auditing, or overhauling a SaaS product's information architecture, navigation menus, role-based permissions, buttons and CTA hierarchy, tables/dashboards/drawers, empty/error/paywall states, user journeys, onboarding to Aha-moment, retention loops, telemetry, or SaaS pricing and value metrics ("МБА для SaaS", "пересобери меню и навигацию", "почини онбординг и отвал", "выстрой пути клиентов в продукте", "аудит UX и кнопок SaaS", "почини NRR и тарифы SaaS").
---

# SaaS Product MBA: IA, Menus, Buttons, User Journeys & PLG Growth

## Core Principle

A SaaS interface is a revenue engine, not a database admin panel. Never mirror SQL tables in the sidebar, never design flows without grounding in actual routes/RBAC/billing code, never polish dead features without a Feature Audit 2x2, and never ship screens with dead empty states, competing Primary CTAs, or unmeasured Aha-moments. Separate grounding, OOUX/PLG architecture, adversarial product audit, owner sign-off, and disjoint wave implementation behind hard gates.

## 6-Phase Pipeline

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

### Phase 0: Product & Code Grounding
Inspect actual product code and usage data BEFORE designing a single menu item, module, or metric:
- Frontend routes, navigation configs, role/RBAC guards, API endpoints, billing/entitlement checks, onboarding code, and existing analytics.
- Current pricing model, unit economics (infra/LLM/support COGS vs ARPA), tax/billing rails (recurring cards/54-ФЗ vs B2B annual invoice/ЭДО, 152-ФЗ, procurement barriers).
- Tag every verified feature/route/price `[ФАКТ]`. Tag every proposed module, TTV target, retention lift, or new price `[ГИПОТЕЗА: проверить у владельца]`.

### Phase 1: SaaS Product MBA Package (`docs/saas-product-mba-<YYYY-MM>/`)
Create the 5 modular product documents (blueprints in `references/`):
1. `01-saas-metrics-pricing-model.md` ([references/saas-metrics-and-pricing.md](references/saas-metrics-and-pricing.md)): North Star & funnel tree, SaaS Unit Economics (MRR/ARR, ARPA, Gross Margin after infra/LLM/support COGS, CAC Payback, Churn, **NRR**), **Value Metric** redesign, Good/Better/Best + Enterprise ladder, Trial/Sandbox motion, grandfathering & RF B2B billing reality.
2. `02-roles-ooux-and-ia-map.md` ([references/ia-navigation-and-ooux.md](references/ia-navigation-and-ooux.md), [references/discovery-telemetry-and-experiments.md](references/discovery-telemetry-and-experiments.md)): **Intercom Feature Audit 2x2** (Kill/Hide/Promote dead weight first!), Role x Jobs RBAC matrix, **OOUX ORCA map** (Objects, Relationships, CTAs, Attributes), navigation topology choice (Sidebar vs Top Bar vs Multi-Tenant Switcher vs Mobile Bottom Bar), **As-Is vs To-Be Menu** (`<= 5–7` primary items per role; Settings/Billing in footer/profile ONLY for admin roles), clean URL map + legacy redirects.
3. `03-user-journeys-and-plg-flows.md` ([references/plg-flows-and-retention.md](references/plg-flows-and-retention.md)): Exact measurable **Aha-moment & TTV budget** per role + ALL **5 mandatory SaaS lifecycle flows** (Bowling Alley Onboarding, Core Habit Loop, Contextual Expansion/Paywall, Team/Viral Handoff Invite, Churn-Prevention/Offboarding) with click budgets and Mermaid flow maps.
4. `04-screen-ux-buttons-and-states.md` ([references/ia-navigation-and-ooux.md](references/ia-navigation-and-ooux.md), [references/screen-patterns-and-components.md](references/screen-patterns-and-components.md)): **1 Primary CTA per viewport/card** budget, Verb+Object microcopy dictionary ("Было -> Стало"), destructive-action safety (Undo > nagging modal), Tables/Saved Views/Bulk Bar rules, Modal vs Slide-Over Drawer vs Full Page rules, Actionable Dashboard 3-zone formula, Notifications escalation ladder, Form Friction audit, and mandatory **5-State Completeness Matrix** (`[EMPTY]`, `[LOADING]`, `[POPULATED]`, `[ERROR]`, `[GATED]`) for every core route.
5. `05-product-ux-backlog-and-waves.md` ([references/discovery-telemetry-and-experiments.md](references/discovery-telemetry-and-experiments.md), [references/saas-deliverables-and-qa.md](references/saas-deliverables-and-qa.md)): Opportunity Solution Tree + RICE-prioritized wave roadmap (`P0 -> Wave 1 IA/Nav/Redirects -> Wave 2 Onboarding/Aha & 5 States -> Wave 3 Expansion/Paywalls/Habit Loops`) with `- [ ]` checkboxes, concrete **`object_action` Event Telemetry Spec** (10 core events + properties), and staged feature-flag rollout / rollback triggers.

### Phase 2: Independent Adversarial Product Audit (`00-PRODUCT-AUDIT.md`)
MANDATORY before building the HTML portal or modifying UI code:
- Launch a fresh read-only subagent to cross-check `01`–`05` against real codebase routes, RBAC guards, billing entitlements, and compliance rules (prompt in [references/saas-deliverables-and-qa.md](references/saas-deliverables-and-qa.md)).
- Fix every P0 blocker until `0 P0` remain (`PASS`).

### Phase 3: Offline Interactive HTML Product Portal + Owner Sign-Off
Compile `00`–`05` into a standalone offline HTML portal with visual flow diagrams, color-coded 5-state & hypothesis pills, `⌘K` search, and `localStorage` backlog tracker:
```bash
python3 ~/.claude/skills/saas-product-mba/scripts/build_saas_portal.py \
  --docs-dir docs/saas-product-mba-<YYYY-MM> \
  --title "<SaaS Name>"
```
Verify `0` console errors and `0` horizontal overflow (desktop + mobile). Present the portal and open `[ГИПОТЕЗА]` decisions to the owner before editing product code.

### Phase 4: Telemetry, Redirect & Entitlement Locks
BEFORE touching UI/navigation code:
- Lock legacy URL redirects (zero 404 on customer bookmarks).
- Lock server-side RBAC + billing entitlement checks (never hide paid/admin routes only in sidebar CSS).
- Lock grandfathering flags for existing paying accounts and wire core telemetry events.

### Phase 5: Disjoint Parallel Waves & Deterministic UX QA
Execute changes in waves via parallel subagents with **strictly disjoint file lists** (coordinator owns builds/tests between waves). After building, run BOTH executable QA tools:
1. **Static Frontend SaaS UX & Microcopy Lint:**
   ```bash
   python3 ~/.claude/skills/saas-product-mba/scripts/audit_saas_ux.py --src <frontend-src-dir>
   ```
2. **Live 2-Engine Playwright Role QA (Chromium `1440x900` + WebKit iPhone `393x852`):**
   ```bash
   node ~/.claude/skills/saas-product-mba/scripts/playwright_saas_audit.mjs \
     --base-url http://localhost:3000 \
     --routes /,/dashboard,/groups \
     --shots-dir /tmp/saas-qa-shots
   ```
   Verifies across every role: visible nav count `<= 7`, `<= 1` Primary CTA per viewport, `0` horizontal overflow, mobile touch targets `>= 44px`, `0` dead empty states without CTA, `0` console or `4xx/5xx` errors, plus visual inspection of captured screenshots with `read_file` (delete `/tmp/saas-qa-shots` when done).

Ship to production ONLY after explicit owner confirmation ("да" / "выкатывай"), rolling out behind feature flags or staged cohorts for active customers.

## Iron Gates (Never Violate)

1. **No ungrounded features or metrics:** Every module, route, price, or TTV/retention target is `[ФАКТ]` from code/analytics or `[ГИПОТЕЗА: проверить у владельца]`.
2. **No DB-table menus & no admin/billing clutter for non-admin roles:** Run Feature Audit 2x2 + OOUX ORCA first; max `5–7` primary items per role; Settings/Billing in utility zone ONLY for admin roles.
3. **No incomplete screen specs:** Every key screen MUST define all 5 states (`[EMPTY]`, `[LOADING]`, `[POPULATED]`, `[ERROR]`, `[GATED]`), container type (Inline/Drawer/Modal/Page), and `<= 1` Primary CTA.
4. **No product code edits before `00-PRODUCT-AUDIT.md` (`0 P0`), HTML portal sign-off, and Redirect/RBAC/Telemetry locks.**
5. **No silent prod deploy:** Require `audit_saas_ux.py` + `playwright_saas_audit.mjs` (Chromium + WebKit) + screenshot review + explicit owner approval.

## Anti-Rationalization Table

| Excuse | Reality |
|---|---|
| "Сделаю 3 коротких блока в одном файле, зачем 6 документов" | One flat doc drops Feature Audit 2x2, OOUX, 4 of 5 lifecycle flows, 5-state specs, and event telemetry. Modular `01`–`05` + `build_saas_portal.py` delivers an interactive portal in minutes. |
| "Добавлю в меню методиста 'Настройки и оплата', пусть будет под рукой" | Non-admin roles must never see Billing/Settings in primary navigation. Utility controls live in profile/footer ONLY for authorized admin roles. |
| "Нарисуем 10-шаговый тур со стрелками, и онбординг заработает" | Tooltip tours are dismissed in 3 seconds and fail to cut TTV. Use Bowling Alley straight-line onboarding: demo sandbox / 1-click import + 3-step checklist to Aha-moment. |
| "Починим только 'Нет данных', остальные состояния очевидны" | Unspecified Error and Plan-Gated states regress into raw `Ошибка 500` / `403` screens that kill activation and lose expansion MRR. Design all 5 states upfront. |
| "Запихнём редактирование карточки в модалку, так быстрее" | Complex forms inside modals lose scroll context and spawn nested modals. Follow the container rule: Inline (1 field) -> Slide-Over Drawer (quick edit) -> Full Page/Wizard (complex). |
| "Поставим на главную 12 графиков, будет солидный дашборд" | Vanity dashboards cause paralysis. Use the 3-zone Actionable Home formula: 3–4 clickable KPIs + Action Queue ("Требует внимания") + 1 Primary CTA. |
| "Спрячем платный раздел из сайдбара, этого хватит" | Sidebar-only hiding leaves URLs/APIs exposed and hides upgrade value. Enforce server-side entitlements AND render contextual soft paywalls. |

## Red Flags (Stop Immediately)

- Proposing `> 7` top-level sidebar items, naming items after SQL tables, or skipping the Feature Audit 2x2 kill list.
- Showing Settings/Billing in primary nav for non-admin roles or nesting modals inside modals.
- Using generic CTA labels ("Отправить", "Сохранить", "Далее", "Подробнее", "Ок") or 2+ filled Primary buttons side-by-side.
- Designing onboarding around a 7+ step tooltip tour instead of direct Time-to-Value.
- Editing frontend/billing code before `00-PRODUCT-AUDIT.md` (`0 P0`), before locking legacy redirects, or without `object_action` event telemetry.

## Reference Files & Tools

- [references/ia-navigation-and-ooux.md](references/ia-navigation-and-ooux.md): OOUX ORCA, role-based IA (`<= 7` items), button hierarchy, Verb+Object microcopy, 5-State Completeness Matrix, form friction rules.
- [references/screen-patterns-and-components.md](references/screen-patterns-and-components.md): Navigation topology, B2B tables & saved views, Modals vs Drawers vs Pages, Actionable Dashboards, Notifications ladder, Multi-tenant & Mobile B2B patterns.
- [references/plg-flows-and-retention.md](references/plg-flows-and-retention.md): Aha-moment & TTV engineering, Bowling Alley onboarding, all 5 SaaS lifecycle flows (Activation, Habit, Expansion/Paywall, Team Viral, Churn Prevention).
- [references/saas-metrics-and-pricing.md](references/saas-metrics-and-pricing.md): SaaS unit economics (MRR/ARR/ARPA/NRR/CAC Payback), Value Metric selection, Good/Better/Best packaging, Trial vs Sandbox matrix, RF B2B billing/compliance.
- [references/discovery-telemetry-and-experiments.md](references/discovery-telemetry-and-experiments.md): Intercom Feature Audit 2x2, Opportunity Solution Tree, RICE prioritization, `object_action` Event Telemetry Spec, Feature-Flag rollout & rollback criteria.
- [references/saas-deliverables-and-qa.md](references/saas-deliverables-and-qa.md): Schema for `00`–`05`, adversarial product auditor prompt, static + Playwright live role QA, staged rollout checklist.
- `scripts/build_saas_portal.py`: Offline HTML Product Portal generator with visual SVG/CSS flowchart renderer (Python 3 stdlib).
- `scripts/audit_saas_ux.py`: Static frontend SaaS UX, microcopy, empty-state, and accessibility linter (Python 3 stdlib).
- `scripts/playwright_saas_audit.mjs`: Live 2-engine (Chromium + WebKit iPhone) SaaS route, nav-count, CTA-budget, touch-target, empty-state, and screenshot auditor.
- Related skills: `mba-business-audit`, `interface-design`, `modern-web-guidance`, `humanizer-ru`, `ru-text`.
