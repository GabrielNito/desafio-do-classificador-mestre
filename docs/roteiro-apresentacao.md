# Roteiro da apresentação e arguição

A apresentação tem 15 slides. Qualquer integrante deve conseguir conduzir os cinco atos. Use os atalhos **Problema**, **Investigação**, **Experimento**, **Resultados** e **Decisão** no rodapé para atender a perguntas fora de ordem. No OpenSlide, abra o modo de apresentação e use **P** para abrir as notas. Cada slide começa com uma fala curta e oferece aprofundamento, uma pergunta provável e a fonte dos números.

| Slides | Ato | Foco e desvio para perguntas |
| --- | --- | --- |
| 1–2 | O problema | Defina churn e retenção na abertura. Diga que 1.869 de 7.043 cancelaram e separe esse número dos 73,45% de acurácia e zero churns identificados pelo baseline no teste. |
| 3–4 | A investigação | Passe pelos contrastes de contrato, relacionamento e suporte no treino. Use o heatmap para explicar Pearson, variáveis indicadoras e a diferença entre associação e causalidade. |
| 5–7 | O experimento | Mostre o tratamento de ausentes, a divisão 70/30, os cinco folds, o F1 positivo e os seis algoritmos. As notas cobrem escala, vazamento, parâmetros e os dois kernels. |
| 8–9 | Os resultados | Compare os vencedores por métrica e leia as seis matrizes pelas mesmas células. As notas do slide 8 têm fórmulas, curvas e tempos completos. |
| 10–15 | A decisão | Explique os 815 alertas (10), compare custos com a logística (11), leia treino/CV/teste (12), examine erros por contrato (13), demonstre o simulador (14) e encerre com o piloto (15). |

## Abertura oral

“De 7.043 clientes, 1.869 cancelaram. Se a equipe tivesse de escolher quem contatar, acertar apenas as permanências deixaria todos esses casos de fora. Testamos seis classificadores e uma referência simples para entender que alertas cada modelo produziria.”

## Demonstração em dois minutos

1. Inicie o dashboard local antes da apresentação. No slide 14, passe para **A aplicação** com **Modo apresentação** ativo e **Random Forest** em destaque. [Como iniciar o dashboard](../dashboard/README.md)
2. Escolha **Entrada recente em fibra** e leia **classe 1, alerta**, probabilidade nativa **0,9307**. Troque para **Contrato bienal estabelecido** e leia **classe 0, permanência**, probabilidade nativa **0,0207**. A saída se atualiza ao alternar o perfil.
3. Se pedirem uma comparação, use a tabela dos seis classificadores para o mesmo perfil. Leia as classes e indique as colunas separadas para probabilidades nativas e margens da Logística e do SVM.
4. Para custos, use **A decisão** e mude a razão FN/FP de 2 para 5. A floresta tem menor custo no par a 2, e a logística a 5. Clique em **Usar ponto de equilíbrio** para mostrar o empate em 42/13 (≈ 3,23). Relacione com o slide 11.
5. Se o dashboard estiver indisponível, use as duas predições do slide 14, **Da previsão à tomada de decisão**. Elas vêm dos mesmos pipelines.

Os perfis são fictícios. Os scores são nativos do modelo e não passaram por calibração operacional. As descrições dos perfis servem de contexto, sem atribuir contribuição individual a cada atributo.

Para perguntas fora da ordem, em **A investigação** escolha contrato ou suporte, aplique um filtro de treino e aponte os denominadores nas barras. Em **Os modelos**, compare o ranking de F1 médio da CV com acurácia ou recall e abra **Matrizes e generalização** para mostrar os erros e o F1 por etapa.

## Fechamento e ensaio

No slide 15, proponha um piloto com coorte temporal, limite de contatos e medição da eficácia. Em cada rodada de ensaio, troque a pessoa que explica o método, a matriz e o veredito. Pergunte “qual é o denominador?”, “de qual conjunto veio?” e “qual decisão esse resultado permite?”. [Guia de estudos](guia-de-estudos.md) · [Simulado](simulado-arguicao.md)
