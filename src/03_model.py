"""
Trains the first churn model: splits the model table into train and test,
fills the missing antiguedad_meses with the train median, fits a logistic regression
and measures its accuracy. gestion_retencion is still inside on purpose (the leak)
"""

# Imports
from pathlib import Path

import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split

# Folder where 02_clean.py left the model table
outputs_dir = Path(__file__).resolve().parent.parent / "outputs"

# Settings: 20 % for test and a fixed seed so every run gives the same result
test_size = 0.2
random_state = 42

# Read the model table made by 02_clean.py
model_table = pd.read_csv(outputs_dir / "model_table.csv")

# Split features (x) and target (y); gestion_retencion is the leak we keep for now
features = [
    "antiguedad_meses",
    "cuota_mensual",
    "consumo_gb_medio",
    "n_tickets",
    "contrato_mensual",
    "gestion_retencion",
]
x = model_table[features]
y = model_table["se_fue"]

# Split into train and test; stratify keeps the same share of churners in both
x_train, x_test, y_train, y_test = train_test_split(
    x, y, test_size=test_size, random_state=random_state, stratify=y
)
print("\n\nTrain rows:", len(x_train), f"(se_fue = 1: {y_train.mean():.1%})")
print("Test rows:", len(x_test), f"(se_fue = 1: {y_test.mean():.1%})")

# Fill the missing antiguedad_meses with the median of the TRAIN set only
# (using all the rows would let the test set leak into training)
tenure_median = x_train["antiguedad_meses"].median()
print("\n\nMissing antiguedad_meses filled with the train median:", tenure_median)
print("Filled in train:", x_train["antiguedad_meses"].isnull().sum())
print("Filled in test:", x_test["antiguedad_meses"].isnull().sum())
x_train = x_train.fillna({"antiguedad_meses": tenure_median})
x_test = x_test.fillna({"antiguedad_meses": tenure_median})

# Train the logistic regression with the train set only
model = LogisticRegression(max_iter=1000, random_state=random_state)
model.fit(x_train, y_train)

# Predict on the test set (rows the model never saw) and measure the accuracy
test_prediction = model.predict(x_test)
test_probability = model.predict_proba(x_test)[:, 1]
print(
    "\n\nAccuracy on the test set:", round(accuracy_score(y_test, test_prediction), 3)
)

# Save the test predictions so 04_evaluate.py can look at them
test_results = pd.DataFrame(
    {
        "cliente_id": model_table.loc[x_test.index, "cliente_id"],
        "se_fue": y_test,
        "prediccion": test_prediction,
        "probabilidad": test_probability,
    }
)
test_results.to_csv(outputs_dir / "test_predictions.csv", index=False)
print("\n\nTest predictions saved in:", outputs_dir / "test_predictions.csv")
