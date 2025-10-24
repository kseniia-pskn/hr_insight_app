import streamlit as st
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

st.set_page_config(page_title="HR Insights Dashboard", page_icon="📊", layout="wide")
st.sidebar.title("HR Insights Dashboard")

def render():
    st.title("📊 HR Insights Dashboard")
    st.subheader("🧭 Navigation Guide")
    st.markdown("""
        Use the sidebar **Pages** to explore detailed analytics:
        - **🔎 Top Snippets**: See the most positive and negative feedback
        - **📈 Cumulative Progression**: Track performance trends over time
        - **↕️ Delta Chart**: Compare current vs previous period performance
        - **🕸️ Spider Plot**: Visualize performance across different dimensions
        - **📈 Adjective Frequency**: Monitor how feedback language changes over time
        - **🧱 Sentiment Composition**: Analyze sentiment distribution by group
    """)
    
    # Add some additional welcome content
    st.markdown("---")
    st.markdown("### 🎯 Welcome to Your HR Analytics Dashboard")
    st.markdown("""
        This comprehensive dashboard provides insights into employee performance, 
        sentiment analysis, and team dynamics. Navigate through the different 
        pages using the sidebar to explore various analytics and visualizations.
    """)
  
if __name__ == "__main__":
    render()
