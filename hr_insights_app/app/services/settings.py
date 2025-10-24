import os

RESPONDENT_GROUPS = ["teammates", "other_employees", "clients"]

# SQL connection settings
SQL_SERVER = os.getenv("SQL_SERVER")  # e.g., "your-sql-server-name"
SQL_DB = os.getenv("SQL_DB")          # e.g., "hr_insights"
SQL_AUTH = os.getenv("SQL_AUTH", "AAD").upper()  # "AAD" or "SQL"
ODBC_DRIVER = os.getenv("ODBC_DRIVER", "ODBC Driver 18 for SQL Server")

# K-anonymity threshold for displaying group aggregates
K_MIN = int(os.getenv("K_MIN", "5"))
