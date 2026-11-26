# Auditoria da expansão Python × Java

## Base histórica verificada

O workspace é `C:\compDist\trab6\comp_distribuida_tb6`. A branch `main` começou limpa. O HEAD local e o remoto apontavam para `a5e9f396841cf5d8a07138d0b26a75da7994fa49`. A auditoria original registra 142 testes Python aprovados na versão corrigida, 12 pilotos e 36 rodadas históricas com 224.276 tentativas, 403 timeouts e zero divergências semânticas. A versão medida antecede a correção de snapshot concorrente. O PPTX de 21 slides e o guia de 30 páginas seguem disponíveis nas versões originais.

- [Resultados históricos](../../results/official/9d10f1cf65d0/20261124T012040Z/audit.json)
- [Testes Python pós-auditoria](../../results/audit/pytest-post-audit.xml)
- [Auditoria original](../AUDITORIA_FINAL_TRABALHO6.md)

## Evidência da nova versão

| Verificação | Evidência |
|---|---|
| Oito APIs no Compose | [Compose](../../compose.yaml), [limites inspecionados](../../results/multilang/validation/compose-resources.json) e [roteiro de reprodução](reproducao.md) |
| 18 operações por API, 144 exposições | [Contrato](contrato-funcional.md), [casos F01–F31](../../tests/integration/test_equivalence.py) e matriz por linguagem e tecnologia |
| Leitura concorrente | [Regressão Python](../../tests/integration/test_read_snapshot.py) e [regressão Java](../../java/src/test/java/musicservice/service/PlaylistSnapshotTest.java) |
| Interoperabilidade | [Testes entre pilhas](../../tests/integration/test_multilang.py) |
| Reapuração dos números | [Auditor com biblioteca padrão](../../scripts/audit_multilang.py) |

O ambiente usado para funcionalidade permitiu os oito healthchecks. Foram observados contêineres de outro projeto no host Docker. A campanha comparativa os monitora como possível fonte de variação. Uma repetição por célula limita inferências sobre variabilidade entre rodadas.

### Testes executados

270 casos pytest e 8 JUnit passaram na versão final. Os 248 casos de rede completam a matriz de 31 casos por interface. Quatro casos adicionais atravessam as duas pilhas, incluindo atualização concorrente, restrição de unicidade e forma canônica de domínios internacionais. As duas regressões JUnit injetam uma exclusão confirmada entre os SELECTs de duas operações no PostgreSQL. [Relatório pytest](../../results/multilang/validation/pytest.xml) · [Matriz funcional](../../results/multilang/validation/functional-matrix.csv) · [Regressão JUnit](../../results/multilang/validation/TEST-musicservice.service.PlaylistSnapshotTest.xml)

A primeira rodada de testes de rede teve 24 falhas relacionadas ao código de SOAP Fault. O resolvedor genérico do Spring-WS precedia a tradução de erros de domínio e de validação XML. A ordem explícita do resolvedor corrigiu as falhas. [JUnit antes da correção](../../results/multilang/validation/pytest-before-soap-fix.xml)

Antes da campanha oficial, foi corrigida a normalização Java para domínios internacionalizados. A campanha-piloto de diagnóstico `20261124T123129Z` preserva três rodadas completas, 1.727 requisições e zero falhas. As rodadas de aceitação usam a imagem posterior ao ajuste.

A auditoria independente recalculou os totais das duas campanhas Python arquivadas e validou 550 hashes primários, 32 hashes derivados e 35 hashes dos arquivos da versão medida. As fontes históricas vêm do arquivo de auditoria ou do snapshot Git pré-expansão. Os arquivos de resultados históricos foram preservados.

### Calibração dos pilotos

Os 24 pilotos da versão final registraram 12.513 chamadas e zero falhas. Cada servidor atendeu três cenários a cinco usuários. A prontidão mediana foi de 3,32 s em Python e 14,26 s em Java. A medida inclui inicialização e detecção pelo healthcheck e é separada da latência das chamadas.

Entre as janelas de 5–10 e 10–15 segundos de aquecimento, a mediana do número de sucessos passou de 317 para 314 em Python e de 381 para 394,5 em Java. A latência média mediana das janelas Java passou de 14,48 ms para 12,35 ms. Esses pilotos indicam a dimensão do transiente inicial em baixa carga. O plano manteve os 15 s comuns, a rampa e a janela de 45 s históricos. JIT, abertura de conexões, caches, GC e rampa coexistem nesses dados. A estimativa baseada nos pilotos foi de 96,9 min para 72 rodadas. [Auditoria dos pilotos](../../results/multilang/pilots/9d10f1cf65d0/20261124T124818Z/independent-audit.json)

### Campanha oficial

A coleta comparativa `20261124T130751Z` começou às 10h07 de 24/11/2026, horário de Fortaleza. Terminou às 03h05min46s de 26/11, com **72/72 rodadas válidas, 859.387 tentativas, 858.560 sucessos e 827 falhas (0,09623%)**. Todas as falhas classificadas foram `ReadTimeout`. Houve zero divergências semânticas segundo a validação dos cenários. [Plano](../../results/multilang/official/9d10f1cf65d0/20261124T130751Z/plan.csv) · [Inventário](../../results/multilang/official/9d10f1cf65d0/20261124T130751Z/environment.json) · [Reapuração independente](../../results/multilang/official/9d10f1cf65d0/20261124T130751Z/independent-audit.json)

