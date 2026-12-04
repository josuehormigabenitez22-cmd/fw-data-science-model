# We are going to create a data exploration file

# Imports
from pathlib import Path

import pandas as pd

# Create a constant with data directory
data_dir = "C:/Users/josue/Desktop/GitHub/big-data/data-science-proyects/real-world/first-week-as-data-science/data"

# Data name lists
data_files = ["clientes.csv", "consumo.csv", "tickets.csv", "bajas.csv", "clientes_hoy.csv"]
data_frame = []

# We gonna read files iteratively
for file in data_files:
    data_frame.append(pd.read_csv(Path(data_dir) / file ))

# We print the number of rows and columns packagin it on zip
for nombre, df in zip(data_files, data_frame):
    print(nombre, df.shape)