# Execução na AWS — MercadoFácil

## Ambiente e infraestrutura

Execução no AWS Academy Learner Lab, região us-east-1, utilizando a LabRole existente. Não foram criados usuários, roles ou políticas IAM.

O Terraform configura:

- Bucket S3 por terraform_data e AWS CLI.
- Bloqueio de acesso público do bucket.
- Criptografia padrão SSE-S3, com AES256.
- Objeto contendo o script PySpark.
- Glue Catalog Database.
- Glue Job.
- Glue Crawler.
- Athena Workgroup com localização de resultados e criptografia impostas.

Os outputs fornecem bucket_name, glue_job_name, crawler_name, database_name e athena_workgroup.

O job utiliza Glue 4.0, dois workers G.1X, timeout de 20 minutos e nenhuma nova tentativa automática. As credenciais temporárias ficam fora do repositório.

## Restrição do laboratório e adaptação

O primeiro apply criou o bucket, mas o provider recebeu AccessDenied ao consultar s3:GetBucketObjectLockConfiguration, com negação explícita por uma Service Control Policy.

A existência do bucket foi confirmada com head-bucket. O vínculo aws_s3_bucket foi removido do estado e substituído por terraform_data, que verifica/cria o bucket com AWS CLI e o remove durante a destruição.

Não houve alteração das políticas do laboratório. A alternativa evita depender da consulta bloqueada, mas possui limitações:

- Requer AWS CLI em /usr/local/bin/aws.
- Não oferece toda a detecção de alterações do recurso nativo de bucket.
- A remoção com --force apaga os objetos.
- Não foi projetada para buckets com versionamento ou Object Lock.

Em uma conta com permissões adequadas, a preferência seria o recurso nativo aws_s3_bucket.

## Organização dos dados

| Prefixo | Finalidade |
|---|---|
| raw/amostra e raw/escala | Arquivos originais enviados |
| silver/amostra e silver/escala | Eventos e produtos validados em Parquet |
| quarantine/amostra e quarantine/escala | Registros rejeitados e motivos |
| gold/amostra e gold/escala | Receita por categoria e contagem de eventos |
| comparacao | Cópias de eventos separadas por formato |
| scripts | Script do job |
| athena-results | Resultados das consultas |

Reviews e features foram preservados na raw e não recebem transformação silver neste job. As regras de eventos e produtos estão em REGRAS_SILVER.md.

As escritas são overwrite, sem implementação de histórico ou carga incremental.

## Sequência executada

1. Validar o ETL localmente com a amostra e testar a quarentena.
2. Inicializar, validar, planejar e aplicar o Terraform.
3. Enviar os arquivos da amostra para a raw.
4. Disparar o Glue e consultar o estado até a conclusão.
5. Enviar os sete arquivos de escala, somando 984256527 bytes.
6. Executar o mesmo job com argumentos apontando para os prefixos de escala.
7. Executar o crawler sobre as duas tabelas gold de escala.
8. Consultar as tabelas pelo Athena.
9. Comparar receita e contagens com as saídas locais.
10. Comparar JSONL e Parquet com consultas equivalentes.
11. Planejar e executar a destruição da infraestrutura.

## Reprodução da execução na AWS

Os comandos abaixo partem da raiz do repositório e exigem Terraform
>= 1.5, AWS CLI disponível em /usr/local/bin/aws, credenciais
temporárias válidas do Learner Lab e os dados locais já gerados.

Uma nova execução cria recursos e pode consumir créditos do laboratório.
Utilize um bucket exclusivo deste projeto, pois a destruição remove
também seus objetos.

### Preparação e provisionamento

Configure as variáveis abaixo com os valores do ambiente.
O nome do bucket deve ser globalmente único.

