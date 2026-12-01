"""Figuras reutilizáveis para apresentação, relatório e notebook."""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from .eda import EDA_GROUPS
from .preprocessing import NUMERIC
from .training import BASELINE, NAMES

STAY = "#176B87"
CHURN = "#C34A25"
INK = "#173042"
NEUTRAL = "#727B84"
PALETTE = [NEUTRAL, "#007D91", "#6D4E99", "#687924", "#AD6615", "#1B4D82", "#B93F6B"]
FEATURE_NAMES = {
    "Contract": "Contrato", "Faixa de tenure": "Meses de relacionamento",
    "PaymentMethod": "Forma de pagamento", "InternetService": "Serviço de internet",
    "TechSupport": "Suporte técnico", "OnlineSecurity": "Segurança online",
    "tenure": "Tempo de relacionamento (meses)", "MonthlyCharges": "Cobrança mensal",
    "TotalCharges": "Cobrança acumulada", "MultipleLines": "Linhas múltiplas",
    "PhoneService": "Serviço telefônico", "SeniorCitizen": "Pessoa idosa", "gender": "Gênero",
    "Partner": "Tem parceiro(a)", "Dependents": "Tem dependentes", "PaperlessBilling": "Fatura digital",
    "StreamingTV": "TV por streaming", "StreamingMovies": "Filmes por streaming",
    "OnlineBackup": "Backup online", "DeviceProtection": "Proteção de dispositivo",
}
GROUP_NAMES = {
    "Month-to-month": "Mensal", "One year": "Anual", "Two year": "Bienal",
    "Electronic check": "Cheque eletrônico", "Mailed check": "Cheque pelo correio",
    "Bank transfer (automatic)": "Transferência automática", "Credit card (automatic)": "Cartão automático",
    "Fiber optic": "Fibra óptica", "No internet service": "Sem acesso à internet",
    "Yes": "Sim", "No": "Não",
}


def configure():
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 11, "text.color": INK, "axes.labelcolor": INK,
        "axes.titlesize": 12, "axes.titleweight": "bold", "axes.spines.top": False,
        "axes.spines.right": False, "grid.alpha": 0.24, "figure.facecolor": "white",
        "savefig.facecolor": "white", "svg.fonttype": "none",
    })


def save(fig, directory, stem):
    path = Path(directory)
    for ext in ("svg", "png"):
        fig.savefig(path / f"{stem}.{ext}", dpi=200, bbox_inches="tight", pad_inches=0.16)
    plt.close(fig)


def target_chart(composition, directory):
    fig, ax = plt.subplots(figsize=(8, 3.7), layout="constrained")
    info = composition["target"]
    bars = ax.barh(["Permanência", "Cancelamento"], [info["no"], info["yes"]], color=[STAY, CHURN])
    ax.invert_yaxis()
    ax.set_xlim(0, info["n"])
    ax.set_xlabel("Clientes")
    ax.set_title("Cancelamento na base original")
    labels = [f"{count:,} clientes  ·  {count / info['n']:.1%}" for count in [info["no"], info["yes"]]]
    ax.bar_label(bars, labels=[label.replace(",", ".") for label in labels], padding=5)
    save(fig, directory, "eda_alvo")


def rates_chart(rates, features, directory, stem):
    fig, axes = plt.subplots(2, len(features) // 2, figsize=(6.3 * (len(features) // 2), 6.8), layout="constrained")
    axes = np.ravel(axes)
    maximum = max(0.65, rates.loc[rates["feature"].isin(features), "rate"].max() + 0.15)
    for ax, feature in zip(axes, features, strict=True):
        data = rates.loc[rates["feature"].eq(feature)]
        labels = [
            "Sem internet" if feature == "InternetService" and group == "No" else GROUP_NAMES.get(group, group)
            for group in data["group"]
        ]
        bars = ax.barh(labels, data["rate"], color=CHURN)
        ax.invert_yaxis()
        ax.set_xlim(0, maximum)
        ax.xaxis.set_major_formatter(lambda val, pos: f"{val:.0%}")
        ax.set_title(FEATURE_NAMES[feature], loc="left")
        ax.xaxis.grid(True)
        ax.set_axisbelow(True)
        ax.bar_label(bars, labels=[f"{value:.1%} (n={size})" for value, size in zip(data["rate"], data["n"])], padding=5, fontsize=9)
    fig.suptitle("Taxa de cancelamento por grupo · treino", fontsize=15, weight="bold")
    save(fig, directory, stem)


def charges_chart(features, labels, directory):
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.9), layout="constrained")
    for column, ax in zip(NUMERIC[1:], axes, strict=True):
        edges = np.histogram_bin_edges(features[column].dropna(), bins=22)
        for label, color, name in [(0, STAY, "Permanência"), (1, CHURN, "Cancelamento")]:
            values = features.loc[labels.eq(label), column].dropna()
            ax.hist(values, bins=edges, density=True, histtype="step", linewidth=2.1, color=color, label=name)
        ax.set_title(FEATURE_NAMES[column])
        ax.set_xlabel("Unidades monetárias da base")
        ax.set_ylabel("Densidade dentro da classe")
    axes[0].legend(frameon=False)
    fig.suptitle("Distribuição das cobranças · treino", fontsize=15, weight="bold")
    save(fig, directory, "eda_cobrancas")


