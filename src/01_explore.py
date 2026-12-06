"""
Loads the five CSV extracts from data/ and checks their shape,
column types, how they join by cliente_id and how many rows each customer has
"""

# Imports
from pathlib import Path

import pandas as pd

pd.set_option("display.max_columns", None)

# Create a constant with data directory
data_dir = Path(__file__).resolve().parent.parent / "data"

# Data name lists
data_files = ["clientes", "consumo", "tickets", "bajas", "clientes_hoy"]
tables = {}

# We gonna read files iteratively
print("\n\nPrint number of rows and columns:")
for file in data_files:
    tables[file] = pd.read_csv(data_dir / f"{file}.csv")
    print(file, tables[file].shape)

# Print client file colum types
print("\n\nPrint the column type:")
clients_dataset_types = tables["clientes"].dtypes
print(clients_dataset_types)

# Print the head of the dataset "clientes"
print("\n\nPrint of 'clients' dataset head:")
print(tables["clientes"].head())

# Comparation into "clients_dataset_columns" and "clients_today_dataset_columns" datasets
clients_dataset_columns = tables["clientes"].columns
clients_today_dataset_columns = tables["clientes_hoy"].columns
print("\n\nWhat columns are in 'clients' dataset and not in 'clients_today' dataset -> ", 
      set(clients_dataset_columns) - set(clients_today_dataset_columns))
