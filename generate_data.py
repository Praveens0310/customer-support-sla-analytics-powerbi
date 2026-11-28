#!/usr/bin/env python3
"""Generate a realistic SYNTHETIC customer-support ticket dataset (~8,200 rows)
for the Customer Support SLA Analytics — Power BI project.

The data is synthetic: it is modelled on the shape of the ticket dataset used
in the companion SQL project (Customer-Support-Ticket-Analytics) — same
columns, same SLA story (compliance collapses for Urgent tickets) — but every
row is generated here, with a fixed seed so the dataset is reproducible.

SLA targets by priority (hours): Low 72, Medium 24, High 8, Urgent 4.
Resolution time is lognormal per priority, with agent speed, after-hours and
weekend multipliers, so compliance falls as the target tightens.
"""
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
N_TICKETS = 8200

OUT = "/home/hatch/workspace/github-projects/customer-support-sla-analytics-powerbi/data"

# ---------------------------------------------------------------- agents
AGENTS = [
    ("Aarav Sharma", "Alpha"), ("Priya Nair", "Alpha"),
    ("Rohan Verma", "Alpha"), ("Sneha Iyer", "Alpha"),
    ("Arjun Mehta", "Beta"), ("Kavya Reddy", "Beta"),
    ("Vikram Singh", "Beta"), ("Ananya Gupta", "Beta"),
    ("Rahul Jain", "Gamma"), ("Divya Menon", "Gamma"),
    ("Karan Malhotra", "Gamma"), ("Neha Kapoor", "Gamma"),
]
# Speed multiplier per agent (1.0 = average; <1 faster). Creates a real
# leaderboard spread without inventing any agent's performance.
agent_speed = {name: float(rng.uniform(0.85, 1.20)) for name, _ in AGENTS}

PRIORITIES = ["Low", "Medium", "High", "Urgent"]
PRIORITY_W = [0.30, 0.35, 0.22, 0.13]
SLA_TARGET = {"Low": 72, "Medium": 24, "High": 8, "Urgent": 4}
# Lognormal parameters (mu, sigma) for resolution hours per priority.
RES_PARAMS = {
    "Low": (2.90, 0.66),      # median ~18h vs 72h target -> ~97% comply
    "Medium": (2.30, 0.61),   # median ~10h vs 24h target -> ~90% comply
    "High": (1.60, 0.57),     # median ~5h vs 8h target -> ~75% comply
    "Urgent": (1.15, 0.57),   # median ~3.2h vs 4h target -> ~59% comply
}
CATEGORIES = ["Technical", "Billing", "Account", "Shipping", "Refund", "General"]
CATEGORY_W = [0.30, 0.22, 0.18, 0.12, 0.10, 0.08]
CHANNELS = ["Email", "Chat", "Phone"]
CHANNEL_W = [0.45, 0.35, 0.20]

# ---------------------------------------------------------------- dates
# Monthly volume grows ~4%/month, Jan 2025 - Nov 2026 (23 months).
months = pd.period_range("2025-01", "2026-11", freq="M")
weights = np.array([1.04 ** i for i in range(len(months))])
weights = weights / weights.sum()
monthly_counts = rng.multinomial(N_TICKETS, weights)

rows = []
ticket_no = 10001
for period, count in zip(months, monthly_counts):
    days = pd.date_range(period.start_time, period.end_time, freq="D")
    # Fewer tickets land on weekends (support is quieter Sat/Sun).
    day_w = np.array([0.55 if d.dayofweek >= 5 else 1.0 for d in days])
    day_w = day_w / day_w.sum()
    chosen_days = rng.choice(days, size=count, p=day_w)
    for day in chosen_days:
        # 85% of tickets arrive in business hours (09:00-18:00).
        if rng.random() < 0.85:
            hour = int(rng.integers(9, 18))
        else:
            hour = int(rng.choice([7, 8, 18, 19, 20, 21]))
        minute = int(rng.integers(0, 60))
        created = pd.Timestamp(day) + pd.Timedelta(hours=hour, minutes=minute)
        priority = rng.choice(PRIORITIES, p=PRIORITY_W)
        category = rng.choice(CATEGORIES, p=CATEGORY_W)
        channel = rng.choice(CHANNELS, p=CHANNEL_W)
        agent_name, team = AGENTS[int(rng.integers(0, len(AGENTS)))]
        mu, sigma = RES_PARAMS[priority]
        resolution = float(rng.lognormal(mu, sigma)) * agent_speed[agent_name]
        # Tickets raised outside business hours or on weekends wait longer.
        if hour < 9 or hour >= 18:
            resolution *= 1.15
        if created.dayofweek >= 5:
            resolution *= 1.10
        resolution = round(max(resolution, 0.1), 2)
        resolved = created + pd.Timedelta(hours=resolution)
        target = SLA_TARGET[priority]
        sla_status = "Met" if resolution <= target else "Breached"
        # First response is quick for urgent tickets, slower for low ones.
        fr_base = {"Urgent": 0.3, "High": 0.8, "Medium": 2.0, "Low": 4.0}[priority]
        fr = round(float(rng.lognormal(np.log(fr_base), 0.5)), 2)
        if channel == "Chat":
            fr *= 0.7
        fr = round(max(fr, 0.05), 2)
        # CSAT follows the SLA outcome.
        if sla_status == "Met":
            csat = int(rng.choice([3, 4, 5], p=[0.10, 0.35, 0.55]))
        else:
            csat = int(rng.choice([1, 2, 3, 4], p=[0.15, 0.35, 0.35, 0.15]))
        # Breached urgent/high tickets get escalated far more often.
        esc_p = 0.40 if (priority == "Urgent" and sla_status == "Breached") else \
            0.25 if (priority == "High" and sla_status == "Breached") else 0.05
        escalated = "Yes" if rng.random() < esc_p else "No"
        rows.append({
            "ticket_id": f"TKT-{ticket_no}",
            "created_at": created,
            "resolved_at": resolved,
            "priority": priority,
            "category": category,
            "channel": channel,
            "agent": agent_name,
            "team": team,
            "resolution_hours": resolution,
            "first_response_hours": fr,
            "sla_target_hours": target,
            "sla_status": sla_status,
            "escalated": escalated,
            "csat": csat,
        })
        ticket_no += 1