def boxplots(features, labels, directory):
    fig, axes = plt.subplots(1, 3, figsize=(11, 4), layout="constrained")
    for column, ax in zip(NUMERIC, axes, strict=True):
        grouping = [features.loc[labels.eq(label), column].dropna() for label in (0, 1)]
        boxes = ax.boxplot(grouping, tick_labels=["Permanece", "Cancela"], patch_artist=True, medianprops={"color": "white", "linewidth": 1.8})
        for box, color in zip(boxes["boxes"], (STAY, CHURN), strict=True):
            box.set_facecolor(color)
        ax.set_title(FEATURE_NAMES[column])
        ax.yaxis.grid(True)
        ax.set_axisbelow(True)
    fig.suptitle("Distribuições numéricas por classe · treino", fontsize=15, weight="bold")
    save(fig, directory, "eda_boxplots")


def correlation_chart(matrix, directory):
    abbreviations = {"PaymentMethod": "Pagamento", "InternetService": "Internet", "OnlineSecurity": "Segurança", "TechSupport": "Suporte"}
    labels = []
    for column in matrix.columns:
        if " | " in column:
            feature, group = column.split(" | ", 1)
            value = "Sem internet" if group in {"No internet service", "No"} and feature == "InternetService" else GROUP_NAMES.get(group, group)
            labels.append(f"{abbreviations.get(feature, 'Contrato')} · {value}")
        else:
            labels.append("Churn (Yes=1)" if column == "Churn" else FEATURE_NAMES[column])
    fig, ax = plt.subplots(figsize=(12, 10), layout="constrained")
    image = ax.imshow(matrix, vmin=-1, vmax=1, cmap="RdBu_r")
    ticks = np.arange(len(labels))
    ax.set_xticks(ticks, labels, rotation=55, ha="right", rotation_mode="anchor", fontsize=8.5)
    ax.set_yticks(ticks, labels, fontsize=8.5)
    ax.set_title("Correlação de Pearson com indicadores binários · treino")
    fig.colorbar(image, ax=ax, shrink=0.76, label="r de Pearson")
    for position, value in enumerate(matrix["Churn"]):
        ax.text(3, position, f"{value:.2f}", color="white" if abs(value) > 0.58 else INK, ha="center", va="center", fontsize=6.8)
    save(fig, directory, "eda_correlacoes")


def metric_charts(metrics, directory):
    positions = np.arange(len(metrics))
    names = metrics["label"].replace({"Gaussian Naive Bayes": "Gaussian NB", "Baseline majoritário": "Baseline"})
    fig, axes = plt.subplots(2, 2, figsize=(11, 7.4), sharey=True, layout="constrained")
    for ax, (field, label) in zip(axes.ravel(), [
        ("accuracy", "Acurácia"), ("precision", "Precisão de churn"), ("recall", "Recall de churn"), ("f1", "F1 de churn"),
    ], strict=True):
        bars = ax.barh(positions, metrics[field], color=PALETTE)
        ax.set_title(label)
        ax.set_xlim(0, 1.15)
        ax.set_xticks(np.arange(0, 1.01, 0.25))
        ax.xaxis.set_major_formatter(lambda val, pos: f"{val:.0%}")
        ax.bar_label(bars, labels=[f"{v:.1%}" for v in metrics[field]], padding=4, fontsize=9)
        ax.set_yticks(positions, names)
    axes[0, 0].invert_yaxis()
    fig.suptitle("Métricas de classificação · teste comum", fontsize=15, weight="bold")
    save(fig, directory, "avaliacao_metricas")

    fig, ax = plt.subplots(figsize=(9, 5.1), layout="constrained")
    ax.plot(metrics["train_f1"], positions, "o", color=STAY, label="Treino completo")
    ax.errorbar(metrics["cv_f1_mean"], positions, xerr=metrics["cv_f1_std"], fmt="s", color="#665191", label="CV · média ± 1 DP", capsize=3)
    ax.plot(metrics["f1"], positions, "^", color=CHURN, label="Teste")
    ax.set_yticks(positions, names)
    ax.invert_yaxis()
    ax.set_xlabel("F1 da classe positiva")
    ax.set_title("Da validação ao teste")
    ax.set_xlim(-0.02, 1.04)
    ax.xaxis.grid(True)
    ax.legend(frameon=False, loc="lower right")
    save(fig, directory, "avaliacao_treino_cv_teste")


