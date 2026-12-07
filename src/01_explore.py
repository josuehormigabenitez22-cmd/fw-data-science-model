"""
Loads the five CSV extracts from data/ and checks their shape,
column types, how they join by cliente_id and how many rows each customer has
"""

# Imports
from pathlib import Path

import pandas as pd

# Show all the columns when printing a table (no "..." in the middle)
pd.set_option("display.max_columns", None)

# Create a constant with data directory
data_dir = Path(__file__).resolve().parent.parent / "data"

# Data name lists
data_files = ["clientes", "consumo", "tickets", "bajas", "clientes_hoy"]
tables = {}

# Read the files one by one and print their shape
print("\n\nPrint number of rows and columns:")
for file in data_files:
    tables[file] = pd.read_csv(data_dir / f"{file}.csv")
    print(file, tables[file].shape)

# Print the column types of "clientes"
print("\n\nPrint the column type:")
clients_dataset_types = tables["clientes"].dtypes
print(clients_dataset_types)

# Print the head of the dataset "clientes"
print("\n\nPrint of 'clients' dataset head:")
print(tables["clientes"].head())

# Compare the columns of "clientes" and "clientes_hoy"
clients_dataset_columns = tables["clientes"].columns
clients_today_dataset_columns = tables["clientes_hoy"].columns
print(
    "\n\nWhat columns are in 'clients' dataset and not in 'clients_today' dataset ->",
    set(clients_dataset_columns) - set(clients_today_dataset_columns),
)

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
client_id_bajas_datasets = set(tables["bajas"]["cliente_id"])

# Client_id 'clientes' datasets
client_id_clientes_datasets = set(tables["clientes"]["cliente_id"])

# Are there any orphaned casualties?
orphaned_casualties = client_id_bajas_datasets - client_id_clientes_datasets
print("\n\nAre there any orphaned casualties?")
if len(orphaned_casualties) == 0:
    print("NO->", len(orphaned_casualties))
else:
    print("YES ->", len(orphaned_casualties))

# Client_id 'clientes_hoy' datasets
client_id_clientes_hoy_datasets = set(tables["clientes_hoy"]["cliente_id"])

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

# Check the number of rows of "consumo" dataset
long_consumo_dataset = len(tables["consumo"])
print("\n\nThe number of rows of the dataset 'consumo' is:")
print(long_consumo_dataset)

# Check the number of distinct clients in "consumo" (only the cliente_id column)
number_clients_consumo_dataset = tables["consumo"]["cliente_id"].nunique()
print("\n\nThe number of distinct clients in 'consumo' is:")
print(number_clients_consumo_dataset)

# Count how many rows (months) each client has in "consumo"
rows_per_client_consumo = tables["consumo"]["cliente_id"].value_counts()
print("\n\nRows per client in 'consumo' (min-max):")
print(rows_per_client_consumo.min(), "-", rows_per_client_consumo.max())

# Check which months there are in "consumo" and how they are written
months_consumo_dataset = tables["consumo"]["mes"].value_counts()
print("\n\nMonths in 'consumo' and how many rows each one has:")
print(months_consumo_dataset)

# Count the missing values (NaN) per column in "clientes"
missing_values_clientes = tables["clientes"].isnull().sum()
print("\n\nMissing values per column in 'clientes':")
print(missing_values_clientes)

# Count the missing values (NaN) per column in "clientes_hoy"
missing_values_clientes_hoy = tables["clientes_hoy"].isnull().sum()
print("\n\nMissing values per column in 'clientes_hoy':")
print(missing_values_clientes_hoy)

# Mask: True if the client is in "bajas" (all bajas, not only apr-jun yet)
is_churned = tables["clientes"]["cliente_id"].isin(tables["bajas"]["cliente_id"])

# Mask: True if the client has no antiguedad_meses
is_tenure_missing = tables["clientes"]["antiguedad_meses"].isnull()

# Churn rate (mean of a True/False mask = share of True) for each group
churn_rate_all = is_churned.mean()
churn_rate_tenure_missing = is_churned[is_tenure_missing].mean()
churn_rate_tenure_known = is_churned[~is_tenure_missing].mean()
print("\n\nChurn rate of all clients:", churn_rate_all)
print("Churn rate of clients without antiguedad:", churn_rate_tenure_missing)
print("Churn rate of clients with antiguedad:", churn_rate_tenure_known)

# The trap: min and max of fecha_baja as text (compared letter by letter)
fecha_baja_text = tables["bajas"]["fecha_baja"]
print("\n\nMin and max of 'fecha_baja' as text (NOT the real date range):")
print(fecha_baja_text.min(), "-", fecha_baja_text.max())

# Print a random sample of fecha_baja to see how dates are written
print("\n\nRandom sample of 'fecha_baja':")
print(fecha_baja_text.sample(20, random_state=42))

# Count how many rows use each date format (by its separator)
rows_with_dash = fecha_baja_text.str.contains("-").sum()
rows_with_slash = fecha_baja_text.str.contains("/").sum()
rows_with_space = fecha_baja_text.str.contains(" ").sum()
print("\n\nRows per date format in 'fecha_baja':")
print("yyyy-mm-dd (dash):", rows_with_dash)
print("dd/mm/yyyy (slash):", rows_with_slash)
print("d mes yyyy (space):", rows_with_space)
print("Total:", rows_with_dash + rows_with_slash + rows_with_space)
