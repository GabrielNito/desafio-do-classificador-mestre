# Resultados — Telco Customer Churn

**Grupo 01 · Fatec · Aprendizagem de Máquina**

A **Random Forest** foi selecionada pelo F1 médio da classe de cancelamento na validação cruzada (**0,6339 ± 0,0203**). No teste, detectou **434 de 561 cancelamentos** e sinalizou **381 clientes que permaneceram**. O F1 de **0,6308** foi o maior observado no teste, com vantagem de **0,0061** sobre a Regressão Logística. A floresta é a candidata a um piloto de validação. A logística é a referência operacional mais simples para a comparação. [Seleção por CV](../artifacts/metrics/selecao.json) · [Métricas completas](../artifacts/metrics/metricas.csv)

## Integridade e composição

| Conjunto | Clientes | Permaneceram | Cancelaram | Taxa de churn |
| --- | ---: | ---: | ---: | ---: |
| Original | 7.043 | 5.174 | 1.869 | 26,54% |
| Treino estratificado | 4.930 | 3.622 | 1.308 | 26,53% |
| Teste estratificado | 2.113 | 1.552 | 561 | 26,55% |

O CSV oficial tem 21 colunas, sem linhas integralmente duplicadas, identificadores duplicados ou ausentes em `customerID`. Há 40 linhas de preditores repetidas além da primeira ocorrência. Correspondem a identificadores de clientes distintos e foram preservadas. As verificações de domínios categóricos, coerência entre serviços e cobranças negativas não sinalizaram inconsistências. Após a conversão numérica, `TotalCharges` tem 11 ausentes gerados por campos em branco, todos com `tenure=0`, sendo 7 no treino e 4 no teste. Aplicamos a regra de saldo acumulado inicial zero no pipeline. Um ausente desse campo com `tenure>0` recebe a mediana calculada no fold de treino. [Auditoria](../artifacts/metrics/auditoria.json) · [Inventário por coluna](../artifacts/metrics/eda_colunas.csv)

A conferência descritiva da **base original** reproduziu **42,71%**, **11,27%** e **2,83%** de churn em contratos mensais, anuais e bienais, nessa ordem. Dos 1.869 cancelamentos, **1.655 (88,55%)** ocorreram em contratos mensais e **1.037 (55,48%)** em clientes com até 12 meses de relacionamento. Estes números servem para conferência. A caracterização analítica a seguir usa apenas o treino. [Contratos na base original](../artifacts/metrics/eda_contratos_base_original.csv)

## Descobertas da EDA no treino

| Recorte | Taxas ou medianas no treino |
| --- | --- |
| Contratos | Mensal 42,86% (1.159/2.704), anual 10,93% (113/1.034), bienal 3,02% (36/1.192) |
| Relacionamento | 52,23% (538/1.030) até 6 meses e 10,14% (159/1.568) entre 49–72 meses. As faixas intermediárias ficam entre essas taxas. |
| Pagamento | Cheque eletrônico 45,65%, cheque pelo correio 19,50%, transferência automática 16,30%, cartão automático 14,71% |
| Internet | Fibra 41,85%, DSL 19,17%, sem internet 6,93% |
| Serviços adicionais | Entre clientes com internet, churn de 41,93% sem suporte versus 15,37% com suporte e 42,03% sem segurança online versus 14,69% com segurança |
| Cobrança e permanência | Quem cancelou teve mediana de 10 meses, cobrança mensal de 80,00 e acumulada de 705,08. Quem permaneceu teve 38 meses, 64,45 e 1.679,40, respectivamente. Cobranças nas unidades do dataset. |

As correlações de Pearson com churn no treino incluíram tempo de relacionamento (`tenure`, r = −0,344), contrato mensal (r = 0,408), cheque eletrônico (r = 0,308) e fibra (r = 0,308). Cada nível nominal analisado virou um indicador binário e a correlação foi computada por pares válidos. Indicadores da mesma variável ou de serviços indisponíveis podem ser redundantes. Pearson mede associação linear marginal. Desempenho no teste e importância por permutação avaliam aspectos preditivos, enquanto causalidade exigiria outro desenho. [Taxas de treino](../artifacts/metrics/eda_taxas_treino.csv) · [Estatísticas numéricas](../artifacts/metrics/eda_numericas_treino.csv) · [Heatmap](../artifacts/figures/eda_correlacoes.svg)

O IQR foi aplicado a `tenure`, `MonthlyCharges` e `TotalCharges` usando os quartis do treino agregado e os limites de 1,5 × IQR. O total sinalizado foi **zero**. Nenhuma linha foi descartada. Um ponto sinalizado num boxplot por classe é relativo aos quartis daquela classe. [IQR do treino](../artifacts/metrics/eda_iqr_treino.csv) · [Boxplots](../artifacts/figures/eda_boxplots.svg)

