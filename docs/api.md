# API de consulta do MercadoFácil

## Objetivo e implementação

A API disponibiliza os resultados previamente produzidos pelo pipeline.
Utiliza `ThreadingHTTPServer`, da biblioteca padrão do Python, para atender
requisições concorrentes sem adicionar um framework.

Os arquivos são carregados na inicialização. As consultas não executam Spark
nem modificam os dados. Para atualizar os resultados publicados, é necessário
executar novamente o pipeline e reiniciar a API.

Essa escolha atende à demonstração local. Para uso em produção, seriam
necessários um servidor apropriado, autenticação, controle de acesso e
monitoramento.

## Dados necessários

O diretório informado em `--input` deve conter:

- `revenue_by_category.csv`
- `top_categories.csv`
- `dashboard_dataset.csv`
- `pipeline_summary.json`

Esses arquivos são gerados pelo estágio `pipeline`.

## Inicialização com Docker

Na raiz do projeto, após gerar os resultados em `resultados/pipeline`:

```bash
docker run --rm --name mercadofacil-api \
  -p 127.0.0.1:8000:8000 \
  --mount "type=bind,source=$PWD,target=/app,readonly" \
  --workdir /app \
  mercadofacil-prova \
  /app/run.sh api \
  --input /app/resultados/pipeline \
  --port 8000
```

O servidor escuta em `0.0.0.0` dentro do contêiner. A publicação da porta
restringe o acesso ao próprio computador, em `localhost:8000`.

A execução utiliza os arquivos locais e não consulta serviços externos.
Mantenha esse terminal aberto durante as consultas. Para encerrar, pressione
Ctrl+C.

## Rotas

| Método | Caminho | Resultado |
|---|---|---|
| GET | `/health` | Estado do serviço |
| GET | `/receita-por-categoria` | Receitas ordenadas por categoria |
| GET | `/receita-por-categoria/{categoria}` | Receita da categoria informada |
| GET | `/top-categorias` | Ranking com receita e participação percentual |
| GET | `/resumo` | Resumo produzido pelo pipeline |

As respostas utilizam JSON em UTF-8, com chaves ordenadas.
Receitas e percentuais são strings com duas casas decimais.
O campo `rank` é inteiro.

## Exemplos de consulta

Em outro terminal:

```bash
curl -i http://localhost:8000/health
curl -i http://localhost:8000/receita-por-categoria
curl -i http://localhost:8000/receita-por-categoria/livros
curl -i http://localhost:8000/top-categorias
curl -i http://localhost:8000/resumo
```

Para a amostra, a consulta da categoria `livros` retorna HTTP 200:

```json
{"category": "livros", "revenue": "885.52"}
```

## Erros

Categorias inexistentes e rotas desconhecidas retornam HTTP 404, com uma
mensagem no campo `erro`.

```bash
curl -i http://localhost:8000/receita-por-categoria/inexistente
curl -i http://localhost:8000/rota-inexistente
```

Os métodos POST, PUT, PATCH, DELETE, HEAD, OPTIONS, TRACE e CONNECT retornam
HTTP 405, com o cabeçalho `Allow: GET`. Nas respostas HEAD, o corpo é omitido.

```bash
curl -i -X POST http://localhost:8000/health
```

Exemplo de corpo para POST:

```json
{"erro": "Método não permitido"}
```

## Testes automatizados

Com o contêiner `mercadofacil-api` em execução e os resultados da amostra
carregados:

```bash
docker exec mercadofacil-api \
  python -m pytest -q -p no:cacheprovider \
  /app/tests/test_api.py
```

Os testes verificam as rotas principais, formatos, resultados da amostra,
erros 404 e 405 e requisições concorrentes.

Resultado observado: 13 testes passaram.

Esta suíte é de integração. Sem API_BASE_URL definida, a fixture gera
os resultados da amostra, inicia o servidor e o encerra após os testes.
Com API_BASE_URL definida, utiliza o servidor externo informado, que deve
disponibilizar os resultados da amostra. Os valores esperados dos testes
não se aplicam a outros conjuntos de dados.
## Testes com servidor automático

Sem API_BASE_URL definida, a fixture de tests/test_api.py executa o
pipeline da amostra em diretório temporário, inicia uma API em porta
dinâmica, aguarda /health e encerra o processo ao finalizar os testes.

Não é necessário iniciar o servidor manualmente nesse modo.
Com API_BASE_URL definida, os testes usam o servidor externo informado,
que deve conter os resultados esperados da amostra.

Validação: 13 testes passaram em 19,22 segundos no Docker, com rede
externa desativada. Evidência: evidencias/teste_api_automatico.txt.
