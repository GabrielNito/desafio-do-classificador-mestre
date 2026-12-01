"""Dashboard offline da P2. Execute streamlit run dashboard/app.py na raiz."""

from pathlib import Path
import sys

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.eda import pearson_matrix, tenure_band
from src.preprocessing import BINARY, FEATURES, INTERNET_ADDONS, NOMINAL, NUMERIC, load_dataset, parse_numeric, split_dataset
from src.retention import (
    DEMO_PROFILES, HIGH, NAMES as PIPELINE_NAMES, break_even, cost_table, load_pipeline,
    predict_profile, read_info, read_metric,
)

PAGES = ["Visão geral", "Análise exploratória", "Laboratório de modelos", "Simulador de risco", "Decisão de negócio"]
STAY, CHURN, FP, INK = "#176456", "#a83e2a", "#a36317", "#17312d"
MODEL_COLORS = ["#6c7973", "#267294", "#695187", "#b26731", "#176456", "#486925", "#a83e62"]
CLASS_NAMES = ["Permanência", "Cancelamento"]
NAMES = {**PIPELINE_NAMES, "svm": "SVM RBF"}
MODELS = list(NAMES)
COLORS = dict(zip(MODELS, MODEL_COLORS))
FIELD = {
    "tenure": "Tempo de relacionamento (meses)", "MonthlyCharges": "Cobrança mensal", "TotalCharges": "Cobrança acumulada",
    "gender": "Gênero cadastrado", "SeniorCitizen": "Pessoa idosa", "Partner": "Tem parceiro(a)", "Dependents": "Tem dependentes",
    "PhoneService": "Serviço telefônico", "PaperlessBilling": "Fatura digital", "MultipleLines": "Linhas adicionais",
    "InternetService": "Serviço de internet", "OnlineSecurity": "Segurança online", "OnlineBackup": "Backup online",
    "DeviceProtection": "Proteção de dispositivo", "TechSupport": "Suporte técnico", "StreamingTV": "Streaming de TV",
    "StreamingMovies": "Streaming de filmes", "Contract": "Tipo de contrato", "PaymentMethod": "Método de pagamento",
    "Faixa": "Faixa de relacionamento",
}
VALUE = {
    "Yes": "Sim", "No": "Não", "Female": "Feminino", "Male": "Masculino", "Month-to-month": "Mensal",
    "One year": "Anual", "Two year": "Bienal", "Fiber optic": "Fibra óptica", "No phone service": "Sem telefone",
    "No internet service": "Sem acesso à internet", "Electronic check": "Cheque eletrônico",
    "Mailed check": "Cheque pelo correio", "Bank transfer (automatic)": "Transferência automática",
    "Credit card (automatic)": "Cartão automático",
}


def fmt(value, places=2):
    return f"{value:,.{places}f}".replace(",", "@").replace(".", ",").replace("@", ".")


def pct(value):
    return f"{fmt(value * 100)}%"


def label(value):
    return VALUE.get(value, str(value))


def group_label(field, value):
    return "Sem internet" if field == "InternetService" and value == "No" else label(value)


@st.cache_data(show_spinner=False)
def cohort(scope):
    raw = load_dataset()
    if scope == "Treino":
        x_train, _, _, _ = split_dataset(raw)
        raw = raw.loc[x_train.index]
    data = parse_numeric(raw).assign(outcome=raw["Churn"].map({"No": 0, "Yes": 1}).astype(int))
    data["Classe"] = data["outcome"].map(dict(enumerate(CLASS_NAMES)))
    data["Faixa"] = tenure_band(data["tenure"])
    return data


@st.cache_data(show_spinner=False)
def csv(name):
    return read_metric(name)


@st.cache_data(show_spinner=False)
def info(name):
    return read_info(name)


@st.cache_resource(show_spinner=False)
def model(key):
    return load_pipeline(key)


