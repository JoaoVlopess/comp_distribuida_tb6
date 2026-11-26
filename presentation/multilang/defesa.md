# Perguntas de defesa técnica

## Contrato e arquitetura

### 01. Por que implementar o serviço em duas linguagens?

- **Resposta oral** Cada linguagem oferece as quatro tecnologias. Isso permite manter o recorte do enunciado e observar quanto a pilha também influencia a comparação.
- **Fundamentação** A comparação por tecnologia mantém operação e massa comuns. Python e Java usam os próprios frameworks, runtimes, serializadores e drivers.
- **Código** `compose.yaml` · `services` e `profiles`. `benchmark/multilang_campaign.py` · `make_plan`.
- **Evidência** O plano oficial tem 36 pares e os relatórios funcionais cobrem oito interfaces.

### 02. Por que escolher Java?

- **Resposta oral** Java 21 e Spring fornecem ferramentas consolidadas para comparar quatro tecnologias na JVM.
- **Fundamentação** A pilha inclui Spring Web, Spring-WS, Spring for GraphQL e grpc-java. Perfis permitem separar os servidores usando uma imagem.
- **Código** `java/pom.xml` · dependências e versão. `java/Dockerfile` · compilação Maven. `compose.yaml` · perfis ativos.

### 03. O que as 18 operações incluem?

- **Resposta oral** Três conjuntos de cinco operações e três consultas entre entidades.
- **Fundamentação** Criar, listar, obter, atualizar e remover usuário, música e playlist. As consultas navegam playlists do usuário, músicas da playlist e playlists da música.
- **Código** `app/contract.py` · `crud` e `OPERATIONS`. `java/src/main/java/musicservice/domain/Operation.java` · enum `Operation`.
- **Evidência** 31 casos de rede por interface, totalizando 248.

### 04. Por que um único PostgreSQL?

- **Resposta oral** As duas linguagens leem e escrevem os mesmos dados e obedecem às mesmas restrições.
- **Fundamentação** Uma base privada do laboratório mantém schema, índices e consistência comuns. Durante a carga, só a API da rodada recebe pedidos.
- **Código** `compose.yaml` · `db` e `DB_HOST`. `app/models.py` · modelos declarativos.
- **Evidência** O teste de interoperabilidade escreve por uma pilha e lê o estado por outra. As rodadas registram a assinatura inicial da massa.

### 05. Quem inicializa o schema?

- **Resposta oral** Os modelos SQLAlchemy fornecem o schema e o seed o aplica no banco experimental.
- **Fundamentação** O reset usa os metadados ORM em uma transação. A imagem Java consome as tabelas existentes com inicialização SQL desativada.
- **Código** `scripts/seed.py` · `reset`. `scripts/init_db.py`. `java/src/main/resources/application.properties` · `spring.sql.init.mode=never`.
- **Evidência** Cada `database_before.json` registra contagens, índices e hash da massa.

### 06. Onde se garante uma música por playlist válida?

- **Resposta oral** Os dois validadores impedem uma lista vazia e os repositórios conferem existência e unicidade.
- **Fundamentação** A regra mínima pertence ao serviço. A tabela de associação usa PK composta, posição única por playlist e FKs.
- **Código** `app/schemas.py` · `PlaylistInput` e `PlaylistCriar`. `app/repository.py` · `replace_links`. `java/src/main/java/musicservice/domain/InputValidator.java` · `validate`.
- **Evidência** F01–F31 incluem criação, atualização e vínculos inválidos.

### 07. Como dono e ordem são preservados?

- **Resposta oral** O dono é definido na criação e cada música guarda posição no vínculo.
- **Fundamentação** A atualização omite o campo de dono. A posição é única dentro da playlist e determina a ordem das respostas.
- **Código** `app/models.py` · `Playlist.vinculos`, `PlaylistMusica.posicao`. `app/schemas.py` · `PlaylistAtualizar`. `MusicRepository.java` · `replaceLinks`.

### 08. Por que REPEATABLE READ?

- **Resposta oral** A leitura do pai e a dos vínculos precisam observar o mesmo instantâneo.
- **Fundamentação** Uma exclusão confirmada entre dois SELECTs poderia mudar o conjunto sob READ COMMITTED. Cada leitura de domínio usa uma única transação com snapshot comum.
- **Código** `app/database.py` · `ReadSession`. `java/src/main/java/musicservice/service/MusicService.java` · `reads` e `invoke`.
- **Evidência** As regressões de snapshot injetam exclusão concorrente em outra conexão. A leitura corrente mantém os vínculos e a seguinte retorna ausência.

