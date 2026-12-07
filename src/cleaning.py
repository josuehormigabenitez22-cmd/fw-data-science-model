"""
Reusable cleaning functions for the FibraNova extracts.
02_clean.py uses them to clean the tables and tests/test_cleaning.py checks them
"""

# Imports
import pandas as pd

# Spanish month abbreviations and their number (for dates like "9 abr 2024")
spanish_months = {
    "ene": "01",
    "feb": "02",
    "mar": "03",
    "abr": "04",
    "may": "05",
    "jun": "06",
    "jul": "07",
    "ago": "08",
    "sep": "09",
    "oct": "10",
    "nov": "11",
    "dic": "12",
}

# Accented vowels and their plain version (so "Málaga" and "Malaga" are the same)
accents = {"á": "a", "é": "e", "í": "i", "ó": "o", "ú": "u"}

# Canonical values for each dirty category (keys are already normalized text)
contract_map = {
    "mensual": "mensual",
    "anual": "anual",
    "dos_anios": "dos_anios",
    "dos años": "dos_anios",
    "2 años": "dos_anios",
}
contact_reason_map = {
    "consulta": "consulta",
    "facturacion": "facturacion",
    "factura": "facturacion",
    "averia": "averia",
    "baja": "baja",
    "quiero darme de baja": "baja",
}
churn_reason_map = {
    "competencia": "competencia",
    "precio": "precio",
    "mala atencion": "mala_atencion",
    "mala_atencion": "mala_atencion",
    "mudanza": "mudanza",
}


def clean_money(series):
    """Turn money text like "29,90 €" or "42.32" into a float."""
    # Remove the euro sign and the spaces
    text = series.str.replace("€", "", regex=False)
    text = text.str.replace(" ", "", regex=False)

    # Change the decimal comma into a decimal point and convert to number
    text = text.str.replace(",", ".", regex=False)
    return text.astype(float)


def normalize_text(series):
    """Strip spaces, lower the case and remove accents: " MÁLAGA" -> "malaga"."""
    # Remove spaces at both ends and write everything in lowercase
    text = series.str.strip().str.lower()

    # Replace each accented vowel with its plain version
    for accented, plain in accents.items():
        text = text.str.replace(accented, plain, regex=False)
    return text


def clean_category(series, mapping):
    """Normalize the text and map every variant to its canonical value.
    Values that are not in the mapping become NaN (so they can be counted)."""
    return normalize_text(series).map(mapping)


def parse_dates(series):
    """Turn dates written as "2024-03-14", "14/03/2024" or "14 mar 2024" into dates."""
    # Rewrite "14 mar 2024" as "14/03/2024" so only two formats are left
    text = series.str.strip().str.lower()
    for name, number in spanish_months.items():
        text = text.str.replace(f" {name} ", f"/{number}/", regex=False)

    # Read each format with its explicit pattern (day first, Spanish style)
    iso_dates = pd.to_datetime(text, format="%Y-%m-%d", errors="coerce")
    slash_dates = pd.to_datetime(text, format="%d/%m/%Y", errors="coerce")

    # Keep the ISO date when it exists, otherwise the slash date
    return iso_dates.fillna(slash_dates)


def parse_month(series):
    """Turn months like "2024-01" or "ene 2024" into the first day of that month."""
    # Rewrite "ene 2024" as "01 2024" so only two formats are left
    text = series.str.strip().str.lower()
    for name, number in spanish_months.items():
        text = text.str.replace(f"{name} ", f"{number} ", regex=False)

    # Read each format with its explicit pattern
    iso_months = pd.to_datetime(text, format="%Y-%m", errors="coerce")
    spanish_style_months = pd.to_datetime(text, format="%m %Y", errors="coerce")

    # Keep the ISO month when it exists, otherwise the other one
    return iso_months.fillna(spanish_style_months)


def clean_clients(table):
    """Clean a clients table (works for both clientes and clientes_hoy)."""
    # Work on a copy so the original table is not changed
    table = table.copy()

    # Types first: money and dates
    table["cuota_mensual"] = clean_money(table["cuota_mensual"])
    table["fecha_alta"] = parse_dates(table["fecha_alta"])

    # Then the categories
    table["tipo_contrato"] = clean_category(table["tipo_contrato"], contract_map)
    table["forma_pago"] = normalize_text(table["forma_pago"])
    table["producto"] = normalize_text(table["producto"])
    table["provincia"] = normalize_text(table["provincia"])
    return table