def setup():
    st.set_page_config(page_title="Churn Intelligence", page_icon="◉", layout="wide")
    st.markdown("""
      <style>
      .block-container{max-width:1450px;padding-top:2.45rem;padding-bottom:3rem}
      .ci-hero{background:#103a36;color:#faf9f2;padding:2rem 2.25rem;border-radius:14px;margin:.25rem 0 1.15rem}
      .ci-hero h1{color:#faf9f2;font-size:clamp(2.15rem,4vw,4rem);line-height:1;letter-spacing:-.055em;margin:0;padding:0}
      .ci-hero p{margin:.72rem 0 .1rem;color:#c1e5d4;font-size:1.05rem}
      div[data-testid="stMetric"]{border-top:2px solid #b6cbbe;padding:.8rem 0 .35rem}
      section[data-testid="stSidebar"] .stRadio label{padding:.23rem 0}
      </style>
      <div class="ci-hero"><h1>Churn Intelligence</h1><p>Customer Retention Analytics · Fatec / Grupo 01</p></div>
    """, unsafe_allow_html=True)


def choose_filters(scope, prefix):
    data = cohort(scope)
    with st.expander("Filtros da amostra", expanded=False):
        cols = st.columns(3)
        contract = cols[0].multiselect("Contratos", list(NOMINAL["Contract"]), format_func=label, key=prefix+"contract")
        internet = cols[1].multiselect("Internet", list(NOMINAL["InternetService"]),
                                        format_func=lambda v: group_label("InternetService", v), key=prefix+"net")
        months = cols[2].slider("Meses de relacionamento", 0, 72, (0, 72), key=prefix+"months")
    active = data["tenure"].between(*months)
    if contract:
        active &= data["Contract"].isin(contract)
    if internet:
        active &= data["InternetService"].isin(internet)
    data = data.loc[active]
    source = f"Origem: {'treino estratificado' if scope == 'Treino' else 'base original da IBM'} · {fmt(len(data), 0)} clientes após os filtros."
    st.caption(source)
    return data, source


def finish(fig, *, height=345, source=None):
    fig.update_layout(
        template="plotly_white", paper_bgcolor="#faf9f2", plot_bgcolor="#faf9f2", height=height,
        font={"color": INK, "size": 13}, margin={"t": 25, "l": 12, "r": 18, "b": 34},
        legend={"orientation": "h", "y": -0.16, "x": 0},
    )
    if source:
        fig.update_layout(meta={"source": source})
    return fig


def rate_chart(data, feature, source, key):
    rate = data.groupby(feature, observed=True)["outcome"].agg(churn="sum", n="size").reset_index()
    rate["taxa"] = rate["churn"] / rate["n"]
    rate["segmento"] = rate[feature].map(lambda v: group_label(feature, v))
    if feature in NOMINAL:
        order = [group_label(feature, level) for level in NOMINAL[feature]]
        rate["segmento"] = pd.Categorical(rate["segmento"], categories=order, ordered=True)
        rate = rate.sort_values("segmento")
    fig = px.bar(rate, y="segmento", x="taxa", orientation="h", text=rate["taxa"].map(pct),
                 custom_data=["churn", "n"], labels={"segmento": "", "taxa": "Taxa de churn"})
    fig.update_traces(marker_color=CHURN, textposition="outside", cliponaxis=False,
                      hovertemplate="%{y}<br>Taxa %{x:.2%}<br>%{customdata[0]} de %{customdata[1]}<extra></extra>")
    fig.update_xaxes(tickformat=".0%", range=[0, min(1.22, max(.62, 1.2 * rate["taxa"].max()))])
    fig.update_yaxes(autorange="reversed")
    st.plotly_chart(finish(fig, source=source), key=key)


