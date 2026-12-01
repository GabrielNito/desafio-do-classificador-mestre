# 1. Introdução e contextualização

Churn é o cancelamento observado do serviço. Uma operadora de telecomunicações pode usar um classificador para priorizar uma fila de investigação ou contato. Uma decisão positiva cria um alerta. O efeito de oferecer uma ação de retenção depende da elegibilidade, da capacidade de contato e da resposta do cliente e precisa de avaliação própria. Este estudo compara o desempenho de classificação em uma base histórica.

**Pergunta.** Como a aprendizagem de máquina pode auxiliar uma operadora na identificação de clientes em risco de cancelamento?

**Base.** Telco Customer Churn, disponibilizada pela IBM, com 7.043 registros, 21 colunas e 1.869 cancelamentos (26,54%). O alvo `Churn` foi codificado como 1 para `Yes` e 0 para `No`. A procedência foi verificada por commit e SHA-256. As cobranças são expressas nas unidades do dataset.

# 2. Objetivos

- Descrever a composição do alvo e as associações entre atributos e cancelamento no treino.
- Comparar seis classificadores e uma referência majoritária com partições comuns.
- Selecionar a melhor configuração por F1 da classe positiva antes da avaliação final.
- Analisar erros, limitações e consequências da aplicação em retenção.

# 3. Análise exploratória

A divisão estratificada destinou 4.930 clientes ao treino (1.308 cancelamentos, 26,53%) e 2.113 ao teste (561, 26,55%). A análise relacional abaixo usa o treino. A base completa serviu à inspeção de integridade e à caracterização original.

| Recorte de treino | Taxa no primeiro grupo | Taxa no segundo grupo |
| --- | --- | --- |
| Contrato mensal versus bienal | 42,86% (1.159/2.704) | 3,02% (36/1.192) |
| Até 6 meses versus 49 a 72 meses | 52,23% (538/1.030) | 10,14% (159/1.568) |
| Sem versus com suporte, entre clientes com internet | 41,93% (1.011/2.411) | 15,37% (223/1.451) |
| Fibra óptica versus DSL | 41,85% (911/2.177) | 19,17% (323/1.685) |

As taxas dividem os cancelamentos pelo total de cada segmento. Na base completa, 88,55% dos eventos ocorreram em contratos mensais e 55,48% em clientes com até 12 meses. Nesse caso, o denominador é o total de 1.869 cancelamentos.

<!-- page -->

## Evidências gráficas e limites da EDA

![Figura 1. Churn por contrato, relacionamento, pagamento e internet, no treino.](../artifacts/figures/eda_perfis.png)

![Figura 2. Distribuição das cobranças em cada classe no treino.](../artifacts/figures/eda_cobrancas.png)

A mediana mensal foi 80,00 para quem cancelou e 64,45 para quem ficou. Para Pearson, níveis nominais analisados foram representados como indicadores. No treino, contrato mensal teve r = 0,408 com o alvo e tenure r = −0,344. As associações marginais podem refletir fatores concomitantes. A regra de 1,5 IQR aplicada a tenure e às duas cobranças no treino agregado encontrou zero candidatos. Boxplots por classe usam quartis da própria classe.

<!-- page -->

# 4. Pré-processamento e engenharia de features

Retiramos `customerID` dos preditores. IDs e linhas completas não estavam duplicados. Mantivemos 40 repetições de perfis além da primeira ocorrência, pois eram clientes distintos. Os 11 espaços em `TotalCharges` pertenciam a clientes com `tenure=0`. O pipeline aplica saldo inicial zero nesses casos e mediana do subtreino para outras ausências numéricas.

Nominais passam por one-hot com níveis inéditos ignorados. Binárias são 0/1, com código reservado para nível novo. Ausentes categóricos recebem a moda aprendida no fold. StandardScaler atua nas três numéricas para KNN, logística e SVM. Usamos matrizes densas, inclusive para GaussianNB. A preparação fica no pipeline e aprende parâmetros somente no subtreino do fold. A prevalência da classe positiva foi preservada.

# 5. Implementação dos algoritmos

