# Auditoria final independente do Trabalho 6

**Veredito local — APROVADO COM RESSALVAS.** O serviço cobre o enunciado e os números da campanha conferem com as amostras. A auditoria reproduziu e corrigiu uma inconsistência de leitura de playlists sob exclusão concorrente. A versão corrigida passou em 142 testes num projeto Compose separado. A campanha histórica tem uma repetição por combinação e foi executada antes dessa correção. A identificação da equipe e o compartilhamento formal ainda estão pendentes.

## Requisitos e evidências

A matriz usa o enunciado oficial de sete páginas, em especial as páginas 3–6, e as convenções complementares registradas pela equipe. Os atributos ampliados e as 18 operações por interface são verificações adicionais ao escopo mínimo do professor. [Enunciado oficial](Trabalho%206%20%E2%80%93%20Compara%C3%A7%C3%A3o%20de%20Tecnologias%20de%20Invoca%C3%A7%C3%A3o%20de%20Servi%C3%A7os%20Remotos.pdf) · [Guia complementar](GUIA_COMPLETO_TRABALHO_6_COMPUTACAO_DISTRIBUIDA.md)

| Requisito | Evidência observada | Situação |
|---|---|---|
| CRUD de usuários, músicas e playlists | Operações F01–F15 por protocolo. Cobrem persistência dos atributos e remoção | Cumprido |
| Cinco consultas oficiais | F02, F07 e F16–F18. As duas travessias N:M conferem conteúdo e ordem | Cumprido |
| Campos ampliados | Pydantic, SQLAlchemy e DTOs de saída. Campos opcionais, timestamp, idade zero, `false`, comprimento e referências exercitados | Cumprido |
| Cardinalidades e integridade | Dono único, FK, restrição de deleção, lista não vazia, chave composta, vínculos em cascata. Leitura concorrente coberta pela regressão da auditoria | Cumprido após correção |
| 18 operações por interface e 72 exposições | 18 operações no OpenAPI, WSDL e `.proto`. Strawberry expõe nove queries e nove mutations. F01–F18 nas quatro interfaces | Cumprido |
| Protocolos reais e mesma linguagem | REST em HTTP/JSON, SOAP 1.1 em XML/WSDL, GraphQL com schema e gRPC unário em HTTP/2/Protobuf. Adaptadores e exemplos em Python | Cumprido |
| Cargas diferentes, gráficos e discussão | 12 pilotos, 36 rodadas oficiais, 13 figuras oficiais e análise dos três cenários. Cobertura de 10, 50 e 100 usuários | Cumprido, uma repetição |
| Apresentação com teoria, código e resultados | 21 slides, quatro trechos reais de consulta em Python, contrato, arquitetura, gráficos e análise crítica | Cumprido localmente |
| Integrantes e compartilhamento formal | Capa identifica a pendência. Upload e permissões dependem da equipe | Pendente |

[Contrato funcional](contrato-funcional.md) · [Testes originais](../results/validation/pytest.xml) · [Testes da revisão](../results/audit/pytest-post-audit.xml) · [WSDL capturado](../results/validation/music.wsdl) · [OpenAPI capturado](../results/validation/openapi.json) · [Contrato Protobuf](../protos/music_service.proto)

## Código, configurações e correções

