"""
Evaluates the first churn model with the test predictions saved by 03_model.py:
compares the accuracy with the baseline ("nobody leaves"), prints the confusion
matrix and measures recall and precision on the class that matters (se_fue = 1)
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

# Folder where 03_model.py left the test predictions
outputs_dir = Path(__file__).resolve().parent.parent / "outputs"

# Read the test predictions made by 03_model.py
test_results = pd.read_csv(outputs_dir / "test_predictions.csv")
real_values = test_results["se_fue"]
predicted_values = test_results["prediccion"]

# Baseline: a "model" that always says "nobody leaves" is right with every se_fue = 0
baseline_accuracy = (real_values == 0).mean()
print("\n\nBaseline accuracy (nobody leaves):")
print(round(baseline_accuracy, 3))

# Accuracy of our model, to compare it with the baseline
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
churn_precision = precision_score(real_values, predicted_values)
print("\n\nPrecision (se_fue = 1):")
print(round(churn_precision, 3))