```bash
export AWS_DEFAULT_REGION=us-east-1
export AWS_PAGER=""
export TF_VAR_regiao=us-east-1
export TF_VAR_student_id=6325197

read -r -p "Nome exclusivo do bucket: " TF_VAR_bucket_name
export TF_VAR_bucket_name

read -r -p "ARN da LabRole existente: " TF_VAR_lab_role_arn
export TF_VAR_lab_role_arn

terraform -chdir=aws-lab/infra init
terraform -chdir=aws-lab/infra fmt -check
terraform -chdir=aws-lab/infra validate
terraform -chdir=aws-lab/infra plan -out=execucao.tfplan
terraform -chdir=aws-lab/infra apply execucao.tfplan
```

Interrompa a sequência se algum comando falhar. Confira o plano antes
de confirmar a criação.

Obtenha os nomes provisionados:

```bash
BUCKET=$(terraform -chdir=aws-lab/infra output -raw bucket_name)
JOB=$(terraform -chdir=aws-lab/infra output -raw glue_job_name)
CRAWLER=$(terraform -chdir=aws-lab/infra output -raw crawler_name)
DATABASE=$(terraform -chdir=aws-lab/infra output -raw database_name)
WORKGROUP=$(terraform -chdir=aws-lab/infra output -raw athena_workgroup)
```

### Execução com a amostra

```bash
aws s3 cp data/amostra/ "s3://$BUCKET/raw/amostra/" --recursive

RUN_AMOSTRA=$(aws glue start-job-run \
  --job-name "$JOB" \
  --query JobRunId --output text)

aws glue get-job-run \
  --job-name "$JOB" \
  --run-id "$RUN_AMOSTRA" \
  --query 'JobRun.{Estado:JobRunState,Segundos:ExecutionTime,Erro:ErrorMessage}'
```

Repita a consulta de estado até SUCCEEDED. Em caso de FAILED, TIMEOUT
ou STOPPED, examine o erro antes de continuar. Os argumentos padrão
do job apontam para os prefixos da amostra.

### Execução em escala

O diretório data/escala deve conter os sete arquivos gerados, sem
alteração de seu conteúdo.

```bash
aws s3 cp data/escala/ "s3://$BUCKET/raw/escala/" --recursive

aws s3 ls "s3://$BUCKET/raw/escala/" --recursive --summarize

RUN_ESCALA=$(aws glue start-job-run \
  --job-name "$JOB" \
  --arguments "{\"--RAW_PATH\":\"s3://$BUCKET/raw/escala\",\"--SILVER_PATH\":\"s3://$BUCKET/silver/escala\",\"--GOLD_PATH\":\"s3://$BUCKET/gold/escala\",\"--QUARANTINE_PATH\":\"s3://$BUCKET/quarantine/escala\"}" \
  --query JobRunId --output text)

aws glue get-job-run \
  --job-name "$JOB" \
  --run-id "$RUN_ESCALA" \
  --query 'JobRun.{Estado:JobRunState,Segundos:ExecutionTime,Erro:ErrorMessage}'
```

Aguarde SUCCEEDED antes de iniciar a catalogação.

### Catalogação e consultas

```bash
aws glue start-crawler --name "$CRAWLER"

aws glue get-crawler \
  --name "$CRAWLER" \
  --query 'Crawler.{Estado:State,UltimaExecucao:LastCrawl}'
```

Repita a consulta até o crawler retornar READY e sua última execução
apresentar Status SUCCEEDED. Depois confira as tabelas:

```bash
aws glue get-tables \
  --database-name "$DATABASE" \
  --query 'TableList[].Name'
```

Execute uma consulta de conferência:

```bash
QUERY_ID=$(aws athena start-query-execution \
  --work-group "$WORKGROUP" \
  --query-execution-context "Database=$DATABASE" \
  --query-string 'SELECT * FROM revenue_by_category ORDER BY category' \
  --query QueryExecutionId --output text)

aws athena get-query-execution \
  --query-execution-id "$QUERY_ID" \
  --query 'QueryExecution.{Estado:Status.State,Erro:Status.StateChangeReason,Metricas:Statistics}'
```

