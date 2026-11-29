# Customer Support SLA Analytics — Power BI Dashboard (DAX)

Why does SLA compliance collapse for **Urgent** tickets — and what should the
support team fix? A Power BI project built on 8,200 support tickets
(Jan 2025 – Nov 2026), with a full DAX measures library and a star-schema
data model. A live interactive demo of the same analysis is in `app.py`
(Streamlit).

> **Live demo:** https://customer-support-sla-analytics-powerbi.streamlit.app/

## The problem

A support team promises a 95% SLA compliance target. Overall it hits 84.9% —
and the shortfall is not spread evenly. Compliance by priority:

| Priority | SLA target | Tickets | SLA compliance | Avg resolution |
|----------|-----------|---------|----------------|----------------|
| Low      | 72 h      | 2,468   | **97.4%**      | 25.1 h         |
| Medium   | 24 h      | 2,932   | **89.6%**      | 13.5 h         |
| High     | 8 h       | 1,754   | **73.9%**      | 6.5 h          |
| Urgent   | 4 h       | 1,046   | **60.8%**      | 4.1 h          |

Urgent tickets are only 12.8% of volume but **33.2% of all breaches**. The
average Urgent ticket takes 4.1 hours against a 4-hour target — the *typical*
Urgent ticket is already late, and breached Urgent tickets overshoot by 2.4
hours on average.

## What the analysis found

1. **The target, not the team, is the main problem.** The Urgent target is
   18× tighter than the Low target, but resolution is only ~6× faster.
   Compliance falls monotonically as the target tightens.
2. **When a ticket arrives matters.** Breach rates run higher outside business
   hours (19.5% vs 14.3%) and on weekends (18.9% vs 14.2%). Urgent tickets
   raised after hours sit in the queue overnight.
3. **Category is not the driver.** Urgent breach rates are similar across
   categories (35–42%) — no single category explains the breaches.
4. **Agents differ more than the ticket mix does.** Agent compliance spans
   81%–92% on similar mixes — a coaching opportunity, not a hiring one.
5. **Volume doubled, compliance never improved.** Monthly volume grew from
   ~236 to ~514 tickets while compliance stayed flat at ~85% — the team
   absorbed growth without getting better or worse.

## What to fix

1. Staff the Urgent queue first — a dedicated triage lane for the 12.8% of
   tickets causing a third of breaches.
2. Cover after-hours and weekends with an on-call rotation for Urgent tickets.
3. Pair the lowest-compliance agents with the top performers and re-measure.
4. Revisit the 4-hour Urgent target: either fund the staffing it needs, or
   reset it to a level the team can hit while protecting the 95% overall target.

## Repo contents

```
├── app.py                  # Streamlit demo of the dashboard (live, clickable)
├── requirements.txt        # Streamlit demo dependencies
├── generate_data.py        # Regenerates the synthetic dataset (seeded, reproducible)
├── data/
│   ├── fact_tickets.csv    # 8,200 tickets (fact table)
│   ├── dim_date.csv        # Daily date dimension, 2025-01-01 → 2026-11-30
│   ├── dim_agent.csv       # 12 agents, 3 teams
│   ├── dim_priority.csv    # 4 priorities with SLA targets
│   └── dim_category.csv    # 6 ticket categories
├── dax/
│   ├── measures.dax        # 27 DAX measures, commented, ready to paste
│   ├── Measures.md         # What each measure does + dashboard mapping
│   ├── calculated_columns.dax  # 7 DAX calculated columns, commented, ready to paste
│   └── CALCULATED_COLUMNS.md   # What each column does + verified distributions
└── PUSH_INSTRUCTIONS.md    # How to put this repo on GitHub
```

## Data model (star schema)

```
Dim Date ──────┐
Dim Agent ─────┤
Dim Priority ──┼──► Fact Tickets
Dim Category ──┘
```

| Table | Grain | Key columns |
|---|---|---|
| `Fact Tickets` | one row per ticket | `ticket_id`, `date_key`, `agent_id`, `priority_id`, `category_id`, `channel`, `created_at`, `resolved_at`, `resolution_hours`, `first_response_hours`, `sla_target_hours`, `sla_status` (Met/Breached), `escalated`, `csat` |
| `Dim Date` | one row per day | `date_key` (YYYYMMDD), `date`, `year`, `month`, `month_name`, `quarter`, `day`, `day_of_week`, `day_name`, `is_weekend` |
| `Dim Agent` | one row per agent | `agent_id`, `agent_name`, `team` |
| `Dim Priority` | one row per priority | `priority_id`, `priority`, `sla_target_hours` |
| `Dim Category` | one row per category | `category_id`, `category` |

Relationships are one-to-many, single direction, from each dimension to
`Fact Tickets`.

## Open it in Power BI Desktop

1. **Get Data → Text/CSV** and import the five CSVs from `data/`. Power BI
   will detect the headers; check that `created_at` / `resolved_at` import as
   Date/Time and `date` in `Dim Date` as Date.
