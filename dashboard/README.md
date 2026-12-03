# Dashboard da P2

Siga a instalação na raiz do projeto, com Python 3.12, 3.13 ou 3.14 e `requirements-dashboard.txt`. O README tem os comandos completos para Windows, macOS e Linux. [Como instalar e iniciar](../README.md#dashboard-local)

O servidor informa o endereço local, normalmente [127.0.0.1:8501](http://127.0.0.1:8501). Depois de instalar as dependências, os cinco painéis funcionam offline com os CSV, JSON e pipelines joblib incluídos no projeto. A navegação usa os dados já exportados e o simulador executa inferência nos pipelines carregados.

## Durante a apresentação

O controle **Modo apresentação** aumenta textos e gráficos e abre as páginas com os detalhes recolhidos. Desative-o para acessar o modo analítico com os detalhes expandidos. Os filtros e seleções são mantidos durante a sessão.

| Página | Demonstração |
| --- | --- |
| O problema | Alterne entre a base original e o treino. Para o baseline, leia os números do teste reservado separadamente. |
| A investigação | Escolha um segmento e abra **Filtros da amostra** para restringir o treino. Leia taxa, cancelamentos e total diretamente nas barras. |
| Os modelos | Troque a métrica do ranking. Em **Matrizes e generalização**, escolha os modelos e confira as matrizes de teste e o F1 no treino, na validação e no teste. |
| A aplicação | Alterne entre os dois perfis. Na Random Forest, **Entrada recente em fibra** mostra alerta e **0,9307**, e **Contrato bienal estabelecido** mostra permanência e **0,0207**. A tabela compara as classes dos seis classificadores. A Regressão Logística e o SVM retornam margens de decisão, exibidas em coluna separada das probabilidades nativas sem calibração. |
| A decisão | Varie a razão de custo FN/FP de 2 para 5 e observe a troca do menor custo no par. Use **Usar ponto de equilíbrio** para mostrar o empate exato em 42/13, cerca de 3,23. Os valores são hipotéticos. |

[Como demonstrar para a banca](../docs/roteiro-apresentacao.md) · [Esquema dos artefatos](../docs/artefatos.md)