| Comportamento | Arquivo / símbolo | Verificação |
|---|---|---|
| Entrada e servidores | [main.py](../main.py) `serve`, [config.py](../app/config.py) `PORTS`, `THREADS` e `POOL_SIZE` | Um processo por tecnologia. Uvicorn/h11 para REST e GraphQL, Waitress/WSGI para SOAP e gRPC com executor de 16 threads |
| Contêineres e rede | [compose.yaml](../compose.yaml), `x-service`, `db`, `tools` | Publicações em loopback, DNS interno, volume PostgreSQL, 1 vCPU/512 MiB por API, 2 vCPU/1 GiB no banco e no gerador |
| Conexões e transações | [database.py](../app/database.py) `engine`, `Session`, `ReadSession` e [service.py](../app/service.py) `invoke` | Fábricas usam o mesmo pool SQLAlchemy de 16, com `max_overflow=0`, espera de 8 s e `pool_pre_ping`. Sessão e transação pertencem à chamada |
| Domínio | [contract.py](../app/contract.py) `OPERATIONS`, [schemas.py](../app/schemas.py), [service.py](../app/service.py) `execute` | As quatro interfaces reaproveitam entrada canônica, validação, erro e persistência. Saída materializada antes de fechar a sessão |
| Relações e concorrência | [models.py](../app/models.py), [repository.py](../app/repository.py) `get`, `related`, `replace_links` | PK composta, posição única e índices por dono e música. Atualização bloqueia a playlist, valida IDs e troca vínculos atomicamente. `selectin` consulta vínculos em lotes, sem consulta por item |
| REST | [rest.py](../app/adapters/rest.py) `endpoint`, registro `add_api_route` e [http_common.py](../app/adapters/http_common.py) `build_app` | OpenAPI, códigos HTTP e threadpool AnyIO de 16 para endpoints síncronos. C1 materializa a coleção e responde em JSON |
| SOAP | [soap.py](../app/adapters/soap.py) `xml_type`, `present_values`, `endpoint` e `application` | Spyne SOAP 1.1, XSD via lxml, WSDL, envelope, `xsi:nil` e Faults. Waitress executa a aplicação em 16 threads |
| GraphQL | [graphql.py](../app/adapters/graphql.py) `resolver`, `output_of`, `schema` | `run_in_threadpool(invoke, …)` tira SQL síncrono do event loop. Parse, validação, resolução de campos, conversão dos DTOs e montagem da resposta ainda consomem CPU no caminho ASGI |
| gRPC | [grpc_api.py](../app/adapters/grpc_api.py) `handler`, `to_inputs`, `to_wire`, `serve_grpc` | RPCs unários, `optional` e `oneof`, `Timestamp`, status gRPC, stubs gerados. Canal persistente por usuário virtual |
| Massa e reset | [seed.py](../scripts/seed.py) `synthetic_rows`, `reset`, `state` | Semente 602026. Um reset por rodada, na base experimental. 1.000 usuários, 10.000 músicas, 2.000 playlists e 40.000 relações |
| Locust | [common.py](../benchmark/common.py) `run` e `MusicUser.music`, [clients.py](../benchmark/clients.py), [scenarios.py](../benchmark/scenarios.py) `Workload` | Usuários e conexões reaproveitados na rodada, espera de 50 ms após cada invocação, suporte gevent do gRPC, WSDL carregado antes da carga |
| Orquestração e análise | [run_benchmarks.py](../benchmark/run_benchmarks.py) `make_plan`, `run_round`, `sample_stats`; [analyze_results.py](../benchmark/analyze_results.py) `summarize`, `plot_metric`, `main` | Uma API ativa por rodada, restauração da massa, telemetria Docker, consolidação e figuras por métrica. O recálculo desta auditoria não importa o consolidador |

