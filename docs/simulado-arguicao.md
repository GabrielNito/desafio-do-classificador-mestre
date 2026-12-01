# Simulado de arguição

Este simulado tem sete perguntas do roteiro e 30 adicionais, divididas por dificuldade. Cubra a resposta, fale por até 30 segundos e compare com a fundamentação. Peça que outra pessoa exija um número, o conjunto de origem e uma limitação.

## Sete perguntas do roteiro do professor

### 1. Por que a acurácia pode ser enganosa em um dataset altamente desbalanceado?

- **Resposta oral.** O acerto da classe majoritária pode esconder todos os erros da minoria.
- **Fundamentação.** Acurácia usa o total de acertos. Se prevalência positiva for baixa, VN domina o numerador.
- **Exemplo.** O baseline acertou 1.552 permanências e perdeu 561 churns. Acurácia 73,45%, recall zero.
- **Evite.** Interpretar 73,45% como capacidade de identificar churn.

### 2. Como a ausência de normalização ou padronização afeta as distâncias calculadas pelo KNN?

- **Resposta oral.** Atributos com grande escala dominam a vizinhança.
- **Fundamentação.** Na distância euclidiana, cada diferença entra ao quadrado. O StandardScaler estima média e desvio no subtreino.
- **Exemplo.** Uma diferença de 1.000 em TotalCharges teria muito mais peso bruto que 12 meses.
- **Evite.** Ajustar o scaler antes da separação ou afirmar que todo algoritmo exige escala.

### 3. Como max_depth ajuda a controlar o overfitting em uma árvore de decisão?

- **Resposta oral.** Limita quantas divisões a árvore pode empilhar.
- **Fundamentação.** Árvores profundas fragmentam o treino. Menor profundidade reduz capacidade e pode aumentar viés.
- **Exemplo.** A busca selecionou profundidade 5 e o F1 saiu de 0,6289 no treino para 0,6174 na CV.
- **Evite.** Confundir profundidade máxima com quantidade de árvores ou prometer generalização.

### 4. Por que Random Forest costuma ser mais robusto a ruídos do que uma árvore isolada?

- **Resposta oral.** Combina árvores diferentes e reduz parte da variância.
- **Fundamentação.** Bootstrap e subconjuntos de atributos tornam os erros individuais menos dependentes. A média amortiza instabilidade.
- **Exemplo.** Floresta F1 0,6308 e árvore 0,5940 no teste, embora a floresta tenha gap treino–CV de 0,1095.
- **Evite.** Dizer que uma floresta nunca sobreajusta.

### 5. Qual erro é mais prejudicial no contexto de churn: falso positivo ou falso negativo?

- **Resposta oral.** Depende do custo e da chance de recuperar o cliente.
- **Fundamentação.** FN perde uma oportunidade. FP consome contato ou incentivo e pode gerar atrito.
- **Exemplo.** Entre floresta e logística, o custo simulado empata em FN/FP = 42/13.
- **Evite.** Pressupor que todo churn sinalizado seria evitado ou que FN tem custo conhecido.

### 6. O que o F1-Score mostra que a acurácia não consegue mostrar?

- **Resposta oral.** Equilibra precisão e recall da classe positiva.
- **Fundamentação.** F1 = 2VP/(2VP+FP+FN). VN fica de fora.
- **Exemplo.** KNN teve maior acurácia, mas F1 de 0,5966 diante de 0,6308 da floresta.
- **Evite.** Confundir F1 com acurácia balanceada ou com precisão.

### 7. Considerando a Navalha de Ockham, qual modelo recomendar entre uma Regressão Logística com 92% de acurácia e um SVM com 93%?

- **Resposta oral.** Preferiria a logística se o ponto percentual não tiver impacto comprovado na métrica relevante.
- **Fundamentação.** Verifique a mesma coorte, ganho reproduzível, custos, interpretabilidade e efeito nos erros.
- **Exemplo.** A logística deste projeto tem F1 CV de 0,6287 frente a 0,6213 do SVM, sob outro critério e outras pontuações.
- **Evite.** Assumir que 92% e 93% vieram deste experimento ou escolher só pela acurácia.

