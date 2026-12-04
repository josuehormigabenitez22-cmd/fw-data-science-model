"""
Loads the five CSV extracts from data/ and checks their shape,
column types, how they join by cliente_id and how many rows each customer has
"""

# Imports
from pathlib import Path

import pandas as pd

# Create a constant with data directory
data_dir = Path(__file__).resolve().parent.parent / "data"

# Data name lists
data_files = ["clientes", "consumo", "tickets", "bajas", "clientes_hoy"]
tables = {}

# We gonna read files iteratively
for file in data_files:
    tables[file] = pd.read_csv(data_dir / f"{file}.csv")
    print(file, tables[file].shape)

# Print client file colum types
print("\n\nPrint the colum types:\n")

tipos = {}

for columna in tables["clientes"].columns:
    tipos[columna] =  tables["clientes"][columna].dtype
print(pd.Series(tipos))

# Print the head of the dataset "clientes"
print("\n\nPrint of 'clients' dataset head:\n")
print(tables["clientes"].head())

# Comparation into "clientes" and "clientes_hoy" datasets
clients = set(tables["clientes"])
clients_today = set(tables["clientes_hoy"])

print("\n\nWhat columns are in 'clients' dataset and not in 'clients_today' dataset -> ", clients - clients_today)
