"""Inferência com pipelines da P2 e cálculos de decisão sem treino."""

import json

import joblib
import numpy as np
import pandas as pd

from .evaluation import ranking_scores
from .preprocessing import BINARY, FEATURES, INTERNET_ADDONS, NOMINAL, ROOT
from .training import NAMES

ARTIFACTS = ROOT / "artifacts"
METRICS = ARTIFACTS / "metrics"
HIGH = "Entrada recente em fibra"
LOW = "Contrato bienal estabelecido"

DEMO_PROFILES = {
    HIGH: {
        "tenure": 2, "MonthlyCharges": 94.50, "TotalCharges": 189.0,
        "gender": "Female", "SeniorCitizen": 0, "Partner": "No", "Dependents": "No",
        "PhoneService": "Yes", "PaperlessBilling": "Yes", "MultipleLines": "Yes",
        "InternetService": "Fiber optic", "OnlineSecurity": "No", "OnlineBackup": "No",
        "DeviceProtection": "No", "TechSupport": "No", "StreamingTV": "Yes",
        "StreamingMovies": "No", "Contract": "Month-to-month", "PaymentMethod": "Electronic check",
    },
    LOW: {
        "tenure": 60, "MonthlyCharges": 64.50, "TotalCharges": 3870.0,
        "gender": "Male", "SeniorCitizen": 0, "Partner": "Yes", "Dependents": "Yes",
        "PhoneService": "Yes", "PaperlessBilling": "No", "MultipleLines": "No",
        "InternetService": "DSL", "OnlineSecurity": "Yes", "OnlineBackup": "Yes",
        "DeviceProtection": "Yes", "TechSupport": "Yes", "StreamingTV": "No",
        "StreamingMovies": "No", "Contract": "Two year", "PaymentMethod": "Bank transfer (automatic)",
    },
}


def read_metric(name):
    return pd.read_csv(METRICS / f"{name}.csv")


def read_info(name):
    return json.loads((METRICS / f"{name}.json").read_text(encoding="utf-8"))


def load_pipeline(key):
    if key not in NAMES:
        raise ValueError("Classificador indisponível.")
    return joblib.load(ARTIFACTS / "models" / f"{key}.joblib")


def profile_frame(profile):
    if set(profile) != set(FEATURES):
        raise ValueError("Preencha os 19 atributos do perfil.")
    for column, options in {**BINARY, **NOMINAL}.items():
        if profile[column] not in options:
            raise ValueError(f"Valor inválido em {column}.")
    no_phone = profile["PhoneService"] == "No"
    if no_phone != (profile["MultipleLines"] == "No phone service"):
        raise ValueError("Linhas adicionais devem ser compatíveis com o serviço telefônico.")
    no_internet = profile["InternetService"] == "No"
    if any(no_internet != (profile[field] == "No internet service") for field in INTERNET_ADDONS):
        raise ValueError("Os adicionais devem ser compatíveis com o acesso à internet.")
    tenure = profile["tenure"]
    if not isinstance(tenure, (int, np.integer)) or not 0 <= tenure <= 72:
        raise ValueError("Informe de 0 a 72 meses inteiros, faixa observada na base.")
    for field in ("MonthlyCharges", "TotalCharges"):
        value = profile[field]
        if not isinstance(value, (int, float, np.number)) or not np.isfinite(value) or value < 0:
            raise ValueError("As cobranças devem ser números finitos e não negativos.")
    return pd.DataFrame([profile], columns=FEATURES)


def predict_profile(pipeline, profile):
    frame = profile_frame(profile)
    scores, kind = ranking_scores(pipeline, frame)
    return {"class": int(pipeline.predict(frame)[0]), "score": float(scores[0]), "kind": kind}


def cost_table(metrics, ratio):
    if not np.isfinite(ratio) or ratio < 0:
        raise ValueError("A razão de custo precisa ser finita e não negativa.")
    table = metrics[["model", "label", "fp", "fn"]].copy()
    table["cost"] = table["fp"] + table["fn"] * ratio
    return table.sort_values("cost", kind="stable").reset_index(drop=True)


def break_even(metrics):
    counts = metrics.set_index("model")
    rf, lr = counts.loc["random_forest"], counts.loc["logistica"]
    fp_saved = int(lr.fp - rf.fp)
    extra_fn = int(rf.fn - lr.fn)
    return fp_saved, extra_fn, fp_saved / extra_fn