### 09. Qual é a diferença entre JDBC e SQLAlchemy?

- **Resposta oral** Python mapeia entidades pelo ORM. Java executa SQL parametrizado com Spring JDBC.
- **Fundamentação** SQLAlchemy gerencia sessões e relacionamentos. Java usa `NamedParameterJdbcTemplate`, mapas de resultados e pool HikariCP.
- **Código** `app/repository.py` · `Repository`. `java/src/main/java/musicservice/repository/MusicRepository.java` · `get`, `related`, `output`.

### 10. Como colisões de e-mail e exclusões são tratadas?

- **Resposta oral** A unicidade e as FKs do banco resolvem conflitos entre processos. O domínio traduz a restrição para um erro comum.
- **Fundamentação** E-mail canônico e único causa ALREADY_EXISTS. Excluir um usuário ou música vinculados causa FAILED_PRECONDITION. A exclusão de playlist propaga aos vínculos.
- **Código** `app/service.py` · `invoke`. `MusicService.java` · `translate`. `app/models.py` · FKs e unicidade.
- **Evidência** Os testes cruzados verificam colisão sob concorrência e consistência entre pilhas.

### 11. Como distinguir campo ausente de nulo?

- **Resposta oral** Ausência preserva o valor na atualização. Nulo explícito limpa um campo opcional.
- **Fundamentação** Pydantic usa campos fornecidos. SOAP carrega presença e xsi:nil. GraphQL usa argumentos de input. Protobuf combina `optional` com `oneof` para nulos.
- **Código** `app/service.py` · `model_dump(exclude_unset=True)`. `app/adapters/soap.py` · `present_values`. `protos/music_service.proto` · mensagens de atualização.
- **Evidência** A suíte de equivalência cobre campos quando ausentes, nulos e falsos.

### 12. Como a escrita mantém a playlist consistente?

- **Resposta oral** Bloqueamos a playlist na atualização e alteramos entidade e vínculos na mesma transação.
- **Fundamentação** A checagem de vínculo e a troca das posições precisam confirmar ou reverter juntas. O bloqueio reduz interferência entre duas escritas da mesma playlist.
- **Código** `app/service.py` · `execute`. `app/repository.py` · `get(lock=True)`. `MusicService.java` · `save`. `MusicRepository.java` · `require`, `replaceLinks`.
- **Evidência** F01–F31 testam rollback e manutenção do estado após entradas inválidas.

## Protocolos e configuração

### 13. Como são registradas as rotas REST?

- **Resposta oral** FastAPI registra a rota com a tabela de operações. Spring Web usa mapeamentos de controller.
- **Fundamentação** Ambos traduzem HTTP em operação de domínio e retornam os códigos 201 para criação e 204 para exclusão. OpenAPI descreve o contrato publicado.
- **Código** `app/adapters/rest.py` · `endpoint`, `app.add_api_route`. `java/src/main/java/musicservice/adapters/rest/RestApi.java` · `obterUsuario`. `results/validation/openapi.json`.

### 14. Como Spring-WS usa o WSDL de Spyne?

- **Resposta oral** Publica a captura de Spyne com endereço ajustado e valida o payload pelo XSD.
- **Fundamentação** As operações, tipos e namespace coincidem. `@PayloadRoot` roteia o corpo, e o resolver priorizado monta SOAP Fault com SAAJ.
- **Código** `results/validation/music.wsdl`. `SoapConfiguration.java` · `soapServlet` e `soapFaults`. `SoapContract.java` · `wsdl`. `SoapApi.java` · `invoke`.
- **Evidência** O Zeep consulta as duas pilhas com o mesmo contrato. A suíte anterior à correção registra falhas de tradução do Fault.

### 15. Como o schema GraphQL preserva o contrato?

- **Resposta oral** As duas pilhas publicam nove queries e nove mutations com a mesma projeção de campos no cliente.
- **Fundamentação** Entradas e saídas são tipadas. O cliente seleciona atributos e o resolver chama o mesmo domínio da linguagem.
- **Código** `app/adapters/graphql.py` · `resolver` e `root_type`. `java/src/main/resources/graphql/music.graphqls`. `GraphqlApi.java` · `operations`.