## Perguntas básicas

### 8. O que é churn?

- **Resposta oral.** É o cancelamento observado.
- **Fundamentação.** Na tarefa binária, o rótulo Yes vale 1.
- **Exemplo.** 1.869 de 7.043 cancelaram.
- **Evite.** Confundir cancelamento com um alerta predito.

### 9. O que são features e target?

- **Resposta oral.** Features entram. Target é a resposta real.
- **Fundamentação.** Um modelo aprende uma função de atributos para classe.
- **Exemplo.** 19 preditores e Churn como alvo. customerID fica fora.
- **Evite.** Usar o alvo nas entradas.

### 10. Quantos clientes foram usados em cada etapa?

- **Resposta oral.** 4.930 no treino e 2.113 no teste.
- **Fundamentação.** A divisão foi estratificada e reproduzível com semente 42.
- **Exemplo.** 1.308 churns no treino e 561 no teste.
- **Evite.** Apresentar 7.043 como volume de treino.

### 11. Por que separar treino e teste?

- **Resposta oral.** Para avaliar em clientes reservados.
- **Fundamentação.** A escolha usa CV no treino. O teste fica para a avaliação final.
- **Exemplo.** A floresta foi selecionada com 0,6339 em CV.
- **Evite.** Usar o teste para mudar a seleção.

### 12. O que significa estratificação?

- **Resposta oral.** Preserva aproximadamente a proporção de classes.
- **Fundamentação.** O sorteio é feito levando em conta o rótulo.
- **Exemplo.** 26,53% no treino e 26,55% no teste.
- **Evite.** Dizer que igualamos o tamanho das classes.

### 13. Como os vazios de TotalCharges foram tratados?

- **Resposta oral.** Saldo zero nos 11 casos de tenure zero.
- **Fundamentação.** Campos com espaço viraram ausentes. A regra de domínio antecede a mediana aprendida no fold.
- **Exemplo.** Falhas fora de tenure zero receberiam a mediana do subtreino.
- **Evite.** Imputar toda cobrança vazia com zero sem verificar contexto.

### 14. Por que excluir customerID?

- **Resposta oral.** Ele identifica registros.
- **Fundamentação.** Um código único introduz dimensionalidade e pode favorecer memorização.
- **Exemplo.** O dataset preserva a chave para auditoria, fora das 19 entradas.
- **Evite.** Afirmar que removemos uma linha por cliente.

### 15. O que o one-hot faz?

- **Resposta oral.** Cria indicadores de níveis nominais.
- **Fundamentação.** Categorias sem ordem passam a ter colunas sem hierarquia artificial.
- **Exemplo.** Contrato mensal, anual e bienal têm indicadores separados.
- **Evite.** Codificar modalidade como 1, 2 e 3 e impor distâncias arbitrárias.

### 16. O que a EDA demonstrou sobre suporte?

- **Resposta oral.** Uma associação no treino.
- **Fundamentação.** Comparamos taxas dentro dos grupos. Há confundidores possíveis.
- **Exemplo.** Em clientes com internet, 41,93% sem suporte e 15,37% com suporte.
- **Evite.** Dizer que contratar suporte causa a diferença.

### 17. O IQR encontrou outliers?

- **Resposta oral.** Zero candidatos pela regra no treino agregado.
- **Fundamentação.** Usamos os quartis das três numéricas e limites de 1,5 IQR.
- **Exemplo.** Os boxplots por classe podem marcar pontos com outros quartis.
- **Evite.** Confundir as populações do IQR e dos boxplots.

## Perguntas intermediárias

### 18. Onde o pipeline impede vazamento?

- **Resposta oral.** Em cada ajuste por fold.
- **Fundamentação.** Encoder, imputador e scaler aprendem somente no subtreino.
- **Exemplo.** O teste recebe transformações já ajustadas no treino completo.
- **Evite.** Ajustar uma vez no dataset todo e depois fazer CV.

