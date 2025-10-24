import pandas as pd
import sqlalchemy as sa
import streamlit as st
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from services.db import execute_query
from services.settings import RESPONDENT_GROUPS

st.set_page_config(page_title="Top Snippets", page_icon="🔎", layout="wide")

def render():
    st.title("🔎 Top 10 Positive / Negative Snippets")
    group = st.selectbox("Respondent group", RESPONDENT_GROUPS, index=0)
    days = st.slider("Lookback days", 7, 180, 30)

    q = sa.text("""
        SELECT text, sentiment_score, created_at, meeting_id
        FROM transcript_chunks
        WHERE respondent_group = :g
          AND created_at >= datetime('now', '-' || :d || ' days')
          AND LENGTH(text) > 40
        ORDER BY created_at DESC
        LIMIT 400
    """ )
    df = execute_query(q, params={"g": group, "d": days})

    if df.empty:
        st.info("No transcript snippets yet.")
        return

    pos = df.sort_values("sentiment_score", ascending=False).head(10)
    neg = df.sort_values("sentiment_score", ascending=True).head(10)

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Most Positive")
        for _, r in pos.iterrows():
            st.write(f"**{r.sentiment_score:+.3f}** — *{pd.to_datetime(r.created_at).date()}* — m#{r.meeting_id}")
            st.write(r.text[:400] + ("…" if len(r.text) > 400 else ""))
            st.divider()
    with col2:
        st.subheader("Most Negative")
        for _, r in neg.iterrows():
            st.write(f"**{r.sentiment_score:+.3f}** — *{pd.to_datetime(r.created_at).date()}* — m#{r.meeting_id}")
            st.write(r.text[:400] + ("…" if len(r.text) > 400 else ""))
            st.divider()

if __name__ == "__main__":
    render()
