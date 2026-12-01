"""Leitura, auditoria inicial e transformação de dados do Telco Customer Churn."""

from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, OrdinalEncoder, StandardScaler

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "telco_customer_churn.csv"
SOURCE_COMMIT = "d5371f5d83a446ad5673cbcca3b814b926491f8a"
SOURCE_BLOB = "3de7a612d1609f25f21a455bda77948729369002"
SOURCE_URL = (
    f"https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/{SOURCE_COMMIT}"
    "/data/Telco-Customer-Churn.csv"
)
DATA_SHA256 = "16320c9c1ec72448db59aa0a26a0b95401046bef5d02fd3aeb906448e3055e91"
SEED = 42
TEST_SIZE = 0.30
TARGET = "Churn"
ID = "customerID"
NUMERIC = ["tenure", "MonthlyCharges", "TotalCharges"]
BINARY = {
    "gender": ["Female", "Male"],
    "SeniorCitizen": [0, 1],
    "Partner": ["No", "Yes"],
    "Dependents": ["No", "Yes"],
    "PhoneService": ["No", "Yes"],
    "PaperlessBilling": ["No", "Yes"],
}
INTERNET_ADDONS = [
    "OnlineSecurity", "OnlineBackup", "DeviceProtection", "TechSupport",
    "StreamingTV", "StreamingMovies",
]
NOMINAL = {
    "MultipleLines": ["No", "Yes", "No phone service"],
    "InternetService": ["DSL", "Fiber optic", "No"],
    **{name: ["No", "Yes", "No internet service"] for name in INTERNET_ADDONS},
    "Contract": ["Month-to-month", "One year", "Two year"],
    "PaymentMethod": ["Electronic check", "Mailed check", "Bank transfer (automatic)", "Credit card (automatic)"],
}
FEATURES = [*NUMERIC, *BINARY, *NOMINAL]
LABELS = {"No": 0, "Yes": 1}


def dataset_hash(path=DATA_PATH):
    return sha256(Path(path).read_bytes()).hexdigest()


def load_dataset(path=DATA_PATH, verify=True):
    if verify and dataset_hash(path) != DATA_SHA256:
        raise ValueError("O SHA-256 do CSV difere da versão da IBM utilizada no experimento.")
    data = pd.read_csv(path, dtype={"TotalCharges": "string"})
    expected = {ID, TARGET, *FEATURES}
    if set(data.columns) != expected:
        raise ValueError(f"Colunas ausentes: {expected - set(data.columns)}. Colunas extras: {set(data.columns) - expected}.")
    if data[TARGET].isna().any() or not data[TARGET].isin(LABELS).all():
        raise ValueError("O alvo deve conter somente No e Yes, sem ausentes.")
    return data


def parse_numeric(data):
    """Converte as três colunas preservando ausentes para a auditoria e a EDA."""
    result = data.copy()
    for column in NUMERIC:
        result[column] = pd.to_numeric(result[column], errors="coerce").astype(float)
    return result


def audit_dataset(data):
    parsed = parse_numeric(data)
    raw_total = data["TotalCharges"]
    blank_total = raw_total.notna() & raw_total.str.strip().eq("").fillna(False)
    missing_total = parsed["TotalCharges"].isna()
    invalid_categories = {
        name: int((data[name].notna() & ~data[name].isin(values)).sum())
        for name, values in {**BINARY, **NOMINAL, TARGET: list(LABELS)}.items()
    }
    invalid_numeric = {
        name: int((data[name].notna() & parsed[name].isna() & ~blank_total).sum())
        if name == "TotalCharges" else int((data[name].notna() & parsed[name].isna()).sum())
        for name in NUMERIC
    }
    tenure = parsed["tenure"]
    valid_phone = data["PhoneService"].eq("No").eq(data["MultipleLines"].eq("No phone service"))
    no_internet = data["InternetService"].eq("No")
    integrity = {
        "tenure_negative_or_fractional": int(((tenure < 0) | (tenure.notna() & tenure.mod(1).ne(0))).sum()),
        "negative_charges": int((parsed[["MonthlyCharges", "TotalCharges"]] < 0).any(axis=1).sum()),
        "non_finite_numeric": int(np.isinf(parsed[NUMERIC]).any(axis=1).sum()),
        "inconsistent_phone_multiple_lines": int((~valid_phone).sum()),
        "inconsistent_internet_addons": {
            name: int(no_internet.ne(data[name].eq("No internet service")).sum())
            for name in INTERNET_ADDONS
        },
    }
    inventory = pd.DataFrame({
        "column": data.columns,
        "raw_dtype": data.dtypes.astype(str).to_numpy(),
        "parsed_dtype": parsed.dtypes.astype(str).to_numpy(),
        "raw_nulls": data.isna().sum().to_numpy(),
        "parsed_nulls": parsed.isna().sum().to_numpy(),
        "distinct_non_null_parsed": parsed.nunique().to_numpy(),
    })
    return {
        "rows": len(data),
        "columns": len(data.columns),
        "missing_customer_ids": int(data[ID].isna().sum()),
        "duplicate_customer_ids_beyond_first": int(data[ID].duplicated().sum()),
        "exact_duplicate_rows_beyond_first": int(data.duplicated().sum()),
        "duplicate_feature_rows_beyond_first": int(parsed[FEATURES].duplicated().sum()),
        "whitespace_total_charges": int(blank_total.sum()),
        "missing_total_charges": int(missing_total.sum()),
        "missing_total_at_zero_tenure": int((missing_total & tenure.eq(0)).sum()),
        "missing_total_at_other_tenure": int((missing_total & ~tenure.eq(0)).sum()),
        "zero_tenure": int(tenure.eq(0).sum()),
        "invalid_categories": invalid_categories,
        "invalid_numeric_tokens": invalid_numeric,
        "integrity_rules": integrity,
    }, inventory


def split_dataset(data):
    """Mantém índices de origem para unir perfis e rótulos apenas na avaliação."""
    y = data[TARGET].map(LABELS).astype(int)
    return train_test_split(data[FEATURES], y, test_size=TEST_SIZE, stratify=y, random_state=SEED)


def clean_features(data):
    clean = parse_numeric(data)
    # Saldo acumulado inicial para cliente com zero mês e cobrança total ausente.
    first_month = clean["tenure"].eq(0) & clean["TotalCharges"].isna()
    clean.loc[first_month, "TotalCharges"] = 0.0
    return clean


def build_pipeline(estimator, *, scale=False):
    numeric_steps = [("impute", SimpleImputer(strategy="median"))]
    if scale:
        numeric_steps.append(("scale", StandardScaler()))
    binary_steps = Pipeline([
        ("impute", SimpleImputer(strategy="most_frequent")),
        ("encode", OrdinalEncoder(categories=list(BINARY.values()), handle_unknown="use_encoded_value", unknown_value=-1)),
    ])
    nominal_steps = Pipeline([
        ("impute", SimpleImputer(strategy="most_frequent")),
        ("encode", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
    ])
    encoder = ColumnTransformer([
        ("numeric", Pipeline(numeric_steps), NUMERIC),
        ("binary", binary_steps, list(BINARY)),
        ("nominal", nominal_steps, list(NOMINAL)),
    ], remainder="drop", sparse_threshold=0)
    return Pipeline([
        ("clean", FunctionTransformer(clean_features, feature_names_out="one-to-one")),
        ("transform", encoder),
        ("model", estimator),
    ])
