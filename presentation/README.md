# O Desafio do Classificador Mestre

Apresentação OpenSlide em 16:9, com 42 slides. A narrativa principal tem 21 páginas em cinco atos. O índice dá acesso a 20 páginas técnicas. Todos os slides têm speaker notes nativas com objetivo, fala, leitura técnica, fonte, pergunta, cuidado e conexões. O deck tem identidade visual própria e usa a convenção `slides/<id>/index.tsx`, a configuração Vercel e a validação por evidência como referência da P1. [Infraestrutura de referência](https://github.com/GabrielNito/desafio-do-oraculo-preditivo/tree/master/presentation)

## Uso e navegação

No ZIP completo da P2, o build está em `dist/`. Na raiz do projeto, basta ter Python para servir o deck em localhost, sem instalar Node ou conectar o dashboard.

~~~powershell
py presentation/scripts/serve_build.py
~~~

Abra [o deck local](http://127.0.0.1:4173/s/telco-churn). Use as setas e o link **Índice da arguição** no rodapé. O modo *Present* do OpenSlide tem acesso à visualização do apresentador e às notas. O slide da demonstração registra as duas saídas de referência mesmo sem o dashboard. A versão estática preserva os atalhos relativos e os marcadores. [PDF da apresentação](apresentacao.pdf)

Para editar ou reconstruir, use Node.js 22 ou posterior. O build foi validado com Node 24.22.0, npm 11.19.1 e OpenSlide 1.17.1.

~~~powershell
cd presentation
npm ci
npm run dev
npm run check
npm run build
npm run preview -- --host 127.0.0.1 --port 4173
~~~

Com o preview ativo, execute na raiz do repositório os comandos abaixo. O primeiro confere os gráficos, os números e as inferências de demonstração contra os artefatos científicos. O segundo verifica as rotas, renderiza todas as páginas e regenera o PDF. Em Windows com Chrome instalado, passe `--browser-channel chrome` para usar o navegador existente. A alternativa padrão usa Chromium do Playwright.

~~~powershell
python presentation/scripts/sync_evidence.py --check
python -m pip install -r presentation/requirements-validation.txt
python -m playwright install chromium
python presentation/scripts/verify_deck.py --render-dir work/slide-check --export presentation/apresentacao.pdf
~~~

A fonte fica em `slides/telco-churn/`. Evidências numéricas são sincronizadas para `evidence.json` e oito arquivos SVG selecionados reproduzem as figuras científicas. Execute `python presentation/scripts/sync_evidence.py` para atualizar essas cópias a partir dos resultados locais. A sincronização executa apenas duas inferências em pipelines existentes.

## Vercel

O projeto `apresentacao-ml2` acompanha a branch `main` com preset Vite e **Root Directory** em `presentation`. O arquivo [vercel.json](vercel.json) usa `npm ci`, `npm run build` e saída `dist`. A raiz redireciona para o deck e as rotas de apresentação e das notas funcionam com acesso direto. [Apresentação online](https://apresentacao-ml2.vercel.app/s/telco-churn)

O build nativo do OpenSlide gera o deck e seus assets. Depois desse build, o script `publish-read-metadata.mjs` grava duas respostas JSON de leitura para as consultas a comentários e metadados de edição do visualizador. Essas respostas usam arquivos estáticos.
