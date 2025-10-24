# HR Insights Visualization Tool (Streamlit + Azure SQL)

This is a ready-to-run Streamlit dashboard for HR analytics across performance reviews, questionnaires, and meeting transcripts.

## Features
- Top 10 positive/negative transcript snippets
- Cumulative score progression (running average)
- Delta chart (period-over-period change)
- Spider plot (performance dimensions)
- Adjective frequency over time
- Sentiment composition (positive/neutral/negative)
- Filters by **respondent_group**: teammates, other_employees, clients

## Architecture
- **Clean separation**: `main.py` handles app startup, `pages/` contains all UI content
- **Modular design**: Each page is a separate module for easy maintenance
- **No sidebar clutter**: Main app doesn't appear as a separate page in the sidebar

## Data Model (Expected Tables)
See `schema.sql` for `CREATE TABLE` statements:
- `reviews`
- `survey_responses`
- `transcript_chunks`
- `adjective_counts`
- `score_timeseries`

## Quickstart (Local)

### Option 1: Quick Start with Sample Data
1. Python 3.10+ recommended
2. Install dependencies: `pip install -r requirements.txt`
3. Run the app: `./run_app.sh`
   - This will automatically create sample data and start the app
   - The app will be available at `http://localhost:8501`

### Option 2: Manual Setup
1. Python 3.10+ recommended
2. `pip install -r requirements.txt`
3. Create sample data: `python3 create_sample_data.py`
4. Run the app:
   ```bash
   cd app
   streamlit run Main.py
   ```

### Option 3: With Azure SQL Database
1. Set environment variables (e.g. in a `.env` file and load via your shell):
   ```bash
   export SQL_SERVER="your-sql-server-name"
   export SQL_DB="hr_insights"
   export SQL_AUTH="AAD"  # or "SQL"
   # If SQL_AUTH=SQL:
   export SQL_USER="..."
   export SQL_PASSWORD="..."
   ```
2. Run: `cd app && streamlit run Main.py`

## Azure Connectivity
- Uses **Managed Identity** (AAD) by default.
- Requires ODBC 18 driver installed in Docker/host.
- For App Service or Container Apps, configure `SQL_SERVER`, `SQL_DB`, `SQL_AUTH` and (if needed) `SQL_USER`/`SQL_PASSWORD` as application settings.

## Notes
- **Local Development**: The app automatically uses SQLite (`hr_insights.db`) when no Azure SQL configuration is provided.
- **Sample Data**: Run `python3 create_sample_data.py` to generate sample data for testing.
- K-anonymity: enforce minimum counts in queries/visuals as needed.
- For NLP (sentiment, adjectives) compute and load into `score_timeseries` and `adjective_counts` via your model pipeline.
