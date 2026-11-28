"""Customer Support SLA Analytics — interactive dashboard demo.

Streamlit recreation of the Power BI analysis in this repo: same star-schema
CSVs, same DAX logic (re-implemented in pandas), same story — SLA compliance
collapses for Urgent tickets. Run with:  streamlit run app.py
"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

BASE = Path(__file__).parent
SLA_TARGET_PCT = 95.0

st.set_page_config(
    page_title="Customer Support SLA Analytics",
    page_icon="🎫",
    layout="wide",
)


@st.cache_data
def load_data():
    fact = pd.read_csv(BASE / "data" / "fact_tickets.csv", parse_dates=["created_at", "resolved_at"])
    dim_agent = pd.read_csv(BASE / "data" / "dim_agent.csv")
    dim_priority = pd.read_csv(BASE / "data" / "dim_priority.csv")
    dim_category = pd.read_csv(BASE / "data" / "dim_category.csv")
    # Fact already carries sla_target_hours per ticket; drop the duplicate
    # from the dimension so the merge does not create _x/_y columns.
    dim_priority = dim_priority.drop(columns=["sla_target_hours"])
    fact = fact.merge(dim_agent, on="agent_id").merge(dim_priority, on="priority_id").merge(dim_category, on="category_id")
    fact["month"] = fact["created_at"].dt.to_period("M").dt.to_timestamp()
    fact["breached"] = (fact["sla_status"] == "Breached").astype(int)
    fact["hour"] = fact["created_at"].dt.hour
    fact["after_hours"] = ((fact["hour"] < 9) | (fact["hour"] >= 18)).astype(int)
    fact["weekend"] = (fact["created_at"].dt.strftime("%u").astype(int) >= 6).astype(int)
    return fact


fact = load_data()

st.title("🎫 Customer Support SLA Analytics")
st.markdown(
    "Why does SLA compliance collapse for **Urgent** tickets — and what should the "
    "support team fix? 8,200 tickets, Jan 2025 – Nov 2026."
)
st.info(
    "About this demo: the data is **synthetic** (generated to match the shape of a real "
    "support-ticket dataset), and this Streamlit app is a **recreation of the Power BI "
    "dashboard** in this repo — the DAX measures live in `dax/measures.dax`, and the "
    "Power BI steps are in the README."
)

# ------------------------------------------------------------------ filters
with st.sidebar:
    st.header("Filters")
    min_date = fact["created_at"].min().date()
    max_date = fact["created_at"].max().date()
    start, end = st.date_input("Date range", value=(min_date, max_date),
                               min_value=min_date, max_value=max_date)
    priorities = st.multiselect("Priority", sorted(fact["priority"].unique()),
                                default=sorted(fact["priority"].unique()))
    categories = st.multiselect("Category", sorted(fact["category"].unique()),
                                default=sorted(fact["category"].unique()))

mask = (
    (fact["created_at"].dt.date >= start)
    & (fact["created_at"].dt.date <= end)
    & fact["priority"].isin(priorities)
    & fact["category"].isin(categories)
)
df = fact[mask]
if df.empty:
    st.warning("No tickets match the selected filters.")
    st.stop()

# ------------------------------------------------------------------ KPIs
total = len(df)
compliance = (1 - df["breached"].mean()) * 100
avg_res = df["resolution_hours"].mean()
breaches = int(df["breached"].sum())

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total tickets", f"{total:,}")
c2.metric("SLA compliance", f"{compliance:.1f}%",
          delta=f"{compliance - SLA_TARGET_PCT:+.1f} pp vs 95% target",
          delta_color="normal")
c3.metric("Avg resolution time", f"{avg_res:.1f} h")
c4.metric("SLA breaches", f"{breaches:,}",
          delta=f"{breaches / total * 100:.1f}% of tickets", delta_color="inverse")

# ------------------------------------------------- 1. compliance by priority
st.subheader("1 · SLA compliance collapses as the target tightens")
by_priority = (
    df.groupby(["priority", "sla_target_hours"], as_index=False)
    .agg(tickets=("ticket_id", "count"),
         compliance=("breached", lambda s: (1 - s.mean()) * 100),
         avg_resolution=("resolution_hours", "mean"))
    .sort_values("sla_target_hours", ascending=False)
)
fig = px.bar(by_priority, x="priority", y="compliance", color="priority",
             text="compliance", color_discrete_sequence=px.colors.qualitative.Safe,
             labels={"compliance": "SLA compliance (%)", "priority": "Priority"})
fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
fig.add_hline(y=SLA_TARGET_PCT, line_dash="dash", line_color="red",
              annotation_text="95% SLA target", annotation_position="top left")
fig.update_layout(yaxis_range=[0, 105], showlegend=False, height=380)
st.plotly_chart(fig, use_container_width=True)
st.markdown(
    f"Low-priority tickets (72-hour target) comply **{by_priority.loc[by_priority['priority'] == 'Low', 'compliance'].iloc[0]:.1f}%** "
    f"of the time. Urgent tickets (4-hour target) comply only "
    f"**{by_priority.loc[by_priority['priority'] == 'Urgent', 'compliance'].iloc[0]:.1f}%** — "
    "the target is 18× tighter, but resolution is only ~6× faster."
)

# ------------------------------------------------- 2. volume & compliance trend
st.subheader("2 · Volume doubled — compliance never improved")
monthly = (
    df.groupby("month", as_index=False)
    .agg(tickets=("ticket_id", "count"),
         compliance=("breached", lambda s: (1 - s.mean()) * 100))
)
fig2 = go.Figure()
fig2.add_bar(x=monthly["month"], y=monthly["tickets"], name="Tickets",
             marker_color="#4C78A8")
fig2.add_trace(go.Scatter(x=monthly["month"], y=monthly["compliance"],
                          name="SLA compliance %", yaxis="y2",
                          line=dict(color="#E45756", width=2.5)))
fig2.update_layout(yaxis=dict(title="Tickets per month"),
                   yaxis2=dict(title="SLA compliance (%)", overlaying="y",
                               side="right", range=[0, 100]),
                   legend=dict(orientation="h", y=1.1), height=380)
st.plotly_chart(fig2, use_container_width=True)

# ------------------------------------------------- 3. resolution vs target
st.subheader("3 · Average resolution vs the SLA target")
fig3 = px.bar(by_priority, x="priority", y="avg_resolution",
              color="priority", text="avg_resolution",
              color_discrete_sequence=px.colors.qualitative.Safe,
              labels={"avg_resolution": "Avg resolution (hours)", "priority": "Priority"})
fig3.update_traces(texttemplate="%{text:.1f} h", textposition="outside")
for _, row in by_priority.iterrows():
    fig3.add_shape(type="line", x0=row["priority"], x1=row["priority"],
                   y0=0, y1=row["sla_target_hours"], line=dict(color="red", dash="dash"))
fig3.update_layout(showlegend=False, height=380,
                   yaxis_title="Hours (red dash = SLA target)")
st.plotly_chart(fig3, use_container_width=True)
st.markdown(
    "Urgent tickets average "
    f"**{by_priority.loc[by_priority['priority'] == 'Urgent', 'avg_resolution'].iloc[0]:.1f} h** "
    "against a 4-hour target — the average Urgent ticket is already late. Breached "
    "Urgent tickets overshoot by ~2.4 hours on average."
)

# ------------------------------------------------- 4. agent leaderboard
st.subheader("4 · Agent leaderboard")
agents = (
    df.groupby("agent_name", as_index=False)
    .agg(tickets=("ticket_id", "count"),
         compliance=("breached", lambda s: (1 - s.mean()) * 100),
         avg_resolution=("resolution_hours", "mean"),
         avg_csat=("csat", "mean"))
    .sort_values("compliance", ascending=False)
)
agents["rank"] = range(1, len(agents) + 1)
fig4 = px.bar(agents, x="compliance", y="agent_name", orientation="h",
              color="compliance", color_continuous_scale="RdYlGn",
              range_color=[70, 100], text="compliance",
              labels={"compliance": "SLA compliance (%)", "agent_name": "Agent"})
fig4.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
fig4.update_layout(yaxis=dict(autorange="reversed"), height=420, showlegend=False)
st.plotly_chart(fig4, use_container_width=True)
st.dataframe(agents[["rank", "agent_name", "tickets", "compliance",
                     "avg_resolution", "avg_csat"]]
             .rename(columns={"rank": "Rank", "agent_name": "Agent",
                              "tickets": "Tickets", "compliance": "SLA compliance %",
                              "avg_resolution": "Avg resolution (h)", "avg_csat": "Avg CSAT"})
             .style.format({"SLA compliance %": "{:.1f}", "Avg resolution (h)": "{:.1f}",
                            "Avg CSAT": "{:.2f}"}),
             use_container_width=True, hide_index=True)

# ------------------------------------------------- 5. why do Urgent tickets breach?
st.subheader("5 · Why do Urgent tickets breach?")
urgent = df[df["priority"] == "Urgent"]
if len(urgent) == 0:
    st.info("No Urgent tickets in the current filter selection.")
else:
    u1, u2 = st.columns(2)
    with u1:
        st.markdown("**Urgent breach rate by category**")
        ub = (urgent.groupby("category", as_index=False)
              .agg(breach_rate=("breached", "mean"), tickets=("ticket_id", "count")))
        ub["breach_rate"] *= 100
        fig5 = px.bar(ub.sort_values("breach_rate"), x="breach_rate", y="category",
                      orientation="h", text="breach_rate",
                      color_discrete_sequence=["#E45756"],
                      labels={"breach_rate": "Breach rate (%)", "category": "Category"})
        fig5.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
        fig5.update_layout(height=320, xaxis_range=[0, 60])
        st.plotly_chart(fig5, use_container_width=True)
        st.caption("Breach rates are similar across categories (35–42%) — the "
                   "category is not the driver; the 4-hour target is.")
    with u2:
        st.markdown("**Urgent resolution-time distribution (target: 4 h)**")
        fig6 = px.histogram(urgent, x="resolution_hours", nbins=30,
                            color_discrete_sequence=["#4C78A8"],
                            labels={"resolution_hours": "Resolution hours"})
        fig6.add_vline(x=4, line_dash="dash", line_color="red",
                       annotation_text="4 h SLA target")
        fig6.update_layout(height=320)
        st.plotly_chart(fig6, use_container_width=True)
        st.caption("A long tail past the 4-hour line: once an Urgent ticket misses "
                   "its target, it typically runs ~2.4 hours over.")

    st.markdown("**When tickets arrive matters**")
    t1, t2 = st.columns(2)
    with t1:
        ah = df.groupby("after_hours")["breached"].mean() * 100
        st.metric("Breach rate — business hours (09:00–18:00)", f"{ah.get(0, 0):.1f}%")
        st.metric("Breach rate — after hours", f"{ah.get(1, 0):.1f}%")
    with t2:
        we = df.groupby("weekend")["breached"].mean() * 100
        st.metric("Breach rate — weekday", f"{we.get(0, 0):.1f}%")
        st.metric("Breach rate — weekend", f"{we.get(1, 0):.1f}%")
    st.markdown(
        "Urgent tickets are only "
        f"**{len(urgent) / len(df) * 100:.1f}%** of volume but "
        f"**{urgent['breached'].sum() / max(df['breached'].sum(), 1) * 100:.1f}%** of all breaches."
    )

# ------------------------------------------------- 6. what to fix
# Figures here are computed on the FULL dataset (not the filtered view),
# because they are the project's conclusions, not a filtered slice.
_full = fact
_urgent_full = _full[_full["priority"] == "Urgent"]
_urgent_share = len(_urgent_full) / len(_full) * 100
_urgent_breach_share = _urgent_full["breached"].sum() / max(_full["breached"].sum(), 1) * 100
_ah = _full.groupby("after_hours")["breached"].mean() * 100
_we = _full.groupby("weekend")["breached"].mean() * 100
_agent_comp = (1 - _full.groupby("agent_name")["breached"].mean()) * 100
_urgent_avg_res = _urgent_full["resolution_hours"].mean()

st.subheader("6 · What to fix")
st.markdown(
    f"""
