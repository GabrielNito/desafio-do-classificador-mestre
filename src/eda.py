"""Estatísticas da base completa para conferência e EDA descritiva de treino."""

import numpy as np
import pandas as pd

from .preprocessing import FEATURES, LABELS, NUMERIC, TARGET, parse_numeric

TENURE_LABELS = ["0–6", "7–12", "13–24", "25–48", "49–72", "73+"]
TENURE_EDGES = [-1, 6, 12, 24, 48, 72, np.inf]
EDA_GROUPS = {
    "Contract": ["Month-to-month", "One year", "Two year"],
    "Faixa de tenure": TENURE_LABELS,
    "PaymentMethod": [
        "Electronic check", "Mailed check", "Bank transfer (automatic)", "Credit card (automatic)",
    ],
    "InternetService": ["DSL", "Fiber optic", "No"],
    "TechSupport": ["Yes", "No", "No internet service"],
    "OnlineSecurity": ["Yes", "No", "No internet service"],
    "OnlineBackup": ["Yes", "No", "No internet service"],
    "DeviceProtection": ["Yes", "No", "No internet service"],
    "StreamingTV": ["Yes", "No", "No internet service"],
    "StreamingMovies": ["Yes", "No", "No internet service"],
}


def tenure_band(tenure):
    return pd.cut(tenure, TENURE_EDGES, labels=TENURE_LABELS, ordered=True)


def distribution(target):
    counts = target.value_counts().reindex([0, 1], fill_value=0)
    return {"n": int(len(target)), "no": int(counts.loc[0]), "yes": int(counts.loc[1]), "rate": float(target.mean())}


def grouped_rates(features, target, columns=EDA_GROUPS):
    data = features.assign(**{"Faixa de tenure": tenure_band(features["tenure"]), TARGET: target})
    tables = []
    for feature, order in columns.items():
        rates = data.groupby(feature, observed=True)[TARGET].agg(n="size", churn="sum")
        rates = rates.reindex(order).dropna(subset=["n"])
        rates[["n", "churn"]] = rates[["n", "churn"]].astype(int)
        rates["rate"] = rates["churn"] / rates["n"]
        rates["share_of_churn"] = rates["churn"] / target.sum()
        rates.index.name = "group"
        tables.append(rates.reset_index().assign(feature=feature))
    return pd.concat(tables, ignore_index=True)[["feature", "group", "n", "churn", "rate", "share_of_churn"]]


def original_composition(data):
    """Confere os números fornecidos no enunciado sem usar resultados na modelagem."""
    y = data[TARGET].map(LABELS)
    events = y.eq(1)
    return {
        "target": distribution(y),
        "contract": grouped_rates(parse_numeric(data), y, {"Contract": EDA_GROUPS["Contract"]}),
        "share_of_churn_up_to_12_months": float((events & data["tenure"].le(12)).sum() / events.sum()),
    }


def numerical_by_class(features, target):
    records = []
    for column in NUMERIC:
        for name, label in LABELS.items():
            values = features.loc[target.eq(label), column]
            records.append({
                "feature": column, "class": name,
                "non_null": int(values.count()), "missing": int(values.isna().sum()),
                "mean": values.mean(), "std": values.std(), "min": values.min(),
                "q1": values.quantile(0.25), "median": values.median(),
                "q3": values.quantile(0.75), "max": values.max(),
            })
    return pd.DataFrame(records)


def iqr_review(features, target):
    rows = []
    union = pd.Series(False, index=features.index)
    for column in NUMERIC:
        values = features[column]
        q1, q3 = values.quantile([0.25, 0.75])
        iqr = q3 - q1
        lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        below, above = values.lt(lower), values.gt(upper)
        mask = below | above
        union |= mask
        rows.append({
            "feature": column, "non_null": int(values.count()),
            "q1": q1, "q3": q3, "iqr": iqr,
            "lower": lower, "upper": upper, "below": int(below.sum()), "above": int(above.sum()),
            "candidates": int(mask.sum()), "churn_among_candidates": int(target[mask].sum()),
            "observed_min": values.min(), "observed_max": values.max(),
        })
    return pd.DataFrame(rows), int(union.sum())


def pearson_matrix(features, target):
    # Nas nominais, cada nível é tratado como uma variável indicadora separada.
    indicators = pd.get_dummies(
        features[["Contract", "PaymentMethod", "InternetService", "TechSupport", "OnlineSecurity"]],
        prefix_sep=" | ", dtype=float,
    )
    data = pd.concat([features[NUMERIC], target.rename(TARGET), indicators], axis=1)
    return data.corr(method="pearson", min_periods=2)


def explore_training(x_train, y_train):
    features = parse_numeric(x_train[FEATURES])
    outliers, unique_rows = iqr_review(features, y_train)
    return {
        "features": features,
        "rates": grouped_rates(features, y_train),
        "numeric_by_class": numerical_by_class(features, y_train),
        "iqr": outliers,
        "iqr_unique_rows": unique_rows,
        "correlation": pearson_matrix(features, y_train),
    }