## Comparação definitiva

F1, precisão e recall dão foco à classe positiva. O F1 de CV é a média em cinco folds da melhor configuração da família, com seu desvio-padrão. As outras métricas são do teste. AP significa *Average Precision*.

| Modelo | F1 CV ± DP | Acurácia | Precisão | Recall | F1 teste | Acurácia balanceada | ROC-AUC | AP |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| KNN | 0,6020 ± 0,0174 | 0,7894 | 0,6070 | 0,5865 | 0,5966 | 0,7246 | 0,8313 | 0,6051 |
| Regressão Logística | 0,6287 ± 0,0192 | 0,7459 | 0,5138 | 0,7968 | 0,6247 | 0,7621 | 0,8436 | 0,6413 |
| Árvore de Decisão | 0,6174 ± 0,0197 | 0,7108 | 0,4735 | 0,7968 | 0,5940 | 0,7383 | 0,8281 | 0,6106 |
| **Random Forest** | **0,6339 ± 0,0203** | 0,7596 | 0,5325 | 0,7736 | **0,6308** | 0,7641 | 0,8408 | **0,6465** |
| SVM RBF | 0,6213 ± 0,0165 | 0,7307 | 0,4956 | 0,8057 | 0,6137 | 0,7547 | 0,8300 | 0,6124 |
| Gaussian Naive Bayes | 0,5942 ± 0,0140 | 0,6843 | 0,4495 | 0,8414 | 0,5860 | 0,7345 | 0,8104 | 0,5947 |
| Baseline majoritário | 0,0000 ± 0,0000 | 0,7345 | 0,0000 | 0,0000 | 0,0000 | 0,5000 | 0,5000 | 0,2655 |

O baseline alcançou 73,45% de acurácia com zero alertas. O KNN teve a maior acurácia (78,94%) e perdeu 232 cancelamentos. O GaussianNB teve o maior recall (84,14%) e o maior número de falsos positivos (578). A logística teve o maior ROC-AUC (0,8436), enquanto a floresta obteve a melhor AP (0,6465). Cada métrica responde a uma pergunta distinta sobre as classes ou a ordenação dos scores. [Comparação visual](../artifacts/figures/avaliacao_metricas.svg) · [ROC e Precision–Recall](../artifacts/figures/avaliacao_roc_pr.svg)

| Modelo | VN | FP | FN | VP | Busca (s) | Ajuste final (s) | Inferência do lote (s) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| KNN | 1.339 | 213 | 232 | 329 | 6,286 | 0,0312 | 0,0660 |
| Regressão Logística | 1.129 | 423 | 114 | 447 | 5,244 | 0,0423 | 0,0121 |
| Árvore de Decisão | 1.055 | 497 | 114 | 447 | 14,652 | 0,0409 | 0,0119 |
| **Random Forest** | 1.171 | 381 | 127 | 434 | 43,959 | 0,3591 | 0,0323 |
| SVM RBF | 1.092 | 460 | 109 | 452 | 31,985 | 0,5555 | 0,3384 |
| Gaussian Naive Bayes | 974 | 578 | 89 | 472 | 3,704 | 0,0324 | 0,0121 |
| Baseline majoritário | 1.552 | 0 | 561 | 0 | 0,000 | 0,0295 | 0,0118 |

Tempos de busca sem refit, ajuste único após a busca e mediana de cinco predições no lote de 2.113 clientes são registrados em segundos. A CV do baseline está na coluna `validation_seconds`; sua busca é zero pois sua estratégia é fixa. Os tempos são específicos da máquina e da execução. [Tempos e métricas](../artifacts/metrics/metricas.csv) · [Protocolo](../artifacts/metrics/protocolo.json) · [Matrizes](../artifacts/metrics/matrizes_confusao.csv)

## Hiperparâmetros selecionados

| Modelo | Melhor configuração encontrada | Candidatos |
| --- | --- | ---: |
| Baseline | `strategy=most_frequent` | 1 |
| KNN | `n_neighbors=31`, `weights=uniform` | 10 |
| Regressão Logística | `C=0.1`, `class_weight=balanced` | 8 |
| Árvore de Decisão | `max_depth=5`, `min_samples_leaf=1`, `class_weight=balanced` | 24 |
| Random Forest | `n_estimators=100`, `max_depth=None`, `min_samples_leaf=5`, `class_weight=balanced` | 24 |
| SVM | `kernel=rbf`, `C=0.1`, `gamma=scale`, `class_weight=balanced` | 18 |
| Gaussian Naive Bayes | `var_smoothing=1e-12` | 6 |

