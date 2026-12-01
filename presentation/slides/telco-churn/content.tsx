import type { ReactNode } from 'react';
import { Columns, DataTable, Heatmap, Matrix, RatePairs, StageChart, Stats,
  decimal as d, percent as pct, signed, whole as n } from './components';
import evidence from './evidence.json';

const repo = 'https://github.com/GabrielNito/desafio-do-classificador-mestre/blob/main/';
const results = evidence.metrics;
const get = (key: string) => results.find(model => model.model === key)!;
const rf = get('random_forest');
const lr = get('logistica');
const dummy = get('dummy');
const cohorts = evidence.audit.splits;
const rate = (feature: string, group: string) => evidence.rates.find(row => row.feature === feature && row.group === group)!;
const support = [rate('TechSupport', 'No'), rate('TechSupport', 'Yes')];
const contracts = [rate('Contract', 'Month-to-month'), rate('Contract', 'Two year')];
const tenure = [rate('Faixa de tenure', '0–6'), rate('Faixa de tenure', '49–72')];
const interval = (group: string) => evidence.segments.find(row => row.feature === 'Contract' && row.group === group)!;
const annual = interval('One year');
const monthly = interval('Month-to-month');
const biennial = interval('Two year');
const important = evidence.importance[0];
const config = evidence.parameters;
const [fpSaved, fnExtra, ratio] = evidence.threshold;
const heatLabels = ['Churn', 'Mensal', 'Tenure', 'Sem segur.', 'Sem sup.', 'Cheque el.', 'Fibra'];
const heat = evidence.pearson.values;
const displayName = (model: typeof rf) => model.model === 'svm' ? 'SVM RBF' : model.label;
const countRate = ({churn, n: size, rate: share}: typeof support[number]) => n(churn) + '/' + n(size) + ' (' + pct(share) + ')';
const keyMetrics = ['accuracy', 'precision', 'recall', 'f1', 'cv_f1_mean'] as const;
const best = keyMetrics.map(key => Math.max(...results.map(model => model[key])));
const confusionModels = results.filter(model => model.model !== 'dummy');
const forestStages = [rf.train_f1, rf.cv_f1_mean, rf.f1];
const logisticStages = [lr.train_f1, lr.cv_f1_mean, lr.f1];
const fitNotes = results.map(m => displayName(m) + ' ' +
  [d(m.search_seconds, 3), d(m.fit_seconds), d(m.predict_seconds)].join(' / ')).join(' • ');
const hyperparams = Object.entries(evidence.parameters).map(([key, values]) =>
  displayName(get(key)) + ' (' + Object.entries(values).map(([label, v]) => label + '=' + (v ?? 'None')).join(', ') + ')').join(' • ');
const metaLinks = [
  ['Relatório acadêmico', 'reports/relatorio_final.pdf'],
  ['Notebook executado', 'notebooks/telco_customer_churn.ipynb'],
  ['Referências e resultados', 'docs/resultados.md'],
] as const;

export const actLinks = [
  { act: 1, id: 'capa', label: 'Problema', section: 'Ato I / O problema' },
  { act: 2, id: 'perfis', label: 'Investigação', section: 'Ato II / A investigação' },
  { act: 3, id: 'dados', label: 'Experimento', section: 'Ato III / O experimento' },
  { act: 4, id: 'metricas', label: 'Resultados', section: 'Ato IV / Os resultados' },
  { act: 5, id: 'alertas', label: 'Decisão', section: 'Ato V / A decisão' },
] as const;
type Act = typeof actLinks[number]['act'];
export type Slide = {
  id: string; act: Act; title: string; intro: string; body: ReactNode; dark: boolean;
  notes: [string, string, string, string, string];
};

const s = (id: string, act: Act, title: string, intro: string, body: ReactNode,
  oral: string, detail: string, question: string, source: string, connection: string, dark = false): Slide =>
  ({ id, act, title, intro, body, dark, notes: [oral, detail, question, source, connection] });
