# SaaS Product MBA Deliverables, Adversarial Audit & Deterministic UX QA

Store all deliverables inside `docs/saas-product-mba-<YYYY-MM>/` in the target project repo so `scripts/build_saas_portal.py` compiles them into a standalone offline Product Strategy & UX Portal.

## 1. Required 6-Document Package (`00`–`05`)

1. **`01-saas-metrics-pricing-model.md`**
   - `## 1. Executive Summary, главные утечки и открытые [ГИПОТЕЗА]`
   - `## 2. Воронка активации, Retention и North Star`
   - `## 3. Юнит-экономика по тарифам (ARPA, COGS, Gross Margin, CAC, LTV, NRR)`
   - `## 4. Value Metric, линейка Good/Better/Best и модель входа (Trial/Sandbox)`
   - `## 5. Биллинг РФ, дедушкина оговорка и комплаенс (152-ФЗ, 54-ФЗ, ЭДО, НДС)`
2. **`02-roles-ooux-and-ia-map.md`**
   - `## 1. Матрица ролей, целей и прав (RBAC x Jobs)`
   - `## 2. OOUX-модель (ORCA: Объекты, Связи, CTA, Атрибуты)`
   - `## 3. Пересборка меню и навигации ("Было -> Стало" по каждой роли, <= 5–7 пунктов)`
   - `## 4. Чистая карта URL, вкладок и редиректов старых маршрутов`
3. **`03-user-journeys-and-plg-flows.md`**
   - `## 1. Карта Aha-Moment и бюджет TTV по ролям`
   - `## 2. Flow 1: Activation & Bowling Alley Onboarding` (Mermaid + чек-лист 3–4 шага)
   - `## 3. Flow 2: Core Habit Loop (D7 / D30 Retention)`
   - `## 4. Flow 3: Contextual Expansion & Paywalls (PQL -> NRR)`
   - `## 5. Flow 4: Team / Multi-Role Viral Handoff Loop`
   - `## 6. Flow 5: Churn Prevention & Offboarding`
4. **`04-screen-ux-buttons-and-states.md`**
   - `## 1. Иерархия кнопок (<= 1 Primary CTA) и защита деструктивных действий`
   - `## 2. Словарь микрокопирайта кнопок и уведомлений ("Было -> Стало")`
   - `## 3. Матрица полноты 5 состояний (`[EMPTY]`, `[LOADING]`, `[POPULATED]`, `[ERROR]`, `[GATED]`) по ключевым экранам`
   - `## 4. Аудит трения форм и таблиц (дефолты, валидация, стресс-данные)`
5. **`05-product-ux-backlog-and-waves.md`**
   - `## 1. ICE/RICE-приоритизация и волны внедрения` (`### P0`, `### Волна 1: Меню, IA и редиректы`, `### Волна 2: Онбординг, Aha и 5 состояний`, `### Волна 3: Paywalls, Habit Loop и Retention` с чекбоксами `- [ ] ...`)
   - `## 2. План продуктовой аналитики и событий (Event Telemetry Spec)`: table of exact event names, triggers, required properties, and how TTV/Activation/NRR are computed.
   - `## 3. План поэтапной выкатки (Feature Flags, A/B когорты, критерии отката)`
6. **`00-PRODUCT-AUDIT.md`** (Phase 2: Independent Adversarial Audit)

---

## 2. Phase 2 Adversarial Product Auditor Prompt Template

Launch a **fresh read-only subagent** that did NOT author `01`–`05`. Give it paths to `01`–`05` plus the actual codebase routes, navigation files, RBAC guards, and billing/entitlement files:

> "Ты независимый жёсткий продуктовый и UX-аудитор SaaS. Ты НЕ писал `01`–`05` и не должен их защищать. Сверь каждый пункт `01`–`05` с реальным кодом маршрутов, RBAC, биллинга и законов РФ (152-ФЗ, 54-ФЗ, 38-ФЗ, НК РФ).
> Выяви все:
> 1. **P0-блокеры**: выдуманные модули/метрики/тарифы без пометки `[ГИПОТЕЗА]`, пункты меню > 7 или настройки/биллинг в основном меню не-админ ролей, сломанные старые URL без редиректа, дыры в серверных проверках прав/лимитов (скрыто только на фронте), экраны без всех 5 состояний (`[EMPTY]`, `[LOADING]`, `[POPULATED]`, `[ERROR]`, `[GATED]`), забытая дедушкина оговорка для текущих клиентов, противоречия между документами.
> 2. **P1-пробелы**: пропущенный любой из 5 продуктовых флоу (Activation/Habit/Paywall/Viral/Churn), слабые кнопки ('Отправить'/'Сохранить'/'Подробнее'), отсутствие Event Telemetry Spec, длинные тире `—` и канцелярит.
> Выдай реестр с точными цитатами, ссылкой на код и правкой."

