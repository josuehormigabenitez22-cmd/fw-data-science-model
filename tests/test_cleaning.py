"""
Tests for the cleaning functions in src/cleaning.py.
Each test builds a tiny Series by hand and checks the cleaned result
"""

# Imports
import pandas as pd

from cleaning import (
    clean_category,
    clean_money,
    contract_map,
    normalize_text,
    parse_dates,
    parse_month,
)


# Money text with euro sign, comma or point must become the same kind of number
def test_clean_money():
    dirty = pd.Series(["29,90 €", "42.32", " 15,75 € "])
    assert clean_money(dirty).tolist() == [29.90, 42.32, 15.75]


# Spaces, upper case and accents must not create different values
def test_normalize_text():
    dirty = pd.Series([" MÁLAGA", "malaga ", "Málaga"])
    assert normalize_text(dirty).tolist() == ["malaga", "malaga", "malaga"]


# Every contract variant must end in one of the three canonical values
def test_clean_category_contract():
    dirty = pd.Series(["MENSUAL", "Anual", "2 años", "dos años", "dos_anios"])
    expected = ["mensual", "anual", "dos_anios", "dos_anios", "dos_anios"]
    assert clean_category(dirty, contract_map).tolist() == expected


# An unknown variant must become NaN, so it can be counted and not hidden
def test_clean_category_unknown_is_missing():
    dirty = pd.Series(["semanal"])
    assert clean_category(dirty, contract_map).isnull().all()


# The three date formats must give the same date, reading the day first
def test_parse_dates():
    dirty = pd.Series(["2024-03-14", "14/03/2024", "14 mar 2024", "03/04/2024"])
    expected = [
        pd.Timestamp("2024-03-14"),
        pd.Timestamp("2024-03-14"),
        pd.Timestamp("2024-03-14"),
        pd.Timestamp("2024-04-03"),
    ]
    assert parse_dates(dirty).tolist() == expected


# The two month formats must give the first day of the same month
def test_parse_month():
    dirty = pd.Series(["2024-01", "ene 2024"])
    expected = [pd.Timestamp("2024-01-01"), pd.Timestamp("2024-01-01")]
    assert parse_month(dirty).tolist() == expected