| Modelo | Mecanismo | Escolha da grade |
| --- | --- | --- |
| Baseline | Prediz a classe mais frequente | Estratégia majoritária |
| KNN | Agrega classes dos vizinhos | K=31, uniforme |
| Regressão Logística | Modela log-odds lineares | C=0,1, balanceado |
| Árvore de Decisão | Divide em regiões por impureza | Profundidade 5, folha mínima 1, balanceado |
| Random Forest | Agrega árvores com bootstrap e atributos sorteados | 100 árvores, sem limite de profundidade, folha mínima 5, balanceado |
| SVM | Aprende margem e fronteira por kernel | RBF, C=0,1, gamma=scale, balanceado |
| Gaussian Naive Bayes | Combina verossimilhanças gaussianas por classe | var_smoothing=1e-12 |

Na mesma validação, SVM linear teve F1 0,6010 ± 0,0191 e RBF 0,6213 ± 0,0165. O SVM avaliado no teste usa RBF.

# 6. Critérios de escolha do melhor algoritmo

GridSearchCV comparou 90 configurações de seis famílias, além de avaliar o baseline fixo. A validação usou cinco folds estratificados, com embaralhamento e `random_state=42`. O maior F1 médio positivo escolheu cada configuração. A Random Forest foi registrada como seleção principal antes do teste. Ajustamos novamente cada vencedor no treino completo e avaliamos todos no mesmo teste reservado. O DP descreve variação entre folds. Como a própria CV participa da busca, seus resultados podem ser otimistas.

F1 equilibra precisão e recall positivos. O baseline marcou todos como permanência. Atingiu 73,45% de acurácia e F1 zero. Esse exemplo motivou a escolha do F1 antes da comparação dos modelos.

<!-- page -->

# 7. Visualização de performance

## Métricas do teste

[[METRICAS]]

AP é Average Precision. ROC-AUC e AP usam a ordenação dos scores. O SVM usa margem e os demais, scores nativos sem calibração operacional. KNN teve a maior acurácia e precisão. GaussianNB liderou em recall, e a logística em ROC-AUC. A floresta alcançou o maior F1 e a maior AP do teste.

## Validação, treino e tempos

[[TEMPOS]]

Busca agrega candidatos e folds, excluindo o ajuste final. O baseline tem estratégia fixa. Inferência é a mediana de cinco previsões do lote de 2.113 clientes, incluindo o pipeline. Tempos variam conforme máquina, lote e paralelismo.

<!-- page -->

## Matrizes de confusão

As linhas das matrizes são classes reais e as colunas são saídas preditas. As contagens incluem o baseline.

[[MATRIZES]]

![Figura 3. Matrizes dos seis classificadores no teste reservado.](../artifacts/figures/matrizes_seis_modelos.png)

### Matriz do baseline majoritário

| Classe real | Predito permanência | Predito cancelamento |
| --- | ---: | ---: |
| Permanência | VN 1.552 | FP 0 |
| Cancelamento | FN 561 | VP 0 |

<!-- page -->

## Curvas e interpretação global

![Figura 4. Curvas ROC e Precision-Recall no teste reservado.](../artifacts/figures/avaliacao_roc_pr.png)

![Figura 5. Queda no F1 ao permutar atributos no teste da Random Forest.](../artifacts/figures/avaliacao_importancia.png)

Contrato apresentou queda média de F1 de 0,1100 quando permutado. Tipo de internet (0,0358) e tenure (0,0222) aparecem em seguida. As barras de erro descrevem a variação entre oito permutações. A medida descreve uso preditivo do atributo pelo modelo e pode compartilhar sinal entre variáveis correlacionadas.

<!-- page -->

# 8. Discussão e veredito final

**Generalização.** A Random Forest obteve F1 de 0,7434 no treino, 0,6339 ± 0,0203 na CV e 0,6308 no teste. A diferença treino–CV de 0,1095 indica possível sobreajuste. A proximidade entre CV e teste se refere a esta divisão. A logística ficou em 0,6276, 0,6287 e 0,6247 e oferece coeficientes mais diretos de interpretar. A diferença de 0,0061 no F1 de teste é descritiva. O desenho empregado não sustenta superioridade estatística.

