# SaaS Screen Patterns, Navigation Topology & Component Engineering

Use this playbook alongside `ia-navigation-and-ooux.md` when designing `02-roles-ooux-and-ia-map.md` and `04-screen-ux-buttons-and-states.md`. Every pattern below resolves the concrete day-to-day UI architecture decisions that make or break B2B SaaS usability.

## 1. Navigation Topology Decision Matrix

Choose navigation layout by product complexity and role frequency, never by aesthetic whim:

| Продуктовый профиль | Лучшая навигация | Как устроен второй уровень | Когда ломается |
|---|---|---|---|
| **3–5 разделов, фокус на 1–2 экранах** (простой трекер, калькулятор, мини-SaaS) | **Top Bar** (горизонтальная шапка) | Выпадающие подпункты или горизонтальные вкладки на странице | При росте до 7+ разделов пункты переносятся в 2 строки |
| **5–7 хабов, мульти-ролевой B2B SaaS** (ERP/LMS/SEO-пульт/биллинг) | **Left Sidebar (240–260px, сворачиваемый в Rail 64px)** | Вкладки (Tabs) внутри хаба + Breadcrumbs вглубь карточки объекта | Когда в сайдбар сваливают 15–25 таблиц БД и настройки для всех ролей |
| **Мульти-тенант (несколько организаций / проектов / сайтов)** | **Workspace / Org Switcher** в самом верху сайдбара | Переключает весь контекст данных + отдельный блок "Настройки организации" внизу | Когда выбор проекта спрятан внутри фильтров отдельных страниц |
| **Мобильный сценарий (директор / согласующий на iPhone 393px)** | **Bottom Tab Bar (3–4 главных действия) + Drawer** для редкого | Крупные карточки задач с 1 действием (`Согласовать`, `Открыть PDF`) | Когда на мобильном сжимают 8-колоночную таблицу в микроскопический скролл |

### Multi-Tenant & Role Boundary Rules
- **Workspace / Org Settings != Personal Profile:** Never mix "Реквизиты ООО / Тариф / Сотрудники" (bottom utility block, admin only) with "Мой пароль / Уведомления / Выйти" (user avatar popover, every role).
- **Impersonation / Role Preview ("Посмотреть глазами роли"):** In multi-role SaaS (Director / Operator / Teacher / Client), include an explicit high-contrast top ribbon when an admin previews or impersonates another role (`Режим просмотра: Преподаватель · Вернуться в Админ`).

## 2. B2B Data Tables & Lists (80 % of Every SaaS Screen)

Most B2B SaaS users live inside tables. Stop building 14-column Excel dumps with 9 filter dropdowns above them.

### Table Architecture Rules
1. **Column Budget:** Show `5–7` highest-decision columns by default; tuck secondary attributes into the Detail Drawer or an optional "Настроить колонки" popover. Right-align numbers with `font-variant-numeric: tabular-nums`.
2. **Search + Smart Filter Chips + Saved Views:**
   - Top toolbar: `[Instant Search]` + `2–3` most common filters (Status, Group/Project, Period) + `[+ Фильтр]` popover for rare filters + **Saved Views tabs** (`Все`, `Требуют внимания (4)`, `Черновики`, `Архив`) instead of 8 permanently open dropdowns.
3. **Row Interaction Pattern:**
   - Clicking a row opens either a **Slide-Over Drawer** (quick inspect/edit while keeping list context) or a **Full Object Page** (complex multi-tab workspace). Pick ONE consistent rule per entity.
   - Put at most `1–2` inline icon/text actions on row hover + `...` overflow menu for secondary/destructive actions.
4. **Bulk Actions Bar:** Never permanently occupy screen space with disabled bulk buttons. Show a floating/sticky **Bulk Action Bar** ONLY when `>= 1` checkboxes are selected (`Выбрано: 4 · Назначить группу · Скачать PDF · В архив`).
5. **Stress-Test Data:** Every table layout must survive: (a) 0 rows (`[EMPTY]` with CTA), (b) 1 row, (c) 500+ rows with pagination/virtualization, (d) 85-character Russian names/orgs without breaking alignment.
6. **Responsive Mobile (< 768px):** Transform wide tables into stacked key-value cards (`@container` or card list) prioritizing Title + Status Badge + Primary Action.

