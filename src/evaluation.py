"""Avaliação final e diagnóstico pós-seleção no conjunto de teste."""

from time import perf_counter

import numpy as np
import pandas as pd
from sklearn.inspection import permutation_importance
from sklearn.metrics import (
    accuracy_score, average_precision_score, balanced_accuracy_score, confusion_matrix,
    f1_score, precision_recall_curve, precision_score, recall_score, roc_auc_score, roc_curve,
)
from threadpoolctl import threadpool_limits

from .eda import EDA_GROUPS, tenure_band
from .preprocessing import SEED, parse_numeric
from .training import NAMES, SCORING


def ranking_scores(pipeline, features):
    if hasattr(pipeline, "decision_function"):
        return pipeline.decision_function(features), "margem_decisao"
    positive = list(pipeline.classes_).index(1)
    return pipeline.predict_proba(features)[:, positive], "predict_proba_nativo_nao_calibrado"


def classification_metrics(actual, predicted, scores):
    tn, fp, fn, tp = confusion_matrix(actual, predicted, labels=[0, 1]).ravel()
    return {
        "accuracy": accuracy_score(actual, predicted),
        "precision": precision_score(actual, predicted, zero_division=0),
        "recall": recall_score(actual, predicted, zero_division=0),
        "f1": f1_score(actual, predicted, zero_division=0),
        "balanced_accuracy": balanced_accuracy_score(actual, predicted),
        "roc_auc": roc_auc_score(actual, scores),
        "average_precision": average_precision_score(actual, scores),
        "tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp),
    }


def evaluate_models(models, x_train, y_train, x_test, y_test, ids):
    results, predictions, curve_data = [], [], []
    with threadpool_limits(limits=1):
        for key, model in models.items():
            pipeline = model.pipeline
            times = []
            for _ in range(5):
                start = perf_counter()
                predicted = pipeline.predict(x_test)
                times.append(perf_counter() - start)
            scores, score_kind = ranking_scores(pipeline, x_test)
            train_pred = pipeline.predict(x_train)
            row = {
                "model": key, "label": NAMES[key], "candidates": len(model.cv_results),
                "search_seconds": model.search_seconds, "validation_seconds": model.validation_seconds,
                "fit_seconds": model.fit_seconds, "predict_seconds": float(np.median(times)),
                "train_accuracy": accuracy_score(y_train, train_pred),
                "train_f1": f1_score(y_train, train_pred, zero_division=0),
                "score_kind": score_kind,
                **classification_metrics(y_test, predicted, scores),
            }
            for metric in SCORING:
                for stat in ("mean", "std"):
                    row[f"cv_{metric}_{stat}"] = float(model.best_cv[f"{stat}_test_{metric}"])
            row["cv_train_f1_mean"] = float(model.best_cv["mean_train_f1"])
            results.append(row)
            predictions.append(pd.DataFrame({
                "source_row": x_test.index, "customerID": ids.loc[x_test.index].to_numpy(),
                "model": key, "actual": y_test.to_numpy(), "predicted": predicted,
                "score": scores, "score_kind": score_kind,
            }))
            fpr, tpr, _ = roc_curve(y_test, scores)
            precision, recall, _ = precision_recall_curve(y_test, scores)
            curve_data.append(pd.DataFrame({"model": key, "curve": "roc", "x": fpr, "y": tpr}))
            curve_data.append(pd.DataFrame({"model": key, "curve": "precision_recall", "x": recall, "y": precision}))
    return pd.DataFrame(results), pd.concat(predictions, ignore_index=True), pd.concat(curve_data, ignore_index=True)


def wilson_interval(errors, total):
    if not total:
        return np.nan, np.nan
    z = 1.959963984540054
    rate = errors / total
    denominator = 1 + z**2 / total
    center = (rate + z**2 / (2 * total)) / denominator
    margin = z * np.sqrt(rate * (1 - rate) / total + z**2 / (4 * total**2)) / denominator
    return max(0.0, float(center - margin)), min(1.0, float(center + margin))


def error_segments(x_test, predictions, selected):
    features = parse_numeric(x_test).assign(**{"Faixa de tenure": tenure_band(x_test["tenure"])})
    selected_predictions = predictions.loc[predictions["model"].eq(selected)].set_index("source_row")
    cases = features.join(selected_predictions[["actual", "predicted"]], validate="one_to_one")
    rows = []
    segment_features = ["Contract", "Faixa de tenure", "PaymentMethod", "InternetService", "TechSupport", "OnlineSecurity"]
    for feature in ["Todos", *segment_features]:
        partition = [("Todos", cases)] if feature == "Todos" else cases.groupby(feature, observed=True)
        for group, subset in partition:
            tn, fp, fn, tp = confusion_matrix(subset["actual"], subset["predicted"], labels=[0, 1]).ravel()
            positives, negatives = int(tp + fn), int(tn + fp)
            fn_low, fn_high = wilson_interval(fn, positives)
            fp_low, fp_high = wilson_interval(fp, negatives)
            rows.append({
                "feature": feature, "group": str(group), "n": len(subset),
                "actual_positive": positives, "actual_negative": negatives,
                "tp": int(tp), "tn": int(tn), "fp": int(fp), "fn": int(fn),
                "fnr": float(fn / positives) if positives else np.nan,
                "fpr": float(fp / negatives) if negatives else np.nan,
                "fnr_ci95_low": fn_low, "fnr_ci95_high": fn_high,
                "fpr_ci95_low": fp_low, "fpr_ci95_high": fp_high,
            })
    result = pd.DataFrame(rows)
    # A ordem das faixas no CSV segue a sequência temporal de interpretação.
    order = {feature: {value: index for index, value in enumerate(groups)} for feature, groups in EDA_GROUPS.items()}
    result["order"] = [order.get(feature, {}).get(group, 0) for feature, group in zip(result.feature, result.group)]
    return result.sort_values(["feature", "order"], kind="stable").drop(columns="order").reset_index(drop=True)


def simulated_costs(metrics, ratios=(1, 2, 5, 10)):
    rows = []
    for ratio in ratios:
        for record in metrics.itertuples(index=False):
            rows.append({
                "relative_fn_cost": ratio, "unit_fp_cost": 1, "model": record.model,
                "fp": record.fp, "fn": record.fn, "simulated_cost": int(record.fp + ratio * record.fn),
            })
    return pd.DataFrame(rows)


def model_importance(model, x_test, y_test):
    with threadpool_limits(limits=1):
        result = permutation_importance(
            model.pipeline, x_test, y_test, scoring=SCORING["f1"], n_repeats=8, random_state=SEED, n_jobs=1,
        )
    return pd.DataFrame({
        "feature": x_test.columns,
        "f1_decrease_mean": result.importances_mean, "f1_decrease_std": result.importances_std,
    }).sort_values("f1_decrease_mean", ascending=False, ignore_index=True)
