# P2 — O Desafio do Classificador Mestre

**Fatec · Aprendizagem de Máquina · Grupo 01**  
Apolo, Nicolas, Caio, Gabriel e Jonatas · Entrega em 04/12/2026

**Como identificar clientes em risco de cancelamento antes que seja tarde demais?**

Este projeto compara seis classificadores e um baseline para identificar cancelamentos em telecomunicações. A Random Forest liderou no F1 de validação e é candidata a um piloto condicionado, com a logística como comparador. O notebook executado é a referência acadêmica. [Notebook](notebooks/telco_customer_churn.ipynb) · [Resultados](docs/resultados.md) · [Esquema de artefatos](docs/artefatos.md)

## Acesso rápido

| Entregável | Acesso |
| --- | --- |
| Apresentação · 15 slides | [Abrir a apresentação online](https://apresentacao-ml2.vercel.app/s/telco-churn) · [PDF da apresentação](presentation/apresentacao.pdf) · [Código e instruções do OpenSlide](presentation/README.md) |
| Relatório e estudo | [Relatório acadêmico em PDF](reports/relatorio_final.pdf) · [Guia de estudos em PDF](docs/guia-de-estudos.pdf) |
| Revisão para a banca | [Resumo rápido](docs/resumo-rapido.md) · [Simulado de arguição](docs/simulado-arguicao.md) · [Roteiro](docs/roteiro-apresentacao.md) |
| Notebook e dashboard | [Notebook executado](notebooks/telco_customer_churn.ipynb) · [Como executar o dashboard localmente](#dashboard-local) |

## Dados e protocolo

O CSV incluído contém 7.043 clientes e corresponde ao arquivo da IBM na revisão `d5371f5d83a446ad5673cbcca3b814b926491f8a`. A leitura padrão verifica o SHA-256 `16320c9c1ec72448db59aa0a26a0b95401046bef5d02fd3aeb906448e3055e91`. A cópia preserva os bytes do original e acompanha a licença Apache 2.0 do repositório de origem. `Churn=Yes` é a classe 1 e `Churn=No` é a classe 0. [Fonte oficial fixada](https://github.com/IBM/telco-customer-churn-on-icp4d/blob/d5371f5d83a446ad5673cbcca3b814b926491f8a/data/Telco-Customer-Churn.csv) · [Licença do repositório IBM](data/LICENSE-IBM.txt) · [Referência no Kaggle](https://www.kaggle.com/datasets/blastchar/telco-customer-churn)

A divisão estratificada usa 70/30 e semente 42. A EDA analítica usa o treino. Os passos que aprendem com os dados ficam dentro do pipeline e são ajustados em cada fold. A seleção por F1 positivo usa `GridSearchCV` e os mesmos cinco folds estratificados por configuração. O teste comum é aberto para avaliação após o registro da escolha. A organização segue a referência metodológica da P1. [Repositório da P1](https://github.com/GabrielNito/desafio-do-oraculo-preditivo)

## Dashboard local

As versões da etapa científica constam de [requirements.txt](requirements.txt). Para usar o dashboard, reconstruir os PDFs e executar os testes, instale [requirements-entrega.txt](requirements-entrega.txt) com Python 3.14.5. Execute estes comandos na raiz do projeto.

~~~powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-entrega.txt
.\.venv\Scripts\python.exe -m streamlit run dashboard/app.py
~~~

Abra o endereço local informado no terminal, normalmente [localhost:8501](http://localhost:8501). O dashboard abre em **Modo apresentação**, com navegação por **O problema**, **A investigação**, **Os modelos**, **A aplicação** e **A decisão**. Desative o modo para abrir os filtros e detalhes da análise. A instalação das dependências precisa de acesso aos pacotes. Depois de instaladas, a navegação e as predições usam os artefatos locais, sem treinamento. [Guia do dashboard](dashboard/README.md) · [Roteiro da demonstração](docs/roteiro-apresentacao.md#demonstração-em-dois-minutos)

Em macOS ou Linux com Python 3.14, use `python3.14 -m venv .venv` e `.venv/bin/python` no lugar do executável do Windows. Para abrir o notebook, use `python -m jupyterlab` com o ambiente preparado.

## Reprodução acadêmica e apresentação offline

O ZIP de entrega do grupo inclui o bundle compilado da apresentação. Em um clone do GitHub, gere o bundle com Node.js 22 ou posterior executando `npm ci` e `npm run build` em `presentation/`. Depois, rode `py presentation/scripts/serve_build.py` na raiz do projeto. [Deck local](http://127.0.0.1:4173/s/telco-churn) · [Guia do OpenSlide](presentation/README.md)

Gere os PDFs acadêmicos com `python reports/build_pdfs.py` usando o mesmo ambiente Python. O gerador lê as fontes Markdown e os gráficos, tabelas e tempos já exportados.

Para reproduzir a etapa científica, use o primeiro comando para atualizar o notebook e seus artefatos, ou o segundo para regenerar somente os artefatos. A entrega pronta usa os arquivos gerados na etapa anterior. O tempo de reprodução depende principalmente das buscas de Random Forest e SVM.

~~~powershell
.\.venv\Scripts\python.exe -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=2400 notebooks/telco_customer_churn.ipynb
.\.venv\Scripts\python.exe -m src.experiment --jobs 4
~~~

Para reproduzir separadamente, use `python -m src.experiment --jobs 4 --output caminho/para/artefatos`. A divisão, os parâmetros escolhidos, as predições e as métricas serão reproduzidos no ambiente registrado. Os tempos de execução e detalhes gráficos podem variar. Consulte `artifacts/metrics/protocolo.json` para o registro da execução.

Para validar CSV, folds, pipelines, artefatos e fluxos do Streamlit, execute com os resultados já gerados.

~~~powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
~~~

## Estrutura

~~~text
desafio-do-classificador-mestre/
├── data/                   # CSV oficial e licença de origem
├── notebooks/telco_customer_churn.ipynb
├── src/                    # experimento reutilizável e inferência do dashboard
├── artifacts/
│   ├── metrics/            # CSV e JSON para consumo sem retreino
│   ├── figures/            # SVG e PNG de 200 dpi
│   └── models/             # sete pipelines locais, compactados com joblib
├── docs/                   # resultados, guia, roteiro, simulado e resumo
├── tests/                  # validações com unittest
├── dashboard/app.py        # cinco páginas do Streamlit
├── presentation/           # OpenSlide, PDF, validator e configuração da Vercel
├── reports/                # relatório final, Markdown e gerador de PDFs
├── requirements.txt
├── .gitattributes
└── .gitignore
~~~

O pacote inclui os dados e modelos necessários para uso local e offline após instalação das dependências. Use somente arquivos joblib confiáveis e as versões registradas. O bundle compilado do OpenSlide vai no ZIP e pode ser reconstruído com o lockfile.

## Publicação da apresentação

O projeto `apresentacao-ml2` na Vercel acompanha a branch `main` do GitHub e usa a pasta `presentation`. A instalação usa `npm ci` e o build nativo do OpenSlide gera `dist` com `npm run build`. A raiz do site redireciona para o deck. [Abrir a apresentação](https://apresentacao-ml2.vercel.app/) · [Configuração do projeto](presentation/vercel.json)
