import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from services.db import execute_query
from services.settings import RESPONDENT_GROUPS
import sqlalchemy as sa

st.set_page_config(page_title="Overview", page_icon="📊", layout="wide")

def render():
    st.title("📊 HR Insights Dashboard")
    st.markdown("Welcome to your comprehensive HR analytics dashboard. Explore key insights and trends across performance reviews, sentiment analysis, and team dynamics.")
    
    # Load key metrics
    try:
        # Get overall performance metrics
        q1 = sa.text("""
            SELECT AVG(score_overall) as avg_overall, 
                   AVG(score_technical) as avg_technical, 
                   AVG(score_leadership) as avg_leadership,
                   COUNT(*) as total_reviews
            FROM reviews
        """)
        review_metrics = execute_query(q1)
        
        # Get sentiment metrics
        q2 = sa.text("""
            SELECT AVG(sentiment_score) as avg_sentiment,
                   COUNT(*) as total_snippets
            FROM transcript_chunks
        """)
        sentiment_metrics = execute_query(q2)
        
        # Get recent trends (last 30 days)
        q3 = sa.text("""
            SELECT respondent_group, metric, AVG(value) as avg_value
            FROM score_timeseries
            WHERE bucket_date >= date('now', '-30 days')
            GROUP BY respondent_group, metric
        """)
        recent_trends = execute_query(q3)
        
        # Get top negative adjectives
        q4 = sa.text("""
            SELECT adjective, SUM(count) as total_count
            FROM adjective_counts
            WHERE adjective IN ('unreliable', 'disorganized', 'unprofessional', 'difficult', 'incompetent', 'lazy', 'arrogant', 'uncooperative', 'inefficient', 'problematic')
            GROUP BY adjective
            ORDER BY total_count DESC
            LIMIT 5
        """)
        negative_adjectives = execute_query(q4)
        
        # Display key metrics
        st.subheader("🎯 Key Performance Indicators")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                label="Overall Score",
                value=f"{review_metrics.iloc[0]['avg_overall']:.2f}",
                delta=None
            )
        
        with col2:
            st.metric(
                label="Technical Score", 
                value=f"{review_metrics.iloc[0]['avg_technical']:.2f}",
                delta=None
            )
        
        with col3:
            st.metric(
                label="Leadership Score",
                value=f"{review_metrics.iloc[0]['avg_leadership']:.2f}",
                delta=None
            )
        
        with col4:
            st.metric(
                label="Sentiment Score",
                value=f"{sentiment_metrics.iloc[0]['avg_sentiment']:.3f}",
                delta=None
            )
        
        # Display data summary
        st.subheader("📈 Data Summary")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.info(f"📝 **Total Reviews:** {review_metrics.iloc[0]['total_reviews']}")
        
        with col2:
            st.info(f"💬 **Transcript Snippets:** {sentiment_metrics.iloc[0]['total_snippets']}")
        
        with col3:
            st.info(f"👥 **Respondent Groups:** {len(RESPONDENT_GROUPS)}")
        
        # Recent performance trends
        if not recent_trends.empty:
            st.subheader("📊 Recent Performance Trends (Last 30 Days)")
            
            # Pivot the data for better visualization
            trends_pivot = recent_trends.pivot(index='respondent_group', columns='metric', values='avg_value')
            
            # Create a heatmap
            fig = px.imshow(
                trends_pivot.values,
                x=trends_pivot.columns,
                y=trends_pivot.index,
                color_continuous_scale='RdYlGn',
                aspect="auto",
                title="Performance Heatmap by Group and Metric"
            )
            fig.update_layout(
                xaxis_title="Metrics",
                yaxis_title="Respondent Groups",
                height=400
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # Top negative adjectives
        if not negative_adjectives.empty:
            st.subheader("😞 Most Common Negative Feedback")
            
            # Create a horizontal bar chart
            fig = px.bar(
                negative_adjectives,
                x='total_count',
                y='adjective',
                orientation='h',
                color='total_count',
                color_continuous_scale='Reds',
                title="Top Negative Adjectives Mentioned"
            )
            fig.update_layout(
                xaxis_title="Total Mentions",
                yaxis_title="Adjectives",
                height=400
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # Quick insights
        st.subheader("🔍 Quick Insights")
        
        # Calculate some insights
        overall_score = review_metrics.iloc[0]['avg_overall']
        sentiment_score = sentiment_metrics.iloc[0]['avg_sentiment']
        
        insights = []
        
        if overall_score < 3.0:
            insights.append("⚠️ **Performance Alert:** Overall scores are below 3.0, indicating significant performance concerns.")
        
        if sentiment_score < 0:
            insights.append("😞 **Sentiment Warning:** Average sentiment is negative, suggesting team morale issues.")
        
        if not negative_adjectives.empty and negative_adjectives.iloc[0]['total_count'] > 1000:
            top_negative = negative_adjectives.iloc[0]['adjective']
            insights.append(f"🚨 **Feedback Focus:** '{top_negative}' is the most mentioned negative term - consider targeted improvement initiatives.")
        
        if overall_score >= 4.0 and sentiment_score > 0.2:
            insights.append("✅ **Positive Trend:** Strong performance scores and positive sentiment indicate healthy team dynamics.")
        
        if not insights:
            insights.append("📊 **Data Available:** Explore the detailed pages in the sidebar for comprehensive analysis.")
        
        for insight in insights:
            st.write(insight)
        
        
    except Exception as e:
        st.error(f"Error loading dashboard data: {str(e)}")
        st.info("Please ensure the database is properly set up and contains data.")

render()