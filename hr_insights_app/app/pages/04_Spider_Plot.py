import numpy as np
import pandas as pd
import sqlalchemy as sa
import streamlit as st
import matplotlib.pyplot as plt
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from services.db import execute_query
from services.settings import RESPONDENT_GROUPS

st.set_page_config(page_title="Spider Plot", page_icon="🕸️", layout="wide")

@st.cache_data(ttl=1800)
def load_profile(dims):
    # Create placeholders for the IN clause
    placeholders = ",".join([f"'{dim}'" for dim in dims])
    q = sa.text(f"""
        SELECT respondent_group AS grp, metric, AVG(value) AS val
        FROM score_timeseries
        WHERE metric IN ({placeholders})
          AND bucket_date >= date('now', '-90 days')
        GROUP BY respondent_group, metric
    """ )
    return execute_query(q)

def render():
    st.title("🕸️ Spider Plot (Performance Dimensions)")
    dims = st.multiselect("Dimensions", ["overall","technical","leadership","communication"], default=["overall","technical","leadership","communication"])
    groups = st.multiselect("Groups", RESPONDENT_GROUPS, default=["teammates","clients"])

    if not dims:
        st.info("Choose at least one dimension.")
        return

    df = load_profile(dims)
    df = df[df["grp"].isin(groups)]

    if df.empty:
        st.info("No data for spider plot.")
        return

    angles = np.linspace(0, 2*np.pi, len(dims), endpoint=False).tolist()
    angles += angles[:1]

    fig = plt.figure(figsize=(5,5))
    ax = plt.subplot(111, polar=True)
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels([d.title() for d in dims])
    ax.set_rlabel_position(0)

    for g, gdf in df.groupby("grp"):
        vals = [gdf[gdf["metric"]==d]["val"].mean() if d in gdf["metric"].values else 0 for d in dims]
        vals += vals[:1]
        ax.plot(angles, vals, linewidth=2)
        ax.fill(angles, vals, alpha=0.1, linewidth=0)

    st.pyplot(fig)

if __name__ == "__main__":
    render()
