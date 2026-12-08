"""
Who Gets to Learn Computer Science?
A dashboard on access to foundational CS courses in U.S. public high schools,
school years 2019-20 through 2025-26.

Data:
- State figures by year and the national trend from 2019-20 on:
  CodeAI (formerly Code.org) (2026). 2026 State of Digital Fluency Report.
- National figures for 2017-18 and 2018-19, and the access gaps by school size,
  locale, and free/reduced lunch (2023-24): Code.org, CSTA, ECEP Alliance (2024).
  2024 State of Computer Science Education.
"""

from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

DATA_DIR = Path(__file__).parent / "data"

ACCENT = "#2E6FBA"
MUTED = "#B8C4D6"
HIGHLIGHT = "#E07B39"
MISSING = "#E3E6EA"

st.set_page_config(page_title="Who Gets to Learn CS?", layout="wide")


@st.cache_data
def load_data():
    by_year = pd.read_csv(DATA_DIR / "state_access_by_year.csv")
    trend = pd.read_csv(DATA_DIR / "national_trend.csv")
    gaps = pd.read_csv(DATA_DIR / "access_gaps_2023_24.csv")
    return by_year, trend, gaps


by_year, trend, gaps = load_data()
years = sorted(by_year["school_year"].unique())
national = dict(zip(trend["school_year"], trend["pct_hs_offering_cs"]))
n_states = by_year["state"].nunique()

# ---------- Sidebar ----------
st.sidebar.header("Explore")
year = st.sidebar.select_slider("School year", options=years, value=years[-1])
selected = st.sidebar.selectbox(
    "Highlight a state",
    options=["(none)"] + sorted(by_year["state_name"].unique().tolist()),
)
nat_pct = national[year]
threshold = st.sidebar.slider(
    "Flag states below this access level (%)",
    min_value=20, max_value=100, value=int(nat_pct), step=5,
)
st.sidebar.markdown(
    "---\n\n**Kondal Reddy Ameerpet**  \nDoctoral Student in Computer Science  \nJudson University"
)
st.sidebar.caption(
    "Source: CodeAI (formerly Code.org), *2026 State of Digital Fluency Report*. "
    "Values are the percent of public high schools offering at least one "
    "foundational CS course. Gray states did not report data for that year."
)

states = by_year[by_year["school_year"] == year].copy()
reported = states.dropna(subset=["pct_hs_offering_cs"])
not_reported = states[states["pct_hs_offering_cs"].isna()]

# ---------- Header ----------
st.title("Who Gets to Learn Computer Science?")
st.markdown(
    f"Access to foundational computer science in U.S. public high schools, **{year}**. "
    f"Nationally, **{nat_pct}%** of high schools offer a CS course, but the odds a student "
    "gets one depend heavily on their state, the size of their school, and how many "
    "of their classmates come from low-income families."
)
if len(reported) < n_states:
    st.caption(
        f"{len(reported)} of {n_states} states (including DC) reported data for {year}. "
        "State rankings below cover only those states."
    )

# ---------- KPI row ----------
below = reported[reported["pct_hs_offering_cs"] < threshold]
lowest = reported.loc[reported["pct_hs_offering_cs"].idxmin()]
spread = int(reported["pct_hs_offering_cs"].max() - reported["pct_hs_offering_cs"].min())
first_nat = trend.iloc[0]

k1, k2, k3, k4 = st.columns(4)
k1.metric("National access", f"{nat_pct}%",
          f"{nat_pct - first_nat['pct_hs_offering_cs']:+d} pts since {first_nat['school_year']}")
k2.metric(f"Reporting states below {threshold}%", f"{len(below)} of {len(reported)}")
k3.metric(f"Lowest: {lowest['state_name']}", f"{int(lowest['pct_hs_offering_cs'])}%")
k4.metric("Gap between top and bottom state", f"{spread} pts")

