"""Validação do protocolo e dos artefatos de uma execução local completa."""

import hashlib
import json
import os
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

import joblib
import nbformat
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, confusion_matrix, roc_auc_score
from sklearn.model_selection import cross_validate
from threadpoolctl import threadpool_limits

from src.evaluation import ranking_scores
from src.preprocessing import (
    DATA_PATH, DATA_SHA256, FEATURES, ROOT, SOURCE_BLOB, audit_dataset,
    build_pipeline, clean_features, dataset_hash, load_dataset, split_dataset,
)
from src.training import NAMES, make_cv

ARTIFACTS = Path(os.getenv("TELCO_ARTIFACT_ROOT", ROOT / "artifacts"))
OUTPUT = ARTIFACTS / "metrics"


class DataAndPipelines(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load_dataset()
        cls.x_train, cls.x_test, cls.y_train, cls.y_test = split_dataset(cls.data)

    def test_official_dataset_and_audit(self):
        raw = DATA_PATH.read_bytes()
        blob = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
        self.assertEqual(dataset_hash(), DATA_SHA256)
        self.assertEqual(blob, SOURCE_BLOB)
        self.assertEqual(self.data.shape, (7043, 21))
        audit, inventory = audit_dataset(self.data)
        self.assertEqual(audit["duplicate_customer_ids_beyond_first"], 0)
        self.assertEqual(audit["exact_duplicate_rows_beyond_first"], 0)
        self.assertEqual(audit["missing_total_at_zero_tenure"], 11)
        self.assertEqual(audit["missing_total_at_other_tenure"], 0)
        self.assertEqual(inventory["parsed_nulls"].sum(), 11)

    def test_stratified_split_and_folds(self):
        self.assertEqual(list(self.x_train.columns), FEATURES)
        self.assertEqual((len(self.y_train), len(self.y_test)), (4930, 2113))
        self.assertEqual((self.y_train.sum(), self.y_test.sum()), (1308, 561))
        self.assertFalse(set(self.x_train.index) & set(self.x_test.index))
        self.assertFalse(set(self.data.loc[self.x_train.index, "customerID"]) & set(self.data.loc[self.x_test.index, "customerID"]))
        all_validation = []
        for fit, validation in make_cv().split(self.x_train, self.y_train):
            self.assertFalse(set(fit) & set(validation))
            self.assertLess(abs(self.y_train.iloc[validation].mean() - self.y_train.mean()), 0.002)
            all_validation.extend(validation)
        self.assertEqual(sorted(all_validation), list(range(len(self.y_train))))

    def test_fitted_scale_statistics_use_only_each_training_fold(self):
        pipeline = build_pipeline(LogisticRegression(max_iter=3000), scale=True)
        cv = list(make_cv().split(self.x_train, self.y_train))
        with threadpool_limits(limits=1):
            fitted = cross_validate(pipeline, self.x_train, self.y_train, cv=cv, return_estimator=True)
        for (fit, _), estimator in zip(cv, fitted["estimator"], strict=True):
            numeric = clean_features(self.x_train.iloc[fit])[["tenure", "MonthlyCharges", "TotalCharges"]]
            means = numeric.fillna(numeric.median()).mean()
            branch = estimator["transform"].named_transformers_["numeric"]
            np.testing.assert_allclose(branch["impute"].statistics_, numeric.median())
            np.testing.assert_allclose(branch["scale"].mean_, means)
            self.assertEqual(branch["scale"].n_samples_seen_, len(fit))

    def test_empty_charges_and_unseen_categories(self):
        examples = self.x_train.head(3).copy()
        examples["tenure"] = [0, 6, 12]
        examples["TotalCharges"] = [" ", " ", "120.50"]
        examples["InternetService"] = ["Satellite", "DSL", "Fiber optic"]
        examples["gender"] = ["Unknown", "Female", "Male"]
        cleaned = clean_features(examples)
        self.assertEqual(cleaned["TotalCharges"].iloc[0], 0.0)
        self.assertTrue(np.isnan(cleaned["TotalCharges"].iloc[1]))
        self.assertEqual(cleaned["TotalCharges"].iloc[2], 120.50)
        with threadpool_limits(limits=1):
            fitted = build_pipeline(LogisticRegression(max_iter=3000)).fit(self.x_train, self.y_train)
        transform = fitted["transform"]
        values = transform.transform(cleaned)
        names = transform.get_feature_names_out()
        self.assertEqual(values[0, [name.startswith("nominal__InternetService_") for name in names]].sum(), 0)
        self.assertEqual(values[0, list(names).index("binary__gender")], -1)
        self.assertEqual(values[1, 2], transform.named_transformers_["numeric"]["impute"].statistics_[2])
        self.assertTrue(np.isfinite(values).all())
        self.assertTrue(set(fitted.predict(examples)).issubset({0, 1}))


class ExportedResults(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        source = load_dataset()
        _, cls.x_test, _, cls.y_test = split_dataset(source)
        cls.expected_ids = source.loc[cls.x_test.index, "customerID"].to_numpy()
        cls.metrics = pd.read_csv(OUTPUT / "metricas.csv").set_index("model")
        cls.predictions = pd.read_csv(OUTPUT / "predicoes_teste.csv")
        cls.selection = json.loads((OUTPUT / "selecao.json").read_text(encoding="utf-8"))

    def test_seven_identical_test_cohorts_and_matrix_consistency(self):
        self.assertEqual(set(self.metrics.index), set(NAMES))
        matrices = pd.read_csv(OUTPUT / "matrizes_confusao.csv").set_index("model")
        for key, records in self.predictions.groupby("model", sort=False):
            with self.subTest(model=key):
                row = self.metrics.loc[key]
                np.testing.assert_array_equal(records["source_row"], self.x_test.index)
                np.testing.assert_array_equal(records["customerID"], self.expected_ids)
                np.testing.assert_array_equal(records["actual"], self.y_test)
                tn, fp, fn, tp = confusion_matrix(records.actual, records.predicted, labels=[0, 1]).ravel()
                np.testing.assert_array_equal([tn, fp, fn, tp], row[["tn", "fp", "fn", "tp"]].astype(int))
                np.testing.assert_array_equal([tn, fp, fn, tp], matrices.loc[key, ["tn", "fp", "fn", "tp"]].astype(int))
                self.assertAlmostEqual((tn + tp) / len(records), row["accuracy"])
                self.assertAlmostEqual(tp / (tp + fp) if tp + fp else 0, row["precision"])
                self.assertAlmostEqual(tp / (tp + fn), row["recall"])
                self.assertAlmostEqual(2 * tp / (2 * tp + fp + fn), row["f1"])
                self.assertAlmostEqual((tp / (tp + fn) + tn / (tn + fp)) / 2, row["balanced_accuracy"])
                self.assertAlmostEqual(roc_auc_score(records.actual, records.score), row["roc_auc"])
                self.assertAlmostEqual(average_precision_score(records.actual, records.score), row["average_precision"])
        self.assertEqual(len(self.predictions), len(self.y_test) * len(NAMES))
        self.assertEqual(self.metrics.loc["dummy", "tp"], 0)
        self.assertEqual(self.metrics.loc["dummy", "fn"], len(self.y_test[self.y_test.eq(1)]))

    def test_grid_selection_and_svm_kernels(self):
        expected = {"dummy": 1, "knn": 10, "logistica": 8, "arvore": 24, "random_forest": 24, "svm": 18, "naive_bayes": 6}
        knobs = json.loads((OUTPUT / "melhores_parametros.json").read_text(encoding="utf-8"))
        self.assertEqual(self.selection["selected_model"], self.metrics["cv_f1_mean"].idxmax())
        self.assertEqual(self.metrics.index[self.metrics["selected"]].tolist(), [self.selection["selected_model"]])
        for name, count in expected.items():
            with self.subTest(model=name):
                table = pd.read_csv(OUTPUT / f"cv_{name}.csv")
                self.assertEqual(len(table), count)
                winner = table.loc[table["mean_test_f1"].idxmax()]
                self.assertAlmostEqual(winner["mean_test_f1"], self.metrics.loc[name, "cv_f1_mean"])
                self.assertAlmostEqual(winner["std_test_f1"], self.metrics.loc[name, "cv_f1_std"])
                if name != "dummy":
                    params = {k.removeprefix("model__"): v for k, v in json.loads(winner.params).items()}
                    self.assertEqual(params, knobs[name])
        kernels = pd.read_csv(OUTPUT / "cv_svm_kernels.csv").set_index("kernel")
        self.assertEqual(kernels["candidates"].to_dict(), {"linear": 6, "rbf": 12})
        self.assertAlmostEqual(kernels["cv_f1_mean"].max(), self.metrics.loc["svm", "cv_f1_mean"])

    def test_trusted_local_joblib_round_trip(self):
        with threadpool_limits(limits=1):
            for key in self.metrics.index:
                with self.subTest(model=key):
                    model = joblib.load(ARTIFACTS / "models" / f"{key}.joblib")
                    records = self.predictions.loc[self.predictions["model"].eq(key)]
                    np.testing.assert_array_equal(model.predict(self.x_test), records.predicted)
                    scores, score_kind = ranking_scores(model, self.x_test)
                    np.testing.assert_allclose(scores, records.score, atol=1e-14, rtol=1e-12)
                    self.assertEqual(records["score_kind"].unique().tolist(), [score_kind])
                    self.assertEqual(tuple(model.classes_), (0, 1))
                    if key == "naive_bayes":
                        sample = model["transform"].transform(model["clean"].transform(self.x_test.head()))
                        self.assertIsInstance(sample, np.ndarray)

    def test_notebook_and_figures(self):
        notebook = nbformat.read(ROOT / "notebooks" / "telco_customer_churn.ipynb", as_version=4)
        cells = [cell for cell in notebook.cells if cell.cell_type == "code"]
        self.assertEqual([cell.execution_count for cell in cells], list(range(1, len(cells) + 1)))
        self.assertFalse(any(output.output_type == "error" for cell in cells for output in cell.outputs))
        output_text = "\n".join(
            output.data.get("text/markdown", output.data.get("text/plain", ""))
            for cell in cells for output in cell.outputs if "data" in output
        )
        winner = self.metrics.loc[self.selection["selected_model"]]
        self.assertIn(f"F1 de teste {winner.f1:.3f}", output_text)
        self.assertIn(f"{winner.cv_f1_mean:.3f} ± {winner.cv_f1_std:.3f}", output_text)
        svg = sorted((ARTIFACTS / "figures").glob("*.svg"))
        png = sorted((ARTIFACTS / "figures").glob("*.png"))
        self.assertEqual(len(svg), 19)
        self.assertEqual([path.stem for path in svg], [path.stem for path in png])
        for vector, raster in zip(svg, png, strict=True):
            with self.subTest(figure=vector.stem):
                self.assertTrue(ET.parse(vector).getroot().tag.endswith("svg"))
                data = raster.read_bytes()
                self.assertTrue(data.startswith(b"\x89PNG\r\n\x1a\n"))
                self.assertGreater(int.from_bytes(data[16:20], "big"), 700)


if __name__ == "__main__":
    unittest.main()
