import os
import urllib.parse
import sqlalchemy as sa
from azure.identity import DefaultAzureCredential
from .settings import SQL_SERVER, SQL_DB, SQL_AUTH, ODBC_DRIVER

def _local_engine():
    """Create a local SQLite engine for development/testing"""
    import os
    # Get the absolute path to the database file in the parent directory
    current_file = os.path.abspath(__file__)
    services_dir = os.path.dirname(current_file)
    app_dir = os.path.dirname(services_dir)
    project_root = os.path.dirname(app_dir)
    db_path = os.path.join(project_root, "hr_insights.db")
    return sa.create_engine(f"sqlite:///{db_path}")

def _aad_engine():
    credential = DefaultAzureCredential(exclude_interactive_browser_credential=False)
    token = credential.get_token("https://database.windows.net/.default").token
    conn_str = (
        f"mssql+pyodbc://@{SQL_SERVER}.database.windows.net:1433/{SQL_DB}"
        f"?driver={ODBC_DRIVER.replace(' ', '+')}&Encrypt=yes&TrustServerCertificate=no&Connection+Timeout=30"
    )
    # 1256 is SQL_COPT_SS_ACCESS_TOKEN
    return sa.create_engine(conn_str, connect_args={'attrs_before': {1256: token}})

def _sql_auth_engine():
    user = os.environ["SQL_USER"]
    password = urllib.parse.quote_plus(os.environ["SQL_PASSWORD"])
    conn_str = (
        f"mssql+pyodbc://{user}:{password}@{SQL_SERVER}.database.windows.net:1433/{SQL_DB}"
        f"?driver={ODBC_DRIVER.replace(' ', '+')}&Encrypt=yes&TrustServerCertificate=no&Connection+Timeout=30"
    )
    return sa.create_engine(conn_str)

def get_engine():
    # Use local SQLite if no Azure SQL configuration is provided
    if not SQL_SERVER or not SQL_DB:
        return _local_engine()
    
    if SQL_AUTH == "AAD":
        return _aad_engine()
    return _sql_auth_engine()

def execute_query(query, params=None):
    """Execute a query and return results as a pandas DataFrame"""
    import pandas as pd
    
    engine = get_engine()
    
    # For SQLAlchemy 2.0+, we need to use the connection context manager
    with engine.connect() as connection:
        if params:
            result = connection.execute(query, params)
        else:
            result = connection.execute(query)
        
        # Convert to DataFrame
        columns = result.keys()
        data = result.fetchall()
        return pd.DataFrame(data, columns=columns)
