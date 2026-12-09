# Relatório de uso de IA

## Ferramenta utilizada

Utilizei somente o Codex durante esta prova, com auxílio na geração
e revisão de código, comandos e documentos, interpretação de erros
e conferência dos resultados das execuções.

## Registro da conversa

A exportação está em [conversa_ia_01.pdf](ia/conversa_ia_01.pdf).
O conteúdo referente a esta prova começa aproximadamente na página 140.
O PDF apresenta falhas na reprodução das imagens.

## Organização das evidências AWS

- Data: 08/12/2026.
- Ferramenta: Codex. Modelo específico não confirmado.
- Pergunta literal: “eu ja tenho os prints salvos”.
- Resumo da resposta: orientação para localizar as capturas,
  conferir seu conteúdo e copiá-las para aws-lab/evidencias.
- Aproveitado: organização das imagens com nomes descritivos.
- Corrigido: algumas associações iniciais entre nomes e capturas
  estavam erradas. Os nomes foram ajustados após conferência visual.
- Validação: conferência das imagens, listagem dos arquivos,
  git diff --cached --check e confirmação do push.
- Resultado: 15 capturas registradas no commit b59292e.

## Alcance da participação da IA

A participação da IA incluiu geração de código, comandos, testes
e documentos, além de explicações e interpretação de erros.
Portanto, o uso realizado ultrapassou a tutoria permitida pelo
enunciado.

O histórico textual está preservado em ia/conversa_ia_01.pdf.
Os resultados das execuções foram registrados separadamente nas
evidências do projeto. A aprovação dos testes comprova os casos
verificados, mas não garante atendimento integral ao enunciado.

## Leitura inicial do enunciado

- Data: não identificada no trecho exportado.
- Ferramenta: Codex, conforme meu registro de uso.
- Modelo: não confirmado.
- Referência: páginas 140 a 142 de ia/conversa_ia_01.pdf.
- Pergunta literal:

> agora eu tenho a segunda prova, eu vou te mandar o repositorio
> dessa prova, quero que me ajude a fazer da mesma maneira, segue
> o repositorio leia entenda e me ajude a fazer com 100% de acerto :
> https://github.com/Tavares785/prova_bigdata_2sem_2026.git

- Resumo da resposta: apresentação das etapas locais, da parte AWS,
  da documentação e das regras de uso de IA e entrega.
- Aproveitado: orientação para criar o fork, verificar o ambiente
  e iniciar o planejamento antes da implementação.
- Validação: as orientações precisam ser confrontadas com o README;
  o resumo da IA não substitui o enunciado.

  ## Correção durante a preparação do Dockerfile

- Data: não identificada no trecho exportado.
- Ferramenta: Codex. Modelo específico não confirmado.
- Referência: páginas 186 e 187 de ia/conversa_ia_01.pdf.
- Pergunta literal: “qual paragrafo é para eu apagar?”
- Resumo da resposta: identificação do parágrafo explicativo que
  havia sido colocado no Dockerfile e orientação para removê-lo.
- Aproveitado: remoção do texto em português e continuação da
  configuração com instruções próprias de um Dockerfile.
- Descartado: o parágrafo explicativo como conteúdo executável.
- Motivo: uma explicação sobre a configuração não substitui
  as instruções necessárias para construir a imagem.
- Validação posterior: construção da imagem Docker e execução
  dos testes, registrada em docs/evidencias/testes_imagem_final.txt.

  ## Implementação do WordCount

- Data: não identificada no trecho exportado.
- Ferramenta: Codex. Modelo específico não confirmado.
- Referência: página 208 de ia/conversa_ia_01.pdf.
- Pergunta literal: “proximo passo”.
- Resumo da resposta: fornecimento de código Python para implementar
  WordCount com MapReduce usando Spark em src/wordcount.py.
- Aproveitado: código fornecido para o estágio de contagem de palavras.
- Natureza do auxílio: geração de implementação, além de tutoria.
- Validação: execução do estágio e conferência da saída durante
  o desenvolvimento, registradas na continuação da conversa.

  ## Implementação do streaming

- Data: não identificada no trecho exportado.
- Ferramenta: Codex. Modelo específico não confirmado.
- Referência: página 217 e continuação de ia/conversa_ia_01.pdf.
- Entrada enviada: captura de tela; a imagem não foi preservada
  na exportação do PDF. Não há pergunta textual nessa interação.
- Resumo da resposta: fornecimento de código para src/stream.py,
  usando Spark Structured Streaming para contar eventos por tipo.
- Aproveitado: implementação fornecida e comandos de execução.
- Natureza do auxílio: geração de código, além de tutoria.
- Validação: execução sobre a amostra e conferência das contagens
  de eventos, registradas na continuação da conversa.
- Limitação: a reprodução visual da entrada depende do print original.

## Parser e agregação do catálogo — NoSQL

