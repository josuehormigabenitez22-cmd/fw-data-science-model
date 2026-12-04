# We are going to create a data exploration file

# Imports
from pathlib import Path

import pandas as pd

# Create a constant with data directory
data_dir = Path("data/")

# Data name lists
data_files = ["clientes.csv", "consumo.csv", "tickets.csv", "bajas.csv", "clientes_hoy.csv"]
data_frame = []
i = 0

# We gonna read files iteratively
for file in data_files:
    data_frame.append(pd.read_csv( data_dir / file ))
    print(file, data_frame[i].shape)
    i += 1
   
