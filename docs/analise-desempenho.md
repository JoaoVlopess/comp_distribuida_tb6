# Análise da campanha oficial do Music Service

Máquina `9d10f1cf65d0` · Intel Core Ultra 7 155H · 23/11/2026 22:21 a 23/11/2026 23:21 BRT (início das janelas).
36 de 36 rodadas. 224.276 chamadas, 403 falhas, 0 falhas semânticas. Repetições por combinação 1.

[Auditoria](../results/official/9d10f1cf65d0/20261124T012040Z/audit.json) · [CSV por rodada](../results/official/9d10f1cf65d0/20261124T012040Z/processed/rounds.csv) · [Comparação e percentis consolidados](../results/official/9d10f1cf65d0/20261124T012040Z/processed/comparison.csv)

Nos gráficos, o eixo horizontal mostra usuários virtuais. O eixo vertical usa a unidade da métrica. O gráfico de corpo compara tecnologias a uma carga comum. Os valores nos gráficos usam mediana das rodadas quando há mais de uma repetição.

## Latência média e mediana

**Medição.** Medianas em ms a 100 usuários. C1 REST 2.133,7, SOAP 10.003,4, GraphQL 4.417,4, gRPC 2.058,5 · C2 REST 432,4, SOAP 780,7, GraphQL 777,3, gRPC 386,9 · C3 REST 284,1, SOAP 367,0, GraphQL 493,2, gRPC 291,6. Médias em C1, a 100: REST 2.206,1, SOAP 9.969,7, GraphQL 4.480,3, gRPC 2.092,9.

**Interpretação.** C1 coloca serialização e parsing de 1.000 usuários no caminho crítico. GraphQL executa a seleção e monta o envelope JSON. REST serializa a representação inteira com FastAPI. SOAP valida e monta XML tipado. gRPC monta a resposta Protobuf. A fila de cada servidor e o tempo de SQL também entram no resultado.

**Conclusão.** A média é sensível à cauda. Compare mediana e média na mesma carga, dentro do mesmo cenário.

**Fala para a defesa.** Medimos a chamada completa até a desserialização. Em C1, a 100 usuários, gRPC ficou em 2.058,5 ms na mediana e SOAP em 10.003,4 ms. Essa consulta retorna mil usuários. O custo do formato, do framework e da execução em uma CPU influencia a diferença. A curva de cada cenário ajuda a observar o custo de manter mais chamadas simultâneas.

![mean_ms](../results/official/9d10f1cf65d0/20261124T012040Z/charts/mean_ms.png)

![p50_ms](../results/official/9d10f1cf65d0/20261124T012040Z/charts/p50_ms.png)

## Percentis de cauda

**Medição.** P95 a 100 usuários, em ms. C1 REST 3.120,8, SOAP 10.035,1, GraphQL 5.137,5, gRPC 2.465,1 · C2 REST 656,2, SOAP 1.140,0, GraphQL 992,4, gRPC 524,8 · C3 REST 356,5, SOAP 465,0, GraphQL 598,3, gRPC 449,1. P99 de C1: REST 3.824,3, SOAP 10.124,9, GraphQL 5.444,5, gRPC 3.030,4.

**Interpretação.** Quando poucas chamadas ficam muito lentas, o P95/P99 pode crescer de forma desproporcional. As amostras incluem chamadas com falha e seus tempos de espera. As threads, o pool e o SO são candidatos para explicar espera. A coleta não decompõe a latência por etapa.

**Conclusão.** A cauda identifica risco para objetivos de latência. Perfis por camada seriam necessários para atribuir a causa.

**Fala para a defesa.** P95 é a latência abaixo da qual ocorreram cerca de 95% das amostras. Em C1 a 100, REST teve mediana de 2.133,7 ms e P99 de 3.824,3 ms. A variação da cauda reflete a experiência das chamadas lentas. Fila, escalonamento, contenção ou timeout são hipóteses para investigar com os logs.

![p95_ms](../results/official/9d10f1cf65d0/20261124T012040Z/charts/p95_ms.png)

![p99_ms](../results/official/9d10f1cf65d0/20261124T012040Z/charts/p99_ms.png)

## Vazão total e de sucesso

