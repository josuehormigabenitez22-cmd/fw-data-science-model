"""
Builds the model features (one row per client) from a time window.
02_clean.py uses it with jan-mar to train,
05_list.py will use it with apr-jun to score
"""


def build_features(clients, consumo, tickets, start, end):
    """One row per client with the model features, using only data from start to end."""
    # Keep only the months and the tickets inside the window
    consumo_window = consumo[(consumo["mes"] >= start) & (consumo["mes"] <= end)]
    tickets_window = tickets[(tickets["fecha"] >= start) & (tickets["fecha"] <= end)]

    # Summarize consumo: mean GB per client in the window
    consumo_gb_medio = (
        consumo_window.groupby("cliente_id")["consumo_gb"]
        .mean()
        .rename("consumo_gb_medio")
        .reset_index()
    )

    # Summarize tickets: how many tickets each client opened in the window
    n_tickets = (
        tickets_window.groupby("cliente_id").size().rename("n_tickets").reset_index()
    )

    # Start from the clients (one row each) and add the summaries with a left merge
    columns = ["cliente_id", "antiguedad_meses", "cuota_mensual", "tipo_contrato"]
    features = clients[columns].copy()
    features = features.merge(consumo_gb_medio, on="cliente_id", how="left")
    features = features.merge(n_tickets, on="cliente_id", how="left")

    # A client with no tickets in the window has 0 tickets (it is not a missing value)
    features["n_tickets"] = features["n_tickets"].fillna(0).astype(int)

    # Contract as a 1/0 column: 1 if the contract is monthly
    features["contrato_mensual"] = (features["tipo_contrato"] == "mensual").astype(int)
    return features.drop(columns="tipo_contrato")
