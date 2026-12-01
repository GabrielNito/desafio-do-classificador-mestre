# Guia de estudos

**O Desafio do Classificador Mestre**  
Fatec · Aprendizagem de Máquina · Grupo 01  
Apolo, Nicolas, Caio, Gabriel e Jonatas

## Como estudar em grupo

Faça uma leitura individual dos cinco módulos. Depois, cada pessoa deve explicar o projeto inteiro em cinco minutos, desenhar de memória a matriz da Random Forest e responder a perguntas de módulos diferentes. Use o [simulado](simulado-arguicao.md) para treinar interrupções e o [roteiro](roteiro-apresentacao.md) para voltar rapidamente aos slides.

**Pergunta central.** Como a aprendizagem de máquina pode auxiliar uma operadora na identificação de clientes em risco de cancelamento?

**Resposta do experimento.** A Random Forest liderou pelo F1 na validação e identificou 434 dos 561 cancelamentos no teste. O passo seguinte seria um piloto com datas de observação, capacidade de contato e comparação com a Regressão Logística.

## Módulo 1 — Problema e dados

**Churn** é o cancelamento observado. Retenção é o conjunto de ações que pode mudar a decisão de um cliente. O classificador pode priorizar a investigação ou uma fila de contatos, mas o efeito da campanha precisa ser medido separadamente. Cada registro é um cliente. **Features** são as informações usadas para a classificação. **Target** é o valor real que queremos estimar. O alvo é `Churn` com `Yes=1` e `No=0`.

| Conjunto | Clientes | Cancelamentos | Churn |
| --- | ---: | ---: | ---: |
| Base original | 7.043 | 1.869 | 26,54% |
| Treino | 4.930 | 1.308 | 26,53% |
| Teste | 2.113 | 561 | 26,55% |

### O que observamos no treino

- **Contrato.** Menos clientes cancelaram proporcionalmente nos bienais, 36 de 1.192 (3,02%), do que nos mensais, 1.159 de 2.704 (42,86%). A participação de um segmento no total de cancelamentos usa outro denominador.
- **Relacionamento.** Até seis meses, 538 de 1.030 cancelaram (52,23%). Entre 49 e 72 meses foram 159 de 1.568 (10,14%).
- **Serviços.** Entre clientes com internet, o churn foi 41,93% sem suporte e 15,37% com suporte. A diferença pode refletir contrato, preços e outros fatores observados ou ausentes.
- **Cobranças.** A mediana mensal foi 80,00 entre quem cancelou e 64,45 entre quem ficou. Cobrança acumulada também depende do tempo de relacionamento.
- **Integridade.** Há 21 colunas, 19 preditores, um identificador e o alvo. O CSV não tem linhas idênticas completas nem IDs repetidos. Existem 40 repetições de perfis entre clientes distintos além da primeira ocorrência.

**Para defender.** Use “associado a” ao interpretar a EDA. Os gráficos de treino descrevem a amostra usada no desenvolvimento. Uma intervenção sobre suporte exigiria outro desenho para estimar seu efeito. [Resultados e fontes](resultados.md)

<!-- page -->

## Módulo 2 — Metodologia

1. **Separar o teste.** Usamos 70/30, estratificado por `Churn`, com semente 42. Estratificar preserva aproximadamente a proporção da classe positiva. O treino orienta EDA e escolha de parâmetros. O teste é reservado para a avaliação final.
2. **Preparar as features.** `customerID` identifica o registro e sai da modelagem. Os 11 brancos de `TotalCharges` estavam em clientes com zero mês. Representamos esse caso como saldo inicial zero. Outros ausentes numéricos recebem a mediana aprendida no fold de treino. Nominais são codificadas em indicadores com one-hot e níveis inéditos são ignorados. Variáveis binárias usam 0/1.
3. **Controlar a escala.** O StandardScaler centraliza e divide as três numéricas pelo desvio-padrão do subtreino em KNN, logística e SVM. A escala afeta as distâncias no KNN e no RBF e a penalização da logística. As árvores dividem por limiares e o GaussianNB usa as numéricas sem esse passo.
4. **Investigar extremos.** IQR é Q3 − Q1. Fora de [Q1 − 1,5 IQR, Q3 + 1,5 IQR] seria um sinal para revisar. Nenhum cliente foi sinalizado pelas três numéricas no treino agregado. Boxplots separados por classe usam quartis diferentes.
5. **Ajustar no pipeline.** Em cada fold, apenas o subtreino fornece mediana, moda, categorias, médias e desvios. O modelo e o pré-processamento são treinados juntos. Ajustar qualquer transformação com dados da validação ou teste introduziria vazamento.
6. **Comparar hiperparâmetros.** Cada candidato passou pelos mesmos cinco folds estratificados. Selecionamos maior F1 médio da classe positiva. Avaliamos 90 candidatos dos classificadores e a estratégia fixa do baseline. Cada vencedor foi reajustado uma vez no treino completo.
7. **Fechar o protocolo.** A seleção fica registrada antes do teste. O DP descreve dispersão entre folds. A CV participa da escolha e pode superestimar o desempenho. A divisão aleatória protege contra mistura de partições e deixa em aberto a disponibilidade temporal de atributos.