1. **Staff the Urgent queue first.** Urgent tickets are {_urgent_share:.1f}% of volume but {_urgent_breach_share:.0f}%
   of all breaches. A dedicated Urgent triage lane — or routing Urgent tickets to the
   fastest agents — attacks the biggest breach pool directly.
2. **Cover after-hours and weekends.** Breach rates run higher outside
   business hours ({_ah.get(1, 0):.1f}% vs {_ah.get(0, 0):.1f}%) and on weekends ({_we.get(1, 0):.1f}% vs {_we.get(0, 0):.1f}%).
   An on-call rotation for Urgent tickets would close much of that gap.
3. **Coach, don't punish, the bottom of the leaderboard.** Agent compliance spans
   {_agent_comp.min():.0f}%–{_agent_comp.max():.0f}% on similar ticket mixes — pair the lowest-compliance agents with the top
   performers for a month and re-measure.
4. **Revisit the 4-hour Urgent target.** Average Urgent resolution is {_urgent_avg_res:.1f} hours, so
   the target is missed by the *typical* ticket, not just the bad ones. Either fund
   the staffing the target needs, or reset it to a level the team can actually hit
   and protect the 95% overall target.
    """
)

st.divider()
st.caption(
    "Data: synthetic, generated for this project (see `generate_data.py`). "
    "Power BI version: import the CSVs in `data/`, build the star schema, paste the "
    "measures from `dax/measures.dax`. Repo: github.com/Praveens0310/customer-support-sla-analytics-powerbi"
)
