# FibraNova — Churn risk model

[Español](README.md) · **English**

FibraNova is a fictional telecom company. Its retention team can only call a few thousand
clients a month, so it needs to know who to call first. This project cleans the client
data, trains an **honest** model (it only uses data that exists at prediction time) and
delivers the list of the **2,000 active clients most likely to leave**.

The first model was 99 % accurate, but it was fake: it used `gestion_retencion`, a column
that is only filled in when the client is already leaving and that does not exist for
today's clients. Without it, the honest list hits about 14 of every 100 calls, against
about 3 or 4 when calling at random: about four times more.

## Requirements

- [pixi](https://pixi.sh) to create the environment (tested with pixi 0.70.2).
- Windows (`win-64`) or Linux (`linux-64`), the platforms declared in `pixi.toml`.

pixi installs everything else from conda-forge. Versions from `pixi.lock`:

| Package | Version | What for |
|---|---|---|
| Python | 3.12.16 | language |
| pandas | 3.1.2 | read, clean and join the tables |
| numpy | 2.5.5 | numerical computing (used by pandas and scikit-learn) |
| scikit-learn | 1.9.1 | train/test split, logistic regression and metrics |
| matplotlib | 3.11.2 | final chart |
| python-duckdb | 2.0.1 | SQL queries for the signals |
| ruff | 0.17.6 | check the style and format the code |
| pytest | 9.2.0 | tests |

## Project structure

```
.
├── data/                     input CSV files (read only)
│   ├── clientes.csv          clients and their contracts
│   ├── clientes_hoy.csv      clients active today (the ones to score)
│   ├── consumo.csv           monthly usage of each client
│   ├── tickets.csv           contacts with customer support
│   ├── bajas.csv             churn records
│   └── tabla_modelo*.csv     reference tables from the course (not used by the code)
├── src/
│   ├── 01_explore.py         first look: sizes, types, missing values, keys and dates
│   ├── 02_clean.py           cleans the tables, applies the cutoff date and builds the model table
│   ├── 03_model.py           trains two logistic regressions: with the leak and honest
│   ├── 04_evaluate.py        compares with the baseline, confusion matrix and leak hunt
│   ├── signals.py            runs the queries in sql/signals.sql with DuckDB
│   ├── 05_list.py            measures the list on the test set, scores today's clients and draws the chart
│   ├── cleaning.py           cleaning functions (money, text, categories, dates)
│   └── features.py           builds the features for a time window
├── sql/
│   └── signals.sql           churn rate by contract and mean tickets by group
├── tests/
│   └── test_cleaning.py      tests for the cleaning functions
├── outputs/                  everything the scripts generate (tables, models, list, chart)
├── docs/
│   ├── data_dictionary.md    what each column is and when it is filled in (in Spanish)
│   └── one_pager.md          one-page report for management (in Spanish)
├── pixi.toml                 environment, dependencies and tasks
├── pixi.lock                 exact versions of the environment
└── pyproject.toml            metadata and ruff and pytest settings
```

The numbered scripts do not import each other: each one reads what the previous one left
in `outputs/`. The shared functions live in `cleaning.py` and `features.py`.

The CSV column names are in Spanish, as they come in the data (`cliente_id`, `se_fue`…).

## Installation and usage

1. Clone the repository and go into the folder:

   ```bash
   git clone https://github.com/josuehormigabenitez22-cmd/fw-data-science-model.git
   cd fw-data-science-model
   ```

2. Create the environment (the first time it downloads the packages):

   ```bash
   pixi install
   ```

3. Run the whole process at once (clean → model → evaluate → signals → list):

   ```bash
   pixi run pipeline
   ```

Or run each step on its own, in this order:

| Command | Script | What it does |
|---|---|---|
| `pixi run explore` | `src/01_explore.py` | explores the CSV files in `data/` (only prints, saves nothing) |
| `pixi run clean` | `src/02_clean.py` | saves the clean tables and `outputs/model_table.csv` |
| `pixi run model` | `src/03_model.py` | saves predictions, coefficients and models for both models |
| `pixi run evaluate` | `src/04_evaluate.py` | prints baseline, accuracy, matrix, recall, precision and the leak |
| `pixi run signals` | `src/signals.py` | prints the two signals with SQL |
| `pixi run list` | `src/05_list.py` | saves `outputs/risk_list.csv` and `outputs/calls_chart.png` |

Each step needs the files the previous one leaves in `outputs/`. `explore` is not part of
the `pipeline`.

To check and format the code:

```bash
pixi run lint
pixi run format
```

## Tests

```bash
pixi run test
```

Runs with pytest the 6 tests in `tests/test_cleaning.py`, which check the cleaning
functions in `src/cleaning.py`.

## Flow diagram

```mermaid
flowchart TD
    data["data/: clientes, clientes_hoy, consumo, tickets, bajas"]
    explore["01_explore.py: explore"]
    clean["02_clean.py: clean, cutoff date 31-mar-2024, jan-mar features and apr-jun target"]
    table["outputs/model_table.csv and clean tables"]
    model["03_model.py: train the leak model and the honest model"]
    saved["outputs/: test predictions, coefficients and .pkl models"]
    evaluate["04_evaluate.py: baseline, confusion matrix and leak hunt"]
    signals["signals.py + sql/signals.sql: signals with DuckDB"]
    scoring["05_list.py: precision in the first N and score today's clients with apr-jun"]
    result["outputs/risk_list.csv and outputs/calls_chart.png"]

    data --> explore
    data --> clean
    clean --> table
    table --> model
    model --> saved
    saved --> evaluate
    table --> evaluate
    table --> signals
    saved --> scoring
    table --> scoring
    scoring --> result
```

## Example output

Real output of `pixi run evaluate` (trimmed) for the honest model and the leak hunt:

```
========== HONEST MODEL ==========


Baseline accuracy (nobody leaves):
0.965


Model accuracy:
0.965


Confusion matrix (rows = real 0/1, columns = predicted 0/1):
[[2178    0]
 [  79    0]]
...

========== HUNTING THE LEAK ==========


Coefficients of the model with the leak (biggest weight first):
             feature  coeficiente
5  gestion_retencion     6.765307
4   contrato_mensual     1.509080
0   antiguedad_meses    -0.095446
3          n_tickets    -0.055407
1      cuota_mensual     0.029218
2   consumo_gb_medio     0.007863


gestion_retencion in the training table: True
gestion_retencion in clientes_hoy: False
Can it be used to predict for real? False
...
```

Real output of `pixi run list` (trimmed):

```
✨ Pixi task (list): python src/05_list.py


Share of today's clients in the list: 17.5%


Clients who left in the first 396 of the test set:
55
Precision in the first of the list: 0.14
Calling at random they would leave: 0.04
The list hits 4.0 times more
Churners left out of the list: 24
Churners in the test set: 79
...

Today's clients in the list: 2000 of 11400
Risk of the last client in the list: 0.06
...
```

The chart saved by `05_list.py` (its labels are in Spanish: "of every 100 calls, how many
go to someone who was going to leave"):

![Of every 100 calls, how many go to someone who was going to leave](outputs/calls_chart.png)
