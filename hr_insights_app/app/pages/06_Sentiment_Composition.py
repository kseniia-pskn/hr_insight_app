import pandas as pd
import sqlalchemy as sa
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from services.db import execute_query
from services.settings import RESPONDENT_GROUPS

st.set_page_config(page_title="Sentiment Composition", page_icon="🧱", layout="wide")

def _labelize(x, eps=0.05):
    if x > eps: return "positive"
    if x < -eps: return "negative"
    return "neutral"

@st.cache_data(ttl=1800)
def load_sentiment(days):
    q = sa.text("""
        SELECT respondent_group AS grp, value AS sentiment, bucket_date
        FROM score_timeseries
        WHERE metric = 'sentiment'
          AND bucket_date >= date('now', '-' || :d || ' days')
    """ )
    return execute_query(q, params={"d": days})

def render():
    st.title("🧱 Sentiment Composition (P / Neut / N)")
    days = st.slider("Lookback days", 30, 365, 180)

    df = load_sentiment(days)

    if df.empty:
        st.info("No sentiment values.")
        return

    df["label"] = df["sentiment"].apply(_labelize)
    comp = (df.groupby(["grp","label"])
              .size()
              .reset_index(name="count"))
    groups = RESPONDENT_GROUPS
    bar = comp.pivot(index="grp", columns="label", values="count").fillna(0).reindex(groups)
    
    # Create a custom color mapping
    color_map = {
        'positive': '#00FF00',    # Green
        'neutral': '#87CEEB',    # Light blue (Sky blue)
        'negative': '#FF0000'     # Red
    }
    
    # Create Plotly bar chart with custom colors
    fig = go.Figure()
    
    # Add bars for each sentiment category
    for sentiment in ['positive', 'neutral', 'negative']:
        if sentiment in bar.columns:
            fig.add_trace(go.Bar(
                name=sentiment.title(),
                x=bar.index,
                y=bar[sentiment],
                marker_color=color_map[sentiment],
                text=bar[sentiment],
                textposition='auto'
            ))
    
    # Update layout
    fig.update_layout(
        title="Sentiment Composition by Respondent Group",
        xaxis_title="Respondent Group",
        yaxis_title="Count",
        barmode='group',
        height=500,
        showlegend=True
    )
    
    # Display the chart
    st.plotly_chart(fig, use_container_width=True)
    
    # Also show the data table
    st.subheader("Data Summary")
    st.dataframe(bar, use_container_width=True)

if __name__ == "__main__":
    render()
