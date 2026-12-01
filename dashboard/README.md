# Churn Intelligence

Execute na raiz do projeto com o ambiente Python 3.14.5 e as versões do arquivo [requirements-entrega.txt](../requirements-entrega.txt).

~~~powershell
.\.venv\Scripts\python.exe -m streamlit run dashboard/app.py
~~~

O servidor informa o endereço local, normalmente [localhost:8501](http://localhost:8501). Os cinco painéis usam CSV, JSON e pipelines joblib inclusos. As páginas de exploração identificam base original ou treino. O laboratório usa o teste reservado para métricas e curvas e apresenta a CV separadamente.

No simulador, **Entrada recente em fibra** produz alerta com score nativo **0,9307** na Random Forest. **Contrato bienal estabelecido** produz permanência com score **0,0207**. Os adicionais incompatíveis são desabilitados e o pipeline de inferência valida os valores. O SVM apresenta margem de decisão. A demonstração usa perfis fictícios e scores sem calibração operacional.

A decisão de negócio compara a soma dos erros ponderados nessa avaliação. Para floresta e logística, o ponto de equilíbrio é 42/13. No laboratório, é possível escolher todos os modelos ou montar um subconjunto. O carregamento usa caches de dados e de recursos e não faz treinamento.

[Como demonstrar para a banca](../docs/roteiro-apresentacao.md) · [Esquema dos artefatos](../docs/artefatos.md)