### 16. Como os stubs gRPC são gerados?

- **Resposta oral** Um `.proto` gera as mensagens e stubs das duas linguagens.
- **Fundamentação** gRPC estabelece métodos unários em HTTP/2, com mensagens Protobuf e timestamps. O código do servidor adapta cada método ao domínio.
- **Código** `protos/music_service.proto` · `service MusicService`. `scripts/generate_proto.py`. `java/pom.xml` · plugin Protobuf. `app/adapters/grpc_api.py` · `handler`.

### 17. O mesmo cliente chama as oito APIs?

- **Resposta oral** Sim. Seleciona o protocolo e aponta o cliente para a porta da pilha.
- **Fundamentação** A normalização compara conteúdo em JSON, XML, GraphQL e Protobuf. O exemplo Java também consulta servidores em Python.
- **Código** `benchmark/targets.py` · `client_environment`. `benchmark/clients.py` · `CLIENTS`, `call`, `normalize_item`. `presentation/multilang/ConsultarUsuario.java`.
- **Evidência** `tests/integration/test_multilang.py` e a matriz funcional registram chamadas cruzadas.

### 18. Onde são definidos hosts, portas e perfis?

- **Resposta oral** Compose publica portas em loopback. O benchmark usa nomes de serviço na rede Docker.
- **Fundamentação** Python escolhe adaptador pelo argumento de `main.py`. Java seleciona perfil Spring. O cliente do host pode sobrescrever as portas.
- **Código** `.env.example`. `compose.yaml` · `ports` e `command`. `main.py` · `serve`. `benchmark/targets.py` · `destination`.
- **Evidência** `parameters.json` de cada rodada mostra o destino interno usado.

### 19. Onde são fixados CPU, memória, threads e pool?

- **Resposta oral** Cada API tem 1 vCPU, 512 MiB, 16 workers configurados e pool máximo de 16 conexões.
- **Fundamentação** Waitress, bridges de thread do Python, Tomcat e executor gRPC usam esses limites de execução. Event loops e threads auxiliares são próprios das pilhas.
- **Código** `compose.yaml` · `x-service` e `x-java-service`. `app/database.py` · `engine`. `application.properties` · Tomcat/HikariCP. `GrpcServer.java` · executor.
- **Evidência** Inventário em `environment.json` e inspeção em `results/multilang/validation/compose-resources.json`.

### 20. Como a JVM foi parametrizada?

- **Resposta oral** Temurin 21 informa um processador à JVM, usa Serial GC e tem heap máximo de 50% do limite.
- **Fundamentação** Heap inicial de 10%, timezone UTC e eventos de GC com timestamp. Memória total inclui classes, stacks, bibliotecas e alocações nativas.
- **Código** `compose.yaml` · `JAVA_TOOL_OPTIONS`. `java/Dockerfile` · imagem runtime.
- **Evidência** Versão do Java em `environment.json`. Pausas e heap em `raw/*java*/api.log`.

## Experimento

### 21. Por que o Locust continua em Python?

- **Resposta oral** O gerador, os clientes e a validação ficam fixos enquanto mudamos a API.
- **Fundamentação** Eventos Locust registram as quatro tecnologias com o mesmo fluxo de tempo e validação. O custo de cada decodificador de protocolo faz parte da latência do cliente.
- **Código** `benchmark/common.py` · `MusicUser.music`. `benchmark/clients.py` · `CLIENTS` e `wire`.
- **Evidência** Amostras e estatísticas Locust conferem nos dois idiomas do servidor.

### 22. Onde se definem carga, rampa, aquecimento e timeout?

- **Resposta oral** 10, 50 e 100 VUs, 15 s de aquecimento, 45 s medidos e timeout de 10 s.
- **Fundamentação** A rampa leva até cinco segundos, seguida pela operação contínua. Cada usuário espera 50 ms entre chamadas. HTTP usa timeout da biblioteca e gRPC usa prazo de RPC.
- **Código** `benchmark/multilang_campaign.py` · `make_plan`, `WARMUP`, `OFFICIAL_DURATION`. `benchmark/clients.py` · `TIMEOUT`.
- **Evidência** `plan.json`, `parameters.json` e `timing.json` registram plano e janela executada.

