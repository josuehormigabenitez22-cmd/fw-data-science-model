"""
Evaluates the two churn models saved by 03_model.py (with the leak and honest):
compares their accuracy with the baseline ("nobody leaves"), prints the confusion
matrix, recall and precision on the class that matters (se_fue = 1),
and hunts the leak with the coefficients and the columns of clientes_hoy
"""

# Imports
from pathlib import Path

import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    precision_score,
    recall_score,
)

# Folder where 03_model.py left the test predictions and the coefficients
outputs_dir = Path(__file__).resolve().parent.parent / "outputs"

# Evaluate both models the same way: first the one with the leak, then the honest one
for name in ["leak", "honest"]:
    print(f"\n\n========== {name.upper()} MODEL ==========")

    # Read the test predictions of this model
    test_results = pd.read_csv(outputs_dir / f"test_predictions_{name}.csv")
    real_values = test_results["se_fue"]
    predicted_values = test_results["prediccion"]

    # Baseline: a "model" that always says "nobody leaves" is right with every 0
    baseline_accuracy = (real_values == 0).mean()
    print("\n\nBaseline accuracy (nobody leaves):")
    print(round(baseline_accuracy, 3))

    # Accuracy of the model, to compare it with the baseline
    model_accuracy = accuracy_score(real_values, predicted_values)
    print("\n\nModel accuracy:")
    print(round(model_accuracy, 3))

    # Confusion matrix: rows are the real values, columns the predicted values
    print("\n\nConfusion matrix (rows = real 0/1, columns = predicted 0/1):")
    print(confusion_matrix(real_values, predicted_values))

    # The same four numbers with a name each
    true_negatives, false_positives, false_negatives, true_positives = confusion_matrix(
        real_values, predicted_values
    ).ravel()
    print("\n\nStayed and predicted to stay (true negatives):", true_negatives)
    print("Stayed but predicted to leave (false positives):", false_positives)
    print("Left but predicted to stay (false negatives):", false_negatives)
    print("Left and predicted to leave (true positives):", true_positives)

    # Recall: of the clients who really left, how many did the model catch?
    churn_recall = recall_score(real_values, predicted_values)
    print("\n\nRecall (se_fue = 1):")
    print(round(churn_recall, 3))

    # Precision: of the clients the model said would leave, how many really left?
    # (zero_division=0: if the model never says "leaves", precision is 0, not an error)
    churn_precision = precision_score(real_values, predicted_values, zero_division=0)
    print("\n\nPrecision (se_fue = 1):")
    print(round(churn_precision, 3))

# Hunt the leak 1: which feature weighs the most in the model with the leak?
# (sorted by absolute value: a big negative weight also matters)
leak_coefficients = pd.read_csv(outputs_dir / "coefficients_leak.csv")
leak_coefficients = leak_coefficients.sort_values(
    "coeficiente", key=abs, ascending=False
)
print("\n\n========== HUNTING THE LEAK ==========")
print("\n\nCoefficients of the model with the leak (biggest weight first):")
print(leak_coefficients)

# Hunt the leak 2: does gestion_retencion exist for the clients we must score today?
clientes_hoy = pd.read_csv(outputs_dir / "clientes_hoy_clean.csv")
in_training = "gestion_retencion" in leak_coefficients["feature"].tolist()
in_today = "gestion_retencion" in clientes_hoy.columns
print("\n\ngestion_retencion in the training table:", in_training)
print("gestion_retencion in clientes_hoy:", in_today)
print("Can it be used to predict for real?", in_training and in_today)

# Coefficients of the honest model, to see which real signals it uses
honest_coefficients = pd.read_csv(outputs_dir / "coefficients_honest.csv")
honest_coefficients = honest_coefficients.sort_values(
    "coeficiente", key=abs, ascending=False
)
print("\n\nCoefficients of the honest model (biggest weight first):")
print(honest_coefficients)
