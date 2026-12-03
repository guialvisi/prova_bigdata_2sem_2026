# Planejamento

## Problema de negócio

A MercadoFacil possui dados de navegação, compras, produtos e avaliações em arquivos separados, o que dificulta analisar o comportamento dos clientes e o desempenho das vendas de forma integrada. O projeto pretende organizar e processar esses dados para identificar categorias que geram receita, compreender a satisfação dos clientes e disponibilizar informações que apoiem melhorias e decisões comerciais.

## Objetivos mensuráveis

- Implementar os 11 estágios exigidos e verificar sua execução pelo run.sh dentro do container, sem internet nem credenciais AWS.
- Validar os arquivos produzidos, conferindo formato, cabeçalhos, regras de cálculo, ordenação e casas decimais.
- Implementar e testar os endpoints da API, incluindo respostas de sucesso e erros exigidos.
- Executar o job localmente, verificando a validação da silver, os registros em quarentena e a geração de pelo menos duas tabelas gold.
- Executar o pipeline no Learner Lab, registrar as evidências exigidas e remover os recursos com terraform destroy ao final de cada sessão.

## Dados e fontes

Os dados são sintéticos e fornecidos pelo gerador determinístico gerar_dados.py. O projeto utilizará a amostra para desenvolvimento e testes e um volume maior para avaliar o processamento em escala.

- events.jsonl e events.parquet: contêm eventos de visualização, adição ao carrinho e compra. Serão usados nas contagens de eventos e nos cálculos de receita.
- products.json e products.parquet: representam o catálogo de produtos, com categoria, marca, preço e título. Permitem analisar o catálogo e relacionar compras às categorias.
- reviews.jsonl: contém comentários e notas dos produtos. Será usado para calcular sentimentos e comparar essa classificação com as notas atribuídas.
- titles.txt: contém os títulos dos produtos e será usado na contagem de palavras.
- features.parquet: contém as variáveis e o rótulo necessários ao treinamento e à avaliação do modelo de Machine Learning.

Os arquivos de referência e o gerador serão preservados sem alterações.

## Ferramentas de Big Data e justificativas

Vou usar API RDD do Apache Spark, usada por meio do PySpark, soma dos preços das compras agrupado por usuário, Essa API permite distribuir os registros e expressar transformações e ações explicitamente. Considerei DataFrames, mas escolhi RDD para controlar as operações de baixo nível. A limitação é precisar implementar manualmente otimizações que a API estruturada oferece.

Spark SQL é a ferramenta utilizada para calcular a receita de compras por categoria.
Lerá events.parquet e products.parquet, selecionará os eventos purchase e relacionará os dados por product_id.
A soma usa o preço do evento, events.price, agrupado pela categoria do produto.
A escolha atende à exigência de usar a API estruturada do Spark e expressar a agregação em SQL.
Uma limitação que você entende: por exemplo, a junção pode exigir movimentação de dados entre partições, aumentando o custo do processamento.

Escolha: Spark Structured Streaming, para contar eventos por event_type de forma acumulada.
Motivo: atende ao requisito de consumir os dados como fluxo e aproveita o Spark já exigido em outros estágios.
Encerramento: precisa consumir todos os arquivos disponíveis, concluir o processamento e só então exportar a contagem final.
Alternativa: Kafka introduziria um broker e mais configuração; é preciso avaliar se essa infraestrutura ajuda neste cenário de entrada em arquivo.
Limitação: inicializar o Spark tem custo elevado para uma amostra pequena, e a consulta exige controle de estado e encerramento.

## Arquitetura

O projeto terá uma parte local e uma parte na AWS. No ambiente local, um container Docker fornecerá as versões exigidas de Python, Java e bibliotecas. Os estágios serão executados pelo run.sh sobre a amostra, produzindo arquivos para análise, gráficos e consulta pela API HTTP local.

Na AWS, o dataset em escala será enviado sem alteração para a camada raw no S3. O job do Glue produzirá a camada silver em Parquet, aplicando as regras de validação e separando os registros rejeitados em quarentena. A partir dos dados válidos, produzirá pelo menos duas tabelas gold, incluindo receita por categoria.

O Crawler registrará as tabelas gold no Glue Data Catalog para consulta pelo Athena. O Terraform provisionará a infraestrutura no Learner Lab, em us-east-1, utilizando a LabRole existente. Ao final de cada sessão, os recursos serão removidos com terraform destroy.

## Riscos

- Incompatibilidade de versões: pode impedir a execução dos estágios. Usarei o container com Python 3.10, JDK 17 e as versões fixadas em requirements.txt, verificando o ambiente antes dos testes.
- Erros de formato e cálculo: diferenças nos cabeçalhos, na ordenação ou nas casas decimais podem causar falhas na correção. Validarei cada estágio isoladamente conforme seu contrato.
- Dados inválidos ou duplicados: podem distorcer as análises. Definirei regras de validação e registrarei os rejeitados em quarentena com os respectivos motivos.
- Restrições e expiração das credenciais do Learner Lab: podem interromper a execução na AWS. Testarei o job localmente antes e verificarei as permissões e credenciais no início de cada sessão.
- Limites de memória e custos: volumes maiores podem tornar o processamento lento ou caro. Começarei com um volume pequeno, medirei o consumo e removerei os recursos ao final de cada sessão.

## Cronograma

Pretendo concentrar o desenvolvimento em 09/12, seguindo esta ordem:

1. Revisar o planejamento, elaborar o desenho da arquitetura e registrar o commit inicial.
2. Preparar e validar o ambiente Docker e a interface run.sh.
3. Implementar os estágios, testando cada um separadamente.
4. Integrar o pipeline, testar a API e produzir os gráficos.
5. Desenvolver o job silver/gold, executá-lo localmente e validar o Terraform.
6. Executar no Learner Lab, coletar as evidências e remover os recursos.
7. Revisar a documentação, os registros de uso de IA e os arquivos de entrega.

Este cronograma é uma previsão. Registrarei os horários reais e eventuais pendências, priorizando a validação local antes da execução na AWS. Caso não conclua tudo hoje, reorganizarei as atividades restantes para cumprir o prazo de 09/12 às 22h.