"""
Runs the queries of sql/signals.sql with DuckDB on the model table made by
02_clean.py: churn rate by contract type and mean tickets of who left and who stayed
"""

# Imports
from pathlib import Path

import duckdb

# Files: the queries live in sql/ and the model table in outputs/
project_dir = Path(__file__).resolve().parent.parent
sql_file = project_dir / "sql" / "signals.sql"
model_table_file = project_dir / "outputs" / "model_table.csv"

# Give the CSV a table name, so the queries can say "FROM model_table"
duckdb.sql(
    "CREATE VIEW model_table AS "
    f"SELECT * FROM read_csv('{model_table_file.as_posix()}')"
)

# The file has one query per ";": run them one by one and print each result
# (as a pandas table: it prints fine in any terminal)
queries = sql_file.read_text(encoding="utf-8").split(";")
for query in queries:
    if query.strip():
        print("\n\n" + query.strip())
        print("\nResult:")
        print(duckdb.sql(query).df())