fact = pd.DataFrame(rows).sort_values("created_at").reset_index(drop=True)

# ---------------------------------------------------------------- dimensions
dim_date = pd.DataFrame({"date": pd.date_range("2025-01-01", "2026-11-30")})
dim_date["date_key"] = dim_date["date"].dt.strftime("%Y%m%d").astype(int)
dim_date["year"] = dim_date["date"].dt.year
dim_date["month"] = dim_date["date"].dt.month
dim_date["month_name"] = dim_date["date"].dt.strftime("%B")
dim_date["quarter"] = dim_date["date"].dt.quarter
dim_date["day"] = dim_date["date"].dt.day
dim_date["day_of_week"] = dim_date["date"].dt.dayofweek + 1  # Mon=1 .. Sun=7
dim_date["day_name"] = dim_date["date"].dt.strftime("%A")
dim_date["is_weekend"] = (dim_date["date"].dt.dayofweek >= 5).astype(int)
dim_date["date"] = dim_date["date"].dt.strftime("%Y-%m-%d")

dim_agent = pd.DataFrame([
    {"agent_id": i + 1, "agent_name": name, "team": team}
    for i, (name, team) in enumerate(AGENTS)
])
dim_priority = pd.DataFrame([
    {"priority_id": i + 1, "priority": p, "sla_target_hours": SLA_TARGET[p]}
    for i, p in enumerate(PRIORITIES)
])
dim_category = pd.DataFrame([
    {"category_id": i + 1, "category": c} for i, c in enumerate(CATEGORIES)
])

agent_id = {r.agent_name: r.agent_id for r in dim_agent.itertuples()}
priority_id = {r.priority: r.priority_id for r in dim_priority.itertuples()}
category_id = {r.category: r.category_id for r in dim_category.itertuples()}

fact_out = pd.DataFrame({
    "ticket_id": fact["ticket_id"],
    "date_key": pd.to_datetime(fact["created_at"]).dt.strftime("%Y%m%d").astype(int),
    "agent_id": fact["agent"].map(agent_id),
    "priority_id": fact["priority"].map(priority_id),
    "category_id": fact["category"].map(category_id),
    "channel": fact["channel"],
    "created_at": fact["created_at"].dt.strftime("%Y-%m-%d %H:%M"),
    "resolved_at": fact["resolved_at"].dt.strftime("%Y-%m-%d %H:%M"),
    "resolution_hours": fact["resolution_hours"],
    "first_response_hours": fact["first_response_hours"],
    "sla_target_hours": fact["sla_target_hours"],
    "sla_status": fact["sla_status"],
    "escalated": fact["escalated"],
    "csat": fact["csat"],
})

fact_out.to_csv(f"{OUT}/fact_tickets.csv", index=False)
dim_date.to_csv(f"{OUT}/dim_date.csv", index=False)
dim_agent.to_csv(f"{OUT}/dim_agent.csv", index=False)
dim_priority.to_csv(f"{OUT}/dim_priority.csv", index=False)
dim_category.to_csv(f"{OUT}/dim_category.csv", index=False)

# ---------------------------------------------------------------- sanity check
print(f"Tickets: {len(fact_out)}")
print(f"Date range: {fact['created_at'].min()} to {fact['created_at'].max()}")
print("\nSLA compliance by priority (target in brackets):")
for p in PRIORITIES:
    sub = fact[fact["priority"] == p]
    print(f"  {p:7s} n={len(sub):5d}  compliance={(sub['sla_status'] == 'Met').mean()*100:5.1f}%  "
          f"avg resolution={sub['resolution_hours'].mean():5.1f}h (target {SLA_TARGET[p]}h)")
print(f"\nOverall compliance: {(fact['sla_status'] == 'Met').mean()*100:.1f}%")
print(f"Avg resolution: {fact['resolution_hours'].mean():.1f}h | Avg first response: {fact['first_response_hours'].mean():.2f}h")
print(f"Avg CSAT: {fact['csat'].mean():.2f} | Escalation rate: {(fact['escalated'] == 'Yes').mean()*100:.1f}%")
print("\nTickets by month (first 6 / last 3):")
print(fact.assign(m=pd.to_datetime(fact['created_at']).dt.to_period('M')).groupby('m').size().head(6).to_string())
print(fact.assign(m=pd.to_datetime(fact['created_at']).dt.to_period('M')).groupby('m').size().tail(3).to_string())