Após o estado SUCCEEDED, obtenha o resultado:

```bash
aws athena get-query-results --query-execution-id "$QUERY_ID"
```

As consultas adicionais estão em sql/, relativamente a este documento.
Antes de executar os DDLs de comparação, ajuste os caminhos S3 para
o bucket da nova execução e prepare os diretórios separados de JSONL
e Parquet. Execute os DDLs antes das respectivas consultas e desative
a reutilização de resultados na comparação.

### Encerramento

Ao concluir as verificações, mantendo as mesmas variáveis e credenciais:

```bash
terraform -chdir=aws-lab/infra plan -destroy -out=encerramento.tfplan
terraform -chdir=aws-lab/infra apply encerramento.tfplan
terraform -chdir=aws-lab/infra state list
```

Confira o plano de destruição antes de confirmar. A listagem final
deve estar vazia. Recursos externos ao estado, como possíveis grupos
de logs, precisam ser conferidos separadamente.

Não versione credenciais, arquivos de estado ou planos Terraform.

## Resultados observados

| Verificação | Resultado |
|---|---|
| Glue na amostra | SUCCEEDED, 97 segundos |
| Glue em escala | SUCCEEDED, 142 segundos |
| Crawler | READY, última execução SUCCEEDED |
| Tabelas gold | revenue_by_category e event_counts |
| Receita total | 127579287,65 |
| Contagem de eventos | 5000000 |
| Comparação com processamento local | Receita e contagens iguais |
| Destruição | 8 recursos destruídos e estado vazio |

O tempo ExecutionTime informado pelo Glue é uma medição da execução, não uma leitura da cobrança final.

## Comparação de organização física

Foram criadas duas tabelas externas sobre cópias equivalentes de eventos: uma JSONL e outra Parquet. Cada formato ficou em um diretório próprio.

A consulta agrupou por event_type e calculou COUNT(*) e SUM do preço convertido para DECIMAL. Essa soma inclui todos os tipos de evento e não deve ser interpretada como receita de compras.

A reutilização de resultados foi desativada explicitamente.

| Formato | Bytes lidos | Tempo do motor | Tempo total |
|---|---:|---:|---:|
| JSONL | 653966625 | 1692 ms | 1883 ms |
| Parquet | 12552187 | 1390 ms | 1516 ms |

Os resultados foram iguais. A redução de bytes lidos foi de 98,08%, com razão de leitura de 52,10.

A comparação combina compressão e organização colunar com leitura seletiva de colunas. Houve apenas uma execução por formato, sem particionamento; não se pode generalizar a diferença de tempo ou atribuir todo o ganho a um único fator.

## Segurança e permissões para uma implantação real

A LabRole foi utilizada conforme o ambiente acadêmico. Uma implantação real deveria separar permissões por função:

| Identidade | Escopo proposto |
|---|---|
| Job Glue | Ler raw e script; ler/gravar silver, gold, quarentena e temporários; publicar logs |
| Crawler | Ler gold e criar/atualizar metadados no database autorizado |
| Analista Athena | Executar consultas no workgroup autorizado, ler dados e metadados, gravar/ler resultados |
| Provisionamento | Gerenciar somente os recursos do projeto e passar apenas a role de serviço autorizada |

Os acessos S3 devem distinguir permissões do bucket, como listagem limitada por prefixo, das permissões sobre objetos.

iam:PassRole deve ficar restrito à role necessária e aos serviços autorizados. Não é necessário conceder administração IAM ao job ou ao analista.

Criptografia com chave KMS própria exigiria permissões adicionais específicas sobre a chave; o laboratório utilizou SSE-S3.

Esta tabela é uma proposta de escopo, não uma política IAM implantada ou validada. Uma política final deve ser conferida com as ações efetivamente utilizadas, os ARNs dos recursos e as restrições da conta.

## Evidências e remoção

Os arquivos de evidência estão em evidencias/, incluindo:

