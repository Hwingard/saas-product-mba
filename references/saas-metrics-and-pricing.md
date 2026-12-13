# SaaS Metrics, Unit Economics & Value-Metric Pricing

Use this playbook inside `01-saas-metrics-pricing-model.md` to connect every UX, menu, and flow decision to recurring SaaS economics (David Skok / Bessemer / OpenView / Reforge).

## 1. Fact vs Hypothesis Discipline

Before modeling a single SaaS metric, inspect actual billing/Stripe/YooKassa/Tochka configs, tariff JSON/DB tables, active customer counts, server/LLM/support costs, and analytics exports.
- Verified in code/billing/CRM -> `[ФАКТ]`
- Estimated benchmark, target lift, or proposed new price/tier -> `[ГИПОТЕЗА: проверить у владельца]`

Collect all open `[ГИПОТЕЗА]` items in a summary table at the top of `01-saas-metrics-pricing-model.md`.

## 2. SaaS North Star & Funnel Metrics Tree

Map every UX problem directly to the exact leaky bucket in the SaaS revenue engine:

| Стадия воронки | Метрика | Формула | Здоровый бенчмарк B2B SaaS | Где течёт сейчас `[ФАКТ / ГИПОТЕЗА]` |
|---|---|---|---|---|
| Acquisition | Visitor -> Signup % | Регистрации / Визиты на продукт | 2–5 % (freemium/trial) | ... |
| Activation | Activation Rate & TTV | % дошедших до Aha-moment за 7 дней; медиана времени | >= 35–50 %; TTV <= 15 мин | ... |
| Engagement | D7 / D30 Retention | % вернувшихся к core action на 7/30 день | >= 40 % D7 / >= 25 % D30 | ... |
| Conversion | Free/Trial -> Paid % | Оплаты / Активированные аккаунты | 8–20 % (opt-in trial) | ... |
| Retention | Monthly Logo Churn | Отменившие клиенты / Активные на начало мес | <= 2–3 % SMB / <= 1 % Mid | ... |
| Expansion | **NRR (Net Revenue Retention)** | `(Start MRR + Expansion - Contraction - Churn) / Start MRR` | **>= 100 % SMB / >= 115 % B2B** | ... |

## 3. SaaS Unit Economics & COGS Reality Table

AI/LLM features and high-touch support silently destroy SaaS Gross Margin if left unpriced! Build this table per tariff:

| Тариф / План | ARPA (₽/мес) | Инфра + LLM / API COGS (₽/мес) | Поддержка / Онбординг (ч × ставка) | Gross Margin (%) | CAC (₽) | CAC Payback (мес) | LTV (₽) | LTV / CAC | Вердикт |
|---|---|---|---|---|---|---|---|---|---|
| Пример: Базовый | ... | ... | ... | Цель `>= 75 %` | ... | Цель `<= 12 мес` | ... | Цель `>= 3.0x` | ... |

### SaaS Margin & Retention Red Flags
- **Gross Margin < 70 %:** You are running a disguised agency, not a SaaS. Usually caused by manual onboarding, unbounded LLM token calls without quotas, or cheap tiers consuming engineer support hours.
- **NRR < 95 %:** Your product has a single flat price with zero natural expansion path (as clients grow, they pay the exact same amount, so every single churn directly shrinks ARR!).
- **Seat-Tax Churn:** Pure per-seat pricing encourages customers to share 1 login password across 5 staff members, breaking audit logs, blocking team viral loops, and creating painful renewal negotiations.

## 4. Choosing the Right Value Metric (Why Flat Per-Seat Often Fails)

Your **Value Metric** (what scales the price as the customer gets more value) is the #1 lever for NRR > 100 %. Evaluate all 4 models honestly:

