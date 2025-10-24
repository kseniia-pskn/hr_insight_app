#!/bin/bash

# HR Insights App Startup Script

echo "🚀 Starting HR Insights App..."

# Check if sample data exists
if [ ! -f "hr_insights.db" ]; then
    echo "📊 Creating sample data..."
    python3 create_sample_data.py
fi

# Navigate to app directory and start Streamlit
echo "🌐 Starting Streamlit server..."
cd app
streamlit run Main.py
