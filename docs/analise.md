# Análise dos resultados

## Dados e alcance

Foram utilizados dados sintéticos com seed 42. A amostra contém 60 eventos e 10 produtos; a execução em escala contém 5.000.000 de eventos, 250.000 produtos e 1.250.000 avaliações.

Os resultados descrevem o conjunto gerado. Não constituem evidência sobre consumidores reais nem demonstram relações causais.

## Receita por categoria

Na amostra, a receita total foi 1816,26: livros liderou com 885,52, seguido de eletrônicos com 679,58 e moda com 251,16.

Em escala:

| Categoria | Receita |
|---|---:|
| casa | 25766547,13 |
| eletronicos | 25745953,17 |
| moda | 25674345,26 |
| livros | 25315759,77 |
| esporte | 25076682,32 |
| **Total** | **127579287,65** |

Casa ficou em primeiro lugar, mas as cinco categorias apresentaram valores próximos. Portanto, a liderança não indica forte concentração. O ranking da pequena amostra também não representa o ranking em escala.

Os valores foram calculados a partir do preço registrado nos eventos purchase. A moeda não está especificada na fonte; não se presume que os valores estejam em reais.

A receita consultada no Athena foi comparada ao CSV local com Decimal e apresentou igualdade por categoria.

## Distribuição dos eventos

| Tipo | Quantidade em escala |
|---|---:|
| view | 3002011 |
| add_to_cart | 1497651 |
| purchase | 500338 |
| **Total** | **5000000** |

Aproximadamente 60,04% dos eventos são visualizações, 29,95% são adições ao carrinho e 10,01% são compras.

Essas proporções descrevem tipos de eventos. Elas não formam automaticamente um funil: não foi demonstrado que uma visualização, uma adição ao carrinho e uma compra correspondam à mesma jornada ou sessão.

As contagens obtidas no Athena coincidiram com o resumo do pipeline local.

## Classificação de conversão

Foram utilizados price, price_ratio e user_bucket para prever converteu. A variável event_type_idx foi excluída para evitar vazamento direto do alvo.

A comparação utilizou divisão aleatória de 70% para treino e 30% para teste, random_state 42, e um baseline que sempre prevê a classe majoritária do treino.

| Conjunto | Modelo | Acurácia | Acurácia balanceada |
|---|---|---:|---:|
| Amostra | Baseline majoritário | 88,89% | 50,00% |
| Amostra | Árvore de decisão | 94,44% | 75,00% |
| Escala | Baseline majoritário | 90,00% | 50,00% |
| Escala | Árvore de decisão | 81,12% | 49,94% |

Na amostra, o teste possui somente 18 registros e duas compras. A árvore acertou uma dessas compras. Esse número é insuficiente para sustentar uma conclusão robusta sobre generalização.

Em escala, o teste possui 1.500.000 registros. A matriz de confusão da árvore, com linhas reais e colunas previstas nas classes [0, 1], foi:

| Classe real | Previsto 0 | Previsto 1 |
|---|---:|---:|
| 0 | 1200281 | 149792 |
| 1 | 133479 | 16448 |

A árvore identificou 16448 das 149927 compras do teste, um recall de aproximadamente 10,97%. Produziu também 149792 falsos positivos.

A acurácia ficou cerca de 8,89 pontos percentuais abaixo do baseline, e a acurácia balanceada ficou próxima de 50%. Portanto, não foi demonstrada capacidade preditiva útil nessa configuração.

Esse comportamento é compatível com pouco sinal nas variáveis e possível sobreajuste, mas o experimento não isola suas causas. Não se deve atribuir o resultado exclusivamente a um desses fatores sem investigação adicional.

Melhorias propostas:

- Examinar como o gerador relaciona as variáveis ao alvo.
- Comparar árvores com profundidade limitada e regressão logística.
- Avaliar precisão, recall, F1 e curva precisão-recall.
- Utilizar validação temporal quando houver histórico representativo.
- Garantir que as variáveis estejam disponíveis antes da conversão.
- Comparar desempenho em diferentes divisões e períodos.

A evidência numérica está em `evidencias/ml_baseline.txt`.

## Sentimento das avaliações

Em escala, o classificador por léxico produziu:

| Classe | Quantidade |
|---|---:|
| neg | 416584 |
| neu | 416760 |
| pos | 416656 |
| **Total** | **1250000** |

As classes ficaram próximas de um terço do total. Isso descreve a saída do método sobre os textos sintéticos, sem comprovar satisfação real dos clientes.

Não houve avaliação contra rótulos humanos. A nota rating não foi utilizada como verdade de referência. O método também não interpreta adequadamente ironia ou negações compostas.

Uma evolução seria construir uma amostra rotulada, examinar erros e comparar o léxico com um modelo supervisionado.

### Comparação entre sentimento e rating

As avaliações foram relacionadas à saída do NLP por review_id.
A conferência verificou identificadores únicos e correspondência
completa: 15 avaliações na amostra e 1.250.000 em escala.

| Rating | neg | neu | pos | Total em escala |
|---|---:|---:|---:|---:|
| 1 | 207701 | 0 | 0 | 207701 |
| 2 | 208883 | 0 | 0 | 208883 |
| 3 | 0 | 416760 | 0 | 416760 |
| 4 | 0 | 0 | 208363 | 208363 |
| 5 | 0 | 0 | 208293 | 208293 |

Considerando notas 1 e 2 como negativas, 3 como neutra e 4 e 5
como positivas, houve concordância de 100% nos dois conjuntos.
Na amostra, não houve avaliações com nota 5.

Essa concordância descreve os dados sintéticos e não equivale
a acurácia contra rótulos humanos. O resultado é compatível com
um alinhamento entre os textos e as notas no gerador, hipótese
que exige inspecionar sua lógica. Não demonstra generalização
para avaliações reais.

## Qualidade e execução

Na validação local da amostra, a silver preservou 60 eventos e 10 produtos, com chaves únicas e nenhum registro rejeitado. Os resultados gold coincidiram com o pipeline.

Um teste separado introduziu registros inválidos para verificar a quarentena. A ausência de rejeições na amostra original não significa que a validação seja desnecessária.

O pipeline local em escala terminou em 73 segundos. O Glue terminou em 97 segundos na amostra e 142 segundos em escala. Os escopos das duas implementações diferem, impedindo comparação direta de velocidade.

## Organização física

A consulta comparativa do Athena produziu resultados iguais nos dois formatos, com reutilização de resultados desativada:

| Formato | Bytes lidos | Tempo total |
|---|---:|---:|
| JSONL | 653966625 | 1883 ms |
| Parquet | 12552187 | 1516 ms |

A redução de leitura foi de 98,08%. Os resultados apoiam o uso de Parquet para essa consulta, que acessa apenas duas colunas.

Houve apenas uma execução por formato. Compressão e leitura colunar atuam conjuntamente; não houve experimento de particionamento. Os tempos não sustentam uma promessa geral de desempenho.

## Próximas melhorias

Prioridades: tornar os testes da API independentes de um servidor iniciado manualmente, ampliar a avaliação do ML, definir processamento incremental e histórico de produtos, e avaliar particionamento conforme consultas reais.

O modelo dimensional documentado é uma proposta. A execução atual entrega os agregados gold, sem implementar a carga das dimensões e da fato propostas.