Fix every P0 until `0 P0` remain and mark `00-PRODUCT-AUDIT.md` as `PASS (0 P0)`.

---

## 3. Phase 3: Offline Interactive HTML Product Portal

Generate `index.html` inside `docs/saas-product-mba-<YYYY-MM>/`:

```bash
python3 ~/.claude/skills/saas-product-mba/scripts/build_saas_portal.py \
  --docs-dir docs/saas-product-mba-<YYYY-MM> \
  --title "<Название SaaS>" \
  --subtitle "<Домен / Версия · ДД.ММ.ГГГГ>"
```

Verify `0` console errors and `0` horizontal overflow in desktop (`1440x900`) and mobile (`393x852`), then present the portal + open `[ГИПОТЕЗА]` list to the owner for sign-off.

---

## 4. Phase 5: Deterministic Frontend UX & Live App QA Gates

### Gate A: Static Frontend UX & Microcopy Lint (`scripts/audit_saas_ux.py`)
Run on the frontend source directory (`src/`, `app/`, `components/`, `pages/`) after wave edits:

```bash
python3 ~/.claude/skills/saas-product-mba/scripts/audit_saas_ux.py \
  --src src \
  --max-nav-items 7
```

Checks automatically:
- Generic weak button labels (`Отправить`, `Сохранить`, `Далее`, `Подробнее`, `Ок`, `Нажать`, `Submit`, `Click here`) inside `<button>` / `<Button>` / CTA links.
- Dead empty-state strings (`Нет данных`, `Список пуст`, `Ничего не найдено`, `Пусто`, `No data`) in components that lack a CTA button/link nearby.
- Raw technical error leaks (`Ошибка 500`, `Ошибка 400`, `Ошибка сервера`, `Internal Server Error`, `Something went wrong`).
- Icon-only `<button>` elements missing `aria-label` / `title` / screen-reader text.
- Dead placeholder links (`href="#"` or `href="javascript:void(0)"`).
- Bloated nav arrays/lists (`> --max-nav-items` top-level items in sidebar/nav configs).
- Em-dashes `—` in UI copy strings.

### Gate B: 2-Engine Playwright Live Role QA (Mandatory Before Deploy)
Run against a staging/local build across **Chromium (`1440x900`, `1280x800`)** and **WebKit iPhone 15 (`393x852`, `isMobile: true`)** for EACH key role (Admin, Core Operator, Free/Limited User):
1. **Navigation count:** Top-level sidebar items visible `<= 7`; zero Billing/Settings items visible for non-admin roles.
2. **Primary CTA budget:** At most `1` high-contrast Primary CTA button per active viewport/modal.
3. **5-State spot check:** Verify Empty state renders helpful copy + Primary CTA (not bare "Нет данных"), Error state recovers gracefully, and Plan-Gated route shows soft upgrade paywall (and API enforces entitlement server-side with 402/403).
4. **Legacy redirects:** Every migrated legacy route resolves without 404.
5. **Layout & Touch QA:** `0` horizontal overflow (`scrollWidth <= innerWidth + 1`), mobile buttons `>= 44x44px`, `0` uncaught console errors or unexpected 4xx/5xx API calls.
6. **Visual Screenshot Inspection:** Capture screenshots of main workspace, empty state, onboarding checklist, and paywall into `/tmp/saas-qa-shots/`, inspect with `read_file`, then clean `/tmp/saas-qa-shots/`.

### Gate C: Staged Release (Only After Explicit Owner Approval)
1. Confirm telemetry events fire cleanly in staging (`signup_completed`, `role_selected`, `aha_completed`, `paywall_viewed`, `upgrade_started`).
2. Roll out navigation/pricing changes behind a feature flag (e.g., 100 % new signups or pilot cohort first; grandfather existing accounts).
3. Deploy only after explicit owner "да" / "выкатывай", verify live HTTP 200 and smoke-test login + core action.
