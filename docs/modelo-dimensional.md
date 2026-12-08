# Modelo dimensional — MercadoFácil

## Escopo

Este modelo estrela é uma proposta de evolução analítica. O ETL executado no laboratório produziu silver de eventos e produtos e dois agregados gold: revenue_by_category e event_counts. As dimensões e a fato descritas abaixo não foram implantadas na AWS.

## Processo e grão

Processo de negócio: interação de usuários com produtos.

Grão da fato: uma linha por evento válido e único, identificado por event_id. Visualizações, adições ao carrinho e compras permanecem como eventos distintos.

Um evento purchase representa uma compra registrada no conjunto fornecido. Não existem pedido, quantidade de itens, desconto, frete ou devolução na fonte; portanto, não se deve inventar essas medidas ou interpretar cada evento como um pedido completo.

## Tabelas e chaves

| Tabela | Chave | Conteúdo |
|---|---|---|
| dim_data | data_sk | Data em UTC, ano, mês e dia |
| dim_produto | produto_sk | Identificador original, categoria, marca e título |
| dim_usuario | usuario_sk | Identificador original do usuário |
| dim_tipo_evento | tipo_evento_sk | view, add_to_cart ou purchase |
| fato_evento | event_id | Chaves das dimensões, instante, valor e contador |

As chaves substitutas das dimensões isolam o modelo dos identificadores da origem. event_id permanece como identificador do evento e chave da fato.

Cada dimensão possui relação de um para muitos com a fato. A carga deve garantir que cada chave estrangeira encontre exatamente uma dimensão.

## Medidas

- quantidade_eventos: constante 1, aditiva.
- valor_evento: price do evento, armazenado como DECIMAL(28,8).
- receita: medida derivada que soma valor_evento somente para purchase.
- quantidade_compras: contagem dos eventos purchase.
- ticket por evento de compra: receita dividida pela quantidade de compras.

Somar valor_evento de todos os tipos não representa receita: visualizações e adições ao carrinho também possuem price.

A proporção de eventos purchase sobre todos os eventos pode ser calculada, mas não corresponde automaticamente à taxa de conversão de usuários ou sessões. O conjunto não contém identificador de sessão.

## Histórico e integridade

A proposta inicial utiliza dimensão de produto tipo 1: mudanças sobrescrevem atributos anteriores. Assim, uma alteração de categoria pode modificar a interpretação de consultas históricas.

Se o requisito for preservar a categoria vigente no instante da interação, deve-se adotar tipo 2, com início e fim de vigência e associação temporal durante a carga.

O valor financeiro deve vir do evento, preservando o preço registrado naquele instante, e não do preço atual do produto.

A carga proposta deve:

1. Aplicar as validações e a quarentena da silver.
2. Carregar dimensões antes da fato.
3. Resolver as chaves substitutas sem multiplicar eventos.
4. Garantir unicidade de event_id e integridade referencial.
5. Reconciliar contagens e receita com os agregados já validados.

## Consulta de negócio

Pergunta: qual foi a receita mensal por categoria, quantas compras foram registradas e qual foi o valor médio por evento de compra?

O arquivo `sql/modelo_dimensional.sql` contém DDL relacional de referência e a consulta. O dialeto é SQLite, permitindo validar a estrutura localmente. A geração das chaves e a carga dos dados não estão implementadas nesse arquivo.

Esse DDL não deve ser executado diretamente no Athena: tabelas externas exigem definição de formato e localização, e a integridade deve ser garantida pelo processo de carga.

## Limites de interpretação

Reviews têm outro grão: uma avaliação por review_id. Uma futura fato_avaliacao deve permanecer separada da fato_evento. Relacionar diretamente todos os eventos a todas as avaliações de um produto multiplicaria linhas e poderia inflar a receita.

Features são entradas derivadas para ML, não uma dimensão de negócio. Seu uso exige rastreabilidade até o evento e cuidado para não incluir informações futuras ou o próprio alvo.