### 19. O que a validação cruzada realmente estima?

- **Resposta oral.** Desempenho em partições internas de desenvolvimento.
- **Fundamentação.** A escolha do melhor candidato induz possível otimismo.
- **Exemplo.** F1 médio da floresta 0,6339, DP 0,0203.
- **Evite.** Ler o DP entre folds como intervalo de confiança.

### 20. Por que usamos class_weight=balanced?

- **Resposta oral.** Para aumentar o peso dos exemplos da classe rara.
- **Fundamentação.** No ajuste, o peso é inversamente relacionado à frequência. Mantivemos a prevalência.
- **Exemplo.** Os quatro modelos compatíveis preferiram a configuração ponderada em CV.
- **Evite.** Confundir peso de classe com reamostragem.

### 21. Por que não escolher KNN com maior acurácia?

- **Resposta oral.** Seu F1 ficou abaixo e ele perdeu mais churns.
- **Fundamentação.** Nosso critério foi F1 positivo médio na CV.
- **Exemplo.** 78,94% de acurácia, mas 232 FN e F1 de teste 0,5966.
- **Evite.** Dizer que KNN foi pior em todas as métricas.

### 22. Por que não escolher Naive Bayes com maior recall?

- **Resposta oral.** O aumento de cobertura veio com muitos FP.
- **Fundamentação.** F1 pune baixa precisão. A fila de contato tem capacidade finita.
- **Exemplo.** 84,14% de recall, 578 FP e precisão 44,95%.
- **Evite.** Tratar todos os alertas como cancelamentos reais.

### 23. Por que manter a floresta se a logística tem maior ROC-AUC?

- **Resposta oral.** O critério predefinido foi F1 em CV.
- **Fundamentação.** AUC resume ranking sobre limiares. F1 mede um ponto de operação.
- **Exemplo.** ROC-AUC da logística 0,8436 e F1 CV da floresta 0,6339.
- **Evite.** Trocar critério depois de ler o teste.

### 24. O que C e gamma controlam no SVM?

- **Resposta oral.** C penaliza violações, gamma define a escala de influência no RBF.
- **Fundamentação.** Gamma alto torna a similaridade mais localizada. C baixo tolera mais violações.
- **Exemplo.** RBF venceu com C=0,1 e gamma=scale.
- **Evite.** Atribuir gamma ao melhor kernel linear.

### 25. O que significa independência condicional no GaussianNB?

- **Resposta oral.** As features são tratadas como independentes dada a classe.
- **Fundamentação.** O modelo multiplica verossimilhanças individuais por classe.
- **Exemplo.** Indicadores de internet e suporte podem violar a hipótese.
- **Evite.** Dizer que a EDA provou a causa do desempenho do modelo.

### 26. Como separam os tempos de execução?

- **Resposta oral.** Busca, ajuste final e predição medem tarefas distintas.
- **Fundamentação.** A busca inclui candidatos e folds. A predição usa mediana de cinco chamadas no lote.
- **Exemplo.** Floresta: 43,959 s, 0,3591 s e 0,0323 s.
- **Evite.** Chamar 43,959 s de latência por cliente.

### 27. O que AP mede e qual sua referência?

- **Resposta oral.** Resume precisão conforme o recall cresce.
- **Fundamentação.** Pondera precisão pelos incrementos de recall. Um score constante tem AP igual à prevalência.
- **Exemplo.** AP da floresta 0,6465, baseline 0,2655.
- **Evite.** Calcular AP a partir de uma matriz única.

## Perguntas desafiadoras

### 28. Random Forest não deveria evitar overfitting?

- **Resposta oral.** Reduz variância de árvores individuais, com risco de sobreajuste ainda presente.
- **Fundamentação.** Árvores correlacionadas podem aprender ruído ou associações particulares da amostra.
- **Exemplo.** F1 0,7434 no treino, 0,6339 em CV e 0,6308 no teste.
- **Evite.** Tratar todo ganho no treino como evidência de fraude ou invalidar o teste.