- terraform_plan.txt e terraform_apply.txt: tentativa inicial.
- terraform_plan_ajustado.txt e terraform_apply_ajustado.txt.
- glue_amostra_status.json e glue_escala_status.json.
- crawler_status.json e tabelas_gold.json.
- athena_receita_status.json e athena_receita_resultado.json.
- athena_eventos_status.json e athena_eventos_resultado.json.
- comparacao_receitas.txt e comparacao_eventos.txt.
- comparar_jsonl_status.json e comparar_parquet_status.json.
- comparacao_formatos.txt.
- terraform_destroy_plan.txt e terraform_destroy.txt.

Os arquivos SQL estão em sql/. Alguns DDLs registram a localização concreta utilizada no laboratório; reproduzir em outra conta exige ajustar essas localizações.

A destruição removeu os oito recursos do estado Terraform e o bucket com seus objetos. Isso não comprova a ausência de recursos externos ao estado, como eventuais grupos de logs do CloudWatch.

As capturas de tela devem retratar as execuções reais e complementar os registros textuais, sem reconstruir resultados.

## Estimativa de custos — quatro bases de 1 TB

### Referências e unidades

Consulta às referências oficiais em 08/12/2026, para planejamento em us-east-1. Valores em USD, sem impostos, câmbio, descontos ou créditos acadêmicos.

Taxas de referência adotadas:

| Serviço | Taxa |
|---|---:|
| S3 Standard, primeira faixa | USD 0,023 por GB-mês |
| Glue Spark, execução padrão | USD 0,44 por DPU-hora |
| Glue Crawler | USD 0,44 por DPU-hora |
| Athena SQL por leitura | USD 5 por TB lido |

O S3 utiliza unidades binárias no cálculo de armazenamento. Nesta projeção, cada base possui 1 TB decimal, ou 10^12 bytes, equivalente a aproximadamente 931,323 GiB. Os cálculos do Athena abaixo também convertem bytes para a unidade binária de TB, usando 2^40 bytes.

O Glue 4.0 possui mínimo de um minuto por execução. O crawler possui mínimo de dez minutos. O Athena arredonda a leitura para cima em MB e aplica mínimo de 10 MB por consulta.

A tabela de armazenamento da página S3 é dinâmica; a taxa de referência também é documentada nos exemplos oficiais listados nas fontes. Os valores devem ser reconferidos na calculadora antes de contratar recursos.

### Premissas mensais

- Eventos: 1 TB; produtos: 1 TB; avaliações: 1 TB; features: 1 TB.
- Estoque fixo de 4 TB decimais, mantido durante um mês completo.
- Não são 4 TB novos por dia.
- Uma cópia raw de cada base.
- Reserva adicional de 4 TB para silver, gold, quarentena e temporários.
- Essa reserva é uma premissa conservadora, não uma taxa de compressão medida.
- Trinta execuções mensais de um futuro ETL que processe as quatro bases.
- Dezesseis DPUs durante duas horas por execução.
- Trinta execuções de crawler, com orçamento de duas DPUs por dez minutos cada.
- Cem consultas mensais, cada uma lendo integralmente as quatro bases no cenário sem otimização.

O job atual transforma somente eventos e produtos. Processar as quatro bases exigiria ampliar a implementação. A configuração de dezesseis DPUs e duas horas é uma hipótese de orçamento, sem benchmark de 4 TB.

### Armazenamento por base

| Base | Raw em TB decimais | Raw em GiB | Custo raw mensal |
|---|---:|---:|---:|
| Eventos | 1 | 931,323 | USD 21,42 |
| Produtos | 1 | 931,323 | USD 21,42 |
| Avaliações | 1 | 931,323 | USD 21,42 |
| Features | 1 | 931,323 | USD 21,42 |

Raw total: (4 × 10^12 / 2^30) × 0,023 = aproximadamente USD 85,68/mês.

Com a reserva adicional de igual tamanho, o armazenamento planejado soma aproximadamente USD 171,36/mês. Resultados maiores, versionamento, retenção adicional ou temporários acima da reserva aumentam esse valor.

