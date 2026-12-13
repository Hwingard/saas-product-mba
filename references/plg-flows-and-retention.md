# PLG User Journeys, Onboarding to Aha-Moment & Retention Loops

Use this playbook to build `03-user-journeys-and-plg-flows.md` (grounded in Reforge PLG, Wes Bush's Bowling Alley Framework, Intercom on Onboarding, and B2B SaaS Retention engineering).

## 1. Engineering the Aha-Moment & Time-to-Value (TTV)

Users do NOT churn because your feature list is too short. They churn on Day 1–3 because they never reach their **Aha-moment**: the exact instant they experience real tangible value in their own workflow.

Define a **measurable Aha-moment** and **TTV click/minute budget** for EACH core role:

| Роль | Aha-Moment (измеримое событие) | Целевой TTV | Макс. кликов от входа | Главный барьер сейчас |
|---|---|---|---|---|
| Пример: Методист | Сформирован и скачан первый приказ / расписание | `<= 10 мин` `[ГИПОТЕЗА]` | `<= 6 кликов` | Ручной ввод 30 студентов вместо импорта Excel |
| Пример: Владелец сайта (SEO) | Получен аудит своего домена с планом исправлений | `<= 3 мин` `[ГИПОТЕЗА]` | `<= 3 клика` | Требование привязать 4 API-ключа до первого показа |

### Straight-Line Onboarding (Bowling Alley Framework)
1. **Eliminate every non-essential step before Aha:** Move company legal requisites, avatar upload, billing card, and advanced permissions AFTER the user gets their first win.
2. **Green / Yellow / Red Step Audit:**
   - *Green (Keep):* Strictly required to produce the Aha-moment.
   - *Yellow (Defer):* Useful later; move to post-Aha checklist or settings.
   - *Red (Kill):* Vanity questions, email re-typing, 12-step tooltip tours ("Вот кнопка меню, вот колокольчик..."). **BAN long tooltip tours.**
3. **2 Fast-Start Lanes on First Login:**
   - **Lane A (Real Data Fast Import):** 1-click CSV/Excel upload, URL scan, or template picker.
   - **Lane B (Interactive Sandbox / Demo Workspace):** Pre-populated realistic workspace with a persistent top ribbon (`Вы в демо-режиме · Перенести свои данные`) so buyers experience value in 30 seconds without typing a single row!
4. **Zeigarnik Onboarding Checklist (3–4 Steps Max):**
   - Step 1 is pre-checked (`✓ Аккаунт создан`) to trigger completion momentum.
   - Steps 2–4 lead straight to the Aha-moment, each with a direct jump button and estimated time (`2 мин`).
   - Checklist dismisses automatically once Aha is completed.
5. **Bumpers (In-App + Lifecycle Triggers):**
   - If user drops mid-onboarding -> send 1 helpful trigger (email/Telegram/Max) pointing directly to the unfinished step with a 1-click deep link, NOT generic "Мы скучаем!".

## 2. All 5 Mandatory SaaS Lifecycle Flows

Never stop at onboarding. Document ALL 5 flows in `03-user-journeys-and-plg-flows.md` with Mermaid diagrams and explicit failure/recovery paths:

### Flow 1: Activation Flow (Signup -> Role Setup -> First Aha-Moment)
- Entry point (site CTA / invite link) -> minimal 1–2 field signup -> Role/Goal selection (shapes sidebar & home!) -> Fast-Start (Import vs Demo) -> Aha-moment achieved -> clear celebration + immediate Next Best Action.
- **Anti-pattern:** Asking for INN/KPP, full staff roster, and contract scan before showing the product.

### Flow 2: Core Habit Loop (Day 2 -> Day 30 Retention)
Why does the user open the app again next Monday without being nagged?
- **External / Internal Trigger:** Weekly digest in Telegram/email with real anomalies ("3 просроченных документа", "2 страницы выпали из Топ-10"), calendar deadline, or colleague tag.
- **Core Action:** Complete the recurring job in <= 3 clicks straight from the notification deep link.
- **Tangible Reward:** Ready PDF/report, closed compliance risk, visible KPI progress.
- **Stored Investment:** Templates, historical metrics, student/client records, team comments that increase switching cost naturally over time.

### Flow 3: Contextual Expansion & Paywall Flow (PQL -> Paid -> Expansion NRR)
- **Define PQL (Product-Qualified Lead) signals:** Exact usage thresholds proving the account gets value (e.g., > 50 students added, 3 team members active, 2nd audit run, export button clicked).
- **Soft Contextual Paywalls:** Show upgrade prompts AT THE MOMENT OF INTENT (when clicking an advanced module, hitting a record/seat limit, or exporting a branded white-label PDF), never via random popups on login.
- **Paywall Anatomy:** (1) Clear benefit unlocked in money/time, (2) Exact plan/add-on price (with transparent VAT/no-VAT status), (3) Two low-friction paths: instant online payment (card/СБП/54-ФЗ) OR 1-click "Выставить счёт по ЭДО / реквизитам" for Russian B2B procurement!
- **Annual Prepay Nudge:** Offer 15–20 % discount for annual invoice right after the 2nd successful monthly cycle (locks in cash flow and cuts logo churn in half).

### Flow 4: Team / Multi-Role Viral Handoff Loop
B2B SaaS sticks when 2+ roles depend on it (single-user accounts churn 3x faster).
- Identify **natural handoff moments** where Role A already shares work with Role B:
  - Metodist generates report -> `Отправить директору на согласование` (creates Director viewer seat in 1 click).
  - SEO agency builds monthly report -> `Поделиться живой ссылкой с клиентом` (client sees branded portal).
  - Admin assigns tasks -> `Пригласить преподавателя по ссылке` (zero-friction join straight to their filtered workspace).
- Ensure your Value Metric does NOT punish inviting light viewers/collaborators (see `references/saas-metrics-and-pricing.md`).

### Flow 5: Churn-Prevention & Offboarding Flow
- **Early Health-Score Alerts:** Track leading indicators BEFORE renewal (`0` logins in 14 days, core habit dropped > 50 %, failed payment, unresolved support ticket > 48h). Trigger proactive outreach or automated check-in.
- **Cancellation / Downgrade Flow (Never Dark-Pattern Trap!):**
  1. Honest 1-click exit reason picker (Too expensive / Missing feature X / Switched to competitor / Seasonal pause / Too complex).
  2. Tailored save option based on reason (e.g., seasonal pause for summer break in colleges, downgrade to archive/lite tier, 15-min onboarding call if "too complex").
  3. Clean confirmation + easy data export (CSV/PDF) so departing users leave with trust and remain eligible to return.

## 3. Mermaid Blueprint Template for Each Flow

Include a clean Mermaid flowchart (`flowchart LR` or `flowchart TD`) for each of the 5 flows, explicitly marking decision points, time/click targets, and `[GATED]` / `[ERROR]` exits:

```mermaid
flowchart LR
    A["Signup (Email / Telegram)"] --> B{"Role Selected?"}
    B -->|Operator| C["Fast Start: Excel Import or Demo"]
    B -->|Director| D["KPI Overview + Invite Operator CTA"]
    C --> E["Checklist Step 1..3 (<= 10 min)"]
    E --> F["Aha-Moment: 1st Document Exported"]
    F --> G{"Hit Plan Limit?"}
    G -->|No| H["Core Habit Loop + Weekly Trigger"]
    G -->|Yes| I["Soft Paywall: Card or B2B Invoice"]
```