**Medição.** Sucessos/s a 100. C1 REST 43,9, SOAP 0,9, GraphQL 22,0, gRPC 46,6 · C2 REST 201,3, SOAP 112,0, GraphQL 117,4, gRPC 221,4 · C3 REST 299,4, SOAP 227,6, GraphQL 180,5, gRPC 280,5. No C1, maior vazão a 10 usuários em REST (64,9 sucessos/s) e a 100 em gRPC (46,6 sucessos/s). Crescimento em C3 do início ao fim, com aquecimento: REST +17.882, SOAP +14.142, GraphQL +10.894, gRPC +17.146.

**Interpretação.** O modelo é fechado. Cada usuário espera 50 ms depois de uma tentativa. Quando as respostas demoram, o próprio cliente reduz o ritmo. Em C3 o PostgreSQL mantém índice único de e-mail e confirma cada escrita, além de retornar os campos com o timestamp. Em C1, SOAP caiu de 9,5 para 0,9 sucessos/s de 50 para 100 usuários (−90,9%).

**Conclusão.** O maior RPS é uma observação da operação e do ambiente testados. A vazão útil usa sucessos.

**Fala para a defesa.** Vazão de sucesso divide as chamadas bem-sucedidas pelos 45 segundos de medição. A 100 usuários, as maiores vazões foram C1 gRPC, C2 gRPC, C3 REST. Quando a taxa se estabiliza e a latência aumenta, mais simultaneidade pode estar ocupando fila. Em C3, cada sucesso grava um usuário e as bases finais refletem ritmos diferentes de inserção.

![rps](../results/official/9d10f1cf65d0/20261124T012040Z/charts/rps.png)

![success_rps](../results/official/9d10f1cf65d0/20261124T012040Z/charts/success_rps.png)

## Taxa de falhas

**Medição.** Total de falhas: 403 em 224.276 chamadas medidas (0,180%). Semânticas: 0. Maior taxa em soap-c1-100-r1: 90,930% (391 de 430). Causa mais frequente: ReadTimeout. CPU média da API 100,5%, gerador 15,3% e banco 4,7%.

**Interpretação.** Falhas na janela íntegra são parte do experimento. Um timeout pode ocorrer antes de chegar a resposta, inclusive após o commit de uma escrita. A reconciliação de C3 compara sucessos do cliente e estado final registrado. soap-c3-100-r1 registrou 14.142 inserções e 14.132 sucessos informados pelo cliente no aquecimento e na medição, diferença de 10. Timeouts próximos de 10 s limitam a cauda observável pelo cliente. A auditoria mantém as causas por rodada.

**Conclusão.** Leia a taxa junto com latência de cauda e vazão. Uma chamada lenta pode continuar sendo sucesso.

**Fala para a defesa.** Registramos 403 em 224.276 chamadas medidas (0,180%). A taxa divide falhas pelo total da janela estável. Maior taxa em soap-c1-100-r1: 90,930% (391 de 430). Causa mais frequente: ReadTimeout. CPU média da API 100,5%, gerador 15,3% e banco 4,7%. A mesma regra classifica erros HTTP, SOAP Fault, errors de GraphQL, status gRPC e divergência semântica. Confira a cauda, o consumo de CPU e a vazão de sucesso.

![failure_pct](../results/official/9d10f1cf65d0/20261124T012040Z/charts/failure_pct.png)

## CPU e memória

**Medição.** Maiores médias por rodada. API 100,8% (grpc-c2-050-r1), gerador 59,4% (soap-c1-010-r1), banco 14,8% (grpc-c3-050-r1). Memória média máxima da API 164,1 MiB. CPU de API no C1 a 100: REST 99,3, SOAP 100,5, GraphQL 100,1, gRPC 100,1.

**Interpretação.** ASGI, WSGI e gRPC têm caminhos de execução distintos, mesmo com 16 threads e pool 16. A amostra de CPU do Docker é normalizada por CPU lógica. Sob cota, tempo de espera também pode aumentar com fila. O processo Python do gerador usa gevent e grpcio também possui componentes nativos.

**Conclusão.** Consumo de CPU e memória ajuda a localizar hipóteses. A coleta não inclui perfil de CPU por função, IO do PostgreSQL ou cache miss.

**Fala para a defesa.** Cada API recebeu a mesma cota de uma CPU e 512 MiB. A maior média de CPU de API foi 100,8%. No gerador, a maior média foi 59,4%. Quando a CPU da API se aproxima da cota, mais usuários podem elevar a fila. A telemetria indica a pressão observada, sem revelar quanto tempo cada função consumiu.