if selected != "(none)":
    row = states[states["state_name"] == selected].iloc[0]
    if pd.isna(row["pct_hs_offering_cs"]):
        st.info(f"**{selected}** did not report data for {year}. Its full history is in the "
                "chart further down.")
    else:
        val = int(row["pct_hs_offering_cs"])
        rank = int((reported["pct_hs_offering_cs"] > val).sum()) + 1
        diff = val - nat_pct
        st.info(
            f"**{selected}**: {val}% of public high schools offer foundational CS in {year}. "
            f"That ranks #{rank} of {len(reported)} reporting states and is {abs(diff)} points "
            f"{'above' if diff >= 0 else 'below'} the national figure."
        )

# ---------- Map + ranking ----------
left, right = st.columns([3, 2])

with left:
    st.subheader("Access by state")
    fig_map = px.choropleth(
        reported, locations="state", locationmode="USA-states",
        color="pct_hs_offering_cs", scope="usa", color_continuous_scale="Blues",
        range_color=(20, 100), hover_name="state_name",
        hover_data={"state": False, "pct_hs_offering_cs": ":.0f"},
        labels={"pct_hs_offering_cs": "% of HS offering CS"},
    )
    if not not_reported.empty:
        fig_map.add_trace(go.Choropleth(
            locations=not_reported["state"], locationmode="USA-states",
            z=[0] * len(not_reported), colorscale=[[0, MISSING], [1, MISSING]],
            showscale=False, text=not_reported["state_name"],
            hovertemplate="%{text}: not reported<extra></extra>",
            marker_line_color="white",
        ))
    fig_map.update_layout(margin=dict(l=0, r=0, t=0, b=0), height=430,
                          coloraxis_colorbar=dict(title="%", ticksuffix="%"))
    st.plotly_chart(fig_map, width="stretch")

with right:
    st.subheader(f"States below {threshold}%")
    ranked = below.sort_values("pct_hs_offering_cs")
    if ranked.empty:
        st.write("No reporting states fall below this level.")
    else:
        colors = [HIGHLIGHT if n == selected else ACCENT for n in ranked["state_name"]]
        fig_low = go.Figure(go.Bar(
            x=ranked["pct_hs_offering_cs"], y=ranked["state_name"], orientation="h",
            marker_color=colors,
            text=ranked["pct_hs_offering_cs"].astype(int).astype(str) + "%",
            textposition="inside", insidetextanchor="end", textfont_color="white",
            hovertemplate="%{y}: %{x}%<extra></extra>",
        ))
        fig_low.add_vline(x=nat_pct, line_dash="dot", line_color="gray",
                          annotation_text=f"National {nat_pct}%", annotation_position="top")
        fig_low.update_layout(height=max(300, 22 * len(ranked) + 80),
                              margin=dict(l=0, r=30, t=30, b=0),
                              xaxis=dict(range=[0, 105], ticksuffix="%"))
        st.plotly_chart(fig_low, width="stretch")

# ---------- Change from the previous year ----------
idx = years.index(year)
if idx > 0:
    prev = years[idx - 1]
    both = (by_year[by_year["school_year"].isin([prev, year])]
            .pivot(index="state_name", columns="school_year", values="pct_hs_offering_cs")
            .dropna())
    both["change"] = both[year] - both[prev]
    moved = both[both["change"] != 0].sort_values("change")
    st.subheader(f"Which states gained or lost ground, {prev} to {year}")
    if moved.empty:
        st.write("No state with data for both years changed.")
    else:
        fig_chg = go.Figure(go.Bar(
            x=moved["change"], y=moved.index, orientation="h",
            marker_color=[ACCENT if c > 0 else HIGHLIGHT for c in moved["change"]],
            text=[f"{c:+.0f}" for c in moved["change"]], textposition="outside",
            cliponaxis=False, customdata=moved[[prev, year]].values,
            hovertemplate="%{y}: %{customdata[0]:.0f}% → %{customdata[1]:.0f}%<extra></extra>",
        ))
        fig_chg.update_layout(height=max(300, 20 * len(moved) + 60),
                              margin=dict(l=0, r=30, t=10, b=0),
                              xaxis_title="Change in percentage points")
        st.plotly_chart(fig_chg, width="stretch")
        up, down = int((moved["change"] > 0).sum()), int((moved["change"] < 0).sum())
        st.caption(
            f"Blue = gained, orange = dropped. Of the {len(both)} states that reported both "
            f"years, {up} gained, {down} dropped, and {len(both) - len(moved)} stayed the same."
        )

