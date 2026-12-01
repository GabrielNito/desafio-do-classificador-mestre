# Revisão de última hora

**Base original** 7.043 clientes, 1.869 churns (26,54%). **Protocolo** 4.930 treino / 2.113 teste, estratificado, semente 42. Cinco folds no treino, seleção pelo F1 positivo. **EDA de treino** mensal 42,86%, bienal 3,02%, até 6 meses 52,23%, de 49 a 72 meses 10,14%, sem suporte 41,93% e com suporte 15,37% entre clientes com internet.

**Preparação** 11 cobranças acumuladas vazias para `tenure=0` recebem saldo zero. ID fora. One-hot nas nominais. StandardScaler nas numéricas para KNN, logística e SVM. IQR de 1,5 no treino, zero candidatos no conjunto agregado.

| Modelo | Ajuste selecionado | F1 CV / teste |
| --- | --- | --- |
| Baseline | Mais frequente | 0 / 0 |
| KNN | 31, uniforme | 0,6020 / 0,5966 |
| Logística | C=0,1, balanceado | 0,6287 / 0,6247 |
| Árvore | Profundidade 5, folha mínima 1, balanceado | 0,6174 / 0,5940 |
| Floresta | 100 árvores, sem limite de profundidade, folha mínima 5, balanceado | 0,6339 / 0,6308 |
| SVM | RBF, C=0,1, gamma=scale, balanceado | 0,6213 / 0,6137 |
| GaussianNB | var_smoothing=10⁻¹² | 0,5942 / 0,5860 |

**Fórmulas** Acurácia = (VP+VN)/N. Precisão = VP/(VP+FP). Recall = VP/(VP+FN). F1 = 2VP/(2VP+FP+FN). Acurácia balanceada = média de recall e especificidade. ROC-AUC e AP resumem ranking em diferentes limiares.

| Matriz da floresta | Pred. permanência | Pred. churn |
| --- | ---: | ---: |
| Real permanência | VN 1.171 | FP 381 |
| Real churn | FN 127 | VP 434 |

**Decisão** Floresta liderou pelo F1 CV. Teste: 815 alertas, 434 verdadeiros, 381 falsos. Logística: 1.129 VN, 423 FP, 114 FN, 447 VP. Floresta tem 42 FP a menos e 13 FN a mais. Em custo hipotético FP + rFN, equilíbrio em r=42/13≈3,23. F1 treino da floresta 0,7434 sugere sobreajuste. Entre anuais, 50 de 53 churns ficaram sem alerta. Scores sem calibração operacional. Piloto depende de janela temporal, custos e eficácia de contato.

## Sete respostas em uma frase

1. Acurácia favorece a maioria quando os erros raros ficam escondidos, como no baseline de 73,45% com zero recall.
2. Sem padronização, atributos numéricos de escala alta dominam a distância do KNN.
3. Limitar a profundidade reduz a chance de a árvore seguir ruído e regras muito específicas.
4. Bootstrap e atributos aleatórios diversificam árvores, e a média reduz parte da variância.
5. FN perde uma oportunidade de retenção. FP consome recursos. O erro mais caro depende da operação.
6. F1 equilibra precisão e recall positivos e pode ser zero mesmo com alta acurácia.
7. Se 92% versus 93% não mudar o resultado relevante e a diferença for incerta, prefira a logística pela simplicidade.

[Guia completo](guia-de-estudos.md) · [Respostas fundamentadas](simulado-arguicao.md)