def overview():
    st.header("Visão geral")
    scope = st.radio("Amostra", ["Base original", "Treino"], horizontal=True, key="overview_scope")
    data, source = choose_filters(scope, "overview")
    if data.empty:
        st.info("Nenhum cliente atende aos filtros. Amplie o recorte.")
        return
    splits = st.columns(4)
    for col, metric, value in zip(splits, ["Clientes", "Cancelamentos", "Taxa de churn", "Cobrança mensal mediana"],
                                  [fmt(len(data), 0), fmt(data.outcome.sum(), 0), pct(data.outcome.mean()), fmt(data.MonthlyCharges.median())]):
        col.metric(metric, value)
    counts = data["Classe"].value_counts().reindex(CLASS_NAMES, fill_value=0)
    fig = go.Figure(go.Bar(x=counts.values, y=counts.index, orientation="h", marker_color=[STAY, CHURN],
                           text=[fmt(x, 0) for x in counts.values], textposition="auto"))
    fig.update_layout(xaxis_title="Clientes", yaxis_autorange="reversed")
    st.subheader("Distribuição do alvo")
    st.plotly_chart(finish(fig, height=235, source=source), key="overview_target")
    a, b = st.columns(2)
    with a:
        st.subheader("Churn por contrato")
        rate_chart(data, "Contract", source, "overview_contract_chart")
    with b:
        st.subheader("Churn por tempo de relacionamento")
        rate_chart(data, "Faixa", source, "overview_tenure_chart")
    internet = data[data.InternetService.ne("No")]
    a, b, c = st.columns(3)
    a.metric("Clientes com internet", fmt(len(internet), 0))
    b.metric("Com suporte, entre clientes com internet", pct(internet.TechSupport.eq("Yes").mean()) if len(internet) else "—")
    c.metric("Cobrança acumulada mediana", fmt(data.TotalCharges.median()) if data.TotalCharges.notna().any() else "—")
    st.caption("Valores monetários nas unidades da base. A visão com a base original é descritiva.")


def exploratory():
    st.header("Análise exploratória")
    data, source = choose_filters("Treino", "eda")
    if data.empty:
        st.info("Nenhum cliente atende aos filtros. Amplie o recorte.")
        return
    distributions, segments, correlations, outliers = st.tabs(["Distribuições", "Segmentos", "Correlações", "Outliers"])
    variable = distributions.selectbox("Variável numérica", NUMERIC, format_func=FIELD.get, key="distribution")
    dist = px.histogram(data, x=variable, color="Classe", barmode="overlay", histnorm="probability",
                        opacity=.62, color_discrete_map=dict(zip(CLASS_NAMES, (STAY, CHURN))), labels={variable: FIELD[variable]})
    distributions.plotly_chart(finish(dist, source=source), key="histogram")
    distributions.caption("A altura das barras representa a proporção dentro da classe para cada intervalo.")
    with segments:
        feature = st.selectbox("Segmentar por", ["Contract", "Faixa", "InternetService", "TechSupport", "OnlineSecurity", "PaymentMethod"],
                               format_func=FIELD.get)
        rate_chart(data, feature, source, "eda_segment_chart")
        st.caption("Cada barra divide os cancelamentos pelo total daquele segmento. As diferenças descrevem associações.")
    matrix = pearson_matrix(data[FEATURES], data["outcome"])
    fig = px.imshow(matrix, zmin=-1, zmax=1, color_continuous_scale="RdBu_r", aspect="auto")
    fig.update_layout(margin={"l": 12, "r": 25, "t": 12, "b": 12})
    correlations.plotly_chart(finish(fig, height=650, source=source), key="correlation_chart")
    correlations.caption("Pearson usa indicadores para níveis nominais. Correlação é linear e marginal. Alguns indicadores são redundantes.")
    columns = csv("eda_iqr_treino").set_index("feature")
    column = outliers.selectbox("Variável para boxplot", NUMERIC, format_func=FIELD.get, key="outlier_var")
    box = px.box(data, x="Classe", y=column, points="outliers", color="Classe",
                 color_discrete_map=dict(zip(CLASS_NAMES, (STAY, CHURN))), labels={column: FIELD[column]})
    row = columns.loc[column]
    outliers.plotly_chart(finish(box, source=source), key="outlier_box")
    outliers.caption(f"Regra global do treino sem filtro: limites {fmt(row.lower)} a {fmt(row.upper)}. "
                     f"{int(row.candidates)} candidatos nessa variável. O boxplot recalcula os quartis dentro de cada classe do recorte.")


TEST_FIELDS = {
    "accuracy": "Acurácia", "precision": "Precisão", "recall": "Recall", "f1": "F1",
    "balanced_accuracy": "Acur. balanceada", "roc_auc": "ROC-AUC", "average_precision": "AP",
}