# ---------- Trend ----------
if selected == "(none)":
    st.subheader("National access over time")
else:
    st.subheader(f"{selected} compared with the national figure")
fig_trend = go.Figure()
fig_trend.add_trace(go.Scatter(
    x=trend["school_year"], y=trend["pct_hs_offering_cs"], name="National",
    mode="lines+markers+text", line_color=MUTED if selected != "(none)" else ACCENT,
    text=trend["pct_hs_offering_cs"].astype(str) + "%", textposition="top center",
))
if selected != "(none)":
    s = by_year[by_year["state_name"] == selected]
    fig_trend.add_trace(go.Scatter(
        x=s["school_year"], y=s["pct_hs_offering_cs"], name=selected,
        mode="lines+markers", line_color=HIGHLIGHT, connectgaps=False,
    ))
fig_trend.update_layout(height=340, yaxis=dict(range=[0, 105], ticksuffix="%"),
                        margin=dict(l=0, r=0, t=10, b=0),
                        legend=dict(orientation="h", y=1.1))
st.plotly_chart(fig_trend, width="stretch")
st.caption("National access rose every year until 2024-25, held flat, then jumped to 65% in "
           "2025-26. Gaps in a state's line mean it did not report that year.")

# ---------- Gaps ----------
st.subheader("Where access gaps show up")
st.caption("Percent of public high schools in each group offering foundational CS, 2023-24 "
           "(national figures from the 2024 State of Computer Science Education report).")
cols = st.columns(3)
axis_titles = {
    "School size": "Number of students",
    "Free/reduced lunch": "Share of students on free/reduced lunch",
    "Locale": "",
}
for col, dim in zip(cols, ["School size", "Free/reduced lunch", "Locale"]):
    d = gaps[gaps["dimension"] == dim].sort_values("sort_order")
    low_val = d["pct_hs_offering_cs"].min()
    bar_colors = [HIGHLIGHT if v == low_val else MUTED for v in d["pct_hs_offering_cs"]]
    fig = go.Figure(go.Bar(
        x=d["group"], y=d["pct_hs_offering_cs"], marker_color=bar_colors,
        text=d["pct_hs_offering_cs"].astype(str) + "%", textposition="outside",
        cliponaxis=False, hovertemplate="%{x}: %{y}%<extra></extra>",
    ))
    fig.update_layout(title=dim, height=340, margin=dict(l=0, r=0, t=40, b=0),
                      xaxis_title=axis_titles[dim],
                      yaxis=dict(range=[0, 105], ticksuffix="%"))
    col.plotly_chart(fig, width="stretch")

st.markdown(
    "**Reading the gaps:** small high schools are less than half as likely as large ones "
    "to offer CS (43% vs. 91%), and schools where most students qualify for free or "
    "reduced-price lunch trail the rest. Because many small schools are rural, these "
    "two gaps likely overlap."
)

# ---------- Data ----------
with st.expander("See the state data for every year"):
    wide = (by_year.pivot(index="state_name", columns="school_year",
                          values="pct_hs_offering_cs")
            .reset_index().rename(columns={"state_name": "State"}))
    st.dataframe(wide, hide_index=True, width="stretch")
    st.caption("Blank cells mean the state did not report data for that year.")

st.caption(
    "Data: CodeAI (formerly Code.org) (2026), *2026 State of Digital Fluency Report*, "
    "https://code.org/state-of-digital-fluency; Code.org, CSTA, ECEP Alliance (2024), "
    "*2024 State of Computer Science Education*. Limitations: a school counts as offering "
    "CS if it lists at least one foundational course, which says nothing about how many "
    "students enroll; not every state reports every year; Virginia's 2020-21 value was "
    "reported as 0% and is treated as missing."
)

st.markdown("---")
st.caption(
    "Created by **Kondal Reddy Ameerpet**, Doctoral Student in Computer Science, Judson University."
)
