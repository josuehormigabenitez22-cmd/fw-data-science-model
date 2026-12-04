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
