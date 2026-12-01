import type { ReactNode } from 'react';
import { Bars, Columns, Figure, Matrix, Stats, Table } from './components';
import evidence from './evidence.json';

const n = (v: number) => v.toLocaleString('pt-BR');
const d = (v: number, digits = 4) => v.toLocaleString('pt-BR', { minimumFractionDigits: digits, maximumFractionDigits: digits });
const pct = (v: number) => d(100 * v, 2) + '%';
const get = (id: string) => evidence.metrics.find(m => m.model === id)!;
const rf = get('random_forest'), lr = get('logistica'), dummy = get('dummy');
const b = evidence.audit.splits;
const rate = (feature: string, group: string, label: string) => {
  const row = evidence.rates.find(item => item.feature === feature && item.group === group)!;
  return { label, value: row.rate, detail: pct(row.rate) + '  (' + n(row.churn) + '/' + n(row.n) + ')' };
};
const seg = (group: string) => evidence.segments.find(item => item.feature === 'Contract' && item.group === group)!;
const annual = seg('One year'), monthly = seg('Month-to-month'), biennial = seg('Two year');
const selectedRows = (cols: (keyof typeof rf)[], digits = 4) => evidence.metrics.map(m => ({
  cells: [m.model === 'svm' ? 'SVM RBF' : m.label, ...cols.map(c => typeof m[c] === 'number' ? d(m[c], digits) : String(m[c]))],
  highlight: m.model === evidence.selected,
}));
const headings = ['Modelo', 'Acurácia', 'Precisão', 'Recall', 'F1'];
const modelColumns = ['accuracy','precision','recall','f1'] as const;
const perf = (m: typeof rf) => [m.label, ...modelColumns.map(k => pct(m[k])), d(m.cv_f1_mean) + ' ± ' + d(m.cv_f1_std)];
const f = (name: string, label: string) => <Figure name={name} alt={label} wide />;
const caps = (s: string) => <p className="cm-paper-note">{s}</p>;
const flag = (s: string) => <p className="cm-callout">{s}</p>;

export type Slide = {
  id: string; section: string; title: string; intro?: string; body?: ReactNode;
  notes: string[]; dark?: boolean; long?: boolean;
};
const s = (id: string, section: string, title: string, intro: string, body: ReactNode,
  objective: string, oral: string, tech: string, source: string, question: string, care: string, link: string,
  options: { dark?: boolean; long?: boolean } = {}): Slide =>
  ({ id, section, title, intro, body, notes: [objective, oral, tech, source, question, care, link], ...options });

const act1 = 'Ato I · O problema', act2 = 'Ato II · A investigação', act3 = 'Ato III · O experimento';
const act4 = 'Ato IV · Os resultados', act5 = 'Ato V · A decisão', tech = 'Apêndice técnico';
export const jumps = [
  ['problema', 'I · Problema e dados'], ['contrato', 'II · Investigação'], ['dados', 'III · Experimento'],
  ['comparacao', 'IV · Resultados'], ['alertas', 'V · Decisão'], ['demo', 'Demonstração'],
  ['dicionario', 'Dicionário e qualidade'], ['tratamento', 'Pipelines e validação'],
  ['knn', 'Algoritmos e parâmetros'], ['metricas-completas', 'Métricas, tempos e curvas'],
  ['interpretacao', 'Importância e segmentos'], ['referencias', 'Limites e referências'],
] as const;

