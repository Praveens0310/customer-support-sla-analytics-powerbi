# DAX Measures — what each one does

All measures live in [`measures.dax`](measures.dax). Paste them into Power BI
Desktop (right-click the **Fact Tickets** table → New measure). Set the number
format shown in the table below after pasting.

> **Prerequisite:** mark **Dim Date** as a date table (Table tools → Mark as
> date table → `Date` column). The time-intelligence measures (`MTD`, `YTD`,
> `SAMEPERIODLASTYEAR`, `PREVIOUSMONTH`) need a continuous daily date table;
> `dim_date.csv` covers every day from 2025-01-01 to 2026-11-30 with no gaps.

## Base measures

| Measure | Format | What it shows | Use it for |
|---|---|---|---|
| `Total Tickets` | Whole number | Tickets in the current filter context | Every KPI card and chart |
| `SLA Met Tickets` | Whole number | Tickets resolved inside their SLA target | Numerator of compliance % |
| `SLA Breached Tickets` | Whole number | Tickets that missed their SLA target | Breach counts |
| `SLA Compliance %` | % (1 decimal) | `DIVIDE([SLA Met Tickets], [Total Tickets])` | Headline KPI; by priority, agent, month |
| `SLA Breach Rate` | % (1 decimal) | `1 − SLA Compliance %` | Breach-focused views |
| `SLA Target` | % (1 decimal) | Constant 0.95 — the team's 95% target | Target line on charts |
| `Gap to SLA Target` | % (1 decimal) | Compliance minus the 95% target, in percentage points | "How far short are we?" |

## Resolution time & quality

| Measure | Format | What it shows |
|---|---|---|
| `Avg Resolution Hours` | Decimal (1) | Mean creation → resolution time |
| `Median Resolution Hours` | Decimal (1) | Median resolution time — not skewed by a few very long tickets |
| `Avg First Response Hours` | Decimal (2) | Mean time to first agent reply |
| `Avg CSAT` | Decimal (2) | Mean customer-satisfaction score (1–5) |
| `Escalation Rate` | % (1 decimal) | Share of tickets escalated to a senior agent |

## Priority — the core of the analysis

| Measure | Format | What it shows |
|---|---|---|
| `Urgent Tickets` | Whole number | Ticket count filtered to Urgent priority |
| `Urgent SLA Compliance %` | % (1 decimal) | Compliance for Urgent tickets only (≈ 61% — the problem) |
| `Low SLA Compliance %` | % (1 decimal) | Compliance for Low tickets only (≈ 97% — the contrast) |
| `Urgent SLA Breach Rate` | % (1 decimal) | Share of Urgent tickets that breached the 4-hour target |

## Time intelligence

| Measure | Format | What it shows |
|---|---|---|
| `Tickets MTD` | Whole number | Tickets from the 1st of the month to the selected date |
| `Tickets YTD` | Whole number | Tickets from 1 January to the selected date |
| `Tickets Same Period Last Year` | Whole number | Tickets in the same dates one year earlier |
| `Tickets MoM Change %` | % (1 decimal) | Volume change vs the previous month |
| `Tickets YoY Change %` | % (1 decimal) | Volume change vs the same period last year |
| `SLA Compliance YoY Change (pp)` | % (1 decimal) | Compliance change vs last year, in percentage points |
| `Running Total Tickets` | Whole number | Cumulative ticket count up to each date — line chart over `Dim Date[Date]` |

## Agent ranking

| Measure | Format | What it shows |
|---|---|---|
| `Agent Rank by Tickets` | Whole number | `RANKX` over all agents by volume (1 = most tickets) |
| `Agent Rank by SLA Compliance` | Whole number | `RANKX` over all agents by compliance (1 = best) |

`RANKX` uses `ALL('Dim Agent'[Agent Name])`, so the rank is computed across
all 12 agents even when the visual is filtered to one team or one month.

## Breach analysis

| Measure | Format | What it shows |
|---|---|---|
| `Breached Hours Over Target` | Decimal (0) | Total hours breached tickets ran past their SLA target |
| `Avg Excess Hours per Breached Ticket` | Decimal (1) | Mean overshoot per breached ticket (≈ 2.4h for Urgent) |

## Dashboard mapping (Power BI)

Suggested visuals, using the measures above:

1. **KPI cards:** `Total Tickets`, `SLA Compliance %`, `Avg Resolution Hours`,
   `SLA Breached Tickets`
2. **SLA compliance by priority** (bar chart): `SLA Compliance %` by
   `Dim Priority[Priority]`, with `SLA Target` (95%) as a constant line
3. **Volume & compliance trend** (combo chart): `Total Tickets` (columns) and
   `SLA Compliance %` (line) by `Dim Date[Month]`
4. **Agent leaderboard** (table): `Dim Agent[Agent Name]`,
   `Agent Rank by SLA Compliance`, `Total Tickets`, `SLA Compliance %`,
   `Avg Resolution Hours`, `Avg CSAT`
5. **Urgent breach deep-dive** (bar chart): `Urgent SLA Breach Rate` by
   `Dim Category[Category]`
6. **Running total** (line chart): `Running Total Tickets` over
   `Dim Date[Date]`
