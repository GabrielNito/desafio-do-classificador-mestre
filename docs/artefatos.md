# Esquema dos artefatos

Os caminhos abaixo são relativos à raiz do projeto. As tabelas CSV são UTF-8 com vírgula como separador e ponto decimal. Indicadores de resultado usam a classe de cancelamento `Yes=1`. Campos ausentes ficam vazios nos CSVs. Os identificadores de modelo são estáveis entre as tabelas e coincidem com o nome base do respectivo arquivo joblib.

## Métricas e insumos de avaliação

| Arquivo em `artifacts/metrics/` | Granularidade e uso |
| --- | --- |
| `metricas.csv` | Uma linha por modelo, inclusive o baseline. Teste em `accuracy`, `precision`, `recall`, `f1`, `balanced_accuracy`, `roc_auc`, `average_precision`, `tn`, `fp`, `fn`, `tp`. Validação em `cv_<métrica>_<mean ou std>`. Treino completo em `train_accuracy` e `train_f1`. Os tempos estão em segundos. |
| `selecao.json` / `melhores_parametros.json` | Modelo escolhido antes de avaliar o teste e parâmetros por família. Para o SVM, mostra o kernel usado no teste principal. |
| `cv_<modelo>.csv` | Uma linha por candidato com parâmetros como JSON, tempos e resultados por fold, média, desvio-padrão e ranking da validação. `test` no nome de uma coluna do GridSearchCV significa a partição de validação do fold. |
| `cv_svm_kernels.csv` | Melhor configuração de cada kernel, número de candidatos e média/desvio-padrão da validação. As duas linhas usam os mesmos folds, sem consultar o teste. |
| `matrizes_confusao.csv` | Quatro contagens por modelo. A matriz usa linhas reais e colunas preditas, na ordem 0, 1. |
| `predicoes_teste.csv` | Uma linha por par `model` e `source_row`. Inclui índice do CSV com base zero, `customerID` como identificador público da fonte, `actual`, `predicted`, `score` e `score_kind`. |
| `curvas_teste.csv` | Pontos das curvas ROC e PR por modelo. ROC usa FPR em `x` e TPR em `y`. PR usa recall em `x` e precisão em `y`. |
| `erros_por_segmento.csv` | Matriz, denominadores, taxas de FN e FP e intervalos de Wilson de 95% do modelo escolhido em cada corte do teste. Grupos sem um dos rótulos têm taxa indefinida para esse rótulo. |
| `custos_simulados.csv` | Uma linha por modelo e razão de custo hipotética de FN em relação a FP. Sem valores monetários da operadora. |
| `importancia_permutacao.csv` | Queda média e desvio-padrão no F1 do modelo recomendado com oito permutações por variável no teste. |
| `protocolo.json` | Revisão e hashes do dataset, seed, divisão, CV, versões, características dos scores e medição dos tempos. |
| `auditoria.json` / `eda_colunas.csv` | Composição da base e das partições, integridade, ausentes, tipos e cardinalidade. |
| `eda_contratos_base_original.csv` | Taxas e participação descritivas na base completa para conferência dos números do enunciado. |
| `eda_taxas_treino.csv` | Uma linha por nível de categoria. `rate` é a taxa dentro do grupo e `share_of_churn` usa os 1.308 cancelamentos do treino como denominador. |
| `eda_numericas_treino.csv`, `eda_iqr_treino.csv`, `eda_pearson_treino.csv` | Estatísticas por classe, limites de 1,5 × IQR e matriz de correlações para a EDA do treino. |

`predict_proba_nativo_nao_calibrado` identifica um score nativo do estimador. `margem_decisao` identifica a margem do SVM, cuja escala é própria do modelo. A apresentação e o dashboard podem usar esses campos para ordenar observações ou desenhar curvas. Para exibir probabilidades operacionais seria preciso validar calibração em dados separados do teste deste experimento.

## Figuras

| Nome base em `artifacts/figures/` | Conteúdo |
| --- | --- |
| `eda_alvo` | Volumes de permanência e cancelamento na base original |
| `eda_perfis`, `eda_servicos_adicionais` | Taxas por contrato, faixa de tenure, pagamento, internet, suporte e segurança |
| `eda_cobrancas`, `eda_boxplots`, `eda_correlacoes` | Distribuições, boxplots e heatmap de treino |
| `validacao_knn_svm` | Curva do KNN e comparação de kernels do SVM |
| `avaliacao_metricas`, `avaliacao_treino_cv_teste` | Métricas principais e diagnóstico de sobreajuste |
| `matriz_<modelo>`, `matrizes_seis_modelos` | Matrizes individuais, inclusive baseline, e painel dos seis algoritmos |
| `avaliacao_roc_pr`, `avaliacao_importancia` | Curvas de ordenação e interpretação por permutação |

Cada figura tem versões SVG e PNG com 200 dpi. Para comparar painéis de confusão, as figuras usam a mesma escala absoluta de contagem.

## Modelos e inferência

Os sete pipelines em `artifacts/models/` recebem um DataFrame com os 19 preditores, com os nomes de coluna listados em `protocolo.json`. `customerID` e `Churn` ficam fora da inferência. A representação esperada preserva a origem dos valores, por exemplo, `SeniorCitizen` como 0 ou 1, os níveis categóricos em inglês e `TotalCharges` como número, texto numérico ou campo vazio.

Execute a partir da raiz do projeto e use arquivos de seu próprio experimento.

~~~python
from pathlib import Path
import json
import joblib
from src.evaluation import ranking_scores
from src.preprocessing import FEATURES, load_dataset

directory = Path("artifacts")
selection = json.loads((directory / "metrics/selecao.json").read_text(encoding="utf-8"))
pipeline = joblib.load(directory / "models" / f"{selection['selected_model']}.joblib")
profiles = load_dataset().loc[:, FEATURES].head(3)
labels = pipeline.predict(profiles)
scores, score_kind = ranking_scores(pipeline, profiles)
~~~