def curve(choices, kind):
    points = csv("curvas_teste")
    fig = go.Figure()
    for key in choices:
        part = points.loc[points["model"].eq(key) & points["curve"].eq(kind)]
        fig.add_scatter(x=part.x, y=part.y, name=NAMES[key], mode="lines", line={"color": COLORS[key]})
    if kind == "roc":
        fig.add_shape(type="line", x0=0, x1=1, y0=0, y1=1, line={"color": "#83928b", "dash": "dot"})
        fig.update_layout(xaxis_title="Taxa de falsos positivos", yaxis_title="Recall")
    else:
        fig.add_hline(y=info("auditoria")["splits"]["test"]["rate"], line_dash="dot", line_color="#83928b")
        fig.update_layout(xaxis_title="Recall", yaxis_title="Precisão")
    return finish(fig, height=410, source="Teste reservado")


def confusion(row):
    values = [[row.tn, row.fp], [row.fn, row.tp]]
    text = [[f"VN {row.tn}", f"FP {row.fp}"], [f"FN {row.fn}", f"VP {row.tp}"]]
    fig = go.Figure(go.Heatmap(z=values, x=CLASS_NAMES, y=CLASS_NAMES, text=text,
                              texttemplate="%{text}", colorscale=[[0, "#e6f1ea"], [1, "#60a997"]], showscale=False,
                              zmin=0, zmax=1552, hovertemplate="Real %{y}<br>Predito %{x}<br>%{text}<extra></extra>"))
    fig.update_yaxes(autorange="reversed", title_text="Real")
    fig.update_xaxes(title_text="Predito")
    return finish(fig, height=280, source="Teste reservado")


def laboratory():
    st.header("Laboratório de modelos")
    st.caption("Avaliação no teste reservado, com 2.113 clientes comuns aos sete pipelines. CV e treino aparecem identificados em separado.")
    choices = st.multiselect("Modelos para os gráficos", MODELS, default=["random_forest", "logistica"],
                             format_func=NAMES.get, key="compare_models")
    metrics = csv("metricas").assign(label=lambda frame: frame["model"].map(NAMES)).set_index("model")
    data, diagnostics, rankings, params = st.tabs(["Métricas do teste", "Matrizes e generalização", "Curvas ROC e PR", "Hiperparâmetros e tempos"])
    data.dataframe(metrics.set_index("label")[list(TEST_FIELDS)].rename(columns=TEST_FIELDS).rename_axis("Modelo").round(4))
    leaders = [metrics.loc[metrics[field].idxmax(), "label"] for field in ["accuracy", "recall", "roc_auc", "f1"]]
    data.caption("Líderes no teste: " + " · ".join(f"{TEST_FIELDS[metric]} — {model_name}" for metric, model_name in
                                                zip(["accuracy", "recall", "roc_auc", "f1"], leaders)))
    data.caption("Acurácia mede o acerto global, recall a cobertura dos cancelamentos e ROC-AUC o ranking. A seleção usou o F1 médio da CV.")
    if choices:
        with diagnostics:
            view = metrics.loc[choices]
            stage = view[["label", "train_f1", "cv_f1_mean", "f1"]].rename(columns={
                "train_f1": "Treino completo", "cv_f1_mean": "CV", "f1": "Teste",
            }).melt(id_vars="label", var_name="Etapa", value_name="F1")
            plot = px.bar(stage, x="label", y="F1", color="Etapa", barmode="group",
                          color_discrete_sequence=[STAY, "#79608e", CHURN], labels={"label": "Modelo"})
            plot.update_yaxes(range=[0, 1])
            st.plotly_chart(finish(plot, height=380), key="train_cv_test")
            st.dataframe(view.set_index("label")[["train_f1", "cv_f1_mean", "cv_f1_std", "f1"]].rename(columns={
                "train_f1": "F1 treino", "cv_f1_mean": "F1 CV", "cv_f1_std": "DP CV", "f1": "F1 teste",
            }).rename_axis("Modelo").round(4))
            columns = st.columns(2)
            for idx, (key, row) in enumerate(view.iterrows()):
                columns[idx % 2].subheader(NAMES[key])
                columns[idx % 2].plotly_chart(confusion(row), key="confusion_"+key)
        with rankings:
            left, right = st.columns(2)
            left.subheader("ROC")
            left.plotly_chart(curve(choices, "roc"), key="roc")
            right.subheader("Precision–Recall")
            right.plotly_chart(curve(choices, "precision_recall"), key="pr")
            st.caption("O SVM usa margem. As demais saídas são scores nativos. As curvas avaliam ordenação, sem calibração.")
    else:
        diagnostics.info("Selecione ao menos um modelo para desenhar as matrizes.")
        rankings.info("Selecione ao menos um modelo para desenhar as curvas.")
    times = {"search_seconds": "Busca (s)", "validation_seconds": "Validação (s)",
             "fit_seconds": "Ajuste final (s)", "predict_seconds": "Inferência do lote (s)"}
    params.dataframe(metrics.set_index("label")[list(times)].rename(columns=times).rename_axis("Modelo").round(5))
    params.caption("Busca exclui o reajuste. A inferência usa a mediana de cinco predições do lote. O baseline tem busca zero.")
    chosen = info("melhores_parametros")
    params.dataframe(pd.DataFrame(
        [{"Modelo": NAMES[key], "Parâmetros": ", ".join(f"{k}={v}" for k, v in chosen[key].items())} for key in MODELS]
    ), hide_index=True)
    params.dataframe(csv("cv_svm_kernels")[["kernel", "candidates", "cv_f1_mean", "cv_f1_std"]].rename(columns={
        "kernel": "Kernel", "candidates": "Candidatos", "cv_f1_mean": "F1 CV", "cv_f1_std": "DP CV",
    }).round(4), hide_index=True)


