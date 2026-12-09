# Fundamentos de Big Data — MercadoFácil

## Contexto e cinco Vs

O projeto analisa dados sintéticos de interação e compra de um comércio eletrônico. A execução em escala utilizou seed 42 e cinco milhões de eventos.

| Dimensão | Aplicação no projeto |
|---|---|
| Volume | 5.000.000 de eventos, 250.000 produtos e 1.250.000 avaliações. Os sete arquivos gerados somaram 984.256.527 bytes. |
| Velocidade | A etapa de streaming processa arquivos com Structured Streaming e availableNow. Trata-se de uma execução finita, sem medição de ingestão contínua em produção. |
| Variedade | Títulos em texto, eventos e avaliações em JSONL, produtos em JSON e dados tabulares em Parquet. Alguns arquivos representam os mesmos registros em formatos diferentes. |
| Veracidade | A silver valida campos, valores, duplicatas e referências entre eventos e produtos. Registros rejeitados são preservados em quarentena com motivo. Dados sintéticos não comprovam qualidade de dados reais. |
| Valor | Receita por categoria, frequência dos eventos, concentração da receita e experimentos de classificação e sentimento apoiam perguntas analíticas. |

Esse volume permite exercitar técnicas de processamento, mas não demonstra, sozinho, necessidade de um cluster distribuído. O Spark local foi executado em um único notebook; a execução no Glue utilizou dois workers G.1X.

## Estratégia de escalabilidade

Na execução realizada, o Spark local utilizou um único notebook,
e o Glue utilizou dois workers G.1X. Essa configuração processou
cinco milhões de eventos, mas não foi comparada com outras
configurações para determinar o melhor custo e desempenho.

Para volumes maiores, a estratégia proposta é distribuir o
processamento entre mais workers, ajustando as partições e
avaliando tempo, memória e custo por execução. Aumentar workers
não garante redução proporcional do tempo: junções e agregações
podem exigir transferência de dados, e chaves muito concentradas
podem sobrecarregar algumas tarefas.

O uso de Parquet reduz a leitura de colunas desnecessárias.
O particionamento deve ser escolhido conforme os filtros das
consultas, evitando excesso de arquivos pequenos. Essas melhorias
são propostas; não foram todas implementadas ou medidas.

## Medições realizadas

| Medição | Resultado observado |
|---|---:|
| Pipeline local em escala | 73 segundos |
| Glue com a amostra | 97 segundos |
| Glue em escala | 142 segundos |
| Objetos enviados à raw de escala | 7 |
| Tamanho total da raw de escala | 984.256.527 bytes |

São execuções individuais, com escopos diferentes: o pipeline local executa várias etapas, enquanto o job Glue transforma eventos e produtos. Portanto, os tempos não permitem concluir qual ambiente é mais rápido para o mesmo trabalho.

As evidências estão em `docs/evidencias/` e `aws-lab/evidencias/`.

## Simulação de armazenamento no HDFS

Para o arquivo `events.jsonl`, foram medidos 653.947.457 bytes. Considerando blocos de 128 MiB:

- Tamanho de cada bloco: 128 × 1024 × 1024 = 134.217.728 bytes.
- Quantidade de blocos lógicos: teto(653.947.457 / 134.217.728) = 5.
- Quatro blocos completos: 536.870.912 bytes.
- Último bloco: 117.076.545 bytes.
- Com fator de replicação 3: 15 réplicas de blocos.
- Conteúdo replicado: 653.947.457 × 3 = 1.961.842.371 bytes, sem metadados e checksums.

O último bloco ocupa apenas o conteúdo efetivamente gravado; não se deve calcular o armazenamento como quinze blocos completos.

Esta é uma simulação conceitual. Não foi implantado um cluster HDFS. O S3 utilizado na nuvem é armazenamento de objetos e não foi configurado com o fator de replicação do HDFS.

Os blocos permitem distribuir partes do arquivo entre máquinas
e processá-las em paralelo. O tamanho do bloco influencia a
quantidade de blocos e o trabalho de gerenciamento dos metadados.

O fator de replicação 3 mantém três cópias de cada bloco.
Isso aumenta a tolerância a falhas quando as cópias são
distribuídas adequadamente entre máquinas, ao custo de triplicar
o armazenamento do conteúdo. Replicação não substitui backup.

## Formato físico e processamento

Na comparação do Athena, JSONL e Parquet produziram resultados iguais para a mesma agregação.

| Formato | Bytes lidos | Tempo total |
|---|---:|---:|
| JSONL | 653.966.625 | 1.883 ms |
| Parquet | 12.552.187 | 1.516 ms |

O Parquet reduziu os bytes lidos em 98,08%. A consulta acessou apenas event_type e price; a organização colunar permite evitar a leitura de colunas desnecessárias, enquanto a compressão também influencia o volume.

A diferença de tempo foi observada em uma execução por formato e está sujeita a variação. Não houve particionamento nem reutilização de resultados. A redução de bytes não pode ser atribuída isoladamente a um único fator, nem interpretada como uma aceleração de 52 vezes.

## Privacidade, ética e governança

Os dados utilizados são sintéticos. Em um cenário real, identificadores de usuários e históricos de navegação poderiam permitir associação de comportamentos a pessoas, mesmo sem nome ou documento explícito.

Em uma implantação com dados pessoais reais, a referência normativa
é a Lei Geral de Proteção de Dados Pessoais (LGPD), Lei nº 13.709/2018.
As medidas propostas se relacionam à finalidade e à necessidade
da coleta, à segurança e à prevenção de danos. A implantação
também exigiria definir a base legal aplicável, os prazos de
retenção e os procedimentos para atender aos direitos dos titulares.
Esses controles são propostas para o cenário real, não uma
declaração de conformidade comprovada neste projeto acadêmico.

As medidas propostas para uma implantação real são:

- Coletar apenas os campos necessários para uma finalidade definida.
- Restringir acesso por função e separar ambientes.
- Definir retenção e exclusão para raw, silver, gold e quarentena.
- Proteger dados em trânsito e em repouso.
- Registrar acesso e alterações, evitando dados pessoais em logs.
- Avaliar risco de reidentificação antes de divulgar agregados.
- Verificar desempenho e possíveis diferenças entre grupos antes de usar previsões em decisões.

A quarentena também exige proteção: preservar o registro original facilita investigação, mas pode conservar informações sensíveis.

O modelo de conversão e a classificação por léxico são experimentos acadêmicos. Seus resultados não justificam decisões automáticas sobre clientes sem avaliação adicional.

Credenciais temporárias da AWS foram armazenadas fora do repositório. O laboratório utilizou a LabRole existente. A infraestrutura gerenciada pelo Terraform foi removida ao final, conforme os registros de destruição; isso não comprova a remoção de recursos externos ao estado, como eventuais logs.