### 29. Por que não podemos interpretar todo score como probabilidade real?

- **Resposta oral.** Score serve para ordenar, e calibração exige validação própria.
- **Fundamentação.** SVM usa margem. Scores nativos dos demais podem estar mal calibrados, em especial sob pesos.
- **Exemplo.** 0,9307 da floresta no perfil fictício recente é score nativo.
- **Evite.** Anunciar 93,07% de chance real de churn.

### 30. Como sabemos que o modelo antecipa um cancelamento?

- **Resposta oral.** A antecedência não pôde ser medida neste desenho.
- **Fundamentação.** Precisamos de data de observação, horizonte futuro e disponibilidade de atributos na data de corte.
- **Exemplo.** O teste aleatório separa clientes e não registra uma linha temporal de previsão.
- **Evite.** Confundir teste reservado com teste prospectivo.

### 31. Por que a floresta errou tantos cancelamentos em contratos anuais?

- **Resposta oral.** Vimos o padrão e temos hipóteses para investigar.
- **Fundamentação.** Poucos positivos e associações por contrato podem levar a menos alertas nesse segmento.
- **Exemplo.** 50 FN de 53 positivos anuais. Mensal: 65 de 496.
- **Evite.** Declarar que sabemos a causa ou ajustar regras com a própria coorte de teste.

### 32. A diferença de F1 é suficiente para afirmar superioridade?

- **Resposta oral.** Ela é pequena e descritiva nesta avaliação.
- **Fundamentação.** Diferença observada depende da amostra. Uma análise pareada ou novas coortes quantificariam incerteza.
- **Exemplo.** 0,6308 frente a 0,6247 no teste.
- **Evite.** Tratar desvios entre folds como conclusão inferencial.

### 33. E se a empresa puder contatar apenas 100 clientes?

- **Resposta oral.** Validaria uma fila ordenada e mediria precisão@100 e recall@100.
- **Fundamentação.** Defina elegibilidade, horizonte e ranking em coorte separada. Meça valor incremental do contato.
- **Exemplo.** A floresta produziu 815 alertas no limiar atual, acima da capacidade hipotética.
- **Evite.** Tomar os primeiros 100 em ordem de arquivo ou tunar no teste.

### 34. Como se deriva o ponto de equilíbrio 3,23?

- **Resposta oral.** Igualando os custos das duas linhas de erro.
- **Fundamentação.** 381+127r = 423+114r, logo 13r=42.
- **Exemplo.** Abaixo do ponto, floresta. Acima, logística, entre as duas.
- **Evite.** Usar a razão aproximada como igualdade exata ou inventar reais monetários.

### 35. Por que 370/381 não é a taxa de FP mensal?

- **Resposta oral.** Divide por todos os FP, não pelas permanências mensais.
- **Fundamentação.** Uma taxa usa o denominador da classe real dentro do segmento.
- **Exemplo.** Mensais: 370/675, ou 54,81% entre os que ficaram nesse grupo.
- **Evite.** Misturar concentração de erros com taxa condicional.

### 36. Contrato tem a maior importância. É motivo individual ou causa?

- **Resposta oral.** É dependência agregada da floresta neste teste.
- **Fundamentação.** Permutamos o atributo e medimos a queda de F1. Correlatos podem compartilhar sinal.
- **Exemplo.** Contrato reduz F1 em média 0,1100 quando permutado.
- **Evite.** Explicar um cliente isolado pela importância global.

### 37. Como desenhar um piloto responsável?

- **Resposta oral.** Use uma coorte temporal e avalie a ação de retenção separadamente.
- **Fundamentação.** Defina janela, valide ranking/calibração, monitore erro por segmento e compare intervenção com controle.
- **Exemplo.** A logística é referência. Anuais e capacidade de contato merecem acompanhamento.
- **Evite.** Publicar diretamente ou medir sucesso apenas por cancelamentos sinalizados.

[Guia de estudos](guia-de-estudos.md) · [Roteiro](roteiro-apresentacao.md) · [Resultados](resultados.md)
