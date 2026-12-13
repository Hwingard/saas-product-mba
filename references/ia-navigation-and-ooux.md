# Information Architecture, OOUX, Buttons & 5-State Completeness

Use this playbook to design `02-roles-ooux-and-ia-map.md` and `04-screen-ux-buttons-and-states.md`. Every rule here replaces intuition and "admin-panel sprawl" with repeatable SaaS UX engineering (OOUX / NN/g / Baymard / Linear / Stripe discipline).

## 1. OOUX: ORCA Method (Stop Building DB-Table Sidebars)

Developers naturally create one sidebar item per database table (`Students`, `Groups`, `Schedules`, `Dictionaries`, `Documents`, `Logs`, `Templates`, `Settings`...). Users do NOT think in SQL tables; they think in **real-world Objects** and **Jobs**.

Before drawing any navigation menu, build the **ORCA Matrix** in `02-roles-ooux-and-ia-map.md`:

| Object (Сущность) | Relationships (С чем связана) | Core CTAs (Действия по ролям) | Key Attributes (Что показывать в карточке/списке) |
|---|---|---|---|
| Пример: Группа | Студенты, Расписание, Куратор, Документы | Создать, Импортировать из Excel, Сформировать ведомость | Название, курс, кол-во студентов, статус набора |

### OOUX Anti-Patterns to Eliminate
- **Masked Objects:** Same object called "Заявка" in one screen, "Лид" in another, "Абитуриент" in a third. Pick ONE canonical domain noun per object across UI, docs, and URLs.
- **Isolated Objects:** Viewing a "Студент" without seeing/clicking their linked "Группа" or "Справки" directly inside their detail view (forces users to bounce across 4 sidebar tabs!).
- **Broken Objects (3 places for 1 entity):** Creating a student in one menu, editing them in a second, and exporting them in a third. Keep all lifecycle actions on the object's canonical workspace.

## 2. Role-Based Navigation & Menu Rules

Build a separate navigation tree for EVERY user role (`Admin/Owner`, `Core Operator`, `Contributor`, `Viewer/End-User`).

### Hard Navigation Rules
1. **5–7 Primary Items Maximum per Role:** Human working memory (Miller's Law) and choice latency (Hick's Law) break down above 7 top-level items. If you have 22 items, consolidate into 4–6 job-oriented hubs with sub-tabs inside each hub.
2. **Primary vs Utility Zone Split (Progressive Disclosure):**
   - **Primary Sidebar (top):** Daily & weekly core job hubs ONLY.
   - **Utility Zone (bottom footer or avatar menu):** Settings, Team/Roles, Billing/Plan, API/Integrations, Audit Logs, Help/Changelog.
   - **Strict RBAC Visibility:** Non-admin roles MUST NEVER see Billing, Organization Settings, or Role Management in their sidebar.
3. **Role-Specific Home Screen:** Do NOT dump every role on the same generic dashboard.
   - Executive/Director -> KPI health, exceptions, approvals waiting on them.
   - Daily Operator (e.g., Metodist / SEO Manager) -> "Сегодня / В работе": prioritized action queue + 1–2 quick creation triggers.
   - Contributor/Student -> Only their personal tasks, schedule, and status.
4. **Global Command / Search (`⌘K`):** For power users managing 100+ entities, provide instant jump-to-object search so collapsing 22 menu items into 5 hubs makes power users FASTER, not slower.
5. **Legacy Redirect Guarantee:** Map every old route (`/old-table-page`) -> new canonical route (`/hub/tab`) with 301/client redirect so bookmarks and emailed links never 404.

## 3. Button Hierarchy & Action Microcopy (NN/g + Baymard)

Every button on screen competes for visual attention. Enforce a strict 4-tier visual budget:

| Tier | Style | Budget per Viewport / Modal | When to Use |
|---|---|---|---|
| **Primary (Filled Accent)** | High-contrast solid fill | **MAX 1** per screen / active card / modal | The single most important forward action (`Сформировать приказ`, `Запустить аудит`, `Перейти на Pro`) |
| **Secondary (Outline / Tinted)** | Subtle border or soft surface | 1–2 max next to Primary | Useful alternative (`Скачать Excel`, `Посмотреть демо`, `Сохранить черновик`) |
| **Tertiary / Ghost** | Text link or icon+label | As needed in toolbars/rows | Low-frequency utilities (`Фильтры`, `История`, `Подробнее в справке`) |
| **Destructive (Danger Red)** | Red text or red fill inside confirm only | Never placed next to Primary with equal weight | Delete, revoke access, cancel subscription |

