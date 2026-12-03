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

PAGES = {
    "Visão geral": "O problema",
    "Análise exploratória": "A investigação",
    "Laboratório de modelos": "Os modelos",
    "Simulador de risco": "A aplicação",
    "Decisão de negócio": "A decisão",
}
PAPER, INK, LINE = "#f8f7ef", "#142b2a", "#cbd8cd"
STAY, CHURN, FP = "#176354", "#a73826", "#855413"
CLASS_NAMES = ["Permanência", "Cancelamento"]
NAMES = {**PIPELINE_NAMES, "svm": "SVM RBF"}
MODELS = tuple(NAMES)
CLASSIFIERS = tuple(key for key in MODELS if key != "dummy")
PAIR = ("random_forest", "logistica")
COLORS = dict(zip(MODELS, ["#677570", "#267294", "#695187", "#b26731", STAY, "#486925", "#a83e62"]))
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
    st.set_page_config(page_title="Classificador Mestre · P2", layout="wide")
    st.html(Path(__file__).with_name("theme.css"))


def choose_filters(scope, prefix, presenting):
    data = cohort(scope)
    with st.expander("Filtros da amostra", expanded=not presenting):
        cols = st.columns(3)
        contract = cols[0].multiselect("Contratos", NOMINAL["Contract"], format_func=label,
                                       key=prefix+"contract", persist_state="page")
        internet = cols[1].multiselect("Internet", list(NOMINAL["InternetService"]),
                                        format_func=lambda v: group_label("InternetService", v),
                                        key=prefix+"net", persist_state="page")
        months = cols[2].slider("Meses de relacionamento", 0, 72, (0, 72),
                                key=prefix+"months", persist_state="page")
    active = data["tenure"].between(*months)
    if contract:
        active &= data["Contract"].isin(contract)
    if internet:
        active &= data["InternetService"].isin(internet)
    data = data.loc[active]
    sample = "treino estratificado da P2" if scope == "Treino" else "base original"
    source = f"Telco Customer Churn (IBM) · {sample} · {fmt(len(data), 0)} clientes no recorte."
    st.caption(source)
    return data, source


def finish(fig, presenting, *, height=345, source=None, bottom=55, right=25):
    fig.update_layout(
        template="plotly_white", paper_bgcolor=PAPER, plot_bgcolor=PAPER, height=height,
        font={"family": "Arial, Helvetica, sans-serif", "color": INK, "size": 17 if presenting else 14},
        margin={"t": 15, "l": 12, "r": right, "b": bottom}, separators=",.",
        legend={"orientation": "h", "y": -0.2, "x": 0},
    )
    fig.update_xaxes(gridcolor=LINE, zerolinecolor=LINE, automargin=True, title_standoff=12, fixedrange=presenting)
    fig.update_yaxes(gridcolor=LINE, zerolinecolor=LINE, automargin=True, title_standoff=12, fixedrange=presenting)
    if source:
        fig.update_layout(meta={"source": source})
    return fig


def draw(fig, presenting, key, **layout):
    st.plotly_chart(finish(fig, presenting, **layout), key=key, width="stretch", theme=None,
                    config={"displayModeBar": not presenting, "scrollZoom": False, "displaylogo": False})


def rate_chart(data, feature, source, key, presenting, *, height=310):
    rate = data.groupby(feature, observed=True)["outcome"].agg(churn="sum", n="size").reset_index()
    rate["taxa"] = rate["churn"] / rate["n"]
    rate["segmento"] = rate[feature].map(lambda v: group_label(feature, v))
    if feature in NOMINAL:
        order = [group_label(feature, level) for level in NOMINAL[feature]]
        rate["segmento"] = pd.Categorical(rate["segmento"], categories=order, ordered=True)
        rate = rate.sort_values("segmento")
    counts = [f"{pct(row.taxa)} · {fmt(row.churn, 0)}/{fmt(row.n, 0)}" for row in rate.itertuples()]
    fig = px.bar(rate, y="segmento", x="taxa", orientation="h", text=counts,
                 custom_data=["churn", "n"], labels={"segmento": "", "taxa": "Taxa de churn"})
    fig.update_traces(marker_color=CHURN, textposition="outside", cliponaxis=False,
                      hovertemplate="%{y}<br>Taxa %{x:.2%}<br>%{customdata[0]} de %{customdata[1]}<extra></extra>")
    fig.update_xaxes(tickformat=".0%", range=[0, 1], dtick=.25, layer="below traces")
    fig.update_yaxes(autorange="reversed")
    draw(fig, presenting, key, height=height, source=source, bottom=45, right=185 if presenting else 155)