| Fase | Rodadas | Tentativas | Sucessos | Timeouts |
|---|---:|---:|---:|---:|
| Original, 24/11 | 13 | 56.732 | 55.911 | 821 |
| Retomada, 26/11 | 59 | 802.655 | 802.649 | 6 |
| Campanha oficial | 72 | 859.387 | 858.560 | 827 |

A retomada ocorreu às 01h50min58s de 26/11. Encontrou Docker operacional e o projeto parado. O mecanismo `--campaign-dir` retomou o mesmo plano, imagens e massa. O manifesto original teve 156 hashes conferidos, dos quais seis correspondem aos arquivos movidos da tentativa parcial `python-graphql-c1-010-r1` para `incomplete/`. Os outros arquivos mantiveram os caminhos e bytes originais. O manifesto final contém 76 hashes de fonte e 821 hashes primários. O manifesto derivado confere 222 arquivos, incluindo 219 figuras, dois CSVs e a auditoria de consolidação. [Registro de retomada](../../results/multilang/official/9d10f1cf65d0/20261124T130751Z/retomada/) · [Manifesto primário](../../results/multilang/official/9d10f1cf65d0/20261124T130751Z/manifest.json) · [Manifesto derivado](../../results/multilang/official/9d10f1cf65d0/20261124T130751Z/processed/manifest.json)

A máquina `9d10f1cf65d0` tem Intel Core Ultra 7 155H, 16 núcleos físicos, 22 lógicos e 15,37 GiB de RAM visível. A coleta usou Windows 11, Docker Desktop Engine 29.4.3, Compose 5.1.3 e kernel WSL2 6.6.114.1. Os IDs das quatro imagens foram iguais nas duas fases e nos pilotos de aceitação. O inventário registra Python 3.11.13, Java Temurin 21.0.9+10 e PostgreSQL 17.11 nas imagens. A memória reportada da VM aumentou 24 KiB entre as fases. Os marcadores registram zero contêineres externos ativos. Processos do host e atividade fora dos contêineres ficaram sem amostragem. O par GraphQL C1 a 10 VUs atravessou a interrupção de 24 para 26/11.

Cada rodada teve 15 s previstos de aquecimento, 45 s monotônicos de medição, uma API com 1 vCPU, 512 MiB, 16 workers e pool de 16, e timeout de 10 s no cliente. A diferença entre timestamps de parede da janela variou de 44,995 a 45,088 s. O aquecimento observado variou de 15,000 a 15,051 s e ficou fora dos totais. O início de cada amostra determina a fase, inclusive nas chamadas que terminam durante a drenagem. A assinatura SHA-256 da massa foi igual nas 72 rodadas, com 1.000 usuários, 10.000 músicas, 2.000 playlists, 40.000 vínculos e os mesmos índices. Cada papel teve 14 a 15 amostras Docker por rodada dentro da janela. [Parâmetros e telemetria](../../results/multilang/official/9d10f1cf65d0/20261124T130751Z/raw/) · [CSV por rodada](../../results/multilang/official/9d10f1cf65d0/20261124T130751Z/processed/rounds.csv)

O primeiro par registrou 400 timeouts de leitura em 400 tentativas Java e 415 em 415 tentativas Python. A CPU média da API foi 104,73% e 100,43% de um núcleo, respectivamente. O PostgreSQL ficou em 9,36% e 1,14%, e o gerador em 2,05% e 4,71%. O Waitress informou fila de até 83 tarefas. Os 97 registros de pausa de GC Java com timestamp na janela somam 19,39 s. Ambas as janelas tiveram zero sucessos e tamanho de corpo bem-sucedido indisponível. [Dados Java](../../results/multilang/official/9d10f1cf65d0/20261124T130751Z/raw/java-soap-c1-100-r1) · [Dados Python](../../results/multilang/official/9d10f1cf65d0/20261124T130751Z/raw/python-soap-c1-100-r1)

Nos pilotos a cinco usuários, o Zeep concluiu 80 chamadas Java e 63 Python sem falha. O corpo médio foi 199.544 B em Java e 232.580 B em Python, também observados em C1 a 10 e 50 VUs. Em ambas as pilhas, C1 caiu para zero sucessos a 100 VUs. Em Python, o Waitress passou de fila máxima de 35 a 50 VUs para 83 a 100 VUs. A soma de pausas Serial GC Java foi 17,87 s a 10 VUs, 23,30 s a 50 e 19,39 s a 100. Houve sucessos nas duas cargas menores. CPU, fila e pausas sustentam a hipótese de pressão no caminho da API, e o GC observado também ocorreu em cargas com sucessos. A telemetria não isola serialização, fila Tomcat, espera por pool, SQL ou efeito do JIT. [Análise de desempenho](analise-desempenho.md)

