"""Pontos de entrada compartilhados pelo notebook e pela execução em linha de comando."""

import argparse
from dataclasses import dataclass
from importlib.metadata import version
import json
import os
from pathlib import Path
import platform
import sys

import joblib
import pandas as pd

from .eda import distribution, explore_training, original_composition
from .evaluation import error_segments, evaluate_models, model_importance, simulated_costs
from .figures import (
    boxplots, charges_chart, configure, confusion_charts, correlation_chart, curve_chart,
    importance_chart, metric_charts, rates_chart, search_chart, target_chart,
)
from .preprocessing import (
    DATA_SHA256, FEATURES, ID, LABELS, ROOT, SEED, SOURCE_BLOB, SOURCE_COMMIT, SOURCE_URL,
    TEST_SIZE, audit_dataset, load_dataset, split_dataset,
)
from .training import CV_FOLDS, NAMES, PRIMARY, best_svm_kernels, selected_model, train_models


@dataclass
class PreparedData:
    source: pd.DataFrame
    audit: dict
    column_inventory: pd.DataFrame
    x_train: pd.DataFrame
    x_test: pd.DataFrame
    y_train: pd.Series
    y_test: pd.Series


def prepare_data():
    source = load_dataset()
    audit, inventory = audit_dataset(source)
    return PreparedData(source, audit, inventory, *split_dataset(source))


def dump_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")


def dump_csv(path, table, *, index=False):
    table.to_csv(path, index=index, encoding="utf-8", lineterminator="\n")


def artifact_dirs(root):
    directories = {key: Path(root) / key for key in ("figures", "models", "metrics")}
    for directory in directories.values():
        directory.mkdir(parents=True, exist_ok=True)
    return directories


def export_eda(data, root=ROOT / "artifacts"):
    directories = artifact_dirs(root)
    figures, metrics = directories["figures"], directories["metrics"]
    configure()
    composition = original_composition(data.source)
    eda = explore_training(data.x_train, data.y_train)
    splits = {
        "base": composition["target"],
        "train": distribution(data.y_train),
        "test": distribution(data.y_test),
    }
    audit = {
        **data.audit, "splits": splits, "iqr_training_unique_rows": eda["iqr_unique_rows"],
        "original_share_of_churn_up_to_12_months": composition["share_of_churn_up_to_12_months"],
    }
    dump_json(metrics / "auditoria.json", audit)
    dump_csv(metrics / "eda_colunas.csv", data.column_inventory)
    dump_csv(metrics / "eda_contratos_base_original.csv", composition["contract"])
    dump_csv(metrics / "eda_taxas_treino.csv", eda["rates"])
    dump_csv(metrics / "eda_numericas_treino.csv", eda["numeric_by_class"])
    dump_csv(metrics / "eda_iqr_treino.csv", eda["iqr"])
    dump_csv(metrics / "eda_pearson_treino.csv", eda["correlation"], index=True)
    target_chart(composition, figures)
    rates_chart(eda["rates"], ["Contract", "Faixa de tenure", "PaymentMethod", "InternetService"], figures, "eda_perfis")
    rates_chart(eda["rates"], ["TechSupport", "OnlineSecurity"], figures, "eda_servicos_adicionais")
    charges_chart(eda["features"], data.y_train, figures)
    boxplots(eda["features"], data.y_train, figures)
    correlation_chart(eda["correlation"], figures)
    return eda, audit, composition["contract"]


def train_and_select(data, root=ROOT / "artifacts", jobs=4):
    directories = artifact_dirs(root)
    metrics = directories["metrics"]
    models = train_models(data.x_train, data.y_train, jobs=jobs)
    selected = selected_model(models)
    parameters = {key: model.params for key, model in models.items()}
    parameters["dummy"] = {"strategy": "most_frequent"}
    dump_json(metrics / "melhores_parametros.json", parameters)
    for key, model in models.items():
        cv = model.cv_results.assign(params=model.cv_results["params"].map(lambda value: json.dumps(value, sort_keys=True)))
        dump_csv(metrics / f"cv_{key}.csv", cv)
    kernels = best_svm_kernels(models["svm"])
    dump_csv(metrics / "cv_svm_kernels.csv", kernels.assign(parameters=kernels["parameters"].map(json.dumps)))
    dump_json(metrics / "selecao.json", {
        "selected_model": selected,
        "label": NAMES[selected],
        "metric": "mean_cv_f1_positive",
        "cv_f1_mean": float(models[selected].best_cv["mean_test_f1"]),
        "cv_f1_std": float(models[selected].best_cv["std_test_f1"]),
        "parameters": models[selected].params,
        "tie_break": "primeiro candidato/algoritmo na ordem declarada pelo GridSearchCV e por candidates()",
    })
    print(f"Seleção registrada antes da avaliação no teste: {NAMES[selected]}.", flush=True)
    return models, selected, kernels


