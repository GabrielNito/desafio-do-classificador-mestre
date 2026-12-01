# Roteiro da apresentação e arguição

A apresentação pode seguir a ordem abaixo ou responder direto à pergunta do professor. Qualquer integrante deve conseguir conduzir os cinco atos. Use **Índice da arguição** no rodapé para alternar entre atos e tópicos técnicos. Em cada slide, as notas registram fonte, pergunta provável e cuidados.

| Trecho | Foco da fala | Se houver interrupção |
| --- | --- | --- |
| Ato I / problema | Defina churn e retenção. Diga que 1.869 de 7.043 cancelaram. | Volte ao alvo e explique cliente, rótulo e intervenção. |
| Ato II / investigação | Passe por contrato, tempo e suporte. Diga “no treino” e cite um denominador. | Abra correlações, boxplots ou dicionário pelo índice. |
| Ato III / experimento | Divisão 70/30, pipelines dentro dos folds, cinco folds e F1 positivo. Use o baseline de 73,45%. | Abra pré-processamento ou validação. Explique o intervalo entre treino e teste. |
| Ato IV / resultados | Compare os vencedores por métrica. Mostre a regra de seleção e o F1 da floresta. | Vá à tabela completa, aos tempos, aos kernels ou às curvas. |
| Ato V / decisão | Leia as quatro células da floresta. Compare logística, custos e erros por contrato. | Abra o apêndice de segmentos ou os limites. Retorne ao veredito. |

## Abertura oral

“De 7.043 clientes, 1.869 cancelaram. Se a equipe tivesse de escolher quem contatar, acertar apenas as permanências deixaria todos esses casos de fora. Testamos seis classificadores e uma referência simples para entender que alertas cada modelo produziria.”

## Demonstração em dois minutos

1. Abra **Simulador de risco** e mantenha **Random Forest**.
2. Escolha **Entrada recente em fibra**. Ao classificar, a saída é **classe 1, alerta**, score nativo **0,9307**.
3. Escolha **Contrato bienal estabelecido**. A saída é **classe 0, permanência**, score nativo **0,0207**.
4. Abra **Decisão de negócio**. Compare floresta e logística em razão FN/FP = 2 e em 5. A preferência entre as duas muda. A tabela geral inclui todos os modelos.
5. Se o dashboard estiver indisponível, use o slide **Dois perfis fictícios, duas decisões**. Ele contém as saídas verificadas dos mesmos pipelines e tem acesso pelo índice.

Os perfis são fictícios. Os scores são nativos do modelo e não passaram por calibração operacional. As descrições dos perfis servem de contexto, sem atribuir contribuição individual a cada atributo.

## Fechamento e ensaio

Finalize propondo um piloto com coorte temporal, limite de contatos e medição da eficácia. Em cada rodada de ensaio, troque a pessoa que explica o ato metodológico, a matriz e o veredito. Interrompa para perguntar “qual é o denominador?”, “de qual conjunto veio?” e “qual decisão esse resultado permite?”. [Guia de estudos](guia-de-estudos.md) · [Simulado](simulado-arguicao.md)
