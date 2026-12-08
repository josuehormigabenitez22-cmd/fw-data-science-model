"""
Trains the churn models: splits the model table into train and test,
fills the missing antiguedad_meses with the train median and fits two logistic
regressions with the same rows: one with gestion_retencion (the leak) and one honest
model without it. Saves their test predictions and coefficients for 04_evaluate.py
and the trained models for 05_list.py
"""

# Imports
import pickle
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

# Two feature lists: the honest one (exists before the churn) and one with the leak
honest_features = [
    "antiguedad_meses",
    "cuota_mensual",
    "consumo_gb_medio",
    "n_tickets",
    "contrato_mensual",
]
leak_features = honest_features + ["gestion_retencion"]
feature_sets = {"leak": leak_features, "honest": honest_features}

# Split features (x) and target (y); x keeps all the columns, each model picks its own
x = model_table[leak_features]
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

# Train one model per feature list, always with the same train and test rows
for name, features in feature_sets.items():
    # Train the logistic regression with the train set only
    model = LogisticRegression(max_iter=1000, random_state=random_state)
    model.fit(x_train[features], y_train)

    # Predict on the test set (rows the model never saw) and measure the accuracy
    test_prediction = model.predict(x_test[features])
    test_probability = model.predict_proba(x_test[features])[:, 1]
    test_accuracy = accuracy_score(y_test, test_prediction)
    print(f"\n\nAccuracy on the test set ({name} model):", round(test_accuracy, 3))

    # Save the test predictions so 04_evaluate.py can look at them
    test_results = pd.DataFrame(
        {
            "cliente_id": model_table.loc[x_test.index, "cliente_id"],
            "se_fue": y_test,
            "prediccion": test_prediction,
            "probabilidad": test_probability,
        }
    )
    test_results.to_csv(outputs_dir / f"test_predictions_{name}.csv", index=False)

    # Save the coefficients: how much each feature pushes towards se_fue = 1
    coefficients = pd.DataFrame({"feature": features, "coeficiente": model.coef_[0]})
    coefficients.to_csv(outputs_dir / f"coefficients_{name}.csv", index=False)

    # Save the trained model, so 05_list.py can score today's clients with it
    with open(outputs_dir / f"model_{name}.pkl", "wb") as model_file:
        pickle.dump(model, model_file)

print("\n\nTest predictions, coefficients and models saved in:", outputs_dir)
