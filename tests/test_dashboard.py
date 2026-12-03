"""Testes de fluxo e inferência com os modelos já treinados."""

from pathlib import Path
import unittest

from streamlit.testing.v1 import AppTest

from src.retention import DEMO_PROFILES, HIGH, LOW, break_even, cost_table, load_pipeline, predict_profile, read_metric

PROJECT = Path(__file__).resolve().parents[1]


def open_app():
    return AppTest.from_file(PROJECT / "dashboard/app.py", default_timeout=35).run()


def metrics(app):
    return {item.label: item.value for item in app.metric}


class RetentionLogic(unittest.TestCase):
    def test_demo_predictions_are_reproduced(self):
        forest = load_pipeline("random_forest")
        high = predict_profile(forest, DEMO_PROFILES[HIGH])
        low = predict_profile(forest, DEMO_PROFILES[LOW])
        self.assertEqual((high["class"], low["class"]), (1, 0))
        self.assertAlmostEqual(high["score"], 0.9307381567708576)
        self.assertAlmostEqual(low["score"], 0.020687937062937062)
        self.assertEqual(high["kind"], "predict_proba_nativo_nao_calibrado")
        for key in ("logistica", "svm"):
            with self.subTest(model=key):
                prediction = predict_profile(load_pipeline(key), DEMO_PROFILES[HIGH])
                self.assertEqual(prediction["kind"], "margem_decisao")

    def test_incompatible_internet_and_phone_are_rejected(self):
        source = DEMO_PROFILES[HIGH]
        forest = load_pipeline("random_forest")
        for invalid in [dict(source, TechSupport="No internet service"), dict(source, PhoneService="No")]:
            with self.assertRaises(ValueError):
                predict_profile(forest, invalid)

    def test_cost_crossing_and_leaders(self):
        values = read_metric("metricas")
        fp, fn, crossing = break_even(values)
        self.assertEqual((fp, fn), (42, 13))
        self.assertEqual(cost_table(values, 2).iloc[0]["model"], "random_forest")
        self.assertEqual(cost_table(values, 5).iloc[0]["model"], "logistica")
        costs = cost_table(values, crossing).set_index("model").cost
        self.assertAlmostEqual(costs["random_forest"], costs["logistica"])


class AppFlows(unittest.TestCase):
    def expect_healthy(self, app):
        self.assertFalse(app.exception, [error.message for error in app.exception])
        self.assertFalse(app.error, [error.value for error in app.error])

    def test_overview_and_filters(self):
        app = open_app()
        self.expect_healthy(app)
        self.assertEqual(metrics(app)["Clientes"], "7.043")
        self.assertEqual(metrics(app)["Cancelamentos"], "1.869")
        app.radio(key="overview_scope").set_value("Treino").run()
        self.expect_healthy(app)
        self.assertEqual(metrics(app)["Clientes"], "4.930")
        app.multiselect(key="overviewcontract").set_value(["Month-to-month"]).run()
        self.expect_healthy(app)
        self.assertEqual(metrics(app)["Clientes"], "2.704")

    def test_eda_and_laboratory_controls(self):
        app = open_app()
        app.radio(key="navigation").set_value("Análise exploratória").run()
        self.expect_healthy(app)
        self.assertGreaterEqual(len(app.get("plotly_chart")), 4)
        app.selectbox(key="eda_segment").select("TechSupport").run()
        app.multiselect(key="edacontract").set_value(["Month-to-month"]).run()
        self.assertIn("2.704 clientes no recorte", " ".join(item.value for item in app.caption))
        app.toggle(key="presentation_mode").set_value(False).run()
        self.expect_healthy(app)
        self.assertEqual(app.selectbox(key="eda_segment").value, "TechSupport")
        app.radio(key="navigation").set_value("Laboratório de modelos").run()
        self.expect_healthy(app)
        self.assertEqual(len(app.dataframe[0].value), 7)
        app.selectbox(key="ranking_metric").select("accuracy").run()
        self.assertIn("Maior Acurácia: KNN", " ".join(item.value for item in app.caption))
        app.multiselect(key="compare_models").set_value(["svm"]).run()
        self.expect_healthy(app)
        self.assertEqual(len(app.dataframe[1].value), 1)
        app.radio(key="navigation").set_value("Análise exploratória").run()
        self.assertEqual(app.multiselect(key="edacontract").value, ["Month-to-month"])

    def test_presets_comparison_and_disabled_addons(self):
        app = open_app()
        app.radio(key="navigation").set_value("Simulador de risco").run()
        self.expect_healthy(app)
        self.assertEqual(metrics(app)["Probabilidade nativa não calibrada"], "0,9307")
        self.assertIn("Alerta", metrics(app)["Classe predita"])
        app.radio(key="risk_preset").set_value(LOW).run()
        self.expect_healthy(app)
        self.assertEqual(metrics(app)["Probabilidade nativa não calibrada"], "0,0207")
        self.assertIn("Permanência", metrics(app)["Classe predita"])
        table = app.table[0].value.set_index("Modelo")
        self.assertEqual(len(table), 6)
        self.assertEqual(table.loc["Random Forest", "Margem de decisão"], "—")
        for name in ("Regressão Logística", "SVM RBF"):
            self.assertEqual(table.loc[name, "Prob. nativa não calibrada"], "—")
            self.assertTrue(table.loc[name, "Margem de decisão"].startswith("-"))
        app.selectbox(key="profile_InternetService").select("No").run()
        self.expect_healthy(app)
        self.assertEqual(app.selectbox(key="profile_TechSupport").value, "No internet service")

    def test_cost_simulation_updates_recommendation(self):
        app = open_app()
        app.radio(key="navigation").set_value("Decisão de negócio").run()
        self.expect_healthy(app)
        self.assertEqual(metrics(app)["Menor custo simulado no par"], "Random Forest")
        app.number_input(key="cost_ratio").set_value(5.0).run()
        self.expect_healthy(app)
        self.assertEqual(metrics(app)["Menor custo simulado no par"], "Regressão Logística")
        app.button(key="cost_break_even").click().run()
        self.expect_healthy(app)
        self.assertEqual(metrics(app)["Menor custo simulado no par"], "Empate no par")


if __name__ == "__main__":
    unittest.main()