**Pesos e prevalência.** `class_weight="balanced"` aumenta o peso dos exemplos da classe rara durante o ajuste. A base permaneceu com a mesma prevalência. Pesos ganharam em CV nas quatro famílias compatíveis. A comparação entre as melhores configurações ponderada e não ponderada pode envolver outros parâmetros. [Protocolo e esquema](artefatos.md)

<!-- page -->

## Módulo 3 — Algoritmos

### KNN

**Intuição e mecanismo.** Observe os exemplos mais próximos do novo perfil. O classificador agrega as classes dos K vizinhos no espaço transformado, por distância euclidiana na configuração selecionada. A escala é essencial. Sem padronização, uma diferença em dívida acumulada dominaria diferenças em meses. K pequeno pode ser instável. K grande suaviza fronteiras e pode esconder segmentos raros.

**Escolha e resultado.** `n_neighbors=31`, `weights=uniform`. F1 **0,6020** na CV e **0,5966** no teste. Teve a melhor acurácia (78,94%) e precisão (60,70%). Perdeu 232 churns. Mais vizinhos melhoraram a CV na grade, o que é compatível com suavização do ruído, sem confirmar a causa. A consulta a vizinhos aumenta o custo de predição conforme o volume de treino.

### Regressão Logística

**Intuição e mecanismo.** Aprende uma soma ponderada dos preditores. Tecnicamente, a combinação linear modela o logaritmo das chances, e a sigmoide fornece um escore entre 0 e 1. Escalar as numéricas ajuda a comparabilidade da penalização. Coeficientes explicam a direção da associação condicional, com cautela para variáveis correlacionadas.

**Escolha e resultado.** `C=0.1`, `class_weight=balanced`. C menor aumenta a regularização. F1 **0,6287** na CV e **0,6247** no teste, com o melhor ROC-AUC (**0,8436**). Uma fronteira linear pode ser suficiente para parte do padrão desta base. A fórmula limita a modelagem de interações sem termos adicionais.

### Árvore de Decisão

**Intuição e mecanismo.** Perguntas sucessivas dividem a amostra em folhas. A implementação busca limiares que reduzem impureza. Transformações monotônicas de escala preservam a ordenação dos candidatos de corte. Uma árvore é visualizável e captura interações, mas pode variar muito com a amostra.

**Escolha e resultado.** `max_depth=5`, `min_samples_leaf=1`, `class_weight=balanced`. A profundidade reduz a oportunidade de seguir ruído, e o tamanho mínimo de folha regula fragmentação. F1 **0,6174** na CV e **0,5940** no teste. A queda é evidência nesta divisão. Instabilidade de cortes é uma explicação plausível, sem comprovação isolada.

<!-- page -->

## Algoritmos (continuação)

### Random Forest

**Intuição e mecanismo.** Muitas árvores respondem ao mesmo problema. Cada árvore usa uma amostra bootstrap e examina subconjuntos de atributos nas divisões. A média das saídas reduz variância em relação a uma árvore isolada quando os erros não coincidem. A escala numérica é dispensável. O conjunto captura interações e custa mais para ajustar e explicar.

**Escolha e resultado.** `n_estimators=100`, `max_depth=None`, `min_samples_leaf=5`, `class_weight=balanced`. Folhas mínimas limitam fragmentação. F1 **0,6339** na CV e **0,6308** no teste. O treino chegou a **0,7434**. Interações são uma hipótese compatível com seu desempenho, e o gap indica sobreajuste possível. Permutar contrato derrubou o F1 em média **0,1100** no teste.

### SVM

**Intuição e mecanismo.** Busca uma fronteira com margem larga. O kernel linear usa produtos internos. O RBF modela similaridade local e permite uma fronteira curva. Padronização importa, em especial para a distância no RBF. `C` controla a penalização por violações. Gamma determina a escala da vizinhança da função RBF.

**Escolha e resultado.** `kernel=rbf`, `C=0.1`, `gamma=scale`, `class_weight=balanced`. Em CV, linear **0,6010**, RBF **0,6213**. No teste, F1 **0,6137** com RBF. A vantagem do RBF na grade é consistente com alguma estrutura não linear. A margem de decisão tem escala própria e o SVM foi o mais lento na inferência do lote nesta execução.

### Gaussian Naive Bayes

**Intuição e mecanismo.** Atualiza a plausibilidade da classe com a regra de Bayes. Estima média e variância de cada atributo por classe e combina verossimilhanças sob independência condicional. Não escalonamos as numéricas. `var_smoothing` estabiliza a variância e evita divisões por zero.