Buscamos todos os valores solicitados, inclusive `gamma=auto` para RBF. GaussianNB usou seis pontos de `1e-12` a `1e-2` em escala logarítmica. Foram 90 configurações dos classificadores mais o baseline, com 455 ajustes em folds e sete ajustes finais separados. O KNN melhorou ao aumentar `k` dentro da grade, com 0,5200 para três vizinhos e 0,6020 para 31, ambos com peso uniforme. [Parâmetros](../artifacts/metrics/melhores_parametros.json) · [Gráfico das buscas KNN e SVM](../artifacts/figures/validacao_knn_svm.svg)

| Kernel do SVM | Melhor F1 CV ± DP | Configuração | Candidatos |
| --- | ---: | --- | ---: |
| Linear | 0,6010 ± 0,0191 | `C=0.1`, `class_weight=balanced` | 6 |
| RBF | 0,6213 ± 0,0165 | `C=0.1`, `gamma=scale`, `class_weight=balanced` | 12 |

A melhor configuração com peso `balanced` superou a melhor sem pesos nas quatro famílias compatíveis. O F1 em CV passou de 0,5986 a 0,6287 na logística, de 0,5690 a 0,6174 na árvore, de 0,5912 a 0,6339 na floresta e de 0,5858 a 0,6213 no SVM. Trata-se da comparação entre os melhores candidatos de cada grupo, cujos demais parâmetros podem diferir. A prevalência original foi preservada. [Validação da logística](../artifacts/metrics/cv_logistica.csv) · [Árvore](../artifacts/metrics/cv_arvore.csv) · [Floresta](../artifacts/metrics/cv_random_forest.csv) · [SVM](../artifacts/metrics/cv_svm.csv) · [Kernels](../artifacts/metrics/cv_svm_kernels.csv)

## Sobreajuste, recomendação e comparabilidade

| Modelo | F1 treino completo | F1 CV | F1 teste | Treino − CV |
| --- | ---: | ---: | ---: | ---: |
| KNN | 0,6282 | 0,6020 | 0,5966 | +0,0263 |
| Regressão Logística | 0,6276 | 0,6287 | 0,6247 | −0,0011 |
| Árvore de Decisão | 0,6289 | 0,6174 | 0,5940 | +0,0115 |
| **Random Forest** | 0,7434 | 0,6339 | 0,6308 | **+0,1095** |
| SVM RBF | 0,6283 | 0,6213 | 0,6137 | +0,0070 |
| Gaussian Naive Bayes | 0,5945 | 0,5942 | 0,5860 | +0,0003 |
| Baseline majoritário | 0,0000 | 0,0000 | 0,0000 | 0,0000 |

A floresta teve o maior sinal de sobreajuste. O F1 do treino ficou 0,1095 acima da CV, embora CV e teste tenham ficado próximos. A árvore teve a maior queda CV → teste entre as configurações selecionadas (0,0234). O F1 da logística permaneceu próximo entre treino, CV e teste. A CV de seleção compara configurações e pode ser otimista. Seu desvio-padrão mede variação entre folds, e a diferença de 0,0052 no F1 médio entre floresta e logística, por si só, não sustenta uma vantagem robusta. As diferenças podem mudar com outra amostra. [Treino, CV e teste](../artifacts/figures/avaliacao_treino_cv_teste.svg)

Recomendamos a **Random Forest** como candidata principal a um piloto porque liderou no critério predefinido e porque, comparada à logística, gerou 42 alertas falsos a menos ao custo de perder 13 cancelamentos a mais. O ganho no F1 é modesto e vem com uma busca mais longa e menor transparência para explicar decisões individuais. O custo e a robustez precisam ser avaliados com a equipe de atendimento. Mantenha a logística como referência no piloto pela consistência entre conjuntos, pelo ROC-AUC e pela explicação mais direta dos coeficientes. [Métricas e tempos](../artifacts/metrics/metricas.csv)

Na floresta, permutar **contrato** reduziu o F1 em 0,1100 em média, seguido de **internet** (0,0358) e **tenure** (0,0222). A permutação mede dependência preditiva no teste e pode subestimar atributos que carregam informação redundante. As barras de erro mostram variação entre oito permutações. [Importância por permutação](../artifacts/figures/avaliacao_importancia.svg)

## Perfis dos erros e implicações empresariais