### 23. Quais são C1, C2 e C3?

- **Resposta oral** C1 lista usuários, C2 lista músicas de uma playlist e C3 cria um usuário.
- **Fundamentação** C1 devolve 1.000 usuários, C2 navega uma relação com 20 músicas, C3 executa inserção com e-mail único por rodada, VU e sequência.
- **Código** `benchmark/scenarios.py` · `SCENARIOS`, `Workload.arguments`. `scripts/seed.py` · massa principal.
- **Evidência** A operação aparece em `timing.json` e as contagens iniciais em `database_before.json`.

### 24. O que faz uma resposta ser considerada sucesso?

- **Resposta oral** A chamada precisa retornar e passar na validação do cenário.
- **Fundamentação** C1 verifica cardinalidade e IDs extremos. C2 verifica cardinalidade e IDs positivos nos extremos. C3 confirma identidade, timestamp e valores da entrada.
- **Código** `benchmark/scenarios.py` · `Workload.validate`. `benchmark/common.py` · prefixo `SEMANTIC`.
- **Evidência** A auditoria reconta erros de transporte, de aplicação e de validação nas amostras.

### 25. Como o aquecimento é excluído?

- **Resposta oral** Cada amostra pertence à fase em que sua requisição começou.
- **Fundamentação** Chamadas iniciadas dentro dos 45 s são drenadas e registradas, mesmo quando acabam depois. A estatística Locust da janela é reconstruída com essas amostras.
- **Código** `benchmark/common.py` · `started_at`, `close_at`, `env.stats.reset_all`.
- **Evidência** `timing.json` e `samples.csv.gz` registram os tempos. A reapuração verifica a janela e a cobertura dos VUs.

### 26. Como retomar preservando o que já foi medido?

- **Resposta oral** O orquestrador reutiliza o diretório e pula rodadas com marcador de conclusão.
- **Fundamentação** Ele exige mesmo plano, imagens, hashes, validação e máquina. Diretório parcial é arquivado antes da nova tentativa.
- **Código** `benchmark/multilang_campaign.py` · `select_campaign` e `checkpoint`. `benchmark/run_benchmarks.py` · `run_round`.
- **Evidência** A retomada de 26/11 encontrou 13 marcadores e arquivou `python-graphql-c1-010-r1` em `incomplete/`.

### 27. Quais métricas foram reapuradas?

- **Resposta oral** Contagens, latência, vazão, payload e recursos foram recalculados a partir de amostras e telemetria.
- **Fundamentação** Os manifestos ligam plano, logs e CSVs. A biblioteca padrão recalcula percentis e confere cada célula dos CSVs consolidados.
- **Código** `benchmark/multilang_analysis.py` · `main`. `scripts/audit_multilang.py` · `audit`. `scripts/audit_campaign.py` · `study_round`.
- **Evidência** `audit.json`, `independent-audit.json`, `manifest.json` e `processed/manifest.json`.

### 28. Como reconciliar C3 com o banco?

- **Resposta oral** Comparamos a variação de linhas com os sucessos do cliente no aquecimento e na medição.
- **Fundamentação** Uma transação pode confirmar mesmo quando o cliente vence o prazo. A diferença exige examinar o momento da gravação e a resposta observada.
- **Código** `benchmark/run_benchmarks.py` · reconciliação em `run_round`.
- **Evidência** `raw/*c3*/writes.json` informa inserções, confirmações observadas e diferença.

### 29. O que distingue RPS total, RPS de sucesso e taxa de falhas?

- **Resposta oral** RPS total conta todas as tentativas. RPS de sucesso conta respostas validadas por segundo. A taxa divide falhas por tentativas.
- **Fundamentação** A duração é 45 s em ambos os RPS. Em carga fechada, esperar uma resposta também reduz o número de novas tentativas por VU.
- **Código** `benchmark/analyze_results.py` · `summarize`. `benchmark/common.py` · ciclo do usuário.
- **Evidência** `processed/rounds.csv` e curvas de vazão em `charts/geral/`.

### 30. Como interpretar p50, p95 e p99?

