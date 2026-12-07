"""
Cleans the five CSV extracts from data/ (money, dates and categories),
checks that nothing was lost by the way and saves the clean tables in outputs/
"""

# Imports
from pathlib import Path

import pandas as pd

from cleaning import (
    churn_reason_map,
    clean_category,
    clean_clients,
    clean_money,
    contact_reason_map,
    parse_dates,
    parse_month,
)

# Folders: data/ is read only, everything we create goes to outputs/
data_dir = Path(__file__).resolve().parent.parent / "data"
outputs_dir = Path(__file__).resolve().parent.parent / "outputs"

# Read the five files into a dict of tables
data_files = ["clientes", "consumo", "tickets", "bajas", "clientes_hoy"]
tables = {}
for file in data_files:
    tables[file] = pd.read_csv(data_dir / f"{file}.csv")

# Clean the two clients tables with the same function
clientes = clean_clients(tables["clientes"])
clientes_hoy = clean_clients(tables["clientes_hoy"])

# Clean "consumo": month as a date and monthly cost as a number
consumo = tables["consumo"].copy()
consumo["mes"] = parse_month(consumo["mes"])
consumo["coste_mes"] = clean_money(consumo["coste_mes"])

# Clean "tickets": contact date and contact reason
tickets = tables["tickets"].copy()
tickets["fecha"] = parse_dates(tickets["fecha"])
tickets["motivo_contacto"] = clean_category(
    tickets["motivo_contacto"], contact_reason_map
)

# Clean "bajas": churn date and churn reason
bajas = tables["bajas"].copy()
bajas["fecha_baja"] = parse_dates(bajas["fecha_baja"])
bajas["motivo_baja"] = clean_category(bajas["motivo_baja"], churn_reason_map)

# Drop the orphan tickets (clients that do not exist) and say how many
is_known_client = tickets["cliente_id"].isin(clientes["cliente_id"])
print("\n\nOrphan tickets dropped (cliente_id not in 'clientes'):")
print((~is_known_client).sum(), "of", len(tickets))
tickets = tickets[is_known_client]

# Check exercise 3.1: the mean monthly fee must be a normal number
print("\n\nMean monthly fee (expected 42.69 EUR):")
print(round(clientes["cuota_mensual"].mean(), 2))

# Check exercise 3.2: three contract types and no variant left out
print("\n\nContract types after cleaning:")
print(clientes["tipo_contrato"].value_counts(dropna=False).sort_index())

# Check the other categories after cleaning
print("\n\nPayment methods after cleaning:")
print(clientes["forma_pago"].value_counts(dropna=False))
print("\n\nProvinces after cleaning:")
print(clientes["provincia"].value_counts(dropna=False))
print("\n\nContact reasons after cleaning:")
print(tickets["motivo_contacto"].value_counts(dropna=False))
print("\n\nChurn reasons after cleaning:")
print(bajas["motivo_baja"].value_counts(dropna=False))

# Check that no value was lost when cleaning (a failed conversion becomes NaN)
print("\n\nMissing values after cleaning (only the ones we already knew):")
print("clientes:", clientes.isnull().sum().to_dict())
print("clientes_hoy:", clientes_hoy.isnull().sum().to_dict())
print("consumo:", consumo.isnull().sum().to_dict())
print("tickets:", tickets.isnull().sum().to_dict())
print("bajas:", bajas.isnull().sum().to_dict())

# Now that they are real dates, min and max give the real date range
print("\n\nReal date ranges:")
print("fecha_alta:", clientes["fecha_alta"].min(), "-", clientes["fecha_alta"].max())
print("consumo mes:", consumo["mes"].min(), "-", consumo["mes"].max())
print("tickets fecha:", tickets["fecha"].min(), "-", tickets["fecha"].max())
print("fecha_baja:", bajas["fecha_baja"].min(), "-", bajas["fecha_baja"].max())

# Save the clean tables in outputs/ (create the folder if it does not exist)
outputs_dir.mkdir(exist_ok=True)
clientes.to_csv(outputs_dir / "clientes_clean.csv", index=False)
clientes_hoy.to_csv(outputs_dir / "clientes_hoy_clean.csv", index=False)
consumo.to_csv(outputs_dir / "consumo_clean.csv", index=False)
tickets.to_csv(outputs_dir / "tickets_clean.csv", index=False)
bajas.to_csv(outputs_dir / "bajas_clean.csv", index=False)
print("\n\nClean tables saved in:", outputs_dir)
