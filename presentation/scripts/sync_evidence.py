"""Sincroniza insumos publicados com os resultados científicos da P2."""

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import pandas as pd

from src.retention import (
    ARTIFACTS, DEMO_PROFILES, break_even, load_pipeline, predict_profile, read_info, read_metric,
)

FIGURES = (
    "eda_cobrancas", "eda_correlacoes", "eda_boxplots", "validacao_knn_svm",
    "matrizes_seis_modelos", "avaliacao_roc_pr", "avaliacao_treino_cv_teste", "avaliacao_importancia",
)
DECK = ROOT / "presentation" / "slides" / "telco-churn"


def sync(check):
    metrics = read_metric("metricas")
    selected = read_info("selecao")["selected_model"]
    pipe = load_pipeline(selected)
    audits = read_info("auditoria")
    rates = read_metric("eda_taxas_treino")
    segments = read_metric("erros_por_segmento")
    evidence = {
        "metrics": metrics.to_dict("records"),
        "audit": audits,
        "selected": selected,
        "rates": rates.to_dict("records"),
        "segments": segments.astype(object).where(pd.notna(segments), None).to_dict("records"),
        "parameters": read_info("melhores_parametros"),
        "kernels": read_metric("cv_svm_kernels").to_dict("records"),
        "threshold": break_even(metrics),
        "demo": [{"label": name, **predict_profile(pipe, profile)} for name, profile in DEMO_PROFILES.items()],
    }
    payload = json.dumps(evidence, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    final = {"evidence.json": payload.encode("utf-8")}
    for figure in FIGURES:
        final[f"figures/{figure}.svg"] = (ARTIFACTS / "figures" / f"{figure}.svg").read_bytes()
    for filename, content in final.items():
        output = DECK / filename
        if check:
            if output.read_bytes() != content:
                raise SystemExit(f"Evidência divergente: {filename}")
        else:
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_bytes(content)
    print(f"{len(final)} arquivos de evidência conferidos.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    sync(parser.parse_args().check)