def overview(presenting):
    st.title("Visão geral do cancelamento")
    st.markdown("**Churn** é o cancelamento do serviço. A classe positiva é o cliente que cancelou.")
    scope = st.radio("Amostra", ["Base original", "Treino"], horizontal=True, key="overview_scope", persist_state="page")
    data, source = choose_filters(scope, "overview", presenting)
    if data.empty:
        st.info("Nenhum cliente atende aos filtros. Amplie o recorte.")
        return
    clients, cancelled, rate = st.columns(3)
    clients.metric("Clientes", fmt(len(data), 0))
    cancelled.metric("Cancelamentos", fmt(data.outcome.sum(), 0))
    rate.metric("Taxa de churn", pct(data.outcome.mean()))
    counts = data["Classe"].value_counts().reindex(CLASS_NAMES, fill_value=0)
    fig = go.Figure(go.Bar(x=counts.values, y=counts.index, orientation="h", marker_color=[STAY, CHURN],
                           text=[fmt(x, 0) for x in counts.values], textposition="outside", cliponaxis=False))
    fig.update_layout(xaxis_title="Clientes", xaxis_range=[0, max(counts) * 1.15], yaxis_autorange="reversed")
    st.subheader("Distribuição do alvo")
    draw(fig, presenting, "overview_target", height=230, source=source)
    baseline = csv("metricas").set_index("model").loc["dummy"]
    st.markdown(f"**No teste reservado**, prever sempre permanência acertou **{pct(baseline.accuracy)}** e "
                f"identificou **{fmt(baseline.tp, 0)} de {fmt(baseline.tp + baseline.fn, 0)}** cancelamentos.")
    with st.expander("Perfil e segmentos da amostra", expanded=not presenting):
        a, b = st.columns(2)
        with a:
            st.subheader("Churn por contrato")
            rate_chart(data, "Contract", source, "overview_contract_chart", presenting)
        with b:
            st.subheader("Churn por tempo de relacionamento")
            rate_chart(data, "Faixa", source, "overview_tenure_chart", presenting)
        internet = data[data.InternetService.ne("No")]
        a, b, c, d = st.columns(4)
        a.metric("Clientes com internet", fmt(len(internet), 0))
        b.metric("Com suporte, entre clientes com internet", pct(internet.TechSupport.eq("Yes").mean()) if len(internet) else "—")
        c.metric("Cobrança mensal mediana", fmt(data.MonthlyCharges.median()))
        d.metric("Cobrança acumulada mediana", fmt(data.TotalCharges.median()) if data.TotalCharges.notna().any() else "—")
        st.caption("Valores monetários nas unidades da base. A visão com a base original é descritiva.")


