# DAX Calculated Columns — what each one does

Seven calculated columns for the `Fact Tickets` table, in
[`calculated_columns.dax`](calculated_columns.dax). Unlike the 27 measures
(which are computed at query time inside a visual), these are computed **once
per ticket row, at refresh time** — so they can be used as **slicers, chart
axes, legends and grouping fields**, which a measure cannot do.

> **Validation note:** the DAX was written and reviewed line by line, and
> every distribution below was computed from the real 8,200-row dataset
> (`data/fact_tickets.csv`) by running the same logic in Python — so the
> logic is verified against the data. But the columns have **not been run
> inside Power BI Desktop** (not available here). Paste them there one at a
> time (right-click `Fact Tickets` → New column) and check each one
> evaluates without errors before relying on it.

## The columns

| # | Column | Type | What it computes | Use it for |
|---|--------|------|------------------|-----------|
| 1 | `SLA Utilisation %` | Percentage | Resolution Hours ÷ SLA Target Hours — how much of the ticket's SLA budget it used | Histogram of near-misses; tickets at 90–100% are one delay away from breaching |
| 2 | `Breach Severity` | Text | Within SLA / Slight (≤25% over) / Moderate (25–100% over) / Severe (>100% over) | Legend on a breach breakdown — slight breaches are a triage-speed problem, severe ones are stuck tickets |
| 3 | `Resolution Time Bucket` | Text | < 1h / 1–4h / 4–8h / 8–24h / 24–72h / > 72h | Histogram axis; slicer to isolate the long tail |
| 4 | `Priority Weight` | Whole number | Low 1, Medium 2, High 3, Urgent 4 (via `RELATED()` on Dim Priority) | Numeric sorting by urgency; weighting breach impact by priority |
| 5 | `CSAT Band` | Text | Detractor (1–2) / Passive (3) / Promoter (4–5) | NPS-style view — an average CSAT hides the detractors; cross with Breach Severity |
| 6 | `Channel Group` | Text | Digital (Email, Chat) / Voice (Phone) | Slicer comparing SLA compliance across digital vs voice service |
| 7 | `First Response Speed` | Text | Under 30 min / 30–60 min / 1–2h / Over 2h | Axis on a response-time chart; does slow first response predict breaches? |

## Verified distributions (computed from the 8,200-row dataset)

These are the values each column produces on the real data — if your Power
BI model shows different counts, something is wrong with the import or the
column.

- **SLA Utilisation %**: 1,236 tickets (15.1%) are over 100% — exactly the
  breach count, as it must be.
- **Breach Severity**: Within SLA 6,964 · Slight 510 · Moderate 558 ·
  Severe 168. (Slight + Moderate + Severe = 1,236 breached.)
- **Resolution Time Bucket**: < 1h: 24 · 1–4h: 1,342 · 4–8h: 1,986 ·
  8–24h: 3,540 · 24–72h: 1,240 · > 72h: 68.
- **Priority Weight**: Low 1 · Medium 2 · High 3 · Urgent 4.
- **CSAT Band**: Promoter 6,451 · Passive 1,155 · Detractor 594.
- **Channel Group**: Digital 6,569 (80.1%) · Voice 1,631 (19.9%).
- **First Response Speed**: Under 30 min 1,443 · 30–60 min 1,347 ·
  1–2h 2,083 · Over 2h 3,327.

## Measures vs calculated columns — when to use which

| Question | Use |
|----------|-----|
| "What % of tickets met SLA this month?" | A **measure** (`SLA Compliance %`) — it re-computes for whatever the visual filters to |
| "Show me breaches split by severity" | A **calculated column** (`Breach Severity`) — severity is a property of the ticket row, used as a chart legend |
| "Average resolution time" | A **measure** (`Avg Resolution Hours`) |
| "Which tickets took over 72 hours?" | A **calculated column** (`Resolution Time Bucket`) — filter/slice on it |