def use_preset():
    name = st.session_state["risk_preset"]
    for key, value in DEMO_PROFILES[name].items():
        st.session_state[f"profile_{key}"] = value


def option(field, choices):
    key = f"profile_{field}"
    if st.session_state.get(key) not in choices:
        st.session_state[key] = choices[0]
    return st.selectbox(FIELD[field], choices, key=key, format_func=lambda v: (
        "Sim" if field == "SeniorCitizen" and v == 1 else "Não" if field == "SeniorCitizen" else group_label(field, v)
    ), disabled=len(choices) == 1)


def simulator():
    st.header("Simulador de risco")
    st.caption("Perfis fictícios. O resultado é produzido pelos pipelines treinados da P2.")
    if "risk_preset" not in st.session_state:
        st.session_state["risk_preset"] = HIGH
        use_preset()
    st.radio("Perfil inicial", list(DEMO_PROFILES), key="risk_preset", horizontal=True, on_change=use_preset)
    selected = st.selectbox("Classificador", MODELS, index=MODELS.index(info("selecao")["selected_model"]),
                            format_func=NAMES.get, key="risk_model")
    compare = st.checkbox("Comparar os sete modelos", key="risk_compare")
    profile = {}
    with st.expander("Dados do perfil", expanded=True):
        a, b, c = st.columns(3)
        with a:
            profile["tenure"] = st.number_input(FIELD["tenure"], min_value=0, max_value=72, step=1, key="profile_tenure")
            for field in ("MonthlyCharges", "TotalCharges"):
                profile[field] = st.number_input(FIELD[field], min_value=0.0, step=0.05, key=f"profile_{field}")
            for field in ("Contract", "PaymentMethod", "PaperlessBilling"):
                profile[field] = option(field, NOMINAL[field] if field in NOMINAL else BINARY[field])
        with b:
            for field in ("gender", "SeniorCitizen", "Partner", "Dependents", "PhoneService"):
                profile[field] = option(field, BINARY[field])
            phone = ["No phone service"] if profile["PhoneService"] == "No" else ["No", "Yes"]
            profile["MultipleLines"] = option("MultipleLines", phone)
        with c:
            profile["InternetService"] = option("InternetService", NOMINAL["InternetService"])
            active = profile["InternetService"] != "No"
            for field in INTERNET_ADDONS:
                profile[field] = option(field, ["No", "Yes"] if active else ["No internet service"])
    st.caption("Os campos de adicionais e linhas ficam limitados às combinações compatíveis com os serviços escolhidos.")
    fingerprint = (selected, compare, tuple(profile.items()))
    if st.button("Classificar perfil", type="primary", key="risk_run"):
        keys = MODELS if compare else [selected]
        try:
            scores = {key: predict_profile(model(key), profile) for key in keys}
            st.session_state["risk_result"] = fingerprint, scores
        except (ValueError, OSError, ImportError) as error:
            st.error(f"Falha na inferência. {error}")
            return
    saved = st.session_state.get("risk_result")
    if saved and saved[0] == fingerprint:
        values = saved[1]
        item = values[selected]
        left, right = st.columns(2)
        left.metric("Classe predita", "1 · Alerta de cancelamento" if item["class"] else "0 · Permanência")
        is_margin = item["kind"] == "margem_decisao"
        right.metric("Margem de decisão" if is_margin else "Score nativo não calibrado", fmt(item["score"], 4))
        if compare:
            st.dataframe(pd.DataFrame([
                {"Modelo": NAMES[key], "Classe": result["class"], "Score": round(result["score"], 4),
                 "Escala": "Margem de decisão" if result["kind"] == "margem_decisao" else "Score nativo não calibrado"}
                for key, result in values.items()
            ]), hide_index=True)
    st.info("As saídas são scores do estimador. A margem do SVM tem escala própria. "
            "Os scores nativos não foram calibrados. Este fluxo não fornece uma explicação individual nem mede antecedência.")