- Data: não identificada no trecho exportado.
- Ferramenta: Codex. Modelo específico não confirmado.
- Referência: páginas 221 e seguintes de ia/conversa_ia_01.pdf.
- Entrada enviada: captura de tela não reproduzida no PDF;
  não há pergunta textual nessa interação.
- Resumo da resposta: fornecimento de código para ler e padronizar
  os produtos em src/nosql.py, integrar o estágio à CLI
  e criar um teste de propriedade com Hypothesis.
- Aproveitado: parser, agregação do catálogo e teste fornecidos.
- Natureza do auxílio: geração de código e teste.
- Validação: teste de ida e volta, tipos e ordem dos campos,
  com resultado registrado de 1 passed.
- Limitação: o estágio trabalha com documentos JSON;
  isso não comprova integração com um banco NoSQL externo.


## Receita por usuário — RDD

- Data: não identificada no trecho exportado.
- Ferramenta: Codex. Modelo específico não confirmado.
- Referência: páginas 228 a 231 de ia/conversa_ia_01.pdf.
- Entrada: captura de tela não reproduzida no PDF, sem pergunta textual.
- Resumo: fornecimento de código para src/rdd.py e integração à CLI,
  somando os preços dos eventos de compra por usuário.
- Aproveitado: implementação e script de conferência fornecidos.
- Natureza do auxílio: geração de código e validação.
- Validação proposta: cálculo separado em Python com Decimal,
  comparando valores, cabeçalho, ordenação e duas casas decimais.
- Registro no histórico: commit c77daa0.

## Receita por categoria — Spark SQL

- Data: não identificada no trecho exportado.
- Ferramenta: Codex. Modelo específico não confirmado.
- Referência: continuação após o RDD até a página 236
  de ia/conversa_ia_01.pdf.
- Entrada: captura de tela não reproduzida no PDF, sem pergunta textual.
- Resumo: fornecimento de código para src/sql.py, relacionando
  eventos de compra e produtos para agregar receita por categoria.
- Aproveitado: implementação, integração à CLI e script de conferência.
- Natureza do auxílio: geração de código e validação.
- Validação proposta: cálculo separado em Python com Decimal,
  comparando receitas, cabeçalho, ordenação e formatação do CSV.

## Classificação com árvore de decisão — ML

- Data: não identificada no trecho exportado.
- Ferramenta: Codex. Modelo específico não confirmado.
- Referência: páginas 236 e seguintes de ia/conversa_ia_01.pdf.
- Entrada: captura de tela não reproduzida no PDF, sem pergunta textual.
- Resumo: fornecimento da implementação de src/ml.py com pandas,
  divisão entre treino e teste e DecisionTreeClassifier.
- Aproveitado: implementação e comandos de execução.
- Natureza do auxílio: geração de código.
- Validação: execução na amostra e em escala; comparação posterior
  com um classificador que sempre prevê a classe majoritária,
  registrada em docs/evidencias/ml_baseline.txt.
- Limitação: em escala, a acurácia da árvore ficou abaixo da baseline;
  a execução bem-sucedida não demonstrou utilidade preditiva.

## Sentimento das avaliações — NLP

- Data: não identificada no trecho exportado.
- Ferramenta: Codex. Modelo específico não confirmado.
- Referência: páginas 239 a 242 e continuação de ia/conversa_ia_01.pdf.
- Entrada: capturas de tela não reproduzidas no PDF.
- Resumo: fornecimento de código para contar tokens e classificar
  sentimentos por léxico; correção posterior de review_id.
- Aproveitado: implementação e correção para manter review_id como texto.
- Descartado: conversão do identificador com int(), indicada pela IA.
- Motivo: identificadores como rev-0000000000 não são números inteiros.
- Validação: nova execução após a correção e conferência das saídas.
- Limitação: classificação por léxico, sem validação humana de qualidade.

## Ranking, visualização, gráficos e pipeline

- Data: não identificada nos trechos exportados.
- Ferramenta: Codex. Modelo específico não confirmado.
- Referência: continuação após o NLP, a partir da página 244
  de ia/conversa_ia_01.pdf.
- Entradas: capturas de tela e pedidos para continuar.
  Na etapa de visualização, a pergunta literal foi:
  “certo, proxima parte”.
- Resumo das respostas: fornecimento das implementações do ranking
  das cinco categorias, dos percentuais de receita, dos gráficos
  e da execução integrada dos nove estágios de processamento.
- Aproveitado: código de src/dw.py, src/viz.py, src/graficos.py
  e src/pipeline.py, integrações à CLI e comandos de conferência.
- Natureza do auxílio: geração de código, documentação e validações.
- Validação: conferência das saídas na amostra, inspeção dos gráficos
  e execução integrada na amostra e em escala.
- Limitações: os percentuais da visualização usam a receita do ranking;
  a execução do pipeline não comprova, sozinha, cada requisito.

## API HTTP e testes automatizados

- Data: não identificada no trecho inicial exportado.
- Ferramenta: Codex. Modelo específico não confirmado.
- Referência: trecho da conversa que começa com
  “agora vamos implementar a API HTTP” e revisão posterior
  dos testes, em ia/conversa_ia_01.pdf.