**Escolha e resultado.** `var_smoothing=1e-12`. F1 **0,5942** na CV e **0,5860** no teste. Recall de **84,14%**, com **578 FP**. Dependência entre serviços e aproximação gaussiana para indicadores são explicações plausíveis para a distribuição de scores, sem teste isolado. O ajuste é rápido e a hipótese simplificadora tem custo interpretativo.

**Baseline.** A regra majoritária sempre prevê a classe mais prevalente no treino. No teste marcou todos como permanência e obteve **73,45% de acurácia**, com **recall e F1 iguais a zero**. Compare com cada algoritmo para explicar por que acurácia não foi usada como único critério. [Grades e tabelas definitivas](resultados.md)

<!-- page -->

## Módulo 4 — Métricas e resultados

| Random Forest / teste | Predito permanência | Predito cancelamento |
| --- | ---: | ---: |
| Real permanência | VN 1.171 | FP 381 |
| Real cancelamento | FN 127 | VP 434 |

| Métrica | Fórmula ou leitura | Exemplo da floresta |
| --- | --- | --- |
| Acurácia | (VP + VN) ÷ total | 1.605 ÷ 2.113 = 75,96% |
| Precisão | VP ÷ (VP + FP) | 434 ÷ 815 = 53,25% |
| Recall | VP ÷ (VP + FN) | 434 ÷ 561 = 77,36% |
| F1 | 2VP ÷ (2VP + FP + FN) | 868 ÷ 1.376 = 0,6308 |
| Acurácia balanceada | (Recall + especificidade) ÷ 2 | (434/561 + 1.171/1.552) ÷ 2 = 0,7641 |
| ROC-AUC | Área sob TPR × FPR ao variar limiar | 0,8408. A logística chegou a 0,8436. |
| Average Precision | Soma de Δrecall × precisão em limiares | 0,6465. Referência constante: prevalência de 0,2655. |

**Cálculo de ranking.** ROC-AUC equivale à probabilidade de um positivo receber escore maior que um negativo em um par aleatório, contando empates pela metade. AP resume a curva precisão–recall ponderando os incrementos de recall. Nenhuma das duas se obtém das quatro células de uma única matriz. O SVM usa margem, e os outros modelos usam scores nativos sem calibração operacional.

**Tempos na máquina do experimento.** Na floresta, busca **43,959 s**, ajuste final **0,3591 s** e inferência **0,0323 s**. Inferência é a mediana de cinco chamadas no lote de 2.113 clientes. A busca agrega múltiplos ajustes. Computação, lote e paralelismo influenciam os números.

**Generalização.** O treino completo mede desempenho na amostra já vista. A CV mede validação repetida no desenvolvimento e guia a escolha. O teste reservado mede o resultado final na base estudada. O gap da floresta entre treino e CV foi 0,1095, compatível com sobreajuste. A logística ficou em 0,6276, 0,6287 e 0,6247. Diferenças pequenas na CV justificam cautela em qualquer declaração de superioridade. [Métricas e diagnóstico](resultados.md)

<!-- page -->

## Módulo 5 — Decisão empresarial

A **Random Forest** venceu no F1 da CV. No teste, teve **434 VP, 1.171 VN, 381 FP e 127 FN**. A **Regressão Logística** teve **447 VP, 1.129 VN, 423 FP e 114 FN**. A floresta reduz 42 falsos alertas e perde 13 cancelamentos adicionais no mesmo lote. O intervalo entre resultados de F1 é pequeno, e a logística é uma referência operacional interpretável.

**Custos simulados.** Para razão r = custoFN/custoFP e custoFP unitário, floresta = 381 + 127r e logística = 423 + 114r. Igualdade em r = 42/13 ≈ **3,23**. A floresta sai na frente abaixo e a logística acima, entre essas duas alternativas. No cenário r=2, os custos são 635 e 651. Em r=5, são 1.016 e 993. O ponto de equilíbrio usa o teste retrospectivamente como ilustração. Os critérios originais de seleção permanecem válidos.

**Segmentos.** A floresta deixou sem alerta 50 dos 53 cancelamentos em contratos anuais, enquanto 370 dos 381 FP estavam em contratos mensais. São denominadores diferentes. Com 12 churns bienais, 12 FN trazem incerteza ampla. Repita a avaliação em novas coortes.

**Fila para 100 clientes.** Defina horizonte e elegibilidade, ordene pelos scores e estime precisão@100 e recall@100 em uma coorte temporal de validação. Compare modelos e acompanhe subgrupos. Se a empresa exigir probabilidade, valide calibração em dados separados. Depois, teste a intervenção com controle para medir ganho incremental.

**Conclusão oral.** “Entre os modelos avaliados, a floresta liderou no F1 de validação. Propomos um piloto com comparação à logística. Para decidir sobre adoção, precisamos verificar se o alerta chega a tempo e se o contato evita cancelamentos a um custo aceitável.”