def exploratory(presenting):
    st.title("Onde o churn se concentra?")
    st.markdown("Compare as taxas observadas entre segmentos do treino.")
    feature = st.selectbox("Segmentar por", ["Contract", "Faixa", "InternetService", "TechSupport", "OnlineSecurity", "PaymentMethod"],
                           format_func=FIELD.get, key="eda_segment", persist_state="page")
    data, source = choose_filters("Treino", "eda", presenting)
    if data.empty:
        st.info("Nenhum cliente atende aos filtros. Amplie o recorte.")
        return
    rate_chart(data, feature, source, "eda_segment_chart", presenting, height=345)
    st.caption("Cada rótulo mostra a taxa e a fração de cancelamentos sobre clientes do segmento. As diferenças descrevem associações.")
    with st.expander("Distribuições, correlações e outliers", expanded=not presenting):
        distributions, correlations, outliers = st.tabs(["Distribuições", "Correlações", "Outliers"])
        class_colors = dict(zip(CLASS_NAMES, (STAY, CHURN)))
        with distributions:
            variable = st.selectbox("Variável numérica", NUMERIC, format_func=FIELD.get, key="distribution", persist_state="page")
            dist = px.histogram(data, x=variable, color="Classe", barmode="overlay", histnorm="probability",
                                opacity=.62, color_discrete_map=class_colors, labels={variable: FIELD[variable]})
            draw(dist, presenting, "histogram", source=source, bottom=85)
            st.caption("A altura das barras representa a proporção dentro da classe para cada intervalo.")
        with correlations:
            matrix = pearson_matrix(data[FEATURES], data["outcome"])
            fig = px.imshow(matrix, zmin=-1, zmax=1, color_continuous_scale=[STAY, PAPER, CHURN], aspect="auto")
            draw(fig, presenting, "correlation_chart", height=650, source=source)
            st.caption("Pearson usa indicadores para níveis nominais. Correlação é linear e marginal. Alguns indicadores são redundantes.")
        with outliers:
            column = st.selectbox("Variável para boxplot", NUMERIC, format_func=FIELD.get, key="outlier_var", persist_state="page")
            box = px.box(data, x="Classe", y=column, points="outliers", color="Classe",
                         color_discrete_map=class_colors, labels={column: FIELD[column]})
            row = csv("eda_iqr_treino").set_index("feature").loc[column]
            draw(box, presenting, "outlier_box", source=source, bottom=85)
            st.caption(f"Regra global do treino sem filtro. Limites de {fmt(row.lower)} a {fmt(row.upper)}, com "
                       f"{int(row.candidates)} candidatos. O boxplot recalcula os quartis em cada classe do recorte.")


TEST_FIELDS = {
    "accuracy": "Acurácia", "precision": "Precisão", "recall": "Recall", "f1": "F1",
    "balanced_accuracy": "Acur. balanceada", "roc_auc": "ROC-AUC", "average_precision": "AP",
}
RANK_FIELDS = {"cv_f1_mean": "F1 médio na validação (CV)", **TEST_FIELDS}
STAGE_FIELDS = {"train_f1": "Treino completo", "cv_f1_mean": "Validação (CV)", "f1": "Teste"}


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
    return fig


def confusion(row):
    st.html(f"""
      <table class="p2-matrix">
        <caption>{row.label}</caption>
        <thead><tr><th>Real ↓ / Predita →</th><th scope="col">Permanência</th><th scope="col">Cancelamento</th></tr></thead>
        <tbody>
          <tr><th scope="row">Permanência</th><td class="p2-right"><b>{fmt(row.tn, 0)}</b> VN</td>
            <td class="p2-fp"><b>{fmt(row.fp, 0)}</b> FP</td></tr>
          <tr><th scope="row">Cancelamento</th><td class="p2-fn"><b>{fmt(row.fn, 0)}</b> FN</td>
            <td class="p2-right"><b>{fmt(row.tp, 0)}</b> VP</td></tr>
        </tbody>
      </table>
    """)


