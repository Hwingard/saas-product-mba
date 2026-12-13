# Product Discovery, Feature Audit 2x2, Event Telemetry & Rollout Playbook

Use this playbook inside `01-saas-metrics-pricing-model.md`, `02-roles-ooux-and-ia-map.md`, and `05-product-ux-backlog-and-waves.md` so product redesigns cut dead weight, measure real impact, and ship safely.

## 1. Intercom Feature Audit 2x2 Matrix (Before Redesigning Any Menu)

Before moving 22 sidebar items into a new layout, audit **what users actually use** (from DB usage logs, analytics, or support tickets; tag `[ГИПОТЕЗА]` if analytics is missing and instrument first!). Plot every existing feature on two axes: **% of Active Accounts Using It** vs **Usage Frequency**:

| Квадрант | Сигнал (Охват × Частота) | Управленческое решение | Где место в новом меню |
|---|---|---|---|
| **1. Core Stars (Много людей × Часто)** | `> 40 %` аккаунтов, ежедневно/еженедельно | **Инвестировать и ускорять:** сокращать клики, выводить в Primary Nav и Home Action Queue | Верхние 3–5 пунктов сайдбара |
| **2. Power / Niche Tools (Мало людей × Часто)** | `< 20 %` аккаунтов, но критично для конкретной роли (напр. админ/бухгалтер) | **Не раздувать общий интерфейс:** показать ТОЛЬКО нужной роли или упаковать в платный Pro-модуль | Ролевой хаб или платный add-on |
| **3. Periodic Critical (Много людей × Редко)** | Раз в месяц/квартал (отчёт, акты, приёмная кампания) | **Доставать по триггеру, не держать на главном экране каждый день:** напоминание + 1 клик к мастеру | Вкладка внутри хаба или сезонный блок |
| **4. Dead Weight (Мало людей × Редко)** | `< 5 %` аккаунтов, почти не открывают | **Kill / Freeze / Hide:** убрать из главного меню, перенести в настройки/архив или вывести из продукта | Удалить из Primary Nav |

Never redesign a bloated SaaS without a explicit **Kill / Demote List** in `02-roles-ooux-and-ia-map.md`: removing 8 dead items delivers more UX lift than polishing 22 items.

## 2. Opportunity Solution Tree & RICE Prioritization

Connect every UX task in `05-product-ux-backlog-and-waves.md` directly to a business outcome (Teresa Torres + Intercom RICE):

```text
Outcome (e.g. Activation Rate 22% -> 45% or NRR 92% -> 108%)
  ├── Opportunity 1: Users hit blank tables on Day 1 and quit
  │     ├── Solution A: 1-click Excel import + sample template (Wave 2)
  │     └── Solution B: Pre-populated Interactive Demo Workspace (Wave 2)
  └── Opportunity 2: Metodist cannot navigate 22 DB-table menu items
        └── Solution C: Role-based 5-hub OOUX sidebar + legacy redirects (Wave 1)
```

Score every candidate change in `05-product-ux-backlog-and-waves.md`:

| Инициатива | Целевая метрика | Reach (акк/мес) | Impact (0.25–3) | Confidence (%) | Effort (чел-дн) | RICE Score | Волна |
|---|---|---|---|---|---|---|---|
| Пример: 1-клик Excel импорт + Empty State CTA | Activation Rate / TTV | ... | 3 | 80 % | 2 | **High** | Волна 2 |

## 3. Ready-to-Implement Event Telemetry Spec (`object_action`)

Never write "подключите аналитику и замерьте TTV". Specify the EXACT event contract in `05-product-ux-backlog-and-waves.md` using strict `snake_case` `object_action` naming:

### Mandatory Global Properties (Attached to EVERY Event)
- `org_id` (tenant/organization ID)
- `user_id` & `user_role` (`director` / `operator` / `contributor` / `viewer`)
- `plan_tier` (`free` / `trial` / `start` / `pro` / `enterprise`)
- `is_demo_mode` (`true` / `false`)
- `app_version` / `feature_flag_cohort`

### Minimum Viable SaaS Event Table (10 Core Events)

| Event Name | Когда срабатывает | Ключевые свойства | Какую метрику считает |
|---|---|---|---|
| `account_signed_up` | Завершена регистрация | `signup_source`, `invite_type` | Acquisition & Cohort Start |
| `onboarding_role_selected` | Выбрана роль / цель на входе | `selected_role`, `start_mode` (`demo`/`import`/`scratch`) | Role Split & Fast-Start preference |
| `onboarding_step_completed` | Выполнен шаг чек-листа | `step_id`, `step_index`, `elapsed_sec` | Onboarding Drop-Off Funnel |
| `aha_action_completed` | Выполнено целевое Aha-действие роли | `aha_type`, `ttv_seconds`, `clicks_count` | **Activation Rate & Median TTV** |
| `core_action_completed` | Ежедневное/недельное ключевое действие | `object_type`, `action_name` | **D7 / D30 / M3 Retention & Habit Loop** |
| `empty_state_cta_clicked` | Клик по кнопке на пустом экране | `route`, `cta_action` | Empty-State Recovery Rate |
| `team_invite_sent` / `team_invite_accepted` | Приглашение коллеги и принятие | `inviter_role`, `invited_role`, `trigger_surface` | Multi-Role Viral Coefficient |
| `paywall_viewed` | Показан контекстный экран лимита / модуля | `gate_reason`, `feature_key`, `route` | Paywall Reach & PQL volume |
| `upgrade_started` / `plan_upgraded` | Переход к оплате/счёту и факт оплаты | `from_plan`, `to_plan`, `payment_rail` (`card`/`invoice_edo`), `mrr_delta` | **Free->Paid %, Expansion MRR, NRR** |
| `subscription_cancel_submitted` | Отправка формы отмены/паузы | `exit_reason`, `save_offer_accepted`, `mrr_lost` | **Churn & Save-Flow Effectiveness** |

## 4. Safe Rollout, Feature Flags & Kill Criteria

Redesigning navigation or pricing in a live B2B SaaS with active daily operators requires controlled rollout:
1. **Feature Flag by Cohort:** Enable new IA/Onboarding for 100 % of **new signups** first (`cohort = new_nav_v2`). Existing active orgs see an optional opt-in banner (`Попробовать новое меню · Можно вернуть старое`) for 14 days before full cutover.
2. **Grandfathering Guard:** Never force mid-contract price jumps or surprise lockouts on legacy paying orgs. Lock `legacy_plan_flag = true` with a clear transition date (6–12 months) or opt-in upgrade bonus.
3. **Explicit Success & Rollback Criteria (Define BEFORE Shipping):**
   - *Success threshold (14–30 days):* Activation Rate +X pp, Median TTV reduced by >= 30 %, Support tickets on "где найти X" reduced.
   - *Rollback trigger:* Spike in critical support tickets, > 1 % 4xx/5xx error rate on core routes, drop in D7 core actions > 10 % on pilot cohort.
4. **Post-Ship 7-Day Review:** Review real funnel numbers, top exit reasons, and 5 session recordings / user calls before declaring the wave closed.
