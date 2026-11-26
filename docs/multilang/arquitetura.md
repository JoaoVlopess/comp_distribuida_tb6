# Arquitetura Python × Java

Music Service expõe o mesmo contrato de 18 operações nas duas pilhas. Cada transportador inicia um processo próprio. Os processos usam as mesmas tabelas e índices do PostgreSQL. O fluxo de uma chamada Java usa Spring JDBC e termina no PostgreSQL.

| ID | Serviço Compose | Transporte | Servidor | Porta interna e publicada padrão |
|---|---|---|---|---:|
| P1 | `rest` | REST | FastAPI / Uvicorn | 8001 |
| P2 | `soap` | SOAP 1.1 | Spyne / Waitress | 8003 |
| P3 | `graphql` | GraphQL | Strawberry / Uvicorn | 8002 |
| P4 | `grpc` | gRPC | grpcio | 50051 |
| J1 | `java-rest` | REST | Spring Web / Tomcat | 8101 |
| J2 | `java-soap` | SOAP 1.1 | Spring Web Services / SAAJ / Tomcat | 8103 |
| J3 | `java-graphql` | GraphQL | Spring for GraphQL / GraphQL Java / Tomcat | 8102 |
| J4 | `java-grpc` | gRPC | grpc-java / Netty | 50052 |

```mermaid
flowchart TB
    C["pytest · Locust · clientes de rede"]
    C --> P["REST · SOAP · GraphQL · gRPC em Python"]
    C --> J["REST · SOAP · GraphQL · gRPC em Java"]
    P --> PD["Domínio Python / Pydantic"]
    J --> JD["Domínio Java / Bean Validation"]
    PD --> PS["SQLAlchemy / psycopg"]
    JD --> JS["Spring JDBC / HikariCP / pgJDBC"]
    PS --> DB[("PostgreSQL 17.11")]
    JS --> DB
```

O [modelo Python](../../app/models.py) é a fonte do schema. A aplicação Java usa `spring.sql.init.mode=never` e não inclui ORM. O gerador [seed.py](../../scripts/seed.py) cria as tabelas e restaura a massa nos dois ambientes.

Os quatro servidores Python atendem ao recorte de usar a mesma linguagem para demonstrar as quatro tecnologias. Java 21 acrescenta um segundo conjunto equivalente pela presença de Spring Web, Spring-WS, Spring for GraphQL e grpc-java na mesma pilha. Um só PostgreSQL mantém schema, índices, restrições e estado consistentes entre as implementações. O Locust permanece em Python porque o mesmo gerador, a mesma regra de validação e os mesmos clientes são usados ao trocar a linguagem do servidor.

Na rede Docker, as APIs acessam `db:5432`. O host acessa as APIs publicadas em `127.0.0.1`. As portas padrão acima podem ser substituídas em `.env`. O comando `python -m main <tecnologia>` seleciona o adaptador Python. O argumento `--spring.profiles.active=<tecnologia>` seleciona o perfil Java. [Configuração Compose](../../compose.yaml) · [Variáveis do host](../../.env.example) · [Resolução de nomes e portas](../../benchmark/targets.py)

## Mapa de código

| Caminho | Responsabilidade |
|---|---|
| `app/contract.py`, `app/schemas.py` | Catálogo das 18 operações, validação estrita, presença e tipos de saída |
| `app/service.py`, `app/repository.py` | Execução de domínio, sessões transacionais, consultas e vínculos ORM |
| `app/models.py`, `scripts/init_db.py`, `scripts/seed.py` | Schema PostgreSQL e massas funcional e principal |
| `app/adapters/`, `main.py` | Adaptação de transporte, mapeamento de erros, seleção de servidor |
| `java/src/main/java/musicservice/{adapters,domain,service,repository}` | Controllers, validação, transações e SQL JDBC |
| `java/src/main/resources/`, `java/pom.xml` | Perfis, schema GraphQL, JVM via Compose, geração Protobuf |
| `benchmark/{targets,clients,common,scenarios}.py` | Destino, protocolo, instrumentação Locust e operações de carga |
| `benchmark/{multilang_campaign,run_benchmarks}.py` | Plano, verificação do ambiente, seed, coleta, retomada e manifesto |

[Seis diagramas em Mermaid e Draw.io](diagramas/README.md)

## Transações

- A leitura de playlist e vínculos requer mais de um comando SQL. [MusicService](../../java/src/main/java/musicservice/service/MusicService.java) executa todos em uma transação somente leitura com `REPEATABLE READ`. A checagem de existência do pai nas consultas relacionais usa o mesmo snapshot.
- [MusicRepository](../../java/src/main/java/musicservice/repository/MusicRepository.java) carrega vínculos em lotes de até 500 playlists, com ordenação por posição. A edição bloqueia o recurso com `SELECT … FOR UPDATE` e regrava os vínculos na transação de escrita. A restrição de unicidade do email e as FKs resolvem conflitos entre processos das duas linguagens.
- [PlaylistSnapshotTest](../../java/src/test/java/musicservice/service/PlaylistSnapshotTest.java) efetua e confirma a exclusão por outra conexão depois do primeiro SELECT. A leitura corrente devolve as associações do snapshot e a próxima consulta devolve `NOT_FOUND`.

## Processos e dependências

Java 21.0.9+10 Temurin, Spring Boot 3.5.16, Maven 3.9.11, grpc-java 1.78.0 e Protobuf Java 4.33.2. O [POM](../../java/pom.xml) fixa essas versões e delega Spring Framework, HikariCP, pgJDBC, Bean Validation, JUnit e Tomcat ao BOM do Spring Boot. O [Dockerfile Java](../../java/Dockerfile) compila os stubs com `protoc` e `protoc-gen-grpc-java`. A normalização do domínio do e-mail usa UTS #46 e IDNA2008 via ICU4J 78.1. [API IDNA do ICU](https://unicode-org.github.io/icu-docs/apidoc/released/icu4j/com/ibm/icu/text/IDNA.html)

O classpath verificado em JUnit contém Spring Web MVC e JDBC 6.2.19, Spring-WS 4.1.4, Spring for GraphQL 1.4.6, GraphQL Java 24.3, Tomcat 10.1.55, pgJDBC 42.7.11 e HikariCP 6.3.3. [Relatório de execução](../../results/multilang/validation/TEST-musicservice.domain.InputValidatorTest.xml)

Em [compose.yaml](../../compose.yaml), cada API tem 1 vCPU e 512 MiB. Banco e gerador têm 2 vCPU e 1.024 MiB cada. Python usa até 16 threads de trabalho e pool SQLAlchemy de 16 com espera de oito segundos. Java usa Tomcat com até 16 request threads e dois mínimos, ou executor de 16 workers, um acceptor Netty e dois event loops de I/O no gRPC. HikariCP tem teto de 16 com espera de oito segundos e abertura sob demanda. A JVM usa Serial GC, um processador anunciado, heap inicial de 10% e heap máximo de 50% do limite de memória, UTC e log de GC.

Spring e Tomcat usam estruturas e caminhos de execução próprios, inclusive a serialização XML no SOAP. Os limites do sistema operacional são iguais. Os detalhes das pilhas fazem parte do tratamento experimental. [Requisitos do Spring Boot](https://docs.spring.io/spring-boot/3.5/system-requirements.html) · [Spring Web Services](https://docs.spring.io/spring-ws/site/reference/html/server.html)