## 3. Modals vs Slide-Over Drawers vs Inline Edit vs Full Page

Never guess which container to use. Follow this exact engineering table:

| Задача пользователя | Правильный контейнер | Почему | Запрещено |
|---|---|---|---|
| Изменить статус, название, тег, 1 число | **Inline Edit / Popover** | 0 лишних переходов, мгновенный автосейв + Undo | Открывать модалку ради смены статуса |
| Быстрый просмотр или редактирование карточки (3–7 полей) с сохранением контекста списка | **Slide-Over Drawer (справа, 480–640px)** | Видно таблицу слева, удобно перелистывать записи | Закрывать весь экран модалкой и терять скролл списка |
| Необратимое подтверждение, короткий фокусный выбор (1–3 поля), контекстный Paywall | **Modal Dialog (макс. 480–560px)** | Жёсткий фокус внимания на одном решении | **Вложенные модалки (Modal inside Modal)**: категорически запрещено! |
| Сложное создание объекта (8+ полей), редактор документа, мастер настройки/импорта | **Full Page или Multi-Step Wizard** | Нужны URL, история браузера, сохранение черновика и пространство | Запихивать 15 полей и таблицу внутрь узкой модалки |

## 4. Actionable Dashboards (Kill the "12-Chart Cockpit" Trap)

A SaaS Home screen is NOT a BI museum. Users open Home to answer two questions in 5 seconds: **"Всё ли в порядке?"** and **"Что мне сделать прямо сейчас?"**

### The 3-Zone Actionable Home Formula
1. **Zone 1: Top 3–4 Decision KPIs (NOT 10 vanity counters):**
   - Each KPI card shows: Metric Name + Current Value (`tabular-nums`) + Period Delta (`+12 % к прошлой неделе`) + **Direct Click-Through** to the filtered list behind that number!
   - If a number does not change any user decision this week, remove it from Home.
2. **Zone 2: Prioritized Action Queue ("Требует внимания сегодня"):**
   - Concrete, actionable items sorted by urgency (`3 приказа ждут подписи`, `2 сайта просели в поиске`, `Оплата тарифа через 4 дня`), each with a 1-click button straight to resolution.
3. **Zone 3: 1 Primary Quick Action (+ Onboarding Checklist if not yet activated):**
   - Keep hero/top area clean: maximum 1 Primary CTA button (`Создать документ`, `Добавить проект`) and 1 Secondary (`Импорт из Excel`).

## 5. Notifications, Toasts, Banners & Inbox Escalation Ladder

Stop turning every event into a modal popup or red badge spam:

| Уровень важности | Компонент | Длительность / Закрытие | Пример |
|---|---|---|---|
| **Успех / Undo** (обратимое фоновое действие) | **Toast** (внизу справа, 4–6 сек) | Исчезает сам; кнопка `Отменить` для удалений/архива | `Группа перенесена в архив · Отменить` |
| **Локальное предупреждение / лимит раздела** | **Inline Banner** внутри экрана | Остаётся до решения или закрытия | `Использовано 48 из 50 лимитов тарифа · Увеличить лимит` |
| **Системный блокер / сбой оплаты / демо-режим** | **Top Sticky Bar** (1 строка поверх приложения) | Не закрывается до устранения проблемы | `Оплата не прошла: доступ сохранится 3 дня · Обновить карту` |
| **Асинхронное событие, требующее действия** | **Notification Inbox (колокольчик)** + Telegram/Email | Только события с прямым переходом к действию | `Директор оставил комментарий к приказу #14 · Открыть` |

## 6. Keyboard, Speed & Power-User Ergonomics

Daily operators spend 4–8 hours inside your SaaS. Optimize for repeat speed:
- Global Command Palette (`⌘K` / `Ctrl+K`) to jump to any object, route, or quick action.
- Consistent `Enter` to submit / `Esc` to close drawer or modal (prompt before discarding unsaved edits!).
- Optimistic UI updates for lightweight toggles/status changes (instant visual feedback, roll back cleanly with toast on server failure).
- Touch targets `>= 44x44px` on mobile/tablet (`<= 768px`), visible `:focus-visible` keyboard focus rings on every interactive control.