def decision():
    st.header("Decisão de negócio")
    st.caption("Erros observados no teste reservado. Custos em unidades hipotéticas, com custo de FP fixo em 1.")
    metrics = csv("metricas").assign(label=lambda frame: frame["model"].map(NAMES))
    a, b = st.columns(2)
    ratio = a.number_input("Razão de custo FN / FP", min_value=0.0, value=2.0, step=0.25, key="cost_ratio")
    saved_fp, extra_fn, crossing = break_even(metrics)
    b.metric("Equilíbrio entre floresta e logística", f"{saved_fp}/{extra_fn} ≈ {fmt(crossing)}")
    table = cost_table(metrics, ratio)
    leaders = table.loc[np.isclose(table.cost, table.cost.iloc[0], atol=1e-8, rtol=1e-10)]
    st.metric("Menor custo simulado", " / ".join(leaders.label), f"{fmt(leaders.cost.iloc[0])} unidades")
    st.caption("Entre floresta e logística, a floresta tem menor custo abaixo do equilíbrio e a logística acima. "
               "O primeiro lugar na tabela considera todos os modelos com as decisões fixadas no teste.")
    plot_data = table.melt(id_vars="label", value_vars=["fp", "fn"], var_name="Erro", value_name="Clientes")
    fig = px.bar(plot_data, y="label", x="Clientes", color="Erro", barmode="group", orientation="h",
                 color_discrete_map={"fp": FP, "fn": CHURN}, labels={"label": ""})
    fig.update_yaxes(autorange="reversed")
    st.plotly_chart(finish(fig, height=410, source="Teste reservado"), key="cost_errors")
    st.dataframe(table.drop(columns="model").rename(columns={
        "label": "Modelo", "fp": "Falsos positivos", "fn": "Falsos negativos", "cost": "Custo simulado",
    }).round(4), hide_index=True)
    st.info("Custo simulado = FP × custoFP + FN × custoFN. O cálculo preserva os limiares observados. "
            "O conjunto não registra valores da operação ou eficácia de contatos. A seleção acadêmica continua baseada na CV.")


def main():
    setup()
    with st.sidebar:
        st.markdown("### Navegação")
        page = st.radio("Seções", PAGES, label_visibility="collapsed", key="navigation")
        st.caption("Telco Customer Churn · Artefatos locais da P2")
    routes = dict(zip(PAGES, [overview, exploratory, laboratory, simulator, decision]))
    try:
        routes[page]()
    except (OSError, ValueError) as error:
        st.error(f"Não foi possível carregar esta seção. Verifique os artefatos da P2. {error}")


if __name__ == "__main__":
    main()
