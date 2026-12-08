# Regras da camada silver

## Escopo

O job `jobs/mercadofacil_etl.py` processa `events.parquet` e
`products.parquet`. Os demais arquivos do gerador permanecem na raw;
esta versão não os transforma em silver.

A raw é preservada. Cada execução substitui os diretórios de saída
informados ao job, utilizando o modo overwrite.

## Validação

| Base | Campo | Regra |
|---|---|---|
| Produtos | product_id | Obrigatório e não negativo |
| Produtos | category, brand, title | Obrigatórios e não vazios após trim |
| Produtos | price | Obrigatório, finito e não negativo |
| Eventos | event_id | Obrigatório e não vazio após trim |
| Eventos | user_id, product_id | Obrigatórios e não negativos |
| Eventos | event_type | view, add_to_cart ou purchase |
| Eventos | price | Obrigatório, finito e não negativo |
| Eventos | ts | Obrigatório, entre 0 e 253402300799 segundos Unix |
| Eventos | product_id | Deve existir entre os produtos válidos |

O trim verifica campos vazios, mas não modifica os textos aceitos.
Preço zero é permitido.

O job pressupõe o esquema dos arquivos Parquet oficiais.
Colunas ausentes ou tipos incompatíveis podem causar falha da execução;
não há recuperação automática de arquivos com esquema diferente.

## Duplicados

As chaves são product_id para produtos e event_id para eventos.

Primeiro são rejeitados os registros que violam as regras de campo.
Entre os candidatos válidos com a mesma chave, permanece o primeiro
na ordenação textual do JSON do registro original. Os demais seguem
para a quarentena.

Essa regra torna a seleção reproduzível para registros conflitantes.
Ela não representa uma escolha pela versão mais recente: os dados
não possuem um campo de atualização que permita essa decisão.

Depois da deduplicação, os eventos são confrontados com os produtos
válidos. Eventos sem correspondência seguem para a quarentena.

## Tipagem

- Identificadores numéricos: long.
- Identificadores de eventos e campos textuais: string.
- Preços: decimal(28,8).
- ts: long, preservando os segundos Unix.
- event_time: timestamp derivado de ts.
- event_date: date derivada de event_time.
- Fuso da sessão Spark: UTC.

A precisão monetária acompanha a soma usada no estágio SQL local.
Valores fora da capacidade do decimal exigem validação adicional
antes de aplicar este job a outras fontes.

## Quarentena

Os diretórios quarantine/events e quarantine/products contêm:

- registro_original: JSON do registro lido.
- motivo: códigos de rejeição separados por ponto e vírgula.

Exemplos: price_invalido, event_id_duplicado,
category_ausente e produto_nao_encontrado.

A quarentena permite investigar e corrigir a origem.
Os registros não são corrigidos ou reinseridos automaticamente.

## Armazenamento e gold

Silver, quarentena e gold são gravadas em Parquet com compressão Snappy.

As tabelas gold são:

- revenue_by_category: soma do preço dos eventos purchase, associados
  aos produtos válidos e agrupados por categoria.
- event_counts: quantidade de eventos válidos por event_type.

A gold é calculada a partir dos arquivos efetivamente gravados na silver.
A ordem física das linhas dos Parquet não é garantida; consultas que
precisam de ordenação devem utilizar ORDER BY.

## Validações realizadas

A amostra produziu 60 eventos válidos, 10 produtos válidos e nenhuma
rejeição. As receitas coincidiram com o pipeline local.

O teste tests/test_etl.py verificou duplicados, identificador ausente,
preços negativos, NaN e infinito, tipo de evento inválido, timestamp
ausente e referência de produto inexistente.

O teste também confirmou a conservação das quantidades entre silver
e quarentena e a exclusão dos registros rejeitados das métricas gold.