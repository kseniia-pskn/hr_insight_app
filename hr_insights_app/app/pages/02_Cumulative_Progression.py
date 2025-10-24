import pandas as pd
import sqlalchemy as sa
import streamlit as st
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from services.db import execute_query
from services.settings import RESPONDENT_GROUPS

st.set_page_config(page_title="Cumulative Progression", page_icon="📈", layout="wide")

@st.cache_data(ttl=3600)
def load_scores(metric, days, groups):
    # Create placeholders for the IN clause
    placeholders = ",".join([f"'{group}'" for group in groups])
    q = sa.text(f"""
        SELECT bucket_date, respondent_group AS grp, metric, value
        FROM score_timeseries
        WHERE metric = :m
          AND bucket_date >= date('now', '-' || :d || ' days')
          AND respondent_group IN ({placeholders})
    """ )
    return execute_query(q, params={"m": metric, "d": days})

def render():
    st.title("📈 Cumulative Score Progression")
    metric = st.selectbox("Metric", ["overall", "technical", "leadership", "sentiment"])
    groups = st.multiselect("Groups", RESPONDENT_GROUPS, default=RESPONDENT_GROUPS)
    days = st.slider("Lookback days", 30, 365, 180)

    df = load_scores(metric, days, groups)

    if df.empty:
        st.info("No scores yet.")
        return

    out = []
    for g, gdf in df.groupby("grp"):
        gdf = gdf.sort_values("bucket_date").copy()
        gdf["cum_avg"] = gdf["value"].expanding().mean()
        gdf["grp"] = g
        out.append(gdf[["bucket_date","grp","cum_avg"]])
    cum = pd.concat(out)
    line = cum.pivot(index="bucket_date", columns="grp", values="cum_avg")
    st.line_chart(line)

if __name__ == "__main__":
    render()
