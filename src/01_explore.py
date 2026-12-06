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

# Check the longitude of "clients" dataset
long_clients_dataset = len(tables["clientes"])
print("\n\nThe longitud of the dataset 'clientes' it's:")
print(long_clients_dataset)

# Check the number of unique values (distinct)
number_unique_values_clients_dataset = tables["clientes"].nunique()
print("\n\nThe unique values are:")
print(number_unique_values_clients_dataset)

# Check the longitude of "bajas" dataset
long_bajas_dataset = len(tables["bajas"])
print("\n\nThe longitud of the dataset 'bajas' it's:")
print(long_bajas_dataset)

# Check the number of unique values (distinct)
number_unique_values_bajas_dataset = tables["bajas"].nunique()
print("\n\nThe unique values are:")
print(number_unique_values_bajas_dataset)

# Client_id 'bajas' datasets
client_id_bajas_datasets = set(tables["bajas"]["cliente_id"].tolist())

# Client_id 'clientes' datasets
client_id_clientes_datasets = set(tables["clientes"]["cliente_id"].tolist())

# Are there any orphaned casualties?
orphaned_casualties = client_id_bajas_datasets - client_id_clientes_datasets
print("\n\nAre there any orphaned casualties?")
if len(orphaned_casualties) == 0:
    print("NO->", len(orphaned_casualties))
else:
    print("YES ->", len(orphaned_casualties))

# Client_id 'clientes_hoy' datasets
client_id_clientes_hoy_datasets = set(tables["clientes_hoy"]["cliente_id"].tolist())

# Are there any clients_today who are not in 'clientes'? (difference with -)
clientes_hoy_not_in_clientes = (
    client_id_clientes_hoy_datasets - client_id_clientes_datasets
)
print("\n\nAre there any clients_today who are not in 'clientes'?")
if len(clientes_hoy_not_in_clientes) == 0:
    print("NO ->", len(clientes_hoy_not_in_clientes))
else:
    print("YES ->", len(clientes_hoy_not_in_clientes))

# Are there any clients_today who are also in 'bajas'? (intersection with &)
clientes_hoy_in_bajas = client_id_clientes_hoy_datasets & client_id_bajas_datasets
print("\n\nAre there any clients_today who are also in 'bajas'?")
if len(clientes_hoy_in_bajas) == 0:
    print("NO ->", len(clientes_hoy_in_bajas))
else:
    print("YES ->", len(clientes_hoy_in_bajas))