### Verb + Object Microcopy Dictionary ("Было -> Стало")
Never ship ambiguous one-word buttons. Users scan buttons without reading the paragraph above them!

| Запрещено (слабый CTA) | Замена (глагол + объект / результат) |
|---|---|
| `Отправить` / `Ок` / `Готово` | `Сформировать справку`, `Отправить счёт на почту`, `Сохранить расписание` |
| `Добавить` / `Создать` | `Добавить группу`, `Создать новый проект`, `Импортировать из Excel` |
| `Подробнее` / `Перейти` | `Открыть карточку студента`, `Посмотреть отчёт по ошибкам` |
| `Удалить` (без уточнения) | `Удалить группу (архив 30 дней)` / `Отозвать доступ` |
| `Нет` / `Отмена` в модалке удаления | `Оставить группу` (слева) + `Удалить навсегда` (справа) |

### Destructive Action Safety Rules
- **Reversible actions (archive, move, dismiss):** Execute immediately + show a 5–8 second **Undo toast** (`Группа перемещена в архив · Отменить`). Do NOT interrupt users with "Вы уверены?" modals for reversible actions.
- **Irreversible high-impact actions (delete workspace, purge data, cancel paid plan):** Require an explicit confirmation modal naming the exact consequence + typed confirmation string only for catastrophic wipes.

## 4. Form Friction Audit (Every Form & Onboarding Step)

Audit every form in `04-screen-ux-buttons-and-states.md`:
- Cut every optional field from creation/signup flows (move optional metadata to profile/edit later).
- Use **smart defaults** (current academic year, user's timezone/city, standard VAT/no-VAT preset).
- Provide **inline real-time validation** on blur (never wipe the whole form on submit error; preserve entered values).
- Group > 6 fields into 2–3 logical steps with clear progress indicator and **Save Draft** support.
- Mark optional fields (`необязательно`) rather than plastering red `*` on every required field.

## 5. Mandatory 5-State Completeness Matrix (Every Core Screen)

A screen specification is **INCOMPLETE** if it only describes the happy populated state. In `04-screen-ux-buttons-and-states.md`, fill this 5-state table for EVERY core route:

| Экран / Маршрут | 1. `[EMPTY]` Пустое состояние | 2. `[LOADING]` Загрузка | 3. `[POPULATED]` Рабочий вид | 4. `[ERROR]` Ошибка / Сбой | 5. `[GATED]` Нет прав / Лимит тарифа |
|---|---|---|---|---|---|
| Пример: `/groups` | Заголовок пользы + Primary CTA `Импортировать из Excel` + Secondary `Открыть демо-данные` (НИКАКИХ "Нет данных") | Skeleton таблицы 6 строк без прыжка вёрстки (`CLS = 0`) | Поиск, 2 быстрых фильтра, таблица с inline-действиями, 1 Primary CTA сверху | Понятная причина (`Не удалось загрузить группы: проверьте сеть`) + кнопка `Повторить` | Для тарифа Старт: мягкий баннер `Лимит 3 группы исчерпан` + CTA `Открыть безлимит на Pro` |

### Rules for Each State
1. **`[EMPTY]`:** Zero dead "Нет данных" / "Список пуст" screens. Always answer: (a) what will appear here and why it pays off, (b) 1 immediate Primary CTA to create/import the first item, (c) optional "Загрузить пример / шаблон" to eliminate blank-page paralysis.
2. **`[LOADING]`:** Skeletons matching exact final layout dimensions (`CLS = 0`), button loading spinner + disabled state to prevent double-submit.
3. **`[POPULATED]`:** Test BOTH sparse data (1–2 rows) AND realistic stress data (500 rows, long 90-char Russian titles, missing avatars).
4. **`[ERROR]`:** Never display raw `400/500/NetworkError/stacktrace`. Explain what happened in plain Russian, keep user input intact, give 1 concrete recovery button (`Повторить`, `Скачать черновик`, `Написать в поддержку с кодом #ID`).
5. **`[GATED]` (RBAC or Billing Limit):**
   - *Role-restricted:* Either hide in nav (for totally irrelevant admin tools) OR show clear message (`Доступно директору организации`) + button `Запросить доступ` instead of raw `403`.
   - *Plan-gated (Upgrade Opportunity!):* Show what the feature does (blurred preview or live sample), exact limit reached, and 1 contextual CTA (`Включить модуль ФИС ФРДО`, `Сравнить тарифы`).