def laboratory(presenting):
    st.title("Laboratório de classificação")
    metrics = csv("metricas").assign(label=lambda frame: frame["model"].map(NAMES)).set_index("model")
    selection = info("selecao")
    selected = selection["selected_model"]
    st.markdown(f"**{NAMES[selected]}** foi selecionada pelo maior F1 médio na validação cruzada "
                f"(**{fmt(selection['cv_f1_mean'], 4)}**).")
    ranking, diagnostics = st.tabs(["Ranking por métrica", "Matrizes e generalização"])
    with ranking:
        field = st.selectbox("Métrica do ranking", list(RANK_FIELDS), format_func=RANK_FIELDS.get,
                             key="ranking_metric", persist_state="page")
        scores = metrics.sort_values(field, ascending=False, kind="stable")
        leaders = scores.index[scores[field].eq(scores[field].iloc[0])]
        source = "Validação cruzada de cinco folds no treino" if field == "cv_f1_mean" else "Teste reservado · 2.113 clientes"
        st.caption(f"{source} · Maior {RANK_FIELDS[field]}: {' / '.join(scores.loc[leaders, 'label'])}.")
        fig = px.bar(scores, y="label", x=field, orientation="h", text=scores[field].map(lambda value: fmt(value, 4)),
                     labels={"label": "", field: RANK_FIELDS[field]})
        fig.update_traces(marker_color=[STAY if key == selected else FP if key in leaders else "#7b9088" for key in scores.index],
                          textposition="outside", cliponaxis=False, hovertemplate="%{y} · %{text}<extra></extra>")
        fig.update_xaxes(range=[0, 1], dtick=.2)
        fig.update_yaxes(autorange="reversed", fixedrange=True)
        draw(fig, presenting, "ranking", height=370, source=source, right=76)
        with st.expander("Tabela de métricas do teste", expanded=not presenting):
            st.dataframe(metrics.set_index("label")[list(TEST_FIELDS)].rename(columns=TEST_FIELDS).rename_axis("Modelo").round(4))
            st.caption("Acurácia mede o acerto global, recall a cobertura dos cancelamentos e ROC-AUC a capacidade de ordenação.")
    with diagnostics:
        choices = st.multiselect("Modelos para comparação", MODELS, default=PAIR,
                                 format_func=NAMES.get, key="compare_models", persist_state="page")
        if choices:
            diagnostics_view(metrics.loc[choices], presenting)
        else:
            st.info("Selecione pelo menos um modelo para comparar.")
    with st.expander("Hiperparâmetros, kernels e tempos", expanded=not presenting):
        model_details(metrics)


def diagnostics_view(view, presenting):
    st.caption("Matrizes do teste reservado. FP é falso positivo, FN é falso negativo. A classe positiva é cancelamento.")
    for offset in range(0, len(view), 2):
        columns = st.columns(2)
        for column, (_, row) in zip(columns, view.iloc[offset:offset + 2].iterrows()):
            with column:
                confusion(row)
    st.subheader("F1 em treino, validação e teste")
    stage = view[["label", *STAGE_FIELDS]].rename(columns=STAGE_FIELDS).melt(id_vars="label", var_name="Etapa", value_name="F1")
    plot = px.bar(stage, x="label", y="F1", color="Etapa", barmode="group", text=stage["F1"].map(lambda value: fmt(value, 3)),
                  color_discrete_sequence=["#739389", STAY, CHURN], labels={"label": ""})
    plot.update_traces(textposition="outside" if len(view) <= 2 else "none", cliponaxis=False)
    plot.update_yaxes(range=[0, 1])
    draw(plot, presenting, "train_cv_test", height=320, bottom=82)
    with st.expander("Valores de F1 e curvas ROC e Precision–Recall", expanded=not presenting):
        st.dataframe(view.set_index("label")[["train_f1", "cv_f1_mean", "cv_f1_std", "f1"]].rename(columns={
            "train_f1": "F1 treino", "cv_f1_mean": "F1 CV", "cv_f1_std": "DP CV", "f1": "F1 teste",
        }).rename_axis("Modelo").round(4))
        roc, pr = st.columns(2)
        for column, name, kind in [(roc, "ROC", "roc"), (pr, "Precision–Recall", "precision_recall")]:
            with column:
                st.subheader(name)
                draw(curve(view.index, kind), presenting, kind, height=380, bottom=86, source="Teste reservado")
        st.caption("As curvas avaliam ordenação. Regressão Logística e SVM usam margem, e os demais modelos usam probabilidades nativas.")


