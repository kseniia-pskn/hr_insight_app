import pandas as pd
import sqlalchemy as sa
import streamlit as st
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from services.db import execute_query

st.set_page_config(page_title="Delta Chart", page_icon="↕️", layout="wide")

@st.cache_data(ttl=1800)
def load_metric(metric, period_days):
    # Get more data to ensure we have enough for comparison
    # Use a simpler approach that works with our data
    q = sa.text("""
        SELECT bucket_date, respondent_group AS grp, value
        FROM score_timeseries
        WHERE metric = :m
        ORDER BY bucket_date DESC
        LIMIT 200
    """ )
    return execute_query(q, params={"m": metric})

def render():
    st.title("↕️ Delta Chart (vs previous period)")
    metric = st.selectbox("Metric", ["overall","technical","leadership","sentiment"])
    period_days = st.slider("Period (days)", 7, 120, 30)

    df = load_metric(metric, period_days)

    if df.empty:
        st.info("No data for deltas.")
        return

    # Convert bucket_date to datetime for proper comparison
    df['bucket_date'] = pd.to_datetime(df['bucket_date'])
    
    # Get the most recent date in our data
    most_recent_date = df['bucket_date'].max()
    st.info(f"📅 Most recent data: {most_recent_date.strftime('%Y-%m-%d')}")
    
    # Calculate periods based on available data
    current_period_start = most_recent_date - pd.Timedelta(days=period_days)
    previous_period_start = current_period_start - pd.Timedelta(days=period_days)
    
    # Filter data for current and previous periods
    current_data = df[df["bucket_date"] > current_period_start]
    previous_data = df[(df["bucket_date"] > previous_period_start) & (df["bucket_date"] <= current_period_start)]
    
    if current_data.empty or previous_data.empty:
        st.warning(f"Not enough data for {period_days}-day periods. Try a shorter period.")
        return
    
    # Calculate averages for each group
    current_avg = current_data.groupby("grp")["value"].mean().rename("curr")
    previous_avg = previous_data.groupby("grp")["value"].mean().rename("prev")
    
    # Merge current and previous data
    merged = pd.concat([current_avg, previous_avg], axis=1).fillna(0.0)
    
    # Display metrics
    st.subheader(f"📊 {period_days}-Day Period Comparison")
    st.write(f"**Current Period:** {current_period_start.strftime('%Y-%m-%d')} to {most_recent_date.strftime('%Y-%m-%d')}")
    st.write(f"**Previous Period:** {previous_period_start.strftime('%Y-%m-%d')} to {current_period_start.strftime('%Y-%m-%d')}")
    
    ccols = st.columns(len(merged.index) if len(merged.index) > 0 else 1)
    for i, (grp, row) in enumerate(merged.iterrows()):
        delta = (row["curr"] - row["prev"])
        ccols[i % len(ccols)].metric(
            label=grp.replace("_"," ").title(), 
            value=f"{row['curr']:.2f}", 
            delta=f"{delta:+.2f}"
        )
    
    # Show data summary
    st.subheader("📈 Data Summary")
    summary_df = merged.copy()
    summary_df['delta'] = summary_df['curr'] - summary_df['prev']
    summary_df['delta_pct'] = ((summary_df['curr'] - summary_df['prev']) / summary_df['prev'] * 100).round(1)
    st.dataframe(summary_df, use_container_width=True)

if __name__ == "__main__":
    render()