![Figura 6. F1 no treino, na validação cruzada e no teste.](../artifacts/figures/avaliacao_treino_cv_teste.png)

**Consequência dos erros.** Dos 815 alertas da floresta, 434 eram cancelamentos observados, 381 eram falsos alertas e 127 cancelamentos ficaram sem alerta. A logística teve 447 VP, 1.129 VN, 423 FP e 114 FN. No mesmo lote, a floresta produz 42 FP a menos e 13 FN a mais. Um alerta correto indica oportunidade de contato. Cancelamentos efetivamente evitados exigiriam avaliação de intervenção.

**Segmentos.** A floresta perdeu 50 dos 53 cancelamentos anuais (FNR 94,34%, Wilson 95% de 84,63% a 98,06%). Entre mensais foram 65 de 496. Mensais concentraram 370 dos 381 FP. Nesse segmento, 370 dos 675 clientes que ficaram foram sinalizados (FPR 54,81%). Em bienais houve 12 FN em 12 churns, com denominador pequeno. São padrões exploratórios a confirmar em outras coortes.

**Custos hipotéticos.** Custo = FP × custoFP + FN × custoFN. Atribuindo valor unitário ao FP e r = custoFN/custoFP, os custos são 381 + 127r e 423 + 114r. A igualdade se dá em r = 42/13 ≈ 3,23. Entre as duas alternativas, a floresta tem menor custo abaixo e a logística acima. O resultado ilustra o trade-off com decisões fixas. Custos reais e eficácia de contato estão fora dos dados, e a seleção acadêmica permanece baseada no F1 da CV.

**Veredito.** Recomendamos um piloto condicionado da Random Forest, com a logística como comparador. Defina datas de observação e horizonte, verifique atributos disponíveis antes do churn, valide em coortes posteriores e teste capacidade de contato e eficácia de retenção. Os dados disponíveis não medem antecedência. Uma probabilidade operacional exigiria validação específica de calibração.

# 9. Referências bibliográficas

- IBM. Telco Customer Churn on ICP4D. [CSV oficial na revisão do experimento](https://github.com/IBM/telco-customer-churn-on-icp4d/blob/d5371f5d83a446ad5673cbcca3b814b926491f8a/data/Telco-Customer-Churn.csv).
- Scikit-learn developers. [Model evaluation](https://scikit-learn.org/stable/modules/model_evaluation.html) e [GridSearchCV](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.GridSearchCV.html).
- BREIMAN, L. Random Forests. Machine Learning 45, p. 5-32, 2001. [Artigo](https://doi.org/10.1023/A:1010933404324).
- GRUPO 01. Notebook executado, documentação de resultados e artefatos da P2. Fatec, 2026.

<!-- page -->

# Apêndice - Questões do roteiro da arguição

1. **Por que a acurácia pode enganar em dados desbalanceados?** A classe majoritária pode dominar o acerto global. O baseline atingiu 73,45% mesmo com recall positivo zero.
2. **Como a falta de padronização afeta o KNN?** Atributos de maior escala dominam a distância. As três numéricas foram padronizadas dentro do fold.
3. **Como max_depth controla overfitting?** Limita a cadeia de divisões e reduz a fragmentação. Um limite excessivo também pode causar subajuste.
4. **Por que a floresta costuma ser mais robusta ao ruído?** Bootstrap e atributos aleatórios diversificam árvores. A média atenua erros individuais, com possibilidade de vieses comuns.
5. **Qual erro é mais prejudicial no churn?** Depende da eficácia, perda evitável e capacidade. FN perde oportunidade de retenção. FP consome tempo ou incentivo.
6. **O que o F1 mostra que a acurácia não mostra?** Equilíbrio entre precisão e recall positivos. F1 ignora VN e revela falha sistemática na classe positiva.
7. **Navalha de Ockham, logística com 92% ou SVM com 93%?** Se o ganho não for reproduzível ou relevante nos erros e custos, a logística facilita explicação e manutenção. Os números são hipotéticos.

Os artefatos científicos sustentam o notebook, a apresentação, o relatório e o dashboard. A versão digital inclui as figuras, predições, matrizes individuais e documentação para reprodução.
