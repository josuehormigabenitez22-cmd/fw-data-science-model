"""
Makes the list for the retention team. First measures how good the top of the list
is on the test set (precision@N against calling at random). Then scores today's
clients with the honest model (features from apr-jun), saves the 2000 with the
highest risk and a bar chart that explains the result without jargon
"""

# Imports
import pickle
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from features import build_features

# Folder where the other scripts left their files
outputs_dir = Path(__file__).resolve().parent.parent / "outputs"

# Settings: the retention team can call 2000 clients
top_n = 2000

# Today's features use the last three months we have (apr-jun)
scoring_start = pd.Timestamp("2024-04-01")
scoring_end = pd.Timestamp("2024-06-30")

# The same five honest features as in 03_model.py, in the same order
honest_features = [
    "antiguedad_meses",
    "cuota_mensual",
    "consumo_gb_medio",
    "n_tickets",
    "contrato_mensual",
]

# Read today's clients and the clean consumo and tickets (dates as real dates)
clientes_hoy = pd.read_csv(outputs_dir / "clientes_hoy_clean.csv")
consumo = pd.read_csv(outputs_dir / "consumo_clean.csv", parse_dates=["mes"])
tickets = pd.read_csv(outputs_dir / "tickets_clean.csv", parse_dates=["fecha"])

# Part of today's clients that fits in the list (2000 of 11400 = 17.5 %)
list_share = top_n / len(clientes_hoy)
print("\n\nShare of today's clients in the list:", f"{list_share:.1%}")

# Precision@N: sort the test set by risk and keep the same share from the top.
# There we already know who left, so we can see how many calls would hit
test_results = pd.read_csv(outputs_dir / "test_predictions_honest.csv")
test_top_n = round(len(test_results) * list_share)
test_top = test_results.sort_values("probabilidad", ascending=False).head(test_top_n)
churned_in_top = test_top["se_fue"].sum()
precision_at_n = test_top["se_fue"].mean()
print(f"\n\nClients who left in the first {test_top_n} of the test set:")
print(churned_in_top)
print("Precision in the first of the list:", round(precision_at_n, 2))

# Calling at random, the hit rate is just the share of churners in the test set
random_rate = test_results["se_fue"].mean()
print("Calling at random they would leave:", round(random_rate, 2))
print("The list hits", round(precision_at_n / random_rate, 1), "times more")

# The list does not catch everybody: say how many churners stay out of it
churned_in_test = test_results["se_fue"].sum()
print("Churners left out of the list:", churned_in_test - churned_in_top)
print("Churners in the test set:", churned_in_test)

# Build today's features with apr-jun, the same way as the model table
# (antiguedad_meses is already measured today, so it is used as it is)
today_features = build_features(
    clientes_hoy, consumo, tickets, scoring_start, scoring_end
)
print("\n\nMissing values in today's features:")
print(today_features[honest_features].isnull().sum())

# Load the honest model trained by 03_model.py
with open(outputs_dir / "model_honest.pkl", "rb") as model_file:
    model = pickle.load(model_file)

# Score today's clients: probability of leaving according to the model
today_probability = model.predict_proba(today_features[honest_features])
today_features["probabilidad"] = today_probability[:, 1]

# The list: the 2000 clients with the highest risk, highest first
risk_list = today_features.sort_values("probabilidad", ascending=False).head(top_n)
print("\n\nToday's clients in the list:", len(risk_list), "of", len(clientes_hoy))
print("Risk of the last client in the list:", round(risk_list["probabilidad"].min(), 2))

# Save the list for the retention team
risk_list = risk_list[["cliente_id", "probabilidad"]]
risk_list.to_csv(outputs_dir / "risk_list.csv", index=False)
print("\n\nList saved in:", outputs_dir / "risk_list.csv")

# Chart for the demo: of every 100 calls, how many go to someone who was leaving.
# The axis starts at 0 so the difference is not made bigger than it is
calls_per_100 = [random_rate * 100, precision_at_n * 100]
bar_names = ["Llamando al azar", "Los primeros\nde la lista"]
figure, axis = plt.subplots(figsize=(6, 4))
bars = axis.bar(bar_names, calls_per_100, width=0.5, color=["#9c9c9c", "#257de0"])
axis.bar_label(bars, fmt="%.1f", padding=3)
axis.set_ylim(0, max(calls_per_100) * 1.15)
axis.set_title("De cada 100 llamadas, cuántas van a quien se iba a ir")
axis.set_ylabel("Llamadas que aciertan (de cada 100)")
axis.spines[["top", "right"]].set_visible(False)
figure.tight_layout()
figure.savefig(outputs_dir / "calls_chart.png", dpi=150)
print("Chart saved in:", outputs_dir / "calls_chart.png")
