# Decisões técnicas

## Wordcount

- **Problema:** contar palavras dos títulos.
- **Escolha:** RDD com split, map, reduceByKey e ordenação por frequência decrescente e palavra crescente.
- **Alternativas consideradas:** Counter do Python e DataFrames.
- **Por que a escolha:** exercita as operações distribuídas solicitadas e produz saída determinística.
- **Limitações e riscos:** separação por espaços não normaliza pontuação, acentos ou flexões.
- **O que mudaria em outro cenário:** definir regras linguísticas antes de implementar tokenização mais elaborada.

## Stream

- **Problema:** contar eventos com Structured Streaming.
- **Escolha:** leitura de arquivos, agregação por event_type e trigger availableNow, com checkpoint temporário.
- **Alternativas consideradas:** processamento batch e fonte Kafka.
- **Por que a escolha:** permite execução finita e reproduzível com os arquivos fornecidos.
- **Limitações e riscos:** não demonstra operação contínua, eventos atrasados ou recuperação entre invocações; o checkpoint temporário não é persistente.
- **O que mudaria em outro cenário:** usar fonte contínua, checkpoint durável e política de tratamento de atrasos.

## NoSQL

- **Problema:** representar produtos como documentos e contar categorias.
- **Escolha:** normalização dos documentos JSON e contagem em memória.
- **Alternativas consideradas:** MongoDB e DynamoDB.
- **Por que a escolha:** mantém a execução local e offline sem serviço adicional.
- **Limitações e riscos:** não há banco NoSQL persistente; a execução não comprova consultas, índices ou disponibilidade de um SGBD.
- **O que mudaria em outro cenário:** persistir os documentos e escolher índices a partir dos padrões de acesso.

## RDD

- **Problema:** calcular receita de compras por usuário.
- **Escolha:** filtrar purchase e agregar valores Decimal com reduceByKey.
- **Alternativas consideradas:** float e agregação SQL.
- **Por que a escolha:** evita acumular erros de ponto flutuante em valores monetários e exercita RDDs.
- **Limitações e riscos:** a entrada precisa respeitar o contrato e a etapa local não implementa quarentena.
- **O que mudaria em outro cenário:** validar os registros antes da agregação e monitorar distribuição desigual de chaves.

## SQL

- **Problema:** relacionar compras e categorias dos produtos.
- **Escolha:** Spark SQL sobre Parquet, com join por product_id e soma em DECIMAL.
- **Alternativas consideradas:** agregação em Python e API de DataFrames.
- **Por que a escolha:** expressa diretamente a regra de negócio e permite leitura colunar.
- **Limitações e riscos:** um inner join exclui referências sem produto correspondente; produtos duplicados podem multiplicar valores.
- **O que mudaria em outro cenário:** aplicar previamente as regras de qualidade e integridade da camada silver.

## ML

- **Problema:** prever a variável converteu.
- **Escolha:** DecisionTreeClassifier, divisão treino/teste de 70/30 e random_state 42.
- **Alternativas consideradas:** regressão logística e classificador majoritário.
- **Por que a escolha:** modelo simples e reproduzível; event_type_idx foi excluído para evitar vazamento direto do alvo.
- **Limitações e riscos:** acurácia isolada não demonstra utilidade; o desbalanceamento pode favorecer um classificador trivial. Não houve validação temporal ou ajuste sistemático de hiperparâmetros.
- **O que mudaria em outro cenário:** medir baseline, precisão, recall, F1, matriz de confusão e desempenho por período antes de considerar uso real.

## NLP

- **Problema:** classificar o sentimento dos textos de avaliações.
- **Escolha:** contagem de termos em léxicos positivos e negativos; empate recebe neu.
- **Alternativas consideradas:** modelo supervisionado e modelo de linguagem.
- **Por que a escolha:** abordagem transparente, determinística e executável offline.
- **Limitações e riscos:** não interpreta contexto, ironia ou negação composta. A classificação não equivale à nota rating nem a uma avaliação humana validada.
- **O que mudaria em outro cenário:** avaliar uma amostra rotulada e comparar modelos com métricas por classe.

## DW

- **Problema:** produzir o ranking de receita por categoria.
- **Escolha:** ordenar receita decrescente, desempatar por categoria e atribuir posições.
- **Alternativas consideradas:** ranking diretamente no Spark SQL.
- **Por que a escolha:** reutiliza a agregação e simplifica a saída exigida.
- **Limitações e riscos:** um ranking agregado não constitui, sozinho, um data warehouse dimensional.
- **O que mudaria em outro cenário:** manter fatos e dimensões com grão, chaves e histórico definidos.

## Visualização

- **Problema:** comunicar distribuição e concentração da receita.
- **Escolha:** barras por categoria e curva de participação acumulada.
- **Alternativas consideradas:** gráfico de pizza e dashboard interativo.
- **Por que a escolha:** barras facilitam comparação e a curva explicita concentração.
- **Limitações e riscos:** o percentual usa o total das categorias presentes no ranking; com mais de cinco categorias, não representa necessariamente toda a receita. Arredondamentos podem alterar o acumulado final.
- **O que mudaria em outro cenário:** incluir período, filtros e total completo como denominador.

## Pipeline integrado

- **Problema:** executar as etapas e consolidar resultados.
- **Escolha:** subprocessos sequenciais, caminhos absolutos e interrupção em caso de falha.
- **Alternativas consideradas:** executar todas as etapas no mesmo processo ou usar um orquestrador.
- **Por que a escolha:** isola sessões Spark e permite identificar a etapa que falhou.
- **Limitações e riscos:** inicialização repetida tem custo; não há retomada automática ou execução paralela.
- **O que mudaria em outro cenário:** usar orquestração com dependências, tentativas controladas e registros de execução.