export const content: Slide[] = [
  s('capa', act1, 'O Desafio do Classificador Mestre', 'Antes que o cliente vá embora.', null,
    'Situar a pergunta do Grupo 01.', 'Abra perguntando como uma operadora poderia identificar clientes em risco de sair.',
    'A tarefa usa classificação binária em dados históricos.', 'Enunciado da P2 e notebook.',
    'Por que precisamos de um classificador?', 'Ainda será preciso medir a antecedência dos alertas.', 'Problema e índice.', { dark: true }),
  s('problema', act1, 'Quem vale a pena sinalizar para retenção?', 'Como a aprendizagem de máquina pode auxiliar uma operadora na identificação de clientes em risco de cancelamento?',
    <Columns items={[['Churn', 'Cancelamento observado no histórico. O alvo é Churn = Yes.'], ['Alerta', 'Uma classificação positiva coloca um perfil na fila de revisão.'], ['Ação de retenção', 'A eficácia depende do contato e da oferta, dados que precisariam ser medidos.']]} />,
    'Distinguir rótulo, alerta e intervenção.', 'Use a fila de retenção como exemplo de capacidade limitada.', 'O alvo é binário e positivo significa cancelamento.',
    'IBM Telco Customer Churn e notebook.', 'Qual é a variável-alvo?', 'O experimento mede classificação. A eficácia de uma intervenção exige avaliação própria.', 'Base original e matriz da floresta.'),
  s('base', act1, 'Mais de um quarto dos clientes cancelou', 'Composição da base original da IBM.',
    <><Stats items={[[n(b.base.n), 'clientes'], [n(b.base.yes), 'cancelamentos', pct(b.base.rate) + ' da base', 'churn'], [n(b.base.no), 'permanências', pct(1-b.base.rate) + ' da base']]} />
    <Bars max={1} items={[{ label: 'Permanência', value: 1-b.base.rate, detail: pct(1-b.base.rate), tone: 'stay' }, { label: 'Cancelamento', value: b.base.rate, detail: pct(b.base.rate) }]} /></>,
    'Dimensionar o desequilíbrio.', 'Divida 1.869 pelo total de 7.043 para chegar à taxa.', 'Cada linha representa um cliente da base amostral.',
    'auditoria.json, splits.base.', 'A taxa é mensal?', 'Refere-se à composição observada da base. O período de previsão não foi informado.', 'Baseline majoritário.'),
  s('contrato', act2, 'Contratos mensais têm a maior taxa de churn', 'Taxa dentro de cada modalidade de contrato no treino.',
    <Bars items={[rate('Contract','Month-to-month','Mensal'),rate('Contract','One year','Anual'),rate('Contract','Two year','Bienal')]} />,
    'Comparar churn dentro de cada contrato.', 'Leia a taxa e seu denominador. No mensal foram 1.159 de 2.704.',
    'A taxa do segmento usa todos os clientes do segmento.', 'eda_taxas_treino.csv, Contract.',
    'Qual a diferença entre taxa e participação no total de churn?', 'Alterar o contrato pode ter efeitos diferentes dos sugeridos por uma associação bruta.', 'Tempo de relacionamento e erros por contrato.'),
  s('tenure', act2, 'O churn é maior nos primeiros meses', 'Taxa por faixa de relacionamento no treino.',
    <Bars items={['0–6','7–12','13–24','25–48','49–72'].map(g=>rate('Faixa de tenure',g,g + ' meses'))} />,
    'Mostrar o gradiente por tempo de relacionamento.', 'Compare as primeiras e as últimas faixas e leia seus denominadores.',
    'Faixas agregam clientes em um retrato histórico.', 'eda_taxas_treino.csv, Faixa de tenure.',
    'Isso mede a chance de cancelar no próximo mês?', 'Não há dados longitudinais para calcular o risco ao longo de janelas futuras.', 'Limites para o piloto.'),
  s('servicos', act2, 'Clientes sem suporte cancelaram mais', 'Comparação entre clientes que tinham acesso à internet, no treino.',
    <><Bars items={[rate('TechSupport','No','Sem suporte'),rate('TechSupport','Yes','Com suporte'),rate('OnlineSecurity','No','Sem segurança'),rate('OnlineSecurity','Yes','Com segurança')]} />
    {caps('Contratos, preços e serviços podem variar juntos.')}</>,
    'Apresentar associação com serviços adicionais.', 'Use suporte como exemplo e indique que segurança mostra padrão semelhante.',
    'A categoria sem internet foi excluída desta comparação entre assinantes.', 'eda_taxas_treino.csv, TechSupport e OnlineSecurity.',
    'Oferecer suporte reduziria o churn?', 'Seria necessária evidência causal. Perfil e contrato podem confundir a associação.', 'Heatmap e importância por permutação.'),
  s('dados', act3, 'Preservamos os clientes e excluímos o ID', 'A preparação trata ausências e diferenças de escala dentro do pipeline.',
    <Columns items={[['Cobrança acumulada', n(evidence.audit.missing_total_charges) + ' campos vazios, todos com zero mês. Para esses casos, o pipeline usa saldo inicial zero.'], ['Variáveis de entrada', 'Retiramos customerID. Codificamos categorias e padronizamos numéricas para KNN, logística e SVM.'], ['Candidatos a outliers', 'IQR de 1,5 nas três numéricas do treino. Zero candidatos no conjunto agregado.']]} />,
    'Explicar os tratamentos aplicados.', 'Diferencie saldo zero justificado e a mediana para futuras ausências nos demais perfis.',
    'Imputadores, encoder e scaler aprendem dentro de cada fold.', 'auditoria.json, eda_iqr_treino.csv e src/preprocessing.py.',
    'Por que retirar o identificador? E se aparecer nível novo?', 'Não force escala em todo modelo. O IQR global e os boxplots por classe têm limites diferentes.', 'Pré-processamento por algoritmo.'),
  s('protocolo', act3, 'Separamos o teste antes da busca', 'Divisão 70/30 estratificada por Churn, com semente 42.',
    <><Stats items={[[n(b.train.n), 'clientes no treino', 'Cinco folds estratificados'],[n(b.test.n), 'clientes no teste', 'Avaliação após a seleção']]} />
    <Columns items={[['Cada fold', 'Ajusta transformações e estimador no subtreino. Avalia o F1 positivo na validação.'],['Após a busca', 'Reajusta a melhor configuração por algoritmo no treino completo e avalia no mesmo teste.']]} /></>,
    'Mostrar onde cada configuração é ajustada e avaliada.', 'Siga da divisão até a comparação final.',
    'GridSearchCV usa F1 positivo. Protocolo preserva a prevalência e testa pesos balanceados.', 'protocolo.json, selecao.json e notebook.',
    'Por que o desvio entre folds não é intervalo de confiança?', 'A CV guia a escolha e pode ser otimista. O teste continua separado.', 'Validação cruzada e diagnóstico de sobreajuste.'),
  s('algoritmos', act3, 'Seis algoritmos enfrentam o mesmo problema', 'Além dos seis classificadores, avaliamos uma regra que sempre prevê a classe mais frequente.',
    <Columns items={[['Vizinhança e escore', 'KNN usa proximidade. Regressão Logística combina atributos em um escore linear.'],['Árvore e ensemble', 'Árvore de Decisão aplica regras. Random Forest agrega muitas árvores.'],['Margem e distribuições', 'SVM aprende uma margem. Gaussian Naive Bayes combina verossimilhanças por classe.']]} />,
    'Dar o mapa conceitual dos candidatos.', 'Associe um mecanismo a cada família usando uma frase.',
    'SVM teve dois kernels na busca; o RBF representa a família no teste.', 'Notebook e melhores_parametros.json.',
    'Qual modelo usa independência condicional?', 'Baseline é a referência, e as famílias foram comparadas com o mesmo protocolo.', 'Apêndice de algoritmos.'),
  s('baseline', act3, 'O baseline acertou 73,45% e perdeu todo o churn', 'Teste reservado. A regra majoritária classificou todos os clientes como permanência.',
    <><Stats items={[[pct(dummy.accuracy), 'acurácia'],[n(dummy.tp), 'cancelamentos identificados'],[n(dummy.fn), 'cancelamentos sem alerta', 'Recall e F1 positivos iguais a zero', 'churn']]} />
    {flag('A escolha do modelo usa F1 da classe de cancelamento.')}</>,
    'Justificar F1 antes dos resultados.', 'A regra acerta todos os que ficam e erra todos os que saem.',
    'Sem previsões positivas, a precisão é indefinida e recebe zero por convenção.', 'metricas.csv, dummy.',
    'Por que a acurácia sozinha engana?', 'Desbalanceamento não torna a acurácia inútil. Ela responde ao acerto global.', 'Definições de métricas e comparação.'),
  s('metricas', act3, 'O F1 exige precisão e recall', 'A classe positiva representa os cancelamentos.',
    <><Columns items={[['Precisão', 'VP ÷ (VP + FP). Entre todos os alertas, quantos eram cancelamentos?'],['Recall', 'VP ÷ (VP + FN). Entre todos os cancelamentos, quantos receberam alerta?'],['F1', '2VP ÷ (2VP + FP + FN). Média harmônica entre precisão e recall.']]} />
    {caps('Acurácia é o acerto global. ROC-AUC e AP avaliam a ordenação dos scores.')}</>,
    'Definir por que a métrica escolhida serve à pergunta.', 'Faça a distinção pelos dois denominadores.',
    'F1 privilegia a classe positiva e ignora VN. A AUC ROC compara ranking entre positivos e negativos.', 'Notebook e documentação scikit-learn.',
    'Por que não maximizar recall sozinho?', 'Recall alto pode vir com um volume excessivo de falsos alertas.', 'Matriz da floresta e curvas.'),
  s('comparacao', act4, 'A floresta liderou pelo F1 predefinido', 'F1 em CV e métricas no teste comum. Valores entre zero e um.',
    <Table compact header={['Modelo','F1 CV','Acurácia','Precisão','Recall','F1 teste']} rows={selectedRows(['cv_f1_mean',...modelColumns])} />,
    'Mostrar os sete resultados lado a lado.', 'Leia primeiro F1 CV, depois a coluna de teste da mesma linha.',
    'A configuração por família foi escolhida antes de consultar o teste.', 'metricas.csv e selecao.json.',
    'O teste poderia mudar a seleção acadêmica?', 'Uma diferença numérica pequena não estabelece superioridade estatística.', 'Vencedores por métrica e tabela completa.'),
  s('vencedores', act4, 'Cada métrica favorece um classificador', 'Vencedores observados no teste.',
    <><Stats items={[[pct(get('knn').accuracy), 'KNN', 'Maior acurácia e precisão'],[pct(get('naive_bayes').recall), 'GaussianNB', 'Maior recall', 'churn'],[d(lr.roc_auc), 'Logística', 'Maior ROC-AUC'],[d(rf.f1), 'Random Forest', 'Maior F1']]} />
    {caps('O KNN teve precisão de ' + pct(get('knn').precision) + '. A floresta também liderou em Average Precision.')}</>,
    'Reconhecer o trade-off entre critérios.', 'Use KNN e Naive Bayes como extremos de volumes de alertas.',
    'A maior ROC-AUC é um critério de ranking, enquanto F1 depende do ponto de decisão.', 'metricas.csv, seis algoritmos e baseline.',
    'Por que não escolher o maior recall?', 'Em aplicações com custo desigual ou fila restrita, pode ser adequado outro objetivo validado.', 'Diferenças operacionais e curvas.'),
  s('floresta', act4, 'A Random Forest foi selecionada na CV', 'Desempenho e configuração da floresta.',
    <><Stats items={[[d(rf.cv_f1_mean), 'F1 médio na CV', 'DP de ' + d(rf.cv_f1_std)],[d(rf.f1), 'F1 no teste'],[pct(rf.recall), 'recall no teste', 'Precisão de ' + pct(rf.precision)]]} />
    {caps('Acurácia de ' + pct(rf.accuracy) + '. A configuração final usa 100 árvores, folha mínima 5 e pesos balanceados.')}</>,
    'Apresentar a configuração selecionada.', 'Separe a escolha por CV do valor observado no teste.',
    'Agrega probabilidades das folhas das árvores; esse score nativo não passou por calibração.', 'selecao.json, metricas.csv e melhores_parametros.json.',
    'O que informa o desvio-padrão de 0,0203?', 'É dispersão entre folds, sem teste de superioridade.', 'Ensemble, comparação e sobreajuste.'),
  s('alertas', act5, 'O que significam os 815 alertas da floresta?', 'Matriz de confusão da Random Forest no teste.',
    <div className="cm-split"><Matrix tn={n(rf.tn)} fp={n(rf.fp)} fn={n(rf.fn)} tp={n(rf.tp)} /><Columns items={[
      [n(rf.tp + rf.fp) + ' alertas', n(rf.tp) + ' cancelamentos identificados e ' + n(rf.fp) + ' alertas falsos.'],
      [n(rf.fn) + ' cancelamentos sem alerta', 'Oportunidades possivelmente perdidas. Efeito da ação ainda desconhecido.'],
    ]} /></div>,
    'Traduzir todas as células em decisões de contato.', 'Comece pela coluna predita como cancelamento. Some VP e FP.',
    'As linhas são rótulos reais. As colunas são decisões do estimador.', 'matrizes_confusao.csv, random_forest.',
    'Quantos clientes deixaram de cancelar graças ao modelo?', '434 é o total identificado no teste. O efeito sobre cancelamentos exigiria medir a intervenção.', 'Custos e erro por contrato.'),
  s('logistica', act5, 'Floresta e logística trocam FP por FN', 'As métricas e contagens abaixo usam os mesmos clientes de teste, exceto o F1 de CV.',
    <><Table compact header={[...headings,'F1 CV ± DP']} rows={[{cells:perf(rf),highlight:true},{cells:perf(lr)}]} />
    <Table compact header={['Modelo','VN','FP','FN','VP']} rows={[rf,lr].map(m=>({cells:[m.label,n(m.tn),n(m.fp),n(m.fn),n(m.tp)]}))} />
    {flag(n(evidence.threshold[0]) + ' falsos positivos a menos e ' + n(evidence.threshold[1]) + ' falsos negativos a mais na floresta.')}</>,
    'Comparar consequências com o concorrente mais próximo.', 'Leia os dois deltas em contagens, pois ambos os modelos usaram o mesmo lote.',
    'A diferença de F1 de teste é ' + d(rf.f1-lr.f1) + '. A logística teve maior ROC-AUC.', 'metricas.csv e matrizes_confusao.csv.',
    'A logística é uma alternativa razoável?', 'A vantagem numérica no F1 não mede superioridade estatística.', 'Custos, veredito e regressão logística.'),
  s('sobreajuste', act5, 'A floresta ajustou melhor o treino', 'F1 por etapa e por modelo.',
    f('avaliacao_treino_cv_teste','Comparação do F1 de treino, validação cruzada e teste de todos os modelos'),
    'Mostrar sinal de sobreajuste sem descartar o resultado fora da amostra.', 'Compare 0,7434 no treino com 0,6339 na CV e 0,6308 no teste da floresta.',
    'A diferença treino menos CV foi ' + d(rf.train_f1-rf.cv_f1_mean) + ' na floresta, ante ' + d(lr.train_f1-lr.cv_f1_mean) + ' na logística.',
    'metricas.csv e figura da avaliação.', 'Random Forest não deveria evitar overfitting?', 'Agregar árvores reduz variância, mas a complexidade e os dados ainda importam.', 'Ensemble e validação adicional.'),
  s('erros', act5, 'A floresta perdeu 50 de 53 churns anuais', 'No teste, taxas condicionais ajudam a comparar grupos de tamanhos diferentes.',
    <><Stats items={[[n(annual.fn) + '/' + n(annual.actual_positive), 'FN em contratos anuais', pct(annual.fnr!) + ' dos cancelamentos anuais', 'churn'],
      [n(monthly.fp) + '/' + n(rf.fp), 'FP em contratos mensais', pct(monthly.fpr!) + ' das permanências mensais', 'fp']]} />
    {caps('Mensal: ' + n(monthly.fn) + '/' + n(monthly.actual_positive) + ' cancelamentos sem alerta. Bienal: ' + n(biennial.fn) + '/' + n(biennial.actual_positive) + ', com denominador pequeno.')}</>,
    'Contextualizar concentração e taxa de erro.', 'Compare os 50/53 anuais com 65/496 mensais. Os 370/381 já usam outro denominador, todos os falsos positivos.',
    'FNR condiciona ao churn real; FPR condiciona à permanência real.', 'erros_por_segmento.csv, Contract.',
    'Por que a floresta errou tanto nos anuais?', 'O padrão é observado. A raridade da classe no segmento é uma hipótese a investigar em novas coortes.', 'Taxas por contrato, intervalos e piloto.'),
  s('custos', act5, 'O equilíbrio de custo ocorre perto de 3,23', 'Simulação com as decisões fixas observadas no teste. Custo = FP × custoFP + FN × custoFN.',
    <><Stats items={[[n(evidence.threshold[0]) + '/' + n(evidence.threshold[1]) + ' ≈ ' + d(evidence.threshold[2],2),'Razão custoFN / custoFP']]}/>
    <Columns items={[['Abaixo de ' + d(evidence.threshold[2],2), 'A Random Forest tem menor custo simulado entre as duas.'],['Acima de ' + d(evidence.threshold[2],2), 'A Regressão Logística tem menor custo simulado entre as duas.']]} />
    {caps('Igualdade na razão exata 42/13. Os pesos são hipotéticos e o critério de seleção permanece F1 na CV.')}</>,
    'Derivar o ponto de equilíbrio para floresta e logística.', 'Iguale 381 + 127r a 423 + 114r para obter 13r = 42.',
    'Os custos são relativos, com custoFP unitário. Consideram apenas dois modelos neste slide.', 'matrizes_confusao.csv, custos_simulados.csv e cálculo 42/13.',
    'Qual modelo ganha a 5:1? E com capacidade para 100 contatos?', 'O cenário é retrospectivo e não estima lucro. Para 100 contatos, validar ranking e precisão no topo.', 'Dashboard de decisão.'),
  s('demo', act5, 'Dois perfis fictícios, duas decisões', 'Use o simulador do dashboard. A leitura abaixo também permite demonstrar o fluxo offline.',
    <><Stats items={evidence.demo.map(x => [d(x.score),x.label,x.class === 1 ? 'Classe 1 · Alerta' : 'Classe 0 · Permanência',x.class === 1 ? 'churn' : 'stay'])} />
    <Columns items={[[evidence.demo[0].label, '2 meses, mensal, fibra e sem suporte.'],[evidence.demo[1].label, '60 meses, bienal, DSL e com suporte.']]} />
    {caps('Scores nativos da Random Forest, sem calibração operacional. Perfis construídos para demonstração.')}</>,
    'Mostrar inferência real e dar alternativa offline.', 'Escolha os dois perfis no simulador, clique em classificar e compare a saída.',
    'O dashboard carrega arquivos joblib e usa predict sem treinar.', 'src/retention.py. Scores calculados com random_forest.joblib.',
    'Que fator causou esse alerta individual?', 'Em um exemplo isolado, só descrevemos o perfil, a saída e associações agregadas.', 'Apêndice de importância e veredito.'),
  s('veredito', act5, 'Recomendamos um piloto condicionado', 'A Random Forest liderou pelo F1 de validação. A Regressão Logística fica como referência operacional.',
    <Columns items={[['Validar o tempo', 'Fixar data de observação, horizonte e disponibilidade dos atributos.'],['Definir a fila de contato', 'Medir precisão no topo da lista, capacidade e custos reais.'],['Medir o efeito da ação', 'Comparar intervenções, acompanhar segmentos e revisar estabilidade em novas coortes.']]} />,
    'Concluir com critérios de prontidão.', 'Reforce a recomendação de teste prospectivo e a comparação com a logística.',
    'O experimento é transversal e usa uma única separação de teste.', 'Notebook, docs/resultados.md e erros_por_segmento.csv.',
    'O que ainda falta para produção?', 'É preciso medir antecedência, custo, capacidade e efeito de retenção.', 'Volte ao índice para perguntas.', {dark:true}),
  s('indice', tech, 'Índice para a arguição', 'Acesse qualquer tópico. O link Índice aparece no rodapé de cada slide.', null,
    'Oferecer navegação direta.', 'Localize a pergunta do professor nos atos ou no apêndice.',
    'Os atalhos levam à primeira página de cada assunto. Use as setas para páginas próximas.', 'Roteiro e ordem do deck.',
    'Onde estão curvas, parâmetros e tempos?', 'Consulte o assunto correspondente e retorne pelo rodapé.', 'Atos e apêndice.'),
  s('dicionario', tech, 'Dicionário de dados', 'Uma linha por cliente no CSV original. O modelo recebe 19 preditores.',
    <Columns items={[['Chaves e alvo', 'customerID identifica. Churn = Yes (1) e No (0) é a classe real.'], ['Numéricas e binárias', 'tenure, MonthlyCharges e TotalCharges. gender, SeniorCitizen, Partner, Dependents, PhoneService e PaperlessBilling.'], ['Nominais', 'MultipleLines, InternetService, OnlineSecurity, OnlineBackup, DeviceProtection, TechSupport, StreamingTV, StreamingMovies, Contract e PaymentMethod.']]} />,
    'Organizar o significado das colunas.', 'Mostre como um perfil percorre os três blocos de preditores.',
    'Atribuição de um tipo define a transformação. Identificador e alvo ficam fora de X.', 'eda_colunas.csv e src/preprocessing.py.',
    'SeniorCitizen é contínua?', 'É uma binária 0/1, mesmo armazenada como inteiro.', 'Qualidade e pipeline.'),
  s('qualidade', tech, 'Qualidade e campos ausentes', 'Inspeção inicial da base completa, antes da EDA do treino.',
    <><Stats items={[[n(evidence.audit.columns),'colunas'],[n(evidence.audit.duplicate_customer_ids_beyond_first),'IDs duplicados'],[n(evidence.audit.missing_total_charges),'TotalCharges vazios','Todos com tenure = 0','churn']]} />
    {caps(n(evidence.audit.exact_duplicate_rows_beyond_first) + ' duplicatas de linha completa. ' + n(evidence.audit.duplicate_feature_rows_beyond_first) + ' perfis repetidos além da primeira ocorrência, com IDs distintos. Nenhuma inconsistência de serviço sinalizada.')}</>,
    'Distinguir duplicata de cliente e perfil repetido.', 'Explique por que perfis iguais podem pertencer a pessoas diferentes.',
    'O SHA-256 do CSV foi verificado e o snapshot é fixado por commit.', 'auditoria.json, eda_colunas.csv e protocolo.json.',
    'Por que o TotalCharges não entrou como string?', 'O vazio vinha como espaço. A coluna foi convertida em valor numérico.', 'Dicionário e pipeline.'),
  s('correlacoes', tech, 'Correlações e suas limitações', 'Pearson no treino. Cada nível nominal mostrado foi representado por um indicador.',
    f('eda_correlacoes','Heatmap de correlações no conjunto de treinamento'),
    'Ler a coluna de churn no heatmap.', 'Compare contrato mensal, tenure e serviços. Os coeficientes são marginais.',
    'Há redundância entre indicadores de categorias mutuamente exclusivas ou de serviços indisponíveis.', 'eda_pearson_treino.csv.',
    'Uma correlação baixa exclui valor preditivo?', 'Pearson descreve associação linear e não implica causalidade.', 'Contratos e permutação.'),
  s('outliers', tech, 'Boxplots e candidatos a outlier', 'Regra global no treino. Limites Q1 − 1,5 IQR e Q3 + 1,5 IQR.',
    <>{f('eda_boxplots','Boxplots por classe para tenure e cobranças')}{caps('Resultado global: zero candidatos. Cada boxplot de classe tem seus próprios quartis.')}</>,
    'Explicar o uso e o limite do IQR.', 'A presença de um ponto fora de um boxplot por classe não contradiz o IQR do treino agregado.',
    'IQR é Q3 menos Q1; usamos somente tenure e as duas cobranças.', 'eda_iqr_treino.csv e eda_boxplots.svg.',
    'Por que não excluir uma cobrança alta?', 'Distância da distribuição pode refletir um cliente real.', 'Cobranças e pré-processamento.'),
  s('tratamento', tech, 'Pré-processamento por algoritmo', 'Modelo, transformações e parâmetros são ajustados juntos.',
    <Columns items={[['Em todos', 'Conversão de cobranças, regra de saldo inicial, imputação, binárias 0/1 e one-hot nas nominais. Matriz densa.'],['Com StandardScaler', 'KNN, Regressão Logística e SVM. Somente tenure, MonthlyCharges e TotalCharges são padronizadas.'],['Sem escalonamento', 'Árvore, Random Forest, GaussianNB e baseline. Os imputadores continuam dentro do pipeline.']]} />,
    'Relacionar transformação à família de modelos.', 'Compare distância euclidiana e divisões feitas por limiares em árvore.',
    'OneHotEncoder ignora níveis desconhecidos. Binárias têm código reservado. Mediana/moda são ajustadas no fold.', 'Pipeline em src/preprocessing.py e src/training.py.',
    'Onde ocorreria vazamento?', 'Ajustar a transformação antes da divisão ou dos folds transmitiria informação.', 'Validação cruzada.'),
  s('cv', tech, 'Validação cruzada em cinco folds', '4.930 clientes de treino. A validação se alterna entre cinco partes.',
    <><Stats items={[[n(b.train.n/5),'clientes por validação'],[n(4*b.train.n/5),'clientes por subtreino'],['42','semente fixa']]}/>
    <Columns items={[['Dentro de cada dobra', 'Ajuste do pipeline e avaliação de cada configuração.'],['Regra de decisão', 'Maior F1 médio positivo em CV. 90 configurações dos algoritmos e 1 regra de referência.']]} /></>,
    'Explicar a estrutura dos folds.', 'Cada cliente do treino serve de validação uma vez por candidato.',
    'Estratificação preserva proporções aproximadas. DP mede dispersão dos cinco escores.', 'protocolo.json e cv_*.csv.',
    'Para que o teste fica reservado?', 'Seu resultado não define escolha, hiperparâmetros ou limiar.', 'Protocolo e tempos.'),
  s('knn', tech, 'KNN melhorou com mais vizinhos na busca', 'Pesos uniformes e por distância foram comparados em cinco valores de K.',
    f('validacao_knn_svm','Influência de K no KNN e comparação dos kernels do SVM'),
    'Entender como o número de vizinhos afeta variância.', 'K pequeno reage mais a exemplos isolados. Neste grid, 31 vizinhos uniformes lideraram.',
    'A distância é calculada no espaço transformado com numéricas padronizadas.', 'cv_knn.csv e validacao_knn_svm.svg.',
    'K ótimo sempre será 31?', 'O resultado vale para a grade e a amostra do estudo.', 'Pré-processamento e SVM.'),
  s('regressao', tech, 'A logística aprende um escore linear', 'Na classificação, o escore linear passa pela função logística.',
    <Columns items={[['Mecanismo', 'Ajusta log-odds como soma ponderada. A sigmoide devolve um score na escala de 0 a 1.'],['Hiperparâmetros', 'C = 0,1 e pesos balanceados. C menor impõe regularização mais forte.'],['Resultado observado', 'F1 de teste ' + d(lr.f1) + ', ROC-AUC ' + d(lr.roc_auc) + ' e recall ' + pct(lr.recall) + '.']]} />,
    'Explicar o principal concorrente.', 'Interprete sinais dos coeficientes mantendo os demais atributos fixos.',
    'Escala afeta como a penalização trata as variáveis. Multicolinearidade limita a leitura por coeficiente.', 'cv_logistica.csv e metricas.csv.',
    'A sigmoide garante probabilidades calibradas?', 'A interpretação operacional depende de checagem de calibração fora do treino.', 'Comparação com a floresta.'),
  s('arvore', tech, 'A profundidade limita a árvore isolada', 'Regras de divisão formam regiões. Árvores muito profundas podem seguir ruído.',
    <Columns items={[['Decisão', 'Cada nó busca uma divisão que reduza impureza. A folha determina a classe.'],['Busca', 'Profundidade 5, folha mínima 1 e peso balanceado.'],['Efeito observado', 'F1 de ' + d(get('arvore').cv_f1_mean) + ' em CV e ' + d(get('arvore').f1) + ' no teste.']]} />,
    'Relacionar profundidade a sobreajuste.', 'Dê um exemplo de divisão por contrato e de regras cada vez mais específicas.',
    'Divisões monotônicas por limiar dispensam padronização das numéricas.', 'cv_arvore.csv e metricas.csv.',
    'max_depth menor sempre melhora?', 'Um limite muito baixo pode causar subajuste.', 'Floresta e diagnóstico.'),
  s('ensemble', tech, 'A floresta agrega 100 árvores', 'Bootstrap, sorteio de atributos e média das saídas das árvores.',
    <Columns items={[['Amostras', 'Cada árvore ajusta um conjunto reamostrado com reposição.'],['Diversidade', 'Um subconjunto de atributos é considerado em cada divisão.'],['Agregação', 'A floresta usa a média das estimativas das folhas. Folha mínima 5 e pesos balanceados.']]} />,
    'Explicar a construção da floresta.', 'A diversidade reduz a dependência entre erros das árvores. O resultado é a média das saídas.',
    'As árvores ainda podem aprender associações instáveis ou compartilhadas.', 'cv_random_forest.csv, melhores_parametros.json e scikit-learn.',
    'Por que ainda existe diferença treino–CV?', 'Reduzir variância não garante generalização nem impede sobreajuste.', 'Diagnóstico e importância.'),
  s('svm', tech, 'SVM Linear e RBF na mesma validação', 'Os kernels foram comparados com os mesmos folds e a mesma métrica.',
    <><Table header={['Kernel','Configurações','F1 CV ± DP']} rows={evidence.kernels.map(k=>({cells:[k.kernel.toUpperCase(),k.candidates,d(k.cv_f1_mean) + ' ± ' + d(k.cv_f1_std)],highlight:k.kernel==='rbf'}))}/>
    <Columns items={[['Linear', 'Busca uma fronteira linear no espaço transformado.'],['RBF', 'Modela semelhança local. Gamma afeta a extensão da influência de cada exemplo.']]} /></>,
    'Distinguir fronteira linear de radial.', 'A busca manteve RBF, C 0,1, gamma scale e peso balanceado.',
    'Os scores do SVM são margens orientadas à classe positiva.', 'cv_svm_kernels.csv e melhores_parametros.json.',
    'Qual é a leitura de uma margem igual a 0,8?', 'É um valor na escala do modelo, sem interpretação como 80% de risco.', 'Curvas e simulador.'),
  s('naive', tech, 'GaussianNB encontrou mais cancelamentos', 'Combina distribuições gaussianas por atributo e classe com a regra de Bayes.',
    <><Stats items={[[pct(get('naive_bayes').recall),'recall'],[n(get('naive_bayes').fp),'falsos positivos',undefined,'fp'],[d(get('naive_bayes').f1),'F1 de teste']]}/>
    {caps('var_smoothing = 10⁻¹² impede variâncias nulas. A independência condicional é uma aproximação.')}</>,
    'Mostrar o trade-off do maior recall.', 'O modelo marca mais clientes como positivos, o que pode aumentar FP.',
    'Independência condicional pode falhar para indicadores de um mesmo serviço. Isso é uma hipótese, não um diagnóstico causal.', 'cv_naive_bayes.csv e metricas.csv.',
    'Por que não escolher o maior recall?', 'O critério predefinido combina recall e precisão pelo F1.', 'Vencedores por métrica.'),
  s('parametros', tech, 'Hiperparâmetros selecionados', 'Melhor configuração por família pelo F1 médio em CV.',
    <Table compact header={['Modelo','Configuração de busca selecionada','Candidatos']} rows={evidence.metrics.map(m=>({
      cells:[m.label,Object.entries(evidence.parameters[m.model as keyof typeof evidence.parameters]).map(([key,value])=>key + '=' + (value ?? 'None')).join(' · '),m.candidates],
      highlight:m.model==='random_forest',
    }))} />,
    'Oferecer uma consulta rápida à grade.', 'Mostre o parâmetro que o professor perguntar e relacione ao funcionamento.',
    'Os quatro modelos compatíveis selecionaram class_weight balanceado.', 'melhores_parametros.json e cv_*.csv.',
    'A classe minoritária foi reamostrada?', 'A prevalência foi preservada. Pesos mudam a contribuição dos exemplos no algoritmo.', 'Validação e laboratórios.'),
  s('metricas-completas', tech, 'Todas as métricas do teste', 'O desvio-padrão é da CV. As métricas de desempenho são do teste.',
    <Table compact header={['Modelo','F1 CV','DP CV','Acur.','Precisão','Recall','F1','Acur. bal.','ROC-AUC','AP']} rows={selectedRows(['cv_f1_mean','cv_f1_std','accuracy','precision','recall','f1','balanced_accuracy','roc_auc','average_precision'])} />,
    'Permitir conferência direta dos resultados.', 'Leia a coluna pedida e enuncie o conjunto e a classe.',
    'AP sumariza precisão ao longo do recall. Acurácia balanceada é a média das duas sensibilidades.', 'metricas.csv.',
    'ROC-AUC e AP podem divergir?', 'As métricas ponderam aspectos diferentes do ranking.', 'Tempos e curvas ROC/PR.'),
  s('tempos', tech, 'Busca, ajuste final e inferência', 'Segundos medidos no ambiente do experimento. Inferência no lote completo de teste.',
    <Table compact header={['Modelo','Busca (s)','Ajuste final (s)','Inferência (s)']} rows={selectedRows(['search_seconds','fit_seconds','predict_seconds'])} />,
    'Separar os três tempos.', 'Busca contém múltiplos ajustes. Inferência é a mediana de cinco predições do lote.',
    'Baseline tem busca zero e seu tempo de avaliação em CV está registrado em separado.', 'metricas.csv e protocolo.json.',
    'Esses tempos valem para produção?', 'Hardware, concorrência e tamanho de lote alteram os tempos.', 'Métricas e decisão empresarial.'),
  s('matrizes', tech, 'Matrizes dos seis classificadores', 'Contagens no teste comum. Linhas reais, colunas preditas.',
    f('matrizes_seis_modelos','Painel de matrizes dos seis algoritmos no teste'),
    'Permitir comparar os tipos de erro.', 'Mostre a mesma célula para dois modelos e compare as contagens.',
    'O baseline está no slide da armadilha da acurácia e nos artefatos.', 'matrizes_confusao.csv e matrizes_seis_modelos.svg.',
    'Qual modelo tem menos FN?', 'Entre os seis, GaussianNB tem 89, com 578 FP.', 'Random Forest e custo.'),
  s('curvas', tech, 'Curvas ROC e Precision–Recall', 'Avaliam diferentes limiares de decisão no conjunto de teste.',
    f('avaliacao_roc_pr','Curvas ROC e PR dos modelos e baseline no teste'),
    'Explicar ranking e limiares.', 'Na ROC compare TPR e FPR. Na PR compare precisão e recall e localize a prevalência na linha de referência.',
    'SVM usa margem. Os demais usam score nativo. Os rankings observados podem variar em outras coortes.', 'curvas_teste.csv e metricas.csv.',
    'ROC-AUC alta garante F1 maior?', 'F1 depende de um limiar, enquanto a AUC mede ordenação.', 'Métricas e pesos de custo.'),
  s('interpretacao', tech, 'Contrato foi o atributo mais influente', 'Queda média no F1 da floresta após permutar cada variável no teste.',
    f('avaliacao_importancia','Importância por permutação para a Random Forest'),
    'Interpretar dependência preditiva agregada.', 'A queda de F1 para contrato foi de cerca de 0,1100. Depois vêm tipo de internet e tenure.',
    'Oito repetições por atributo. Variáveis correlacionadas podem compartilhar a informação.', 'importancia_permutacao.csv.',
    'Essa importância explica um cliente individualmente?', 'A medida é global e não demonstra impacto causal.', 'Heatmap, demo e segmentos.'),
  s('segmentos', tech, 'Denominadores e incerteza por contrato', 'O teste indica diferenças grandes de erro entre modalidades.',
    <Table header={['Contrato','FN / churn','FNR','Wilson 95% (FNR)','FP / permanências']} rows={[['Mensal',monthly],['Anual',annual],['Bienal',biennial]].map(([label,row])=>{
      const a = row as typeof monthly;
      return { cells:[String(label),n(a.fn)+' / '+n(a.actual_positive),pct(a.fnr!),pct(a.fnr_ci95_low!)+' a '+pct(a.fnr_ci95_high!),n(a.fp)+' / '+n(a.actual_negative)] };
    })} />,
    'Interpretar intervalos e taxas condicionais.', 'No bienal, destaque os 12 positivos e o intervalo largo.', 'Os intervalos de Wilson são descritivos, sem ajuste por comparações múltiplas.',
    'erros_por_segmento.csv.', 'Podemos ajustar o modelo para anuais com o próprio teste?', 'Use o diagnóstico para propor uma validação independente.', 'Onde o modelo falha e próximos passos.'),
  s('referencias', tech, 'Limites e referências', 'Os resultados descrevem a avaliação de uma base histórica.',
    <><Columns items={[['Validação externa', 'Observar coortes no tempo e verificar a disponibilidade de cada variável antes da janela do churn.'],
      ['Efeito e custos', 'Medir a capacidade de contato, o impacto incremental da retenção e a calibração dos scores.'],
      ['Evidências', 'IBM Telco Customer Churn, notebook executado da P2, documentação Scikit-learn e material de arguição do Grupo 01.']]} />
    <p className="cm-link"><a href="https://github.com/IBM/telco-customer-churn-on-icp4d" target="_blank" rel="noreferrer">Repositório da IBM</a>　 <a href="https://scikit-learn.org/stable/modules/model_evaluation.html" target="_blank" rel="noreferrer">Documentação de avaliação</a></p></>,
    'Encerrar com fontes verificáveis e limitações.', 'Reforce que antecedência de alerta e efeito de intervenção continuam por demonstrar.',
    'Teste aleatório independente mede desempenho nesta base. A CV foi usada na busca.', 'IBM, scikit-learn, notebook da P2 e docs/resultados.md.',
    'Como testar a antecedência?', 'Fixar data de corte, horizonte e coortes de teste posteriores.', 'Veredito e índice.'),
];

export const deckPage = (id: string) => content.findIndex(item=>item.id===id)+1;
