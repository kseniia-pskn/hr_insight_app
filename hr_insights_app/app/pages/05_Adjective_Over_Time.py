import pandas as pd
import sqlalchemy as sa
import streamlit as st
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from services.db import execute_query
from services.settings import RESPONDENT_GROUPS

st.set_page_config(page_title="Adjective Over Time", page_icon="📈", layout="wide")

@st.cache_data(ttl=1800)
def load_adj(adj, groups):
    # Create placeholders for the IN clause
    placeholders = ",".join([f"'{group}'" for group in groups])
    q = sa.text(f"""
        SELECT bucket_date, respondent_group AS grp, adjective, SUM(count) AS cnt
        FROM adjective_counts
        WHERE adjective = :a
          AND respondent_group IN ({placeholders})
        GROUP BY bucket_date, respondent_group, adjective
    """ )
    return execute_query(q, params={"a": adj.lower()})

def render():
    st.title("📈 Adjective Frequency Over Time")
    adj = st.text_input("Adjective to track (lemma, lowercase)", "collaborative")
    groups = st.multiselect("Groups", RESPONDENT_GROUPS, default=RESPONDENT_GROUPS)

    df = load_adj(adj, groups)

    if df.empty:
        st.info("No counts for that adjective yet.")
        return

    line = df.pivot(index="bucket_date", columns="grp", values="cnt").sort_index().fillna(0)
    st.line_chart(line)

if __name__ == "__main__":
    render()