## API

- **Problema:** consultar resultados já calculados por HTTP.
- **Escolha:** servidor da biblioteca padrão do Python, com dados carregados na inicialização.
- **Alternativas consideradas:** Flask, FastAPI e consulta direta a um banco.
- **Por que a escolha:** atende às consultas locais com poucas dependências.
- **Limitações e riscos:** os dados ficam desatualizados até reiniciar o servidor; não há autenticação, TLS ou estrutura de operação em produção.
- **O que mudaria em outro cenário:** adotar servidor apropriado, autenticação, atualização controlada e observabilidade.

# Nuvem AWS

## Alternativa ao recurso de bucket bloqueado

- **Problema:** após criar o bucket, o provider tentou consultar Object Lock e recebeu AccessDenied com negação explícita por SCP.
- **Escolha:** substituir o gerenciamento de aws_s3_bucket por terraform_data com comandos da AWS CLI para verificar/criar e remover o bucket.
- **Alternativas consideradas:** alterar a versão do provider ou solicitar mudança da política do laboratório.
- **Por que a escolha:** usa operações permitidas pelo laboratório sem alterar políticas ou permissões.
- **Limitações e riscos:** exige AWS CLI no caminho configurado; reduz a detecção declarativa de mudanças do bucket. A remoção usa --force e apaga os objetos.
- **O que mudaria em outro cenário:** usar o recurso nativo aws_s3_bucket em uma conta com as permissões necessárias.

## Camadas raw, silver e gold

- **Problema:** separar dados originais, dados tratados e resultados analíticos.
- **Escolha:** raw preserva os arquivos enviados; silver contém eventos e produtos tratados; gold contém receita por categoria e contagem de eventos.
- **Alternativas consideradas:** consultar diretamente raw ou criar uma única camada.
- **Por que a escolha:** permite rastrear a origem e separar qualidade de dados da regra analítica.
- **Limitações e riscos:** reviews e features permanecem na raw; não recebem transformação silver neste job. As escritas usam overwrite.
- **O que mudaria em outro cenário:** definir contratos para as outras bases, versionar entradas e adotar processamento incremental.

## Validação e quarentena

- **Problema:** impedir que registros inválidos afetem os agregados.
- **Escolha:** validar campos, valores, tipos de evento e referências; separar rejeitados com registro original e motivo; resolver duplicatas de forma determinística.
- **Alternativas consideradas:** descartar silenciosamente ou interromper toda a execução.
- **Por que a escolha:** conserva evidência dos problemas e permite processar os registros aceitos.
- **Limitações e riscos:** a regra de duplicatas não identifica a versão mais recente. Schemas incompatíveis podem interromper a leitura. Valores extremos exigem atenção ao limite do DECIMAL.
- **O que mudaria em outro cenário:** definir precedência por versão/data, limites monetários explícitos e indicadores de rejeição.

## Tabelas gold

- **Problema:** disponibilizar indicadores comparáveis ao pipeline local.
- **Escolha:** revenue_by_category e event_counts em Parquet.
- **Alternativas consideradas:** tabela detalhada única e agregação em todas as consultas.
- **Por que a escolha:** os resultados pequenos simplificam consultas e permitem conferência exata com a execução local.
- **Limitações e riscos:** os agregados não permitem investigar cada evento individualmente.
- **O que mudaria em outro cenário:** publicar também uma fato detalhada e dimensões apropriadas.

## Workers do Glue

- **Problema:** executar o ETL no Learner Lab com recursos limitados.
- **Escolha:** Glue 4.0, dois workers G.1X, sem novas tentativas automáticas e timeout de 20 minutos.
- **Alternativas consideradas:** mais workers ou outra classe de worker.
- **Por que a escolha:** a configuração executou a amostra e os cinco milhões de eventos; a execução em escala registrou 142 segundos.
- **Limitações e riscos:** uma execução não comprova configuração ótima; não foi realizado benchmark entre tamanhos de worker.
- **O que mudaria em outro cenário:** comparar custo, tempo e uso de recursos com volumes e distribuições representativos.

## Organização física comparada no Athena

- **Problema:** medir o efeito do formato na leitura.
- **Escolha:** comparar JSONL e Parquet em diretórios separados, com a mesma consulta e reutilização de resultados desativada.
- **Alternativas consideradas:** comparar particionamento ou diferentes compressões.
- **Por que a escolha:** permite verificar igualdade dos resultados e medir bytes lidos com dados equivalentes.
- **Limitações e riscos:** houve uma execução por formato. A comparação combina organização colunar, compressão e leitura seletiva de colunas; não isola cada fator.
- **O que mudaria em outro cenário:** repetir as medições e avaliar filtros e particionamento compatíveis com o uso real.
- **Evidência:** JSONL leu 653966625 bytes em 1883 ms; Parquet leu 12552187 bytes em 1516 ms. A redução de bytes lidos foi de 98,08%, com resultados iguais.

## Ambiente de execução

- Escolha: imagem python:3.10-slim-bookworm, com instalação do
  openjdk-17-jdk-headless e das dependências de requirements.txt.
- Justificativa: a imagem fornece Python 3.10, e o JDK 17 permite
  executar o Spark. A instalação pelo requirements.txt utiliza
  as versões de bibliotecas exigidas pelo enunciado.
- Configuração: os diretórios de usuário e de configuração do
  Matplotlib apontam para /tmp. O Spark utiliza o endereço local
  127.0.0.1 e o nome localhost.
- Limitações: a construção da imagem depende do acesso aos
  repositórios de pacotes. A tag da imagem não está fixada por
  digest, e os pacotes do sistema não têm versões fixadas.
  A execução offline foi verificada separadamente nos testes.