- **FN:** na floresta, 127 clientes que cancelaram ficaram sem alerta. Em contratos anuais, a taxa foi de **50/53 (94,34%)**, com intervalo de Wilson de 95% de **84,63% a 98,06%**. Nos mensais, foram **65/496 (13,10%)**. Os bienais somaram **12/12**, com intervalo amplo pela amostra pequena. Entre clientes com 49–72 meses, a taxa foi de **37/54 (68,52%)**.
- **FP:** a floresta sinalizou incorretamente 381 clientes que permaneceram. Os contratos mensais concentraram **370 desses 381 erros**, ou 54,81% dos 675 clientes mensais que ficaram. A taxa entre clientes de até seis meses que permaneceram foi **138/205 (67,32%)**. Os perfis podem se sobrepor. A lista total de 815 alertas consumiria capacidade de contato, e a proporção de cancelamentos identificados que seriam evitáveis é desconhecida.
- **Sensibilidade de custos:** com custo unitário de FP e multiplicadores de FN de 1, 2, 5 e 10, os menores custos relativos no teste foram, respectivamente, KNN (445), floresta (635), logística (993) e GaussianNB (1.468). Cada ponto de operação ficou fixo e a simulação não modelou a eficácia de contatos. Ela ilustra como o custo pode mudar a preferência entre modelos. A seleção acadêmica continuou baseada na CV.

Os segmentos são diagnósticos descritivos do teste. Replicação temporal e denominadores adequados são necessários antes de interpretar as diferenças como persistentes. [Erros por segmento](../artifacts/metrics/erros_por_segmento.csv) · [Cenários de custo](../artifacts/metrics/custos_simulados.csv) · [Painel de confusão](../artifacts/figures/matrizes_seis_modelos.svg)

## Limitações e próximos insumos

- Base histórica de uma única fonte, com divisão aleatória. As colunas públicas não informam data de corte, janela de previsão, momento exato de cancelamento ou quando cada preditor foi observado. O protocolo impede vazamento computacional entre os conjuntos. O risco de vazamento temporal dos atributos e a antecedência de alerta exigem dados temporais.
- Atribuir 0 a cobranças acumuladas vazias com `tenure=0` é uma hipótese de domínio. O efeito de intervenções, os custos reais e a capacidade de atendimento são desconhecidos.
- A margem do SVM e as saídas nativas dos outros modelos servem para ordenação. Não passaram por calibração operacional. A escolha do limiar para um piloto pode ser feita com coortes de desenvolvimento separadas do teste, junto à calibração se forem necessárias probabilidades.
- As associações da EDA e as importâncias preditivas não justificam a hipótese de que mudar contrato, cobrança ou suporte reduzirá churn.
- As próximas etapas usam os artefatos prontos para consumo sem repetir o treino. [Esquema dos arquivos](artefatos.md)

## Verificação

O notebook foi executado do início ao fim e reexecutado em um ambiente virtual novo com Python 3.14.5 e as dependências declaradas. As execuções produziram a mesma seleção, as mesmas predições e as mesmas métricas, dentro da tolerância numérica e excluindo medições de tempo. Os oito testes automatizados passaram. Eles conferem hashes, estratificação, ajuste de transformadores nos folds, imputação e categoria inédita, busca, matrizes, scores e recarga dos sete pipelines. As 19 figuras foram exportadas e verificadas em PNG e SVG. [Testes](../tests/test_experiment.py) · [Dependências](../requirements.txt)

## Narrativa sugerida para a apresentação

| Etapa | Número que pode ir ao slide | Origem |
| --- | --- | --- |
| Dimensionar o problema | 1.869 de 7.043 clientes cancelaram (26,54%). | Base original, [distribuição do alvo](../artifacts/figures/eda_alvo.svg) |
| Mostrar onde o churn se concentra | 42,86% nos contratos mensais e 3,02% nos bienais. Até 6 meses, 52,23%. | Treino, [perfis](../artifacts/figures/eda_perfis.svg) |
| Demonstrar a armadilha da acurácia | Baseline com 73,45% de acurácia, zero alertas e 561 cancelamentos perdidos. | Teste, [matriz do baseline](../artifacts/figures/matriz_dummy.svg) |
| Explicar a seleção | Floresta com F1 0,6339 ± 0,0203, logística com 0,6287 ± 0,0192. | Validação cruzada, [métricas](../artifacts/metrics/metricas.csv) |
| Traduzir decisões em consequências | Floresta detectou 434 cancelamentos, deixou passar 127 e gerou 381 falsos alertas. | Teste, [matriz da floresta](../artifacts/figures/matriz_random_forest.svg) |
| Mostrar o limite do modelo e fechar o piloto | Floresta perdeu 50 dos 53 cancelamentos anuais. Contrato foi o atributo de maior importância por permutação. | Teste pós-seleção, [segmentos](../artifacts/metrics/erros_por_segmento.csv) e [importância](../artifacts/figures/avaliacao_importancia.svg) |