def model_details(metrics):
    times = {"search_seconds": "Busca (s)", "validation_seconds": "Validação (s)",
             "fit_seconds": "Ajuste final (s)", "predict_seconds": "Inferência do lote (s)"}
    st.dataframe(metrics.set_index("label")[list(times)].rename(columns=times).rename_axis("Modelo").round(5))
    st.caption("Busca exclui o reajuste. A inferência usa a mediana de cinco predições do lote. O baseline tem busca zero.")
    chosen = info("melhores_parametros")
    st.dataframe(pd.DataFrame(
        [{"Modelo": NAMES[key], "Parâmetros": ", ".join(f"{k}={v}" for k, v in chosen[key].items())} for key in MODELS]
    ), hide_index=True)
    st.dataframe(csv("cv_svm_kernels")[["kernel", "candidates", "cv_f1_mean", "cv_f1_std"]].rename(columns={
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
    ), disabled=len(choices) == 1, persist_state="page")


def simulator(presenting):
    st.title("Simulador de risco")
    st.markdown("Alterne os perfis fictícios e acompanhe a inferência dos pipelines treinados da P2.")
    if "risk_preset" not in st.session_state:
        st.session_state["risk_preset"] = HIGH
        use_preset()
    preset = st.radio("Perfil inicial", list(DEMO_PROFILES), key="risk_preset", horizontal=True,
                      on_change=use_preset, persist_state="page")
    choice, comparison = st.columns([1, 1], vertical_alignment="bottom")
    selected = choice.selectbox("Classificador em destaque", MODELS, index=MODELS.index(info("selecao")["selected_model"]),
                                format_func=NAMES.get, key="risk_model", persist_state="page")
    compare = comparison.checkbox("Comparar os seis classificadores", value=True, key="risk_compare", persist_state="page")
    results = st.container()
    profile = {}
    with st.expander("Editar dados do perfil", expanded=not presenting):
        a, b, c = st.columns(3)
        with a:
            profile["tenure"] = st.number_input(FIELD["tenure"], min_value=0, max_value=72, step=1,
                                                key="profile_tenure", persist_state="page")
            for field in ("MonthlyCharges", "TotalCharges"):
                profile[field] = st.number_input(FIELD[field], min_value=0.0, step=0.05,
                                                 key=f"profile_{field}", persist_state="page")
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
        st.caption("Adicionais e linhas seguem os serviços escolhidos.")
    keys = dict.fromkeys((selected, *CLASSIFIERS) if compare else (selected,))
    with results:
        status = "Perfil editado" if profile != DEMO_PROFILES[preset] else "Perfil de demonstração"
        st.caption(f"{status} · {profile['tenure']} meses · Contrato {label(profile['Contract']).lower()} · "
                   f"Internet: {group_label('InternetService', profile['InternetService'])} · Suporte técnico: {label(profile['TechSupport']).lower()}.")
        values = {key: predict_profile(model(key), profile) for key in keys}
        item = values[selected]
        margin = item["kind"] == "margem_decisao"
        with st.container(key="risk_alert" if item["class"] else "risk_stay"):
            left, right = st.columns([3, 2])
            left.metric("Classe predita", class_label(item["class"]))
            right.metric("Margem de decisão" if margin else "Probabilidade nativa não calibrada", fmt(item["score"], 4))
        if compare:
            st.table(pd.DataFrame([
                {"Modelo": NAMES[key], "Classe": class_label(values[key]["class"]),
                 "Prob. nativa não calibrada": "—" if values[key]["kind"] == "margem_decisao" else fmt(values[key]["score"], 4),
                 "Margem de decisão": fmt(values[key]["score"], 4) if values[key]["kind"] == "margem_decisao" else "—"}
                for key in CLASSIFIERS
            ]), hide_index=True, border="horizontal")
        st.caption("Compare as classes. As margens têm escala própria de cada estimador e as probabilidades nativas carecem de calibração operacional.")


def class_label(value):
    return "1 · Alerta de cancelamento" if value else "0 · Permanência"


def set_cost_ratio(value):
    st.session_state["cost_ratio"] = value


def decision(presenting):
    st.title("Floresta ou Regressão Logística?")
    st.markdown("Varie o custo de perder um cancelamento em relação ao custo de um alerta falso.")
    metrics = csv("metricas").assign(label=lambda frame: frame["model"].map(NAMES))
    saved_fp, extra_fn, crossing = break_even(metrics)
    a, b, c = st.columns([1, 1.15, 1.85])
    st.session_state.setdefault("cost_ratio", 2.0)
    ratio = a.number_input("Razão de custo FN / FP", min_value=0.0, step=0.25, key="cost_ratio",
                           format="%.4f", persist_state="page")
    a.button("Usar ponto de equilíbrio", key="cost_break_even", on_click=set_cost_ratio, args=(crossing,))
    b.metric("Equilíbrio hipotético", f"{saved_fp}/{extra_fn} ≈ {fmt(crossing)}")
    table = cost_table(metrics, ratio)
    pair = table.set_index("model").loc[list(PAIR)]
    minimum = pair.cost.min()
    tied = np.isclose(pair.cost, minimum, atol=1e-8, rtol=1e-10)
    winner = "Empate no par" if tied.all() else pair.loc[tied, "label"].iloc[0]
    c.metric("Menor custo simulado no par", winner)
    st.caption("Teste reservado · FP custa 1 unidade. Custo simulado = FP + FN × razão. Os limiares do teste ficam fixos.")
    fig = go.Figure()
    for name, counts, weighted, color in [("Custo dos FP", pair.fp, pair.fp, FP), ("Custo dos FN", pair.fn, pair.fn * ratio, CHURN)]:
        fig.add_bar(name=name, y=pair.label, x=weighted, customdata=counts, marker_color=color, orientation="h",
                    hovertemplate="%{y}<br>%{customdata} erros · %{x:.2f} unidades<extra>%{fullData.name}</extra>")
    fig.update_layout(barmode="stack", xaxis_title="Custo simulado (unidades)", yaxis_autorange="reversed")
    draw(fig, presenting, "decision_pair", height=240, bottom=81, source="Teste reservado")
    st.table(pd.DataFrame({"Modelo": pair.label, "FP": pair.fp, "FN": pair.fn, "Custo simulado": pair.cost.map(fmt)}),
             hide_index=True, border="horizontal")
    st.caption("A floresta custa menos abaixo do equilíbrio, e a logística custa menos acima. O cenário é hipotético e mantém o F1 de CV como critério científico.")
    with st.expander("Custos e erros de todos os modelos", expanded=not presenting):
        labels = {"fp": "Falsos positivos", "fn": "Falsos negativos"}
        plot_data = table.rename(columns=labels).melt(id_vars="label", value_vars=list(labels.values()), var_name="Erro", value_name="Clientes")
        fig = px.bar(plot_data, y="label", x="Clientes", color="Erro", barmode="group", orientation="h",
                     color_discrete_sequence=[FP, CHURN], labels={"label": ""})
        fig.update_yaxes(autorange="reversed")
        draw(fig, presenting, "cost_errors", height=410, bottom=82, source="Teste reservado")
        st.dataframe(table.drop(columns="model").rename(columns={"label": "Modelo", "cost": "Custo simulado", **labels}).round(4),
                     hide_index=True)


def main():
    setup()
    with st.container(key="dashboard_nav"):
        st.html('<p class="p2-brand">Antes que o cliente vá embora. <span>Fatec · P2</span></p>')
        nav, view = st.columns([4, 1], vertical_alignment="center")
        page = nav.radio("Navegação do dashboard", PAGES, format_func=PAGES.get, label_visibility="collapsed",
                         horizontal=True, key="navigation")
        presenting = view.toggle("Modo apresentação", value=True, key="presentation_mode",
                                 help="Aumenta a leitura em projeção e recolhe os detalhes. Desative para abrir o modo analítico.")
    routes = dict(zip(PAGES, [overview, exploratory, laboratory, simulator, decision]))
    with st.container(key="presentation" if presenting else "analysis"):
        try:
            routes[page](presenting)
        except (OSError, ValueError, ImportError) as error:
            st.error(f"Não foi possível carregar esta seção. Verifique os artefatos da P2. {error}")


if __name__ == "__main__":
    main()