def search_chart(knn, kernels, directory):
    fig, (left, right) = plt.subplots(1, 2, figsize=(11, 4.6), layout="constrained")
    for weight, color in [("uniform", STAY), ("distance", CHURN)]:
        group = knn.loc[knn["weights"].eq(weight)].sort_values("n_neighbors")
        left.errorbar(group["n_neighbors"], group["mean_test_f1"], yerr=group["std_test_f1"], marker="o", capsize=3, color=color, label=weight)
    left.set_xticks(sorted(knn["n_neighbors"].unique()))
    left.set(title="KNN por número de vizinhos", xlabel="Número de vizinhos", ylabel="F1 CV · média ± 1 DP")
    left.legend(frameon=False)
    for item, color in zip(kernels.itertuples(index=False), [STAY, CHURN], strict=True):
        right.errorbar(item.kernel.upper(), item.cv_f1_mean, yerr=item.cv_f1_std, marker="o", capsize=5, color=color)
        right.annotate(f"{item.cv_f1_mean:.3f}  ·  {item.candidates} configs.", (item.kernel.upper(), item.cv_f1_mean), xytext=(9, 1), textcoords="offset points", fontsize=9)
    right.set_xlim(-0.4, 1.75)
    right.set(title="SVM · melhor configuração de cada kernel", xlabel="Kernel", ylabel="F1 CV · média ± 1 DP")
    for ax in (left, right):
        ax.yaxis.grid(True)
    save(fig, directory, "validacao_knn_svm")


def confusion_axis(ax, record, limit):
    matrix = np.array([[record.tn, record.fp], [record.fn, record.tp]])
    image = ax.imshow(matrix, vmin=0, vmax=limit, cmap="Blues")
    annotations = np.array([["VN", "FP"], ["FN", "VP"]])
    for (actual, predicted), value in np.ndenumerate(matrix):
        ax.text(predicted, actual, f"{annotations[actual, predicted]}  {value}", ha="center", va="center", color="white" if value > limit * 0.57 else INK, fontsize=11)
    ax.set_xticks([0, 1], ["Permanece", "Cancela"], fontsize=9)
    ax.set_yticks([0, 1], ["Permanece", "Cancela"], fontsize=9)
    ax.set(xlabel="Predito", ylabel="Real", title=record.label)
    return image


def confusion_charts(metrics, directory):
    limit = metrics[["tn", "fp", "fn", "tp"]].to_numpy().max()
    for record in metrics.itertuples(index=False):
        fig, ax = plt.subplots(figsize=(4.4, 4.1), layout="constrained")
        confusion_axis(ax, record, limit)
        save(fig, directory, f"matriz_{record.model}")
    fig, axes = plt.subplots(2, 3, figsize=(11, 7), layout="constrained")
    for ax, record in zip(axes.ravel(), metrics.loc[metrics["model"].ne(BASELINE)].itertuples(index=False), strict=True):
        image = confusion_axis(ax, record, limit)
    fig.colorbar(image, ax=axes, label="Número de clientes", shrink=0.72)
    fig.suptitle("Matrizes de confusão · seis algoritmos · teste", fontsize=15, weight="bold")
    save(fig, directory, "matrizes_seis_modelos")


def curve_chart(curves, metrics, prevalence, directory):
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.65), layout="constrained")
    settings = [
        ("roc", "Curvas ROC", "Taxa de falsos positivos", "Taxa de verdadeiros positivos", "roc_auc", "AUC"),
        ("precision_recall", "Curvas Precision–Recall", "Recall da classe positiva", "Precisão da classe positiva", "average_precision", "AP"),
    ]
    for ax, (kind, title, x_label, y_label, metric, label) in zip(axes, settings, strict=True):
        if kind == "roc":
            ax.plot([0, 1], [0, 1], ":", color="#4F5559", linewidth=1)
        else:
            ax.axhline(prevalence, linestyle=":", color="#4F5559", linewidth=1)
        for color, row in zip(PALETTE, metrics.itertuples(index=False), strict=True):
            subset = curves.loc[curves["model"].eq(row.model) & curves["curve"].eq(kind)]
            ax.plot(subset.x, subset.y, color=color, linewidth=1.6, linestyle="--" if row.model == BASELINE else "-", label=f"{row.label} · {label} {getattr(row, metric):.3f}")
        ax.set(title=title, xlabel=x_label, ylabel=y_label, xlim=(-0.015, 1.015), ylim=(-0.02, 1.025))
        ax.grid(True)
        ax.legend(frameon=True, fontsize=7.6, loc="lower right" if kind == "roc" else "upper right")
    fig.suptitle("Qualidade da ordenação por risco · teste", fontsize=15, weight="bold")
    save(fig, directory, "avaliacao_roc_pr")


def importance_chart(importance, selected, directory):
    top = importance.head(12).iloc[::-1]
    fig, ax = plt.subplots(figsize=(8.5, 5.9), layout="constrained")
    names = [FEATURE_NAMES.get(name, name) for name in top["feature"]]
    ax.barh(names, top["f1_decrease_mean"], xerr=top["f1_decrease_std"], color=STAY, alpha=0.92, capsize=3)
    ax.axvline(0, linewidth=0.8, color=INK)
    ax.set(xlabel="Queda no F1 após permutação · média ± 1 DP", title=f"Importância no teste · {NAMES[selected]}")
    ax.xaxis.grid(True)
    ax.set_axisbelow(True)
    save(fig, directory, "avaliacao_importancia")