**Defeito comprovado.** Em `READ COMMITTED`, excluir a playlist e seus vínculos depois do SELECT do pai faz o SELECT seguinte enxergar um estado diferente. A versão medida devolveu `musica_ids=[]` em `obter_playlist` e uma lista vazia em `listar_musicas_playlist`. Reproduzi os dois casos com duas conexões PostgreSQL no banco isolado. A revisão usa `REPEATABLE READ` nas consultas, preservando um instantâneo por invocação. As escritas mantêm o isolamento anterior e o bloqueio da linha quando a atualização exige. A mesma suíte direcionada depois da correção passou nos dois casos. [Falhas reproduzidas](../results/audit/concurrency-before.xml) · [Regressões aprovadas](../results/audit/concurrency-after.xml) · [Isolamento no PostgreSQL 17](https://www.postgresql.org/docs/17/transaction-iso.html)

**Compose e reprodutibilidade.** O alias YAML original de `healthcheck` era substituído pelo mapa específico de cada API, deixando o intervalo nativo de 30 s em vigor. A revisão explicita 30 s em regime e verificações de 1 s nos primeiros 10 s de inicialização. As imagens de auditoria foram construídas com [restrições das versões transitivas registradas](../requirements-lock.txt). Os cinco arquivos medidos que mudaram foram arquivados byte a byte e seus hashes históricos conferem. O laboratório original ficou ativo enquanto o projeto separado validou a revisão. [Fontes históricas](../results/audit/measured-source/)

**Equivalência e alcance.** C1 faz um SELECT lógico de coleção. C2 verifica a existência da playlist e consulta as músicas na ordem da posição. C3 valida e-mail e grava o usuário com índice único e commit. As quatro tecnologias usam o mesmo SQL de domínio e apresentam diferenças de envelope, representação de ID/data e tratamento de erro. Na rodada histórica, C1/C2 conferiam cardinalidade e campos dos extremos da resposta, e C3 conferia o usuário criado. O interesse do teste de rede suplementar foi comparar **todos** os atributos e a ordem de 1.000 usuários em C1 e 200 músicas em dez playlists de C2 por protocolo, além de um ciclo C3 por protocolo. Isso reforça a equivalência funcional. As respostas integrais de cada chamada histórica ficaram fora dos arquivos amostrais. [Equivalência na massa principal](../results/audit/equivalence-principal.json)

## Recálculo e controles experimentais

O [recálculo independente](../scripts/audit_campaign.py) usa a biblioteca padrão do Python. Lê cada `samples.csv.gz`, cruza plano, parâmetros, timestamps, seed, estado do banco, resumo Locust e telemetria. Recalcula contagem, média, mediana, P90/P95/P99 por interpolação linear nas amostras, vazão total, vazão de sucesso, falhas, médias de corpo e CPU/memória dos três serviços. As 48 rodadas conferem com ambos os CSVs consolidados, 550 hashes primários, 32 hashes de arquivos derivados e 35 hashes de fonte medida. O resumo da rede original tem 140 aprovados. A suíte isolada passou em 142, incluindo as duas regressões novas. [Números recalculados por rodada](../results/audit/independent-recalculation.json) · [Campanha oficial](../results/official/9d10f1cf65d0/20261124T012040Z/audit.json) · [Pilotos](../results/pilots/9d10f1cf65d0/20261124T010854Z/audit.json)

| Coleta | Rodadas | Chamadas | Sucessos | Falhas | Divergências semânticas detectadas |
|---|---:|---:|---:|---:|---:|
| Pilotos | 12 | 6.078 | 6.078 | 0 | 0 |
| Oficial | 36 | 224.276 | 223.873 | 403 | 0 |

- **Mesma carga prevista.** Em cada cenário todos os protocolos usaram a mesma massa e hash, índices, ordem sorteada registrada, 10/50/100 usuários, mesma rampa, 15 s de aquecimento e 45 s de medição. Os 36 conjuntos tiveram todos os usuários previstos. A carga em malha fechada produz taxas de chegada distintas conforme a latência.
- **Aquecimento e contagem.** A medição seleciona o instante de início no intervalo `[0,45)`, em relógio monotônico. 1.745 tentativas oficiais começaram nessa janela e terminaram na drenagem. Isso inclui as 100 em voo do SOAP C1 a 100 usuários. O aquecimento tem contador separado. Há um evento Locust por invocação. Ao final o código zera as estatísticas nativas e reconstrói o resumo da janela com as amostras. A auditoria cruzou contagens, bytes, histograma e intervalos sem sobreposição por usuário virtual. O tráfego de rede independente por tentativa ficou fora da coleta.
- **Denominadores.** RPS total = tentativas / 45. RPS de sucesso = sucessos / 45. A taxa de falha usa tentativas como denominador. As latências publicadas incluem as falhas. Os bytes publicados nas figuras representam o corpo das respostas de sucesso. São `len(response.content)` para as três APIs HTTP e `ByteSize()` em gRPC. Cabeçalhos, frames, retransmissões e tráfego total são medidas distintas. O cálculo de tamanho Protobuf entra no relógio medido.
- **Comparabilidade de timeouts.** O valor nominal de 10 s é comum. Requests/Zeep aplicam espera de conexão/leitura da rede. O gRPC passa 10 s como prazo da invocação. Por isso os limites efetivos de tempo total, especialmente quando há desserialização, diferem. [Timeouts do Requests](https://requests.readthedocs.io/en/latest/user/advanced/#timeouts)
- **Telemetria.** A média é dos instantâneos `docker stats` cujo ponto médio cai na janela estável. `100%` corresponde aproximadamente a uma CPU lógica ocupada. Valores ligeiramente acima de 100% são possíveis na amostragem curta. A memória é a apresentada pelo Docker para cada contêiner. Perfis de função, I/O, throttling e uso do host ao longo de cada rodada ficaram fora da coleta. [Docker stats](https://docs.docker.com/reference/cli/docker/container/stats/)

## SOAP a 100 usuários em C1

**Fatos medidos.** Foram 430 tentativas em 45 s, com 39 sucessos e 391 `ReadTimeout`. A vazão total foi **9,56/s**, próxima dos 9,49/s a 50 usuários. A vazão de sucesso caiu de **9,49 para 0,87/s**. Cada tentativa esperou em média 9,970 s. A tabela separa o tempo medido no cliente por desfecho.

| Desfecho | n | Média | Mediana | P95 | Soma das latências |
|---|---:|---:|---:|---:|---:|
| Resposta bem-sucedida | 39 | 9,566 s | 9,840 s | 10,112 s | 373,08 s |
| Timeout de leitura | 391 | 10,010 s | 10,004 s | 10,031 s | 3.913,88 s |

As falhas somaram **91,3%** da latência acumulada das amostras. As somas se sobrepõem porque havia concorrência. Sucessos com mais de 10 s de relógio completo são compatíveis com o limite de espera de leitura e com o processamento da resposta pelo cliente. `benchmark/clients.py::TIMEOUT` define 10. `SoapClient.__init__` passa esse valor como `operation_timeout` do Zeep. `MeasuredTransport.post` lê o corpo e registra o tamanho.

**Fila e recursos.** A CPU média da API foi **100,47%**. O Waitress registrou 677 avisos de fila na rodada e pico de **82 tarefas**, comparado a pico 35 a 50 usuários. O log preservado não delimita cada aviso pela janela estável. O gerador ficou em **15,26%** e o PostgreSQL em **4,68%** de uma CPU. A API teve pico de 152,6 MiB diante da cota de 512 MiB. As 100 chamadas em voo foram confirmadas. Esses sinais sustentam pressão de CPU no servidor e fila. A baixa CPU amostrada do banco e do cliente oferece pouca evidência de saturação nesses componentes durante o pior ensaio. [Log do Waitress](../results/official/9d10f1cf65d0/20261124T012040Z/raw/soap-c1-100-r1/api.log) · [Telemetria](../results/official/9d10f1cf65d0/20261124T012040Z/raw/soap-c1-100-r1/resources.json) · [Modelo de fila do Waitress](https://docs.pylonsproject.org/projects/waitress/en/stable/design.html)

**Inferência.** O menor número de respostas úteis é compatível com a combinação de trabalho por resposta, fila e clientes desistindo antes do retorno. O SOAP devolve 232.580 bytes por sucesso em C1, cerca de 4,4 vezes os 52.766 bytes Protobuf. Spyne monta XML tipado e Zeep faz parsing e conversão. O cliente usou cerca de 59% de uma CPU em C1 a 10/50 usuários, e 15% a 100, quando recebeu muito menos respostas úteis. A queda de CPU no cliente é compatível com menor volume de parsing. O custo isolado de XML no servidor, do Zeep no cliente e de cada etapa da fila permanece sem medição. O WSDL foi preparado fora do relógio da carga.

**Hipóteses a testar.** Marcar a chegada, a entrada na thread, a saída do SQL e a produção do primeiro byte permitiria estimar qual espera domina. Uma comparação pareada de Zeep com recepção do mesmo envelope, em condições controladas, poderia estimar a parcela de desserialização. Repetições com a mesma cota e um perfil de CPU ajudariam a distinguir trabalho XML de escalonamento. A auditoria não executou esses novos ensaios de desempenho.

**Classificação das 403 falhas.** Todas foram `ReadTimeout` SOAP com 100 usuários. Houve 391/430 em C1 (90,930%), 6/5.044 em C2 (0,119%) e 6/10.246 em C3 (0,059%). O C3 teve quatro outros timeouts no aquecimento. O banco registrou 14.142 inserções e o cliente confirmou 14.132 contando as duas fases. A diferença de dez é compatível com commits cujas respostas não chegaram no tempo observado pelo cliente. A reconciliação foi agregada. [Contagem de escritas](../results/official/9d10f1cf65d0/20261124T012040Z/raw/soap-c3-100-r1/writes.json)

## REST, gRPC, GraphQL e leitura das curvas

As sequências na tabela seguem 10 / 50 / 100 usuários. Todas as curvas de média, mediana, P95 e P99 cresceram. A RAM média cresceu nos quatro protocolos em cada cenário. C1 exibiu a maior variação de RAM em REST, de 76,0 para 164,1 MiB. A CPU de C1 já estava perto de uma CPU em todas as cargas. Em C2 e C3 subiu progressivamente até a cota por volta de 50 usuários. O corpo por resposta ficou constante em C1 e variou pouco em C2/C3. As figuras usam corpo das respostas bem-sucedidas e cada painel tem escala própria. [CSV oficial](../results/official/9d10f1cf65d0/20261124T012040Z/processed/rounds.csv)

| Curva de sucessos/s | REST | SOAP | GraphQL | gRPC |
|---|---|---|---|---|
| C1 | 64,9 / 56,5 / 43,9 | 8,8 / 9,5 / 0,9 | 22,5 / 23,2 / 22,0 | 46,8 / 41,5 / 46,6 |
| C2 | 164,5 / 217,9 / 201,3 | 156,3 / 116,0 / 112,0 | 120,8 / 131,6 / 117,4 | 179,1 / 223,0 / 221,4 |
| C3 | 172,9 / 296,9 / 299,4 | 155,3 / 227,2 / 227,6 | 123,8 / 183,5 / 180,5 | 176,7 / 302,4 / 280,5 |

- **REST versus gRPC.** Em C1 a 10 usuários REST liderou e teve mediana de 97,5 ms, frente a 152,4 ms do gRPC, embora seu corpo fosse 124.287 contra 52.766 bytes. Em C1 a 100, gRPC obteve 46,6 contra 43,9 sucessos/s e P95 de 2.465 contra 3.121 ms. Em C2 a 100, gRPC obteve 221,4 contra 201,3 sucessos/s, com corpo de aproximadamente 973 contra 2.715 bytes. Em C3 a 100, REST obteve 299,4 contra 280,5 sucessos/s e P95 de 356,5 contra 449,1 ms, embora o corpo gRPC tivesse aproximadamente metade dos bytes. Formato compacto reduz bytes e pode reduzir cópias, mas as quatro medições juntam transporte, framework, carregamento ORM, filas e processamento no cliente. A virada é uma observação, com diferença de cerca de 6% em C1 e 7% em C3. Uma rodada por célula impede uma conclusão robusta sobre variabilidade ou significância.
- **PostgreSQL.** O mesmo seed e repositório reduzem diferenças no trabalho lógico do banco. C2 faz duas leituras e usa índices. C3 disputa escrita, consistência de e-mail e commit. A maior CPU média observada entre rodadas no banco foi 14,83% de uma CPU, com cota de duas. Essa medida não separa espera em WAL, disco, lock, rede ou pool. O corpo fica menor em C3 e o custo fixo da escrita pesa relativamente mais.
- **GraphQL.** A projeção de todos os campos é deliberadamente equivalente. Os IDs são strings no contrato GraphQL e datas podem ocupar representação textual diferente. Em C1 o JSON GraphQL tem 146.310 bytes, ante 124.287 no REST. Parse, validação da query, execução de campos, conversão DTO–Strawberry e envelope `data` adicionam processamento. O SQL síncrono está na threadpool, mas `output_of` e a execução dos campos ocupam o event loop enquanto realizam trabalho de CPU. A API próxima da cota e a vazão em torno de 22–23/s em C1 são compatíveis com esse custo. A contribuição de cada fase permanece sem perfil. C2 e C3 mostram crescimento inicial e platô ou recuo quando a API chega à cota. [Integração FastAPI/Strawberry](https://strawberry.rocks/docs/integrations/fastapi)
- **Demais efeitos.** SOAP perdeu vazão de C2 já de 10 a 50, com fila e API perto de uma CPU. Em C3 o SOAP estabilizou perto de 227 sucessos/s. REST perdeu vazão no C1 com mais usuários, mas ganhou no C3. gRPC recuperou vazão de C1 entre 50 e 100 e recuou no C3. Essas curvas são compatíveis com diferenças entre ler 1.000 entidades, ler 20 músicas e escrever uma linha, e com mais espera quando a cota satura. As métricas existentes não isolam GIL, serialização, cache, escalonamento, pool ou tempo de commit. As métricas de falha dentro de C2/C3 foram próximas de zero mesmo com caudas crescentes.

## Ambiente e limites de interpretação

| Item | Valor | Evidência e alcance |
|---|---:|---|
| RAM instalada no computador | 16,00 GiB | Capacidade física agregada, consultada via CIM durante a auditoria |
| RAM visível ao Windows | 15,37 GiB | `host.memory_bytes` da campanha |
| RAM disponível ao Windows na captura inicial | 0,62 GiB | `host.available_bytes`. Instantâneo de abertura, sem série por rodada |
| RAM total reportada pelo daemon Docker | 7,44 GiB | `docker.MemTotal` da campanha. Capacidade da VM e não memória livre |
| RAM disponível dentro do WSL no inventário preliminar | 6.716 MiB | Consulta prévia `free -m`. Na auditoria posterior foram 6.267 MiB. Sem disponibilidade histórica contínua por rodada |
| Processador | Core Ultra 7 155H, 16 núcleos/22 lógicas | Windows e `docker.NCPU=22`. Cota de 1 vCPU por API e 2 para banco/gerador. Nenhuma afinidade fixa observada |
| Sistemas | Windows 11, Docker 29.4.3, WSL2 6.6.114.1 | A rede Docker, a VM e outros processos do host podem influenciar medições. A campanha não comparou Linux nativo |
| RAM por contêiner | 512 MiB/API e 1 GiB para banco e gerador | As APIs originais ainda em execução confirmaram os limites via `docker inspect`. Pico observado de 202,1 MiB entre APIs |

Fonte primária do inventário da coleta em [environment.json](../results/official/9d10f1cf65d0/20261124T012040Z/environment.json).

O hardware compartilhado, a amostragem do Docker e a repetição única limitam inferências causais. Os ensaios equivalem em objetivo, dados e cotas, com diferenças documentadas de transporte, prazo e representação. A correção da consistência de leitura se aplica ao código posterior. O desempenho desse código não foi medido na campanha preservada.

## Entregáveis e publicação

**Apresentação e PDF.** Conferi os 16 gráficos editáveis do PPTX nas planilhas embutidas contra o recálculo e as 13 figuras do PDF pixel a pixel contra os PNGs oficiais. Revisei renderizações dos 21 slides e das 30 páginas da versão revisada. O PPTX explicita o timeout e a fila, além das cotas da VM. O PDF mantém gráficos por métrica, inclui tabelas das curvas por cenário e dedica uma seção à separação entre sucesso e timeout. As 30 perguntas discutem localização do código, metodologia, cota, percentis e defesa. [Apresentação](../presentation/TRABALHO6_COMPUTACAO_DISTRIBUIDA.pptx) · [Guia de defesa](TRABALHO6_GUIA_DEFESA_TECNICA.pdf) · [Roteiro](../presentation/roteiro.md)

O enunciado orienta pesquisa de origem e características. Os exemplos Python consultam o mesmo usuário, com as assinaturas que as capturas comprovaram. Verifiquei as fontes de Fielding, SOAP 1.1, GraphQL e gRPC e a publicação de Brito e Valente. O estudo é apresentado como avaliação de esforço de implementação de consultas. [Referências da apresentação](../presentation/referencias.md) · [Fielding](https://ics.uci.edu/~fielding/pubs/dissertation/rest_arch_style.htm) · [SOAP 1.1](https://www.w3.org/TR/soap11/) · [GraphQL](https://www.graphql.org/blog/2015-09-14-graphql/) · [gRPC](https://developers.googleblog.com/en/introducing-grpc-a-new-open-source-http2-rpc-framework/) · [Artigo ICSA](https://arxiv.org/abs/2003.04761)

**Publicação.** Os manifestos exigem bytes estáveis, inclusive CSVs com final de linha CRLF. O Windows deste workspace usa `core.autocrlf=true`. A regra `results/** -text` preserva a evidência byte a byte e as regras de fonte garantem LF para os arquivos que a campanha indexou por hash. `.gitignore` e `.dockerignore` cobrem `.venv`, caches, `.tmp`, `.env` e variantes, bancos locais, dumps e logs avulsos. Logs, amostras, CSVs e gráficos das campanhas continuam elegíveis. `.env.example` e os valores padrão usam credenciais fictícias do PostgreSQL local. A busca por chaves privadas, tokens reconhecíveis e senhas fora da configuração local cobriu os arquivos elegíveis para publicação. O inventário de publicação acompanha a evidência de auditoria. [Atributos do Git](../.gitattributes) · [Regras de exclusão](../.gitignore) · [Limites de arquivos do GitHub](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github)

Git permanece em `main`, no HEAD `a016ebb`, com alterações locais. O checkout simulado confirmou cerca de 12,3 MiB de arquivos e o maior item foi o PDF de defesa, com 1,39 MiB. Nenhum arquivo alcança o aviso de 50 MiB ou o bloqueio de 100 MiB. O simulado usa índice e objetos em `.tmp` e deixa o índice da equipe intacto. A verificação de espaços em código continua ativa. Em `results/`, os formatos das evidências são preservados, inclusive CRLF. [Inventário e checkout simulado](../results/audit/publication-check.json) · [Validação dos gráficos e figuras](../results/audit/artifacts-verification.json)

### Demonstração após clonar

```sh
docker compose config --quiet
docker compose --profile tools build rest tools
docker compose up -d --wait db
docker compose run --rm --no-deps tools python -m scripts.seed funcional --reset-experimental
docker compose up -d --wait rest graphql soap grpc
docker compose run --rm --no-deps tools python -m pytest -q -p no:cacheprovider
curl http://localhost:8001/usuarios/1
```

No PowerShell, use `curl.exe`. O comando de seed é para a base experimental dedicada. A apresentação utiliza as portas 8001, 8002, 8003 e 50051 e a massa funcional. O Compose revisado exige Engine 25+ e Compose 2.20.2+ para o intervalo de inicialização do healthcheck. [README](../README.md)

### Preparação do commit e publicação autorizada

```sh
git status --short
git switch -c entrega/trabalho-6
git add -- .gitattributes .dockerignore .env.example .gitignore Dockerfile README.md app benchmark compose.yaml docs main.py presentation protos pytest.ini requirements.txt requirements-tools.txt requirements-lock.txt results scripts tests
git diff --cached --check
git diff --cached --stat
git commit -m "Conclui Music Service e auditoria do Trabalho 6"
# Com autorizacao da equipe:
git push -u origin entrega/trabalho-6
```

A equipe precisa informar nomes e matrículas, importar o PPTX e validar as permissões no Google Drive. Um novo estudo de desempenho deve usar a revisão atual, pilotos novos e várias repetições. As conclusões desta entrega ficam vinculadas à campanha histórica de 36 rodadas.

**APROVADO COM RESSALVAS.** Os requisitos técnicos foram demonstrados, a corrida de leitura foi corrigida e as evidências foram preservadas. As ressalvas são a repetição única, os limites de atribuição causal, a diferença entre revisão publicada e versão medida e as pendências da entrega formal.
