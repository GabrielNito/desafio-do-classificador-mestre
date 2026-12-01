"""Sincroniza insumos publicados com os resultados científicos da P2."""

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import pandas as pd

from src.retention import ARTIFACTS, DEMO_PROFILES, break_even, load_pipeline, predict_profile, read_info, read_metric

HEATMAP_FEATURES = (
    "Churn", "Contract | Month-to-month", "tenure", "OnlineSecurity | No",
    "TechSupport | No", "PaymentMethod | Electronic check", "InternetService | Fiber optic",
)
EVIDENCE = ROOT / "presentation" / "slides" / "telco-churn" / "evidence.json"


def sync(check):
    metrics = read_metric("metricas")
    selected = read_info("selecao")["selected_model"]
    pipe = load_pipeline(selected)
    audits = read_info("auditoria")
    rates = read_metric("eda_taxas_treino")
    segments = read_metric("erros_por_segmento")
    pearson = pd.read_csv(ARTIFACTS / "metrics" / "eda_pearson_treino.csv", index_col=0)
    focused = pearson.loc[list(HEATMAP_FEATURES), list(HEATMAP_FEATURES)]
    evidence = {
        "metrics": metrics.to_dict("records"),
        "audit": audits,
        "selected": selected,
        "rates": rates.to_dict("records"),
        "segments": segments.astype(object).where(pd.notna(segments), None).to_dict("records"),
        "parameters": read_info("melhores_parametros"),
        "kernels": read_metric("cv_svm_kernels").to_dict("records"),
        "pearson": {"features": list(HEATMAP_FEATURES), "values": focused.to_numpy().tolist()},
        "importance": read_metric("importancia_permutacao").head(3).to_dict("records"),
        "iqr": read_metric("eda_iqr_treino").to_dict("records"),
        "threshold": break_even(metrics),
        "demo": [{"label": name, **predict_profile(pipe, profile)} for name, profile in DEMO_PROFILES.items()],
    }
    payload = json.dumps(evidence, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    encoded = payload.encode("utf-8")
    if check:
        if EVIDENCE.read_bytes() != encoded:
            raise SystemExit("Evidência divergente: evidence.json")
    else:
        EVIDENCE.write_bytes(encoded)
    print("Evidências do deck conferidas contra as fontes científicas.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    sync(parser.parse_args().check)
