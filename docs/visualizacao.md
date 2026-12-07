# Visualização dos resultados

## Fonte dos dados

Os gráficos utilizam resultados/dashboard_dataset.csv, produzido pelo
estágio viz a partir do ranking gerado pelo estágio dw.

A receita considera somente eventos purchase, usando o preço registrado
no evento e a categoria obtida no catálogo de produtos.

O percentual representa a participação na soma das receitas das categorias
presentes no ranking. Quando houver mais de cinco categorias, esse
percentual não representará a participação em todo o catálogo.

## Receita por categoria

![Receita por categoria](img/receita_por_categoria.png)

Pergunta de negócio: quais categorias do ranking geram mais receita?

Escolhi barras horizontais porque permitem comparar os valores e ler
os nomes das categorias. O eixo começa em zero para preservar a proporção
visual entre as receitas.

Na amostra, livros apresenta receita de 885,52, seguido por eletrônicos,
com 679,58, e moda, com 251,16.

Esses resultados descrevem receita, mas não permitem concluir quais
categorias têm maior lucro, pois não incluem custos e margens.

## Concentração da receita

![Concentração da receita](img/concentracao_receita.png)

Pergunta de negócio: quanto da receita do ranking se concentra nas
primeiras categorias?

Escolhi uma curva acumulada para mostrar o aumento da participação
conforme as categorias são incluídas na ordem do ranking.
O eixo horizontal representa a ordem das categorias, e não o tempo.

Livros representa 48,76% da receita do ranking. Com eletrônicos,
a participação acumulada chega a 86,18%. Ao incluir moda, chega
a 100,01%, devido à soma dos percentuais arredondados do CSV.

A concentração nas duas primeiras categorias indica que mudanças em
suas vendas podem afetar bastante a receita desta amostra.

## Limitações

A amostra é pequena e sintética. Os gráficos não comprovam tendências
do mercado nem justificam, isoladamente, decisões de investimento.

A análise comercial também precisaria considerar custos, margens,
quantidade de compras, sazonalidade e satisfação dos clientes.

## Reprodução

A partir da raiz do repositório, dentro do ambiente Docker com
as dependências instaladas:

python src/graficos.py --input resultados/dashboard_dataset.csv --output-dir docs/img

O script utiliza Matplotlib 3.8.4 com o backend Agg, permitindo gerar
os PNGs sem interface gráfica e sem acesso à internet durante a execução.