2. **Model view:** create the four relationships listed above (drag
   `date_key`, `agent_id`, `priority_id`, `category_id` from each dimension
   onto the matching column in `Fact Tickets`).
3. **Mark Dim Date as a date table:** select `Dim Date` → Table tools →
   Mark as date table → `Date` column. (The time-intelligence measures need
   this.)
4. **Add the calculated columns:** right-click `Fact Tickets` → New column,
   and paste the seven columns from `dax/calculated_columns.dax` one at a
   time — `SLA Utilisation %`, `Breach Severity`, `Resolution Time Bucket`,
   `Priority Weight`, `CSAT Band`, `Channel Group`, `First Response Speed`.
   Set `SLA Utilisation %` to Percentage (0 decimals) and `Priority Weight`
   to Whole Number. Check the counts in `dax/CALCULATED_COLUMNS.md` against
   your model — if they differ, the import or a column is wrong.
5. **Add the measures:** right-click `Fact Tickets` → New measure, and paste
   the measures from `dax/measures.dax` one at a time. Set the number formats
   noted in `dax/Measures.md` (percentages to 1 decimal, hours to 1 decimal).
6. **Build the dashboard** using the visual mapping in `dax/Measures.md` —
   KPI cards, compliance-by-priority bar with a 95% target line, volume &
   compliance trend, agent leaderboard, and the Urgent breach deep-dive.
   Use the calculated columns as slicers and legends — e.g. breaches split
   by `Breach Severity`, or a `Resolution Time Bucket` histogram.

## DAX measures (27)

Base: `Total Tickets`, `SLA Met Tickets`, `SLA Breached Tickets`,
`SLA Compliance %`, `SLA Breach Rate`, `SLA Target` (95%), `Gap to SLA Target`.
Resolution & quality: `Avg Resolution Hours`, `Median Resolution Hours`,
`Avg First Response Hours`, `Avg CSAT`, `Escalation Rate`.
Priority: `Urgent Tickets`, `Urgent SLA Compliance %`, `Low SLA Compliance %`,
`Urgent SLA Breach Rate`.
Time intelligence: `Tickets MTD`, `Tickets YTD`, `Tickets Same Period Last Year`,
`Tickets MoM Change %`, `Tickets YoY Change %`,
`SLA Compliance YoY Change (pp)`, `Running Total Tickets`.
Agent ranking: `Agent Rank by Tickets`, `Agent Rank by SLA Compliance`
(`RANKX`).
Breach analysis: `Breached Hours Over Target`, `Avg Excess Hours per Breached Ticket`.

## DAX calculated columns (7)

Row-level columns computed once per ticket at refresh time, so they work as
slicers, chart axes and legends — see
[`dax/CALCULATED_COLUMNS.md`](dax/CALCULATED_COLUMNS.md) for what each does
and the verified distributions on the 8,200-row dataset:

`SLA Utilisation %` (Resolution Hours ÷ SLA Target Hours),
`Breach Severity` (Within SLA / Slight / Moderate / Severe),
`Resolution Time Bucket` (< 1h … > 72h),
`Priority Weight` (Low 1 → Urgent 4, via `RELATED()` on Dim Priority),
`CSAT Band` (Detractor / Passive / Promoter),
`Channel Group` (Digital / Voice),
`First Response Speed` (Under 30 min … Over 2h).

> **Validate in Power BI Desktop before relying on them.** The measures and
> calculated columns were written and reviewed line by line, and the column
> logic was verified against the real dataset — but none of the DAX has been
> run inside Power BI Desktop. Paste each one there and check it evaluates
> without errors first.

## Live demo (Streamlit)

The same analysis as an interactive dashboard — filter by date, priority and
category, and explore the Urgent-breach deep-dive:

**Live:** https://customer-support-sla-analytics-powerbi.streamlit.app/

To run it locally:

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Honesty notes

- **The data is synthetic.** It was generated for this project
  (`generate_data.py`, fixed seed 42) to match the shape and SLA story of a
  real support-ticket dataset — same columns, same 8,200-ticket scale, same
  pattern of compliance collapsing for Urgent tickets. No real customer data
  is included, and no real agent's performance is represented: the 12 agent
  names are placeholders.
- **The Streamlit app is a recreation of the Power BI dashboard**, not Power BI
  itself — it re-implements the same DAX logic in pandas so the analysis can be
  viewed without Power BI Desktop. The authoritative measures are the DAX in
  `dax/measures.dax`.
- This project extends an earlier SQL project,
  [Customer-Support-Ticket-Analytics](https://github.com/Praveens0310/Customer-Support-Ticket-Analytics),
  which analysed the same ticket data with 9 SQL KPI queries.
- Cleaning first: the raw ticket export is cleaned with Power Query (M) in
  the companion project,
  [Power Query Data Cleaning & Transformations](https://github.com/Praveens0310/power-query-data-cleaning-transformations)
  — dedup, mixed date formats, merge, unpivot, M calendar table — before a
  model like this one is built.