As demais falhas foram seis timeouts em SOAP Python C2 a 100 VUs e seis em SOAP Python C3 a 100 VUs. Em C3, a coleta encontrou 12.763 inserções contra 12.753 sucessos observados no cliente, considerando aquecimento e medição. A diferença é compatível com escritas confirmadas sem resposta percebida. A evidência reconcilia totais agregados. [Reconciliação de escrita](../../results/multilang/official/9d10f1cf65d0/20261124T130751Z/raw/python-soap-c3-100-r1/writes.json)

### Leitura das curvas na defesa

- **REST.** Java obteve maior vazão de sucesso nos nove pares. Em C1, o corpo REST tem 124.287 B nas duas linguagens. A 100 VUs, Java fez 187,1 sucessos/s e Python fez 46,0. Em Java C1, a sequência 175,4 → 97,6 → 187,1 sucessos/s inclui uma queda a 50 VUs. A mediana da própria rodada de 50 caiu de 591,0 ms nos primeiros 15 s para 386,0 ms nos últimos. Aquecimento residual é plausível, e as rodadas C1 ocorreram em fases distintas. FastAPI/Uvicorn, Spring MVC/Tomcat, mapeamento de objetos e codificação JSON são componentes do tratamento. A medição não separa seus custos.
- **SOAP.** Java teve maior vazão de sucesso em oito pares. O empate foi zero sucessos a 100 VUs em C1. De 10 para 50 VUs, a vazão de C1 cresce pouco enquanto o P95 aumenta. A 100, as tentativas começam a acumular timeouts. Waitress mostra fila e Java registra pausas do coletor. A soma de pausas Java a 50 VUs foi maior que a 100 VUs e a rodada ainda teve sucessos. O cliente Zeep, a listagem de 1.000 registros, o WSDL e o timeout permanecem constantes.
- **GraphQL.** Java teve maior vazão de sucesso nos nove pares. Em C1, a vazão Python ficou entre 22,6 e 24,7 sucessos/s nas três cargas enquanto o P95 foi de 674,8 para 4.830,1 ms. Em C3, de 50 a 100 VUs, Java caiu de 662,5 para 204,9 sucessos/s e Python de 147,3 para 90,4. A CPU Java passou de 86,9% a 101,4%, com P95 de 61,5 a 832,9 ms. A forma é compatível com contenção sob carga. Strawberry e GraphQL Java lidam com a mesma seleção de campos. Execução do schema, serialização e JDBC/ORM ficaram agregados.
- **gRPC.** Java teve maior vazão de sucesso nos nove pares. Em C1, a vazão Java estabilizou entre 224,2 e 221,4 sucessos/s de 50 a 100 VUs, com CPU próxima de 100% e P95 de 265,0 a 627,9 ms. Em C2 e C3, Java continuou ganhando vazão até 1.437,0 e 1.571,2 sucessos/s, respectivamente. C2 Java a 100 VUs mediu aproximadamente 973 B por mensagem gRPC e 2.714 B no corpo REST. A magnitude depende da representação e inclui o trabalho de consultas, processamento e formato da resposta.
- **Recursos.** Java apresentou maior memória média em todos os 36 pares. A mediana das médias por rodada foi 209,8 MiB em Java e 69,4 MiB em Python. SOAP Java C1 a 50 VUs teve a maior média de memória, 401,2 MiB. O maior consumo médio de CPU do banco foi 89,47% de um núcleo, em gRPC Java C2 a 100 VUs. O banco tinha dois núcleos de cota. O maior consumo médio do gerador foi 80,59%, em REST Java C3 a 100. CPU agregada não mede espera em SQL ou no pool.

As 36 comparações correspondem às mesmas condições nominais dentro dos pares. Cada célula foi executada uma vez e 13 medições antecederam a retomada. A variação de JIT, carregamento de classes, conexões e caches é hipótese para parte dos transientes. Os dados sustentam conclusões sobre as pilhas, cenários e recursos medidos. [Tabelas e gráficos](analise-desempenho.md) · [CSV pareado](../../results/multilang/official/9d10f1cf65d0/20261124T130751Z/processed/paired.csv)

### Conferência com o enunciado original

| Página | Requisito | Evidência |
|---|---|---|
| 3–4 | Origem, características, vantagens, desvantagens e código em uma mesma linguagem | PPTX e roteiro. As quatro tecnologias estão completas em Python e replicadas em Java |
| 5–6 | CRUD, cardinalidades e cinco consultas | Contrato, diagramas e 248 casos de rede, além dos quatro testes cruzados e das regressões |
| 3–4 | Testes sob cargas diferentes, gráficos e análise crítica | 72 rodadas com 10, 50 e 100 VUs, gráficos e análise de desempenho |
| 4 | Identificação dos integrantes e compartilhamento em Google Drive | Nomes e matrículas a confirmar. O PPTX está preparado para importação local, com compartilhamento pendente |

[Enunciado de sete páginas](<../Trabalho 6 – Comparação de Tecnologias de Invocação de Serviços Remotos.pdf>) · [Contrato](contrato-funcional.md) · [Diagramas](diagramas/README.md) · [Roteiro](../../presentation/multilang/roteiro.md)