| Модель ценообразования | Когда работает отлично | Когда убивает рост |
|---|---|---|
| **Per-Seat (за пользователя)** | Инструменты ежедневной индивидуальной работы (CRM, task tracker, IDE) | Когда в продукте много редких наблюдателей (директор, преподаватели, клиенты): все делят 1 пароль! |
| **Usage / Volume (объём)** | Прозрачная единица ценности: активные студенты, проверяемые сайты, AI-запросы, документы/мес | Если клиент боится непредсказуемого счёта в конце месяца (лечится пакетами/тирами) |
| **Tiered Features (Good/Better/Best)** | Разные сегменты по зрелости (Старт -> Бизнес -> Корпоративный) | Без привязки к объёму нет естественного апселла при росте клиента |
| **Hybrid (База за организацию + пакеты объёма + платные модули)** | **Лучший выбор для B2B SaaS в РФ:** предсказуемый чек для бюджета + бесплатные viewer-роли + рост NRR через объём и модули | Требует понятного калькулятора на странице тарифов (не сложнее 2 ползунков!) |

### Good / Better / Best Packaging Blueprint
1. **Tier 1 (Start / Entry):** Solves the core single-team job cleanly; capped by volume/projects (NOT crippled basic UX); proves value fast.
2. **Tier 2 (Pro / Recommended Anchor):** Unlocks automation, multi-role workflows, team permissions, key integrations, and higher volume caps. Target 60 %+ of revenue here.
3. **Tier 3 (Business / Enterprise):** Unlimited/high-volume caps, white-label, API/SSO, dedicated SLA, custom legal contract/ЭДО, on-boarding workshops.
4. **Paid Add-On Modules (NRR Boosters):** Specialized high-value compliance or AI modules (e.g., AI generator credits, regulatory exports, advanced analytics) sold right inside contextual in-app upgrade prompts.

## 5. Acquisition Motion Matrix (Trial vs Freemium vs Sandbox vs Demo)

Pick the motion matching your ACV (Annual Contract Value) and TTV:

| ACV / Сегмент | Лучшая модель входа | Почему |
|---|---|---|
| `< 60 000 ₽/год` (Micro/SMB) | **Reverse Trial** (14 дней Pro -> автопереход на ограниченный Free) или **14-day Opt-In Trial без карты** | Максимальная активация до оплаты, нулевой трение на входе |
| `60 000–300 000 ₽/год` (SMB / Private Org) | **Интерактивный Demo-Sandbox за 1 клик + пилот 14 дней** | ЛПР видит живой продукт за 2 минуты без созвона, затем переводит на счёт |
| `> 300 000 ₽/год` (Mid-Market / Enterprise / Гос) | **Interactive Preview + Guided Pilot с чек-листом критериев успеха** | Слишком длинный цикл согласования для голого self-serve, но живое демо ускоряет сделку в 2 раза |

## 6. RF B2B SaaS Billing, Grandfathering & Compliance Reality

Document these exact constraints in `01-saas-metrics-pricing-model.md`:
- **Dual Payment Rails:** SMB buyers expect instant card / СБП / T-Pay / SberPay with automatic 54-ФЗ receipt; B2B & educational organizations often require **annual/quarterly invoice + ЭДО (Диадок/СБИС) + акт/УПД**. Never force B2B accountants to pay by personal card!
- **VAT / Tax Clarity:** Explicitly state `без НДС` (ИП УСН п. 1 ст. 145 НК РФ) or `с НДС 5/7/22 %` on the pricing screen AND inside every in-app paywall/invoice generator.
- **Grandfathering (Дедушкина оговорка):** When restructuring tariffs, NEVER silently break existing paying customers' limits or double their bill overnight. Define explicit migration cohorts: legacy accounts keep old rates for 6–12 months OR get an incentive banner to upgrade to new features.
- **Data & Procurement Compliance:** 152-ФЗ (RF servers, DPA/operator role clarity), ст. 437 ГК РФ, and honest positioning if the product is NOT yet in the Unified Registry of Russian Software (focus commercial motion on private/commercial orgs without 44-ФЗ barriers).