### Processamento e consultas

| Componente | Cálculo mensal | Estimativa |
|---|---|---:|
| Glue ETL | 30 × 16 DPUs × 2 horas × 0,44 | USD 422,40 |
| Crawler | 30 × 2 DPUs × (10/60 hora) × 0,44 | USD 4,40 |
| Athena sem otimização | 100 × (4 × 10^12 / 2^40) × 5 | USD 1818,99 |
| S3 com reserva | 8 × 10^12 / 2^30 × 0,023 | USD 171,36 |
| **Subtotal modelado** | | **USD 2417,15/mês** |

A quantidade de DPUs do crawler foi assumida para orçamento; o consumo real deve ser medido.

O Data Catalog tem franquia de um milhão de objetos de metadados armazenados e um milhão de acessos. Assumindo uso total da conta dentro dessas franquias, estima-se USD 0 para esse componente. Registros das bases não equivalem a objetos do catálogo; tabelas e partições influenciam essa contagem.

O subtotal não inclui requisições S3, CloudWatch, transferência de saída, suporte ou outros serviços. Esses itens dependem de número e tamanho dos objetos, volume de logs e padrão de acesso. Portanto, não é uma previsão completa da fatura.

### Otimização e sensibilidade

No cenário definido, o Athena representa aproximadamente 75% do subtotal e é o componente dominante.

Aplicando apenas como hipótese a razão observada no experimento:

- Fração de leitura Parquet/JSONL: 12552187 / 653966625.
- Athena projetado: 1818,99 × essa fração = aproximadamente USD 34,91/mês.
- Mantendo os outros componentes: subtotal aproximado de USD 633,07/mês.

Essa projeção não demonstra que avaliações, produtos e features terão o mesmo ganho de eventos. Consultas que leem outras colunas, formatos já comprimidos e distribuições diferentes podem produzir resultados distintos.

Outras medidas propostas:

- Consultar agregados gold quando o detalhe não for necessário.
- Selecionar somente as colunas necessárias.
- Avaliar particionamento por data quando houver filtros temporais e distribuição adequada.
- Evitar arquivos excessivamente pequenos.
- Processar incrementos em vez de reler todo o histórico.
- Reduzir a frequência de crawler quando o schema não mudar.
- Definir retenção para temporários, resultados e logs.
- Medir DPU-horas antes de aumentar workers.

Dobrar a duração ou o número de DPUs dobra o custo de computação, mantidas as outras condições. Dobrar o número de consultas dobra a parcela Athena. A frequência de ingestão e a retenção alteram o estoque de armazenamento.

### Relação com o experimento realizado

O experimento utilizou aproximadamente 0,984 GB decimal de arquivos raw, e não quatro bases de 1 TB.

Como aproximação de computação, duas DPUs durante 142 segundos corresponderiam a 2 × 142/3600 × 0,44 = USD 0,0347 para a execução em escala. Isso não substitui os registros de faturamento.

Os 165 e 114 bytes informados nas consultas gold não devem ser multiplicados diretamente pela tarifa para representar cobrança: aplica-se o mínimo por consulta.

Não foi extrapolado o tempo de 142 segundos linearmente para 4 TB. Inicialização, joins, shuffle, distribuição das chaves e quantidade de arquivos tornam essa extrapolação pouco confiável.

### Fontes oficiais

- S3: https://aws.amazon.com/s3/pricing/
- Exemplo oficial de taxa S3 em Northern Virginia: https://aws.amazon.com/blogs/storage/getting-visibility-into-storage-usage-in-multi-tenant-amazon-s3-buckets/
- Glue e Data Catalog: https://aws.amazon.com/glue/pricing/
- Mínimos de cobrança: https://aws.amazon.com/glue/faqs/
- Athena: https://aws.amazon.com/athena/pricing/
- Calculadora: https://calculator.aws/