def protocol(jobs):
    packages = [
        "numpy", "pandas", "scipy", "scikit-learn", "joblib", "threadpoolctl", "matplotlib",
        "nbformat", "nbclient", "nbconvert", "ipykernel", "jupyterlab", "tabulate",
    ]
    return {
        "dataset": {"url": SOURCE_URL, "commit": SOURCE_COMMIT, "git_blob_sha1": SOURCE_BLOB, "sha256": DATA_SHA256},
        "target": {"name": "Churn", "labels": LABELS},
        "features": FEATURES,
        "split": {"test_size": TEST_SIZE, "train_size": 1 - TEST_SIZE, "stratify": True, "seed": SEED},
        "cross_validation": {
            "name": "StratifiedKFold", "splits": CV_FOLDS, "shuffle": True, "seed": SEED,
            "search": "GridSearchCV", "selection_metric": PRIMARY, "n_jobs": jobs,
            "parallel_backend": "threading", "inner_thread_limit": 1,
        },
        "software": {
            "python": platform.python_version(), "platform": platform.platform(),
            "dependencies": {name: version(name) for name in packages},
        },
        "timing": {
            "unit": "seconds", "validation": "CV incluindo pré-processamento e sem refit",
            "search": "Tempo da CV da busca, igual a zero para o baseline fixo",
            "fit": "Um ajuste completo no treino, após a busca",
            "predict": "Mediana de cinco chamadas de predict sobre todo o teste, incluindo pré-processamento",
        },
        "scores": {
            "svm": "Margem de decisão orientada à classe positiva",
            "other_models": "predict_proba nativo, não calibrado para uso operacional",
            "labels": "predict nativo de cada estimador, sem ajuste de limiar no teste",
        },
    }


def export_evaluation(data, models, selected, kernels, root=ROOT / "artifacts", jobs=4):
    directories = artifact_dirs(root)
    figures, output = directories["figures"], directories["metrics"]
    configure()
    metrics, predictions, curves = evaluate_models(
        models, data.x_train, data.y_train, data.x_test, data.y_test, data.source[ID],
    )
    metrics["selected"] = metrics["model"].eq(selected)
    segments = error_segments(data.x_test, predictions, selected)
    costs = simulated_costs(metrics)
    importance = model_importance(models[selected], data.x_test, data.y_test)
    for filename, table in {
        "metricas": metrics, "predicoes_teste": predictions, "curvas_teste": curves,
        "erros_por_segmento": segments, "custos_simulados": costs, "importancia_permutacao": importance,
    }.items():
        dump_csv(output / f"{filename}.csv", table)
    dump_csv(output / "matrizes_confusao.csv", metrics[["model", "label", "tn", "fp", "fn", "tp"]])
    dump_json(output / "protocolo.json", protocol(jobs))
    for key, model in models.items():
        joblib.dump(model.pipeline, directories["models"] / f"{key}.joblib", compress=3)
    knn = models["knn"].cv_results.rename(columns={"param_model__weights": "weights", "param_model__n_neighbors": "n_neighbors"})
    metric_charts(metrics, figures)
    search_chart(knn, kernels, figures)
    confusion_charts(metrics, figures)
    curve_chart(curves, metrics, float(data.y_test.mean()), figures)
    importance_chart(importance, selected, figures)
    return metrics, segments, costs, importance


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, default=min(4, os.cpu_count() or 1))
    parser.add_argument("--output", type=Path, default=ROOT / "artifacts")
    args = parser.parse_args()
    data = prepare_data()
    export_eda(data, args.output)
    models, selected, kernels = train_and_select(data, args.output, args.jobs)
    metrics, _, _, _ = export_evaluation(data, models, selected, kernels, args.output, args.jobs)
    columns = ["label", "cv_f1_mean", "accuracy", "precision", "recall", "f1", "fp", "fn"]
    print(metrics[columns].to_string(index=False))


if __name__ == "__main__":
    main()