![api_cpu_pct](../results/official/9d10f1cf65d0/20261124T012040Z/charts/api_cpu_pct.png)

![api_mem_mib](../results/official/9d10f1cf65d0/20261124T012040Z/charts/api_mem_mib.png)

## Tamanho do corpo da resposta

**Medição.** Corpos bem-sucedidos em bytes a 10 usuários. C1 REST 124.287, SOAP 232.580, GraphQL 146.310, gRPC 52.766 · C2 REST 2.714, SOAP 5.108, GraphQL 3.146, gRPC 973 · C3 REST 150, SOAP 522, GraphQL 202, gRPC 74.

**Interpretação.** JSON repete nomes dos campos. SOAP inclui as tags e envelope XML. GraphQL inclui o envelope data, usa IDs como strings e devolve todos os campos. Protobuf usa números de campo e representação binária. HTTP/2 e HTTP/1.1 têm overhead próprio fora da comparação de corpo.

**Conclusão.** Em C1 a 10, REST teve 124.287 bytes e mediana de 97,5 ms. gRPC teve 52.766 bytes e mediana de 152,4 ms.

**Fala para a defesa.** Em C1 a 10 usuários, gRPC transmitiu 52.766 bytes por resposta bem-sucedida e SOAP 232.580 bytes. São bytes do corpo, excluindo cabeçalhos e frames. Mensagens menores podem reduzir trabalho de transmissão e cópia, mas a latência também depende do cliente, do framework e do banco.

![mean_bytes](../results/official/9d10f1cf65d0/20261124T012040Z/charts/mean_bytes.png)

## Comportamentos entre cargas

**Medição.** Nenhuma queda acima de 10% na média de latência entre cargas adjacentes. Em C1, SOAP caiu de 9,5 para 0,9 sucessos/s de 50 para 100 usuários (−90,9%). Variação de vazão de sucesso em C1 de 50 para 100: REST -22,2%, SOAP -90,9%, GraphQL -5,1%, gRPC 12,5%.

**Interpretação.** Mais usuários podem elevar fila e contenção. RPS estável com CPU alta e latência crescente é compatível com capacidade de serviço limitada. Quedas inesperadas também podem refletir escalonamento, mistura de IDs, caches, pressão no gerador ou variabilidade da única rodada.

**Conclusão.** As anomalias são pontos para medir de novo em repetições pareadas e testes com perfis por camada.

**Fala para a defesa.** Nenhuma queda acima de 10% na média de latência entre cargas adjacentes. Em C1, SOAP caiu de 9,5 para 0,9 sucessos/s de 50 para 100 usuários (−90,9%). Compare contagem, falhas, CPU e cauda na mesma janela antes de atribuir uma causa. As diferenças entre C1 e C3 também refletem a quantidade de dados e o trabalho de persistência.

## Limitações

**Medição.** Máquina 9d10f1cf65d0, Intel Core Ultra 7 155H. 36 rodadas oficiais.

**Interpretação.** Diferenças envolvem componentes concretos e o estado do host durante a coleta. Não se identificou causalidade isolada de formato, transporte, GIL, banco ou escalonador.

**Conclusão.** Use os resultados para comparar as implementações documentadas na mesma carga.

**Fala para a defesa.** Banco, API e Locust compartilharam um host Docker Desktop com WSL2. O serviço, o driver, o formato de saída e o servidor foram medidos em conjunto. Cada célula usa a cobertura indicada no CSV, e o experimento representa três operações com espera fixa em malha fechada.

## Conclusão

**Medição.** Cobertura de 36/36 rodadas e 403 em 224.276 chamadas medidas (0,180%).

**Interpretação.** Os mecanismos compartilham um banco e um domínio, oferecendo contratos e experiências de implementação distintos. Os ganhos observados são condicionados às cargas e ao ambiente.

**Conclusão.** A escolha tecnológica depende dos consumidores, do contrato e dos requisitos de desempenho do cenário.

**Fala para a defesa.** Concluímos a equivalência com 124 casos de integração. A campanha oficial teve 224.276 chamadas. Tamanho do corpo, cauda de latência e vazão de sucesso são dimensões complementares. O protocolo, o servidor e o tipo de operação influenciam a estratégia de integração escolhida para o projeto.