const footnote = (text: string) => <p className="cm-paper-note">{text}</p>;

export const content: Slide[] = [
  s('capa', 1, 'Antes que o cliente vá embora.',
    'Como a aprendizagem de máquina pode ajudar uma operadora de telecomunicações a identificar clientes em risco de cancelar?',
    null,
    'Apresente o Grupo 01. Uma operadora com capacidade de contato limitada pode usar um alerta para priorizar clientes para investigação.',
    'A tarefa é classificação supervisionada binária. O rótulo histórico registra churn observado. Uma intervenção de retenção exige medir se o contato realmente reduz cancelamentos.',
    'O estudo mede uma campanha? Ele compara alertas dos classificadores com cancelamentos observados. Uma campanha precisa de avaliação separada.',
    'Notebook executado, Introdução. IBM Telco Customer Churn.',
    'O slide 2 dimensiona a base e mostra por que a acurácia isolada é insuficiente.', true),

  s('base', 1, 'Mais de um quarto dos clientes cancelou', 'Base completa da IBM. Alvo Churn: Yes = 1 (cancelamento), No = 0 (permanência).',
    <><Stats items={[[n(cohorts.base.n), 'clientes na base'], [n(cohorts.base.yes), 'cancelamentos', undefined, 'churn'],
      [pct(cohorts.base.rate), 'taxa de churn']]}/>
      <div className="cm-callout"><strong>Baseline no teste</strong><p>{pct(dummy.accuracy)} de acurácia e {n(dummy.tp)} cancelamentos identificados.</p></div></>,
    'Separe as duas populações. Mais de um quarto da base cancelou. Entre os 2.113 clientes do teste, prever permanência para todos já acerta 73,45% e deixa passar os 561 churns.',
    'A regra majoritária aprende apenas a classe mais frequente. VN=1.552, FP=0, FN=561, VP=0. Recall e F1 são zero. Precisão fica indefinida sem alertas e foi registrada como zero pelo protocolo.',
    'Por que a acurácia engana? Os verdadeiros negativos dominam o total de acertos. O F1 usa precisão e recall da classe positiva.',
    'auditoria.json, composição da base. metricas.csv e matrizes_confusao.csv, linha dummy no teste.',
    'A EDA está nos slides 3–4. A definição e os resultados de F1 estão nos slides 6–8.'),

  s('perfis', 2, 'Nem todos os clientes apresentam o mesmo risco', 'Taxa de churn dentro de cada grupo do treino.',
    <><RatePairs groups={[
      { name: 'Contrato', items: [{label:'Mensal',value:contracts[0].rate},{label:'Bienal',value:contracts[1].rate}] },
      { name: 'Relacionamento', items: [{label:'Até 6 meses',value:tenure[0].rate},{label:'49 a 72 meses',value:tenure[1].rate}] },
      { name: 'Suporte técnico', items: [{label:'Sem suporte',value:support[0].rate},{label:'Com suporte',value:support[1].rate}] },
    ]}/>
    {footnote('A comparação de suporte considera apenas clientes com internet. As taxas descrevem associações no treino.')}</>,
    'Compare as taxas dentro de cada recorte. Mensais, clientes recentes e assinantes sem suporte tiveram taxas maiores que os grupos de referência.',
    'Mensal ' + countRate(contracts[0]) + ' e bienal ' + countRate(contracts[1]) + '. Até 6 meses ' + countRate(tenure[0]) +
      ' e 49–72 meses ' + countRate(tenure[1]) + '. Internet sem suporte ' + countRate(support[0]) + ' e com suporte ' + countRate(support[1]) +
      '. Cada denominador é o número de clientes no grupo. Pagamento, internet e segurança também foram explorados no treino.',
    'Oferecer suporte reduz churn? A diferença observada é descritiva. Contrato, preços, tempo de relacionamento e outras características podem estar associados ao mesmo resultado.',
    'eda_taxas_treino.csv, Contract, Faixa de tenure e TechSupport. Barras usam a mesma escala, de 0% a 60%.',
    'O heatmap aprofunda as associações no slide 4. Os erros por contrato aparecem no slide 13.'),

  s('correlacoes', 2, 'Quais variáveis estão associadas ao churn?', 'Heatmap de Pearson no treino, com foco em Churn e seis variáveis selecionadas.',
    <div className="cm-heat-layout">
      <Heatmap labels={heatLabels} values={heat}/>
      <aside><h2>Correlação com Churn</h2>
        <dl>{[['Contrato mensal', 1], ['Tempo de relacionamento', 2], ['Sem suporte técnico', 4]].map(([label, i]) =>
          <div key={label}><dt>{label}</dt><dd>{signed(heat[Number(i)][0])}</dd></div>)}</dl>
        <p>Cada categoria foi representada por um indicador binário.</p>
        <p className="cm-heat-key"><strong className="stay">− Negativa</strong><strong className="churn">+ Positiva</strong></p>
        <a href={repo + 'artifacts/figures/eda_correlacoes.svg'} target="_blank" rel="noreferrer">Ver heatmap completo</a>
      </aside>
    </div>,
    'A primeira coluna concentra a leitura de churn. Contrato mensal tem associação positiva. Tempo de relacionamento tem associação negativa.',
    'Pearson mede associação linear marginal. Cada nível de categorias selecionadas virou um indicador 0/1 e Churn usa Yes=1. Sem segur. significa sem segurança online, sem sup. é sem suporte técnico e cheque el. é cheque eletrônico. Verde indica correlação negativa e terracota positiva. Categorias mutuamente exclusivas ou serviços indisponíveis geram redundância. A matriz completa está no notebook e no SVG do repositório.',
    'Correlação baixa exclui valor preditivo? A medida é marginal e linear. Um modelo ainda pode combinar variáveis ou aprender relações não lineares.',
    'artifacts/metrics/eda_pearson_treino.csv. Matriz completa em artifacts/figures/eda_correlacoes.svg e no notebook.',
    'Cruze com as taxas do slide 3 e com a importância por permutação do slide 13.'),

  s('dados', 3, 'Transformando dados em informação', 'O pipeline resolve ausências, codifica categorias e ajusta a escala quando necessário.',
    <Columns items={[
      ['Cobrança acumulada', n(evidence.audit.missing_total_charges) + ' campos vazios em TotalCharges. Todos tinham tenure = 0 e receberam saldo inicial zero.'],
      ['Variáveis de entrada', 'Retiramos customerID. One-hot nas nominais. StandardScaler nas numéricas do KNN, da logística e do SVM.'],
      ['Valores extremos', 'IQR de 1,5 no treino agregado. Nenhum candidato foi sinalizado e todos os registros foram mantidos.'],
    ]}/>,
    'Mostre que a preparação começa pela causa do vazio. No retrato da base, o cliente com zero mês ainda não tinha cobrança acumulada registrada.',
    'Há 21 colunas e 19 preditores. Não houve IDs ou linhas completas duplicadas. Perfis iguais de clientes distintos ficaram. Outros valores numéricos ausentes recebem mediana do subtreino. Nominais passam por one-hot com níveis novos ignorados. Binárias usam 0/1 e código reservado para desconhecidos. Padronizar impede que valores de maior amplitude dominem a distância no KNN e a geometria do SVM. Também torna a penalização da logística comparável. IQR usa Q1 − 1,5 IQR e Q3 + 1,5 IQR. Candidatos no treino agregado: ' +
      evidence.iqr.map(variable => variable.feature + '=' + n(variable.candidates)).join(', ') + '. Boxplots separados por classe têm quartis próprios.',
    'Por que não excluir um ponto extremo? O IQR sinaliza observações para revisão. Para excluir, seria necessário justificar erro ou inviabilidade do valor.',
    'auditoria.json, eda_colunas.csv, eda_iqr_treino.csv e src/preprocessing.py.',
    'O slide 6 mostra em que momento cada peça do pipeline aprende parâmetros.'),

  s('protocolo', 3, 'Como garantimos uma comparação justa?', 'Os mesmos clientes e o mesmo protocolo para comparar os classificadores.',
    <><ol className="cm-flow" aria-label="Fluxo do protocolo experimental">
      {[['Dataset', n(cohorts.base.n) + ' clientes'], ['Divisão 70/30', 'Estratificada, semente 42'],
        ['Cinco folds', n(cohorts.train.n) + ' no treino / GridSearchCV'],
        ['Seleção', 'F1 médio da classe positiva'], ['Teste reservado', n(cohorts.test.n) + ' clientes']].map(([label, text]) =>
        <li key={label}><h2>{label}</h2><p>{text}</p></li>)}
    </ol>
    <div className="cm-callout"><strong>Dentro de cada fold</strong><p>Imputação, encoding e scaler, quando aplicável, são ajustados no subtreino.</p></div></>,
    'Separe o teste logo no início. Validamos os candidatos somente no treino e avaliamos todos os selecionados sobre os mesmos clientes reservados.',
    'Cada uma das cinco dobras tem 986 clientes de validação e 3.944 de subtreino. Repetimos as mesmas partições para comparar. São 90 candidatos dos classificadores, além da regra majoritária. GridSearchCV escolhe maior F1 médio positivo por família, depois os vencedores são reajustados no treino completo. Ajustar o pré-processamento na validação ou no teste causaria vazamento. Como a CV participa da escolha, o teste reservado ajuda a aferir desempenho nesta base. Outra coorte seria necessária para testar generalização temporal.',
    'O que significa DP da CV? É dispersão dos cinco escores, sem equivaler a intervalo de confiança ou prova de superioridade.',
    'protocolo.json, cv_*.csv e selecao.json. Semente 42 e proporção estratificada 70/30.',
    'Os candidatos aparecem no slide 7, as métricas no 8 e o diagnóstico em três etapas no 12.'),

  s('algoritmos', 3, 'Seis maneiras de resolver o mesmo problema', 'Configurações escolhidas pelo F1 médio na validação cruzada.',
    <><DataTable label="Os seis classificadores" textual header={['Algoritmo','Como chega à classe','Parâmetro selecionado']} rows={[
      {cells:['KNN','Vota entre os perfis mais próximos.',n(config.knn.n_neighbors) + ' vizinhos, peso uniforme']},
      {cells:['Regressão Logística','Combina atributos num escore linear.','C = ' + d(config.logistica.C,1)]},
      {cells:['Árvore de Decisão','Separa clientes por regras sucessivas.','Profundidade máxima = ' + n(config.arvore.max_depth)]},
      {cells:['Random Forest','Combina a saída de muitas árvores.',n(config.random_forest.n_estimators) + ' árvores, folha mínima = ' + n(config.random_forest.min_samples_leaf)]},
      {cells:['SVM','Aprende uma fronteira com margem.','Kernel ' + config.svm.kernel.toUpperCase() + ', C = ' + d(config.svm.C,1)]},
      {cells:['Gaussian Naive Bayes','Combina evidências por classe.','Suavização = 10⁻¹²']},
    ]}/>
    {footnote('SVM em CV · Linear ' + d(evidence.kernels[0].cv_f1_mean) + ' | RBF ' + d(evidence.kernels[1].cv_f1_mean) + '.')}</>,
    'Mostre que cada família usa um princípio diferente. Os seis modelos e o baseline passaram pela mesma validação.',
    'KNN usa distância euclidiana no espaço transformado e voto uniforme. Na logística, a sigmoide transforma log-odds e C menor aumenta regularização. Na árvore, limitar a profundidade reduz a fragmentação. Na floresta, amostras bootstrap e subconjuntos de atributos diversificam árvores e a média reduz variância. SVM linear busca hiperplano, RBF aprende fronteiras locais e gamma controla seu alcance. GaussianNB usa verossimilhanças gaussianas sob independência condicional, com suavização de variância. Configurações completas: ' + hyperparams + '.',
    'Por que balancear pesos? Dar contribuição maior à classe rara melhorou o melhor F1 de CV nas quatro famílias compatíveis. A frequência observada dos rótulos foi preservada.',
    'melhores_parametros.json, cv_svm_kernels.csv e notas metodológicas do notebook.',
    'Compare as escolhas nos slides 8–9 e o sobreajuste da floresta no slide 12.'),

  s('metricas', 4, 'Cada métrica conta uma história diferente', 'Desempenho no teste comum, F1 da validação cruzada e tempo de ajuste final.',
    <><DataTable label="Comparação dos sete modelos" header={['Modelo','Acurácia','Precisão','Recall','F1 teste','F1 CV','Ajuste (s)']} rows={results.map(model => ({
      cells:[displayName(model),pct(model.accuracy),pct(model.precision),pct(model.recall),d(model.f1),d(model.cv_f1_mean),d(model.fit_seconds)],
      highlight:model.model === evidence.selected,
      leaders:keyMetrics.flatMap((key, i) => model[key] === best[i] ? [i + 1] : []),
    }))}/>
    {footnote('Destaques por coluna de desempenho. A Random Forest foi selecionada pelo maior F1 médio na CV.')}</>,
    'KNN liderou em acurácia e precisão, GaussianNB em recall e a floresta em F1. A logística liderou ROC-AUC. A regra de escolha foi registrada antes de olhar o teste.',
    'Exemplo da floresta: acurácia=(VP+VN)/N=1.605/2.113, precisão=VP/(VP+FP)=434/815, recall=VP/(VP+FN)=434/561 e F1=2VP/(2VP+FP+FN)=868/1.376. Acurácia balanceada é a média de recall e especificidade (VN/(VN+FP)). A curva ROC varia recall e FPR=FP/(FP+VN). Sua área mede a ordenação de pares. Precision–Recall mostra o compromisso entre as duas métricas e AP pondera a precisão por incrementos de recall. ROC-AUC e AP da floresta: ' + d(rf.roc_auc) + ' e ' + d(rf.average_precision) + '. Da logística: ' + d(lr.roc_auc) + ' e ' + d(lr.average_precision) + '. Tempos em segundos, busca / ajuste final / inferência mediana em 2.113 clientes: ' + fitNotes + '.',
    'Por que não KNN? Tem a maior acurácia, mas F1 de teste de 0,5966 e 232 FN. Por que não GaussianNB? Recall alto vem com 578 FP. As diferenças observadas são descritivas.',
    'metricas.csv, curvas_teste.csv e artifacts/figures/avaliacao_roc_pr.svg. O relatório conserva métricas e tempos completos.',
    'Matrizes dos seis no slide 9 e comparação de floresta e logística no 11.'),

  s('matrizes', 4, 'Onde cada algoritmo erra?', 'Teste. Linhas representam a classe real, colunas a predita. Cancelamento é a classe positiva.',
    <><div className="cm-matrix-grid">{confusionModels.map(model =>
      <Matrix key={model.model} counts={model} name={displayName(model)} small scale={1552}/>)}</div>
      <div className="cm-matrix-key"><span className="stay">VN e VP · acertos</span>
        <span className="fp">FP · falsos alertas</span><span className="churn">FN · churn sem alerta</span>
        <span>Escala comum: 0 a 1.552 clientes</span></div></>,
    'Compare a mesma célula entre modelos. KNN deixa mais churns sem alerta. GaussianNB perde menos churns, mas produz mais alertas falsos.',
    'Cada matriz usa o mesmo teste de 2.113 clientes: 1.552 permanências e 561 cancelamentos. Nesta grade, a intensidade segue a mesma escala de contagem, e a cor distingue acertos, falsos alertas e churn sem alerta. Baseline no slide 2: VN=1.552, FP=0, FN=561, VP=0.',
    'Qual erro pesa mais? FPs consomem a fila de contato. FNs perdem oportunidades de investigar risco. A importância relativa depende de custos e eficácia.',
    'matrizes_confusao.csv, com uma linha por pipeline. Relatório acadêmico, seção 7.',
    'Leia a matriz da Random Forest em detalhe no slide 10 e compare custos no 11.'),

  s('alertas', 5, 'O que significam ' + n(rf.tp + rf.fp) + ' alertas?', 'Matriz de confusão da Random Forest no teste reservado.',
    <div className="cm-split">
      <Matrix counts={rf} name={rf.label}/>
      <Stats items={[[n(rf.tp) + ' de ' + n(cohorts.test.yes), 'cancelamentos identificados', pct(rf.recall) + ' de recall'],
        [n(rf.fp), 'alertas falsos', n(rf.fn) + ' cancelamentos ficaram sem alerta.', 'fp']]}/>
    </div>,
    'Some a coluna predita como cancelamento: 434 verdadeiros positivos e 381 falsos positivos, totalizando 815 alertas para revisão.',
    'A floresta identificou 77,36% dos churns e acertou 53,25% dos alertas. Deixou 127 cancelamentos sem alerta, enquanto 1.171 permanências ficaram fora da fila. Se houvesse contato, seria preciso medir elegibilidade, resposta e impacto incremental.',
    'Quantos cancelamentos foram evitados? O teste observa decisões do modelo e rótulos históricos. Cancelamentos evitados exigem avaliar uma intervenção.',
    'matrizes_confusao.csv e metricas.csv, linha random_forest. auditoria.json para o total de churn no teste.',
    'Compare as consequências com a logística no slide 11 e por segmento no 13.'),

  s('logistica', 5, 'Floresta ou Regressão Logística?', 'No teste, a diferença de F1 foi de ' + d(rf.f1 - lr.f1) + '. A logística teve maior recall e ROC-AUC.',
    <><DataTable label="Floresta e logística" header={['Modelo','F1 teste','Recall','ROC-AUC','FP','FN']}
      rows={[rf,lr].map(m => ({cells:[m.label,d(m.f1),pct(m.recall),d(m.roc_auc),n(m.fp),n(m.fn)],highlight:m.model === rf.model}))}/>
      <Columns items={[
        ['Troca entre erros', n(fpSaved) + ' falsos positivos a menos e ' + n(fnExtra) + ' falsos negativos a mais na floresta.'],
        ['Equilíbrio hipotético · ' + n(fpSaved) + '/' + n(fnExtra) + ' ≈ ' + d(ratio,2), 'Abaixo, a floresta tem menor custo. Acima, a logística.'],
      ]}/>
      {footnote('Razão de custo de FN para FP entre os dois modelos. A seleção original usa F1 da CV.')}</>,
    'Destaque que são os mesmos clientes. A floresta diminui contatos falsos e deixa passar mais churns que a logística.',
    'Custo = FP × custoFP + FN × custoFN. Com custoFP=1 e razão r, floresta custa 381+127r e logística 423+114r. A igualdade dá 13r=42, ou r≈3,23. A 2:1, floresta 635 e logística 651, e a 5:1, 1.016 e 993. Simulação retrospectiva com os limiares fixos no teste, sem custos reais nem eficácia observada. F1 CV da floresta ' + d(rf.cv_f1_mean) + ' ± ' + d(rf.cv_f1_std) + ' e logística ' + d(lr.cv_f1_mean) + ' ± ' + d(lr.cv_f1_std) + '.',
    'A diferença de F1 prova superioridade? É pequena nesta amostra, sem teste inferencial. Na pergunta hipotética de 92% de acurácia da logística e 93% do SVM, a Navalha de Ockham favorece a logística se o ganho for incerto e os erros operacionais forem equivalentes.',
    'metricas.csv e matrizes_confusao.csv. Razão calculada a partir de 42 FP e 13 FN de diferença.',
    'A estabilidade está no slide 12. O piloto proposto no 15 conserva a logística como comparador.'),

  s('sobreajuste', 5, 'Complexidade não garante generalização', 'F1 positivo no treino, na validação cruzada e no teste.',
    <div className="cm-stage-layout">
      <StageChart forest={forestStages} logistic={logisticStages}/>
      <aside><h2>Diferença treino − CV</h2>
        <p className="cm-stage-forest"><strong>{signed(rf.train_f1-rf.cv_f1_mean,4)}</strong><span>Random Forest</span></p>
        <p className="cm-stage-logistic"><strong>{signed(lr.train_f1-lr.cv_f1_mean,4)}</strong><span>Regressão Logística</span></p>
        <p>A logística variou menos entre as três etapas.</p>
      </aside>
    </div>,
    'Compare a inclinação da floresta com a estabilidade da logística. O maior resultado no treino precisa ser lido junto do desempenho fora dele.',
    'Floresta: ' + forestStages.map(v=>d(v)).join(' / ') + '. Logística: ' + logisticStages.map(v=>d(v)).join(' / ') + '. O primeiro número é do treino completo visto pelo modelo, a CV orienta a seleção e o teste é a avaliação reservada. O gap positivo da floresta é sinal de possível sobreajuste. Bootstrap e sorteio de atributos reduzem parte da variância quando as árvores são diversas. Ainda é possível aprender padrões particulares da amostra.',
    'A floresta deveria evitar overfitting? A média ajuda a estabilizar as árvores. Ela não elimina correlações ou padrões espúrios compartilhados.',
    'metricas.csv, train_f1, cv_f1_mean e f1. Figura completa no relatório e em artifacts/figures/avaliacao_treino_cv_teste.svg.',
    'Revise a regra de seleção no slide 6 e os pontos cegos no 13.'),

  s('erros', 5, 'O modelo também possui pontos cegos', 'Os erros da floresta se concentram de formas diferentes por contrato.',
    <><Stats items={[[n(annual.fn) + ' de ' + n(annual.actual_positive), 'cancelamentos anuais sem alerta', pct(annual.fnr!) + ' entre os cancelamentos anuais.', 'churn'],
      [n(monthly.fp) + ' de ' + n(rf.fp), 'falsos positivos são de contratos mensais', n(monthly.fp) + ' de ' + n(monthly.actual_negative) + ' permanências mensais sinalizadas.', 'fp'],
      [d(important.f1_decrease_mean), 'queda média de F1 ao permutar contrato', 'Maior importância preditiva global.']]}/>
    {footnote('Teste reservado. A importância por permutação descreve dependência preditiva agregada.')}</>,
    'Comece pelo denominador de cada número. Anuais concentram perdas entre os que cancelaram. Mensais concentram falsos alertas e também têm alta FPR entre os que ficaram.',
    'FNR anual 50/53, IC Wilson 95% de ' + pct(annual.fnr_ci95_low!) + ' a ' + pct(annual.fnr_ci95_high!) + '. Mensais: ' +
      n(monthly.fn) + '/' + n(monthly.actual_positive) + ' FN. Bienais: ' + n(biennial.fn) + '/' + n(biennial.actual_positive) +
      ', com amostra pequena. Nos mensais, FPR 370/675 = ' + pct(monthly.fpr!) + '. A permutação embaralha um atributo no teste e mede a queda de F1 em oito repetições. Depois de contrato vieram tipo de internet e tenure. Atributos correlatos podem compartilhar o sinal. O método é global e não explica uma pessoa individualmente.',
    'Por que tanto erro em anuais? A raridade do churn no segmento é uma hipótese plausível. O diagnóstico deve ser reproduzido em novas coortes.',
    'erros_por_segmento.csv e importancia_permutacao.csv. Outras variáveis, intervalos e segmentos estão no relatório e nos artefatos.',
    'Relacione risco observado do slide 3, correlação do 4 e as barreiras para o piloto no 15.'),

  s('demo', 5, 'Da previsão à tomada de decisão', 'Simulação com dois perfis fictícios no dashboard Streamlit e no pipeline treinado.',
    <><div className="cm-demo">{evidence.demo.map(item => <article key={item.label} className={item.class ? 'churn' : 'stay'}>
      <h2>{item.class ? 'Cliente mensal recente' : 'Cliente bienal estabelecido'}</h2>
      <strong>{d(item.score)}</strong>
      <p>{item.class ? 'Classe 1 · Alerta de cancelamento' : 'Classe 0 · Permanência'}</p>
      <small>{item.class ? '2 meses, fibra e sem suporte técnico.' : '60 meses, DSL e com suporte técnico.'}</small>
    </article>)}</div>
    {footnote('Scores nativos da Random Forest, sem calibração operacional.')}</>,
    'Se houver demo ao vivo, mude entre os dois perfis em Simulador de risco e classifique com Random Forest. O slide permite conduzir a mesma explicação offline.',
    'Os perfis conferidos são “Entrada recente em fibra” e “Contrato bienal estabelecido”. São exemplos fictícios. A saída de 0,9307 não significa 93,07% de chance real de cancelamento. O simulador usa joblib com os pipelines treinados e a margem no caso do SVM. Não atribua o alerta individual a um único atributo. A importância mostrada antes é global.',
    'E se houver capacidade para 100 contatos? Defina elegibilidade e valide precisão@100 e recall@100 em outra coorte. Depois, meça o efeito do contato.',
    'src/retention.py, DEMO_PROFILES e random_forest.joblib. dashboard/README.md ensina a reproduzir a demonstração.',
    'Retome a fila de alertas do slide 10 e a recomendação do slide 15.'),

  s('veredito', 5, 'Antes que o cliente vá embora.',
    'Propomos um piloto com Random Forest e Regressão Logística como comparador.',
    <><Columns items={[
      ['Validar a antecedência', 'Definir data de observação, horizonte e atributos que estarão disponíveis a tempo.'],
      ['Dimensionar os contatos', 'Medir custos, capacidade e precisão nos primeiros nomes da fila.'],
      ['Medir o efeito da ação', 'Comparar intervenções e acompanhar resultados e erros por segmento.'],
    ]}/>
    <div className="cm-references">{metaLinks.map(([label, path]) =>
      <a key={label} href={repo + path} target="_blank" rel="noreferrer">{label}</a>)}</div></>,
    'Volte à pergunta inicial. Os modelos podem ajudar a formar uma fila de investigação. O uso prático depende de saber se o alerta chega a tempo e se o contato tem efeito.',
    'O critério predefinido elegeu a floresta. A logística foi próxima em F1 e fácil de interpretar. Uma única divisão aleatória não estabelece antecedência, transferibilidade a outras coortes ou benefícios de uma campanha. Recomenda-se piloto temporal e comparação das ações de retenção com controle.',
    'Qual seria o primeiro passo? Definir a janela de previsão e a data de observação. Depois conferir a disponibilidade das features e como medir o resultado da intervenção.',
    'Relatório final, seção 8. Notebook executado, discussão final. IBM Telco Customer Churn e documentação do scikit-learn nas referências.',
    'O rodapé permite voltar aos cinco atos. Para perguntas de banca, combine os slides 6, 8, 10–13 conforme o assunto.', true),
];

export const deckPage = (id: string) => content.findIndex(slide => slide.id === id) + 1;