- **Resposta oral** P50 é a mediana. P95 e P99 descrevem as caudas. As métricas gerais incluem falhas.
- **Fundamentação** Percentis são calculados sobre as latências individuais na janela, por interpolação linear. Séries condicionadas ao sucesso usam só respostas validadas.
- **Código** `benchmark/multilang_analysis.py` · `latencies_by_outcome`. `scripts/audit_campaign.py` · `quantile` e `latencies`.
- **Evidência** SOAP C1 a 100 VUs tem percentis de falha e nenhum percentil de sucesso.

### 31. O que representa o tamanho da resposta?

- **Resposta oral** Corpo HTTP recebido ou tamanho serializado da mensagem Protobuf de sucesso.
- **Fundamentação** A métrica exclui cabeçalhos e framing. A média Locust por tentativa também contabiliza o efeito de tentativas sem corpo registrado.
- **Código** `benchmark/clients.py` · `MeasuredTransport.post`, `GrpcClient.wire`. `benchmark/analyze_results.py` · `mean_bytes`.
- **Evidência** `size_samples` e `mean_bytes` em `rounds.csv` mostram a cobertura e a média de sucessos.

### 32. O que causou os timeouts SOAP de C1?

- **Resposta oral** As tentativas venceram no cliente. A CPU das APIs e a fila Waitress indicam pressão no atendimento.
- **Fundamentação** Ambas processam 1.000 usuários por chamada com 16 threads, cota de um núcleo e 10 s de timeout. O efeito isolado de serialização, consulta, pool e fila não foi medido.
- **Código** `benchmark/clients.py` · `SoapClient.wire`. `app/adapters/soap.py` · `endpoint`. `SoapApi.java` · `listarUsuarios`.
- **Evidência** 415 de 415 timeouts em Python e 400 de 400 em Java. Consulte `raw/*soap-c1-100*/samples.csv.gz`, `resources.json` e `api.log`.

### 33. O que a telemetria diz sobre o PostgreSQL e o gerador?

- **Resposta oral** No SOAP C1 a 100 usuários, ambos registraram CPU média bem abaixo da CPU da API.
- **Fundamentação** CPU agregada ajuda a localizar pressão. O mesmo número convive com possíveis esperas em pool, SQL, rede e agendamento.
- **Código** `benchmark/run_benchmarks.py` · `sample_stats`. `scripts/audit_campaign.py` · `telemetry`.
- **Evidência** `db_cpu_pct`, `load_cpu_pct` e `api_cpu_pct` em `rounds.csv` e amostras em `resources.json`.

### 34. Como interpretar JIT e GC?

- **Resposta oral** A JVM registra pausas do coletor. O efeito isolado do JIT fica indeterminado.
- **Fundamentação** As janelas de cinco segundos misturam rampa, conexões, cache, carregamento de classes e possível compilação JIT. Startup é uma medição separada.
- **Código** `compose.yaml` · `JAVA_TOOL_OPTIONS`. `benchmark/common.py` · `warmup_windows`. `prepare_evidence.py` · `java_gc_pauses`.
- **Evidência** Java SOAP C1 a 100 usuários teve 97 pausas com timestamp na janela e soma de 19,39 s.

### 35. Por que uma curva sobe, cai ou estabiliza?

- **Resposta oral** Compare a vazão útil com P95, CPU e falhas da mesma pilha.
- **Fundamentação** Mais usuários podem manter trabalhadores ocupados. CPU próxima à cota e P95 crescente com vazão estável apontam para fila. Uma queda com timeouts mostra perda de respostas efetivas.
- **Código** `benchmark/multilang_analysis.py` · `render`. `presentation/multilang/prepare_evidence.py` · `flow_details`.
- **Evidência** Veja a tabela com trajetórias 10 → 50 → 100 em `docs/multilang/analise-desempenho.md`.

### 36. Qual pilha teve melhor desempenho?

- **Resposta oral** A resposta depende de cenário, carga e métrica. Eu citaria a célula e o RPS de sucesso junto da latência.
- **Fundamentação** A campanha compara servidor, runtime, biblioteca, configuração e cliente. Uma rodada por célula não estima a dispersão entre coletas.
- **Código** `benchmark/multilang_campaign.py` · `make_plan`. `presentation/multilang/prepare_evidence.py` · `extrema` e `paired_details`.
- **Evidência** `processed/paired.csv` e o quadro por carga da análise de desempenho.
