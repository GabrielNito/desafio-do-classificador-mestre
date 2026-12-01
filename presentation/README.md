# O Desafio do Classificador Mestre

**Antes que o cliente vá embora.** Apresentação OpenSlide em 16:9, com 15 slides nos cinco atos. Os detalhes da arguição ficam nas notas nativas de cada slide, com fala inicial, aprofundamento, pergunta, fonte e conexão. O roteiro relaciona as perguntas aos slides. A versão extensa fica preservada no histórico do Git. [Apresentação online](https://apresentacao-ml2.vercel.app/s/telco-churn) · [Roteiro](../docs/roteiro-apresentacao.md)

## Uso e navegação

No ZIP completo da P2, o build está em `dist/`. Na raiz do projeto, basta ter Python para servir o deck em localhost, sem instalar Node ou conectar o dashboard.

~~~powershell
py presentation/scripts/serve_build.py
~~~

Abra [o deck local](http://127.0.0.1:4173/s/telco-churn). Use as setas ou os cinco links de atos no rodapé. No modo de apresentação, pressione **P** para abrir as notas nativas. Os dois perfis do slide 14 permitem a demonstração mesmo sem o dashboard. O PDF inclui os atalhos por ato e marcadores de página. [PDF da apresentação](apresentacao.pdf)

Para editar ou reconstruir, use Node.js 22 ou posterior. O build foi validado com Node 24.22.0, npm 11.19.1 e OpenSlide 1.17.1.

~~~powershell
cd presentation
npm ci
npm run dev
npm run check
npm run build
~~~

Com `python presentation/scripts/serve_build.py` ativo na raiz, use os comandos abaixo para verificar as evidências, renderizar os slides e regenerar o PDF. Em Windows com Chrome instalado, passe `--browser-channel chrome` para usar o navegador existente. A alternativa padrão usa Chromium do Playwright.

~~~powershell
python presentation/scripts/sync_evidence.py --check
python -m pip install -r presentation/requirements-validation.txt
python -m playwright install chromium
python presentation/scripts/verify_deck.py --render-dir work/slide-check --export presentation/apresentacao.pdf
~~~

A fonte fica em `slides/telco-churn/`. O heatmap focado, a tabela de métricas e as matrizes leem `evidence.json`. O heatmap completo permanece nos artefatos e no notebook. Execute `python presentation/scripts/sync_evidence.py` para atualizar as evidências a partir dos resultados locais. A sincronização executa duas inferências em pipelines existentes. [Heatmap completo](../artifacts/figures/eda_correlacoes.svg)

## Vercel

O projeto `apresentacao-ml2` acompanha a branch `main` com preset Vite e **Root Directory** em `presentation`. O arquivo [vercel.json](vercel.json) usa `npm ci`, `npm run build` e saída `dist`. A raiz redireciona para o deck e as rotas de apresentação e das notas funcionam com acesso direto. [Apresentação online](https://apresentacao-ml2.vercel.app/s/telco-churn)

O build nativo do OpenSlide gera o deck e seus assets. Depois desse build, o script `publish-read-metadata.mjs` grava duas respostas JSON de leitura para as consultas a comentários e metadados de edição do visualizador. Essas respostas usam arquivos estáticos.