- Entradas: capturas de tela e pedidos de continuidade.
- Resumo: fornecimento da implementação de src/api.py,
  integração à CLI, testes e documentação da API.
  Posteriormente foi fornecida uma fixture para iniciar
  e encerrar automaticamente o servidor durante os testes.
- Aproveitado: código, testes, fixture e documentação fornecidos.
- Natureza do auxílio: geração de implementação, testes e documentos.
- Validação: 13 testes da API aprovados; suíte completa com
  15 testes aprovados na imagem Docker.
- Evidências: docs/evidencias/teste_api_automatico.txt
  e docs/evidencias/testes_imagem_final.txt.
- Limitação: os testes também foram gerados com auxílio da IA
  e cobrem apenas os casos implementados.

## Terraform, Glue, crawler e Athena

- Datas: execução e evidências de 07 e 08/12/2026.
- Ferramenta: Codex. Modelo específico não confirmado.
- Referência: trechos sobre mercadofacil_etl.py
  execução do Glue e consultas Athena em ia/conversa_ia_01.pdf.
- Entradas: capturas de comandos, erros e resultados, além
  de pedidos de continuidade.
- Resumo: geração de Terraform, job PySpark, testes, SQL,
  comandos de execução e documentação da parte AWS.
- Aproveitado: implementações e orientações para processar dados,
  separar rejeitados, gerar silver/gold e consultar no Athena.
- Corrigido: configuração de infraestrutura após restrição
  de acesso encontrada no Learner Lab.
- Validação: teste local do ETL, Glue concluído na amostra
  e em escala, crawler concluído e comparação das receitas
  e contagens AWS com os resultados locais.
- Comparação de formatos: resultados iguais entre JSONL e Parquet,
  com redução de 98,08% nos bytes lidos nessa consulta.
- Encerramento: oito recursos removidos e estado Terraform vazio.
- Evidências: arquivos textuais e capturas em aws-lab/evidencias/.
- Limitações: uma execução por formato não comprova desempenho
  geral; a remoção dos recursos do estado não comprova ausência
  de recursos externos, como logs do CloudWatch.

## Avaliação do assistente sobre o processo

Na avaliação do Codex, o desenvolvimento apresentou resultados
técnicos verificáveis: execução do pipeline, testes no Docker,
processamento no Glue e comparação dos resultados locais com a AWS.

A IA também forneceu orientações incorretas que exigiram correção,
como a conversão de review_id para inteiro e a identificação inicial
de algumas capturas. Isso demonstra a necessidade de conferir
as respostas antes de aproveitá-las.

A participação da IA foi extensa e incluiu geração de código,
testes e documentos. Os resultados das execuções não demonstram,
por si só, o domínio individual do aluno sobre as implementações.

## Revisão final da documentação — 08/12/2026

- Ferramenta: Codex, nesta conversa; identificador exato do modelo
  não confirmado.
- Etapas: revisão da análise, API, decisões técnicas, fundamentos,
  planejamento, visualização, uso de IA e relatório AWS.
- Prompts utilizados nesta revisão incluem: “me mande exatamente
  o que preciso colocar e aonde” e “me mande o que voce mandaria”.
  Esses exemplos não representam a transcrição completa.
- Auxílio recebido: elaboração de textos e comandos, interpretação
  das capturas e sugestão de uma conferência entre sentimento e rating.
- Adotado: comparação entre sentimento e rating, esclarecimento dos
  testes da API, ajuste do caminho do SQL dimensional, complementos
  de documentação e instruções de reprodução da execução AWS.
- Correção necessária: o assistente indicou docs/nuvem.md, mas o
  arquivo existente foi localizado em aws-lab/nuvem.md.
- Validação: revisão dos diffs e execução de git diff --check.
  A comparação entre sentimento e rating foi executada localmente.
  Os comandos AWS acrescentados nesta revisão não foram reexecutados;
  a infraestrutura permaneceu removida.
- - Registro da continuação: docs/ia/conversa_ia_02.pdf.
  A exportação cobre a revisão até o momento em que foi salva.
  As mensagens posteriores de fechamento não estão incluídas.

## Reflexão pessoal

O Codex me auxiliou na implementação, na interpretação de erros,
nos comandos de execução e na documentação. Esse auxílio incluiu
geração de código, testes e textos, conforme registrado no relatório.

Houve orientações incorretas, como converter review_id para inteiro
e associar algumas capturas aos nomes errados. As correções foram
conferidas por novas execuções e pela revisão das imagens.

O processo mostrou a importância de conferir as respostas da IA
e comparar os resultados com o enunciado. A execução bem-sucedida
dos testes não comprova, sozinha, meu domínio sobre todo o projeto.
Ainda preciso avaliar quais partes consigo explicar e modificar
sem auxílio.

A redação desta reflexão foi sugerida pelo Codex e revisada por mim.