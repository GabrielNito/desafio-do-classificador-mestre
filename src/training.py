"""Busca de hiperparâmetros usando somente os dados de desenvolvimento."""

from dataclasses import dataclass
from time import perf_counter

from joblib import parallel_config
import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, make_scorer, precision_score, recall_score
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier
from threadpoolctl import threadpool_limits

from .preprocessing import SEED, build_pipeline

PRIMARY = "f1"
CV_FOLDS = 5
BASELINE = "dummy"
NAMES = {
    BASELINE: "Baseline majoritário",
    "knn": "KNN",
    "logistica": "Regressão Logística",
    "arvore": "Árvore de Decisão",
    "random_forest": "Random Forest",
    "svm": "SVM",
    "naive_bayes": "Gaussian Naive Bayes",
}
SCORING = {
    "accuracy": "accuracy",
    "precision": make_scorer(precision_score, pos_label=1, zero_division=0),
    "recall": make_scorer(recall_score, pos_label=1, zero_division=0),
    PRIMARY: make_scorer(f1_score, pos_label=1, zero_division=0),
    "balanced_accuracy": "balanced_accuracy",
    "roc_auc": "roc_auc",
    "average_precision": "average_precision",
}


@dataclass
class TrainedModel:
    key: str
    pipeline: object
    params: dict
    best_cv: pd.Series
    cv_results: pd.DataFrame
    validation_seconds: float
    search_seconds: float
    fit_seconds: float


def candidates():
    weights = [None, "balanced"]
    return {
        BASELINE: (DummyClassifier(strategy="most_frequent"), False, {}),
        "knn": (KNeighborsClassifier(n_jobs=1), True, {
            "n_neighbors": [3, 5, 11, 21, 31], "weights": ["uniform", "distance"],
        }),
        "logistica": (LogisticRegression(max_iter=3000, random_state=SEED), True, {
            "C": [0.01, 0.1, 1, 10], "class_weight": weights,
        }),
        "arvore": (DecisionTreeClassifier(random_state=SEED), False, {
            "max_depth": [None, 3, 5, 10], "min_samples_leaf": [1, 5, 20], "class_weight": weights,
        }),
        "random_forest": (RandomForestClassifier(random_state=SEED, n_jobs=1), False, {
            "n_estimators": [100, 200], "max_depth": [None, 5, 10],
            "min_samples_leaf": [1, 5], "class_weight": weights,
        }),
        "svm": (SVC(random_state=SEED, cache_size=256), True, [
            {"kernel": ["linear"], "C": [0.1, 1, 10], "class_weight": weights},
            {"kernel": ["rbf"], "C": [0.1, 1, 10], "gamma": ["scale", "auto"], "class_weight": weights},
        ]),
        "naive_bayes": (GaussianNB(), False, {
            "var_smoothing": [float(f"{value:.2g}") for value in np.logspace(-12, -2, 6)],
        }),
    }


def make_cv():
    return StratifiedKFold(n_splits=CV_FOLDS, shuffle=True, random_state=SEED)


def parameter_grid(values):
    grids = values if isinstance(values, list) else [values]
    return [{f"model__{parameter}": choices for parameter, choices in grid.items()} for grid in grids]


def train_models(x_train, y_train, jobs=4):
    cv = make_cv()
    models = {}
    # Limita as bibliotecas numéricas a uma thread por tarefa paralela do grid.
    with parallel_config(backend="threading"), threadpool_limits(limits=1):
        for key, (estimator, scale, parameters) in candidates().items():
            pipeline = build_pipeline(estimator, scale=scale)
            search = GridSearchCV(
                pipeline, parameter_grid(parameters), scoring=SCORING, refit=False,
                cv=cv, n_jobs=jobs, return_train_score=True, error_score="raise",
            )
            start = perf_counter()
            search.fit(x_train, y_train)
            validation_seconds = perf_counter() - start

            results = pd.DataFrame(search.cv_results_)
            best = results.loc[results[f"mean_test_{PRIMARY}"].idxmax()]
            params = {name.removeprefix("model__"): value for name, value in best["params"].items()}
            fitted = clone(pipeline).set_params(**best["params"])
            start = perf_counter()
            fitted.fit(x_train, y_train)
            fit_seconds = perf_counter() - start
            models[key] = TrainedModel(
                key, fitted, params, best, results, validation_seconds,
                0.0 if key == BASELINE else validation_seconds, fit_seconds,
            )
            print(f"{NAMES[key]} | {len(results)} configurações | F1 CV {best['mean_test_f1']:.4f}", flush=True)
    return models


def selected_model(models):
    # Em empate exato, vence o primeiro algoritmo na ordem declarada em candidates().
    return max((key for key in models if key != BASELINE), key=lambda key: models[key].best_cv["mean_test_f1"])


def best_svm_kernels(model):
    records = []
    kernels = model.cv_results["params"].map(lambda params: params["model__kernel"])
    for kernel, partition in model.cv_results.groupby(kernels, sort=False):
        best = partition.loc[partition["mean_test_f1"].idxmax()]
        records.append({
            "kernel": kernel, "candidates": len(partition),
            "parameters": {name.removeprefix("model__"): value for name, value in best["params"].items()},
            **{
                f"cv_{metric}_{stat}": float(best[f"{stat}_test_{metric}"])
                for metric in SCORING for stat in ("mean", "std")
            },
        })
    return pd.DataFrame(records)
