# Preparação para a arguição

## 1. Por que a acurácia pode ser enganosa quando há desequilíbrio?

A acurácia divide os acertos pelo total de exemplos. Quando uma classe é muito mais frequente, acertar essa classe rende uma pontuação alta mesmo que todos os casos da classe de interesse sejam perdidos. No nosso teste, 1.552 de 2.113 clientes ficaram. O baseline marcou todos como permanência e acertou 73,45%, com zero cancelamentos identificados, recall positivo zero e acurácia balanceada de 50%. A pergunta de retenção exige olhar diretamente para o desempenho sobre os cancelamentos. [Matriz do baseline](../artifacts/figures/matriz_dummy.svg)

## 2. Como a ausência de padronização afeta o KNN?

O KNN compara distâncias. Na distância euclidiana, uma diferença de 1.000 na cobrança acumulada domina uma diferença de 12 meses quase independentemente do conteúdo dessas medidas. O `StandardScaler` subtrai a média e divide pelo desvio-padrão aprendido no treino de cada fold. Essa transformação coloca as variáveis numéricas em escalas comparáveis. As indicadoras binárias mantêm escala 0/1. O KNN selecionado usou 31 vizinhos com pesos uniformes e F1 de 0,6020 na CV. A grade variou vizinhos e pesos dentro da configuração padronizada, então ela não mede o efeito isolado de padronizar. [Busca do KNN](../artifacts/metrics/cv_knn.csv)

## 3. Como `max_depth` ajuda a controlar o sobreajuste da árvore?

Limitar `max_depth` restringe o número de divisões da raiz à folha. Isso impede que a árvore crie uma regra muito específica para pequenas combinações do treino. A profundidade excessiva pode captar ruído e produzir alto F1 no treino com baixo desempenho fora dele. Um limite estreito demais pode fazer a árvore perder padrões legítimos. Nesta busca, os cinco folds selecionaram profundidade 5, folha mínima 1 e peso balanceado para a árvore isolada. O F1 de treino, CV e teste foi 0,6289, 0,6174 e 0,5940. [Busca da árvore](../artifacts/metrics/cv_arvore.csv)

## 4. Por que a Random Forest costuma ser mais robusta a ruídos?

Uma árvore isolada pode mudar bastante quando poucas observações mudam. Uma floresta treina várias árvores em amostras com reposição (*bootstrap*) e usa subconjuntos aleatórios de atributos nas divisões, o que reduz a dependência entre as árvores. Em classificação, a implementação agrega as probabilidades estimadas pelas folhas das árvores e usa a classe com maior média. A média reduz a influência do ruído que afeta árvores específicas, embora possa preservar vieses compartilhados e padrões de sobreajuste. A nossa floresta de 100 árvores obteve F1 0,6308 no teste, contra 0,5940 da árvore. Ela também registrou F1 0,7434 no treino, com uma distância relevante em relação à CV de 0,6339. [Busca da floresta](../artifacts/metrics/cv_random_forest.csv) · [Treino, CV e teste](../artifacts/figures/avaliacao_treino_cv_teste.svg)

## 5. Qual erro é mais prejudicial no churn?

Um falso negativo deixa de sinalizar um cliente que cancelará e pode eliminar uma oportunidade de retenção. Um falso positivo direciona contato ou incentivo para alguém que ficaria, consome capacidade e pode gerar atrito. Qual erro custa mais depende da perda evitável, da eficácia da ação, dos recursos e da política de contato. A floresta produziu 127 FN e 381 FP, e a logística produziu 114 FN e 423 FP. Se o FN fica cada vez mais caro em relação ao FP, a preferência pode mudar. No cenário ilustrativo 2:1, a floresta teve 635 unidades de custo contra 651 da logística. No cenário 5:1, foram 1.016 e 993, respectivamente. [Erros por modelo](../artifacts/metrics/matrizes_confusao.csv) · [Cenários de custo](../artifacts/metrics/custos_simulados.csv)

## 6. O que o F1 revela que a acurácia deixa de mostrar?

F1 é a média harmônica de precisão e recall. A precisão mede quantos alertas correspondem a cancelamentos reais. O recall mede quantos cancelamentos reais receberam alerta. Se qualquer uma dessas medidas é zero, o F1 é zero. Escrevendo em termos da matriz de confusão, F1 = 2VP / (2VP + FP + FN). Os verdadeiros negativos ficam fora do cálculo, de modo que prever corretamente muitas permanências deixa de mascarar o fracasso na classe positiva. A acurácia preferiria o KNN (78,94%); o F1 positivo de teste foi maior na floresta (0,6308 versus 0,5966). [Comparação de métricas](../artifacts/metrics/metricas.csv)

## 7. Pela Navalha de Ockham, qual escolher entre logística com 92% e SVM com 93%?

Se ambos foram avaliados no mesmo conjunto, o ganho de 1 ponto percentual é incerto ou irrelevante para o objetivo e os perfis de erro são equivalentes, recomendaria a Regressão Logística. Ela oferece coeficientes interpretáveis na escala das variáveis transformadas, tende a facilitar manutenção e permite avaliar o sentido da associação condicional. Em churn, eu verificaria validação cruzada, F1, erros, custos e estabilidade antes da escolha. Escolheria o SVM se o ganho na métrica relevante fosse reproduzível e tivesse impacto operacional que compensasse a menor transparência. Os 92% e 93% são hipotéticos. Neste projeto, a logística teve F1 de CV de 0,6287 e a melhor configuração de SVM teve 0,6213. A vencedora predefinida por F1 de CV foi a floresta. [Comparação e recomendação](resultados.md)

## Linear e RBF no SVM

O kernel linear encontra um hiperplano de separação no espaço dos atributos transformados. O RBF compara semelhança local com uma função exponencial da distância quadrática e permite fronteiras curvas. `C` controla a penalidade de violações da margem. Em RBF, `gamma` alto faz a influência de cada ponto decair a distâncias menores, o que permite uma fronteira mais localizada. Com os mesmos folds, a melhor média de F1 foi 0,6010 no linear e 0,6213 no RBF. O RBF foi avaliado como representante do SVM no teste. A margem usada para ROC e PR é um score de decisão. [Validação dos kernels](../artifacts/metrics/cv_svm_kernels.csv)
