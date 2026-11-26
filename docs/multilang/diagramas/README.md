# Diagramas do Music Service

O [arquivo Draw.io](music-service.drawio) reúne seis abas. Caixas, textos e conexões podem ser editados individualmente. Os blocos Mermaid abaixo descrevem os mesmos fluxos e dependências.

## 1. Arquitetura

```mermaid
flowchart TB
    C["Locust · pytest · clientes de rede"]
    C --> PR["REST · FastAPI / Uvicorn · 8001"]
    C --> PS["SOAP · Spyne / Waitress · 8003"]
    C --> PG["GraphQL · Strawberry / Uvicorn · 8002"]
    C --> PC["gRPC · grpcio · 50051"]
    C --> JR["REST · Spring Web / Tomcat · 8101"]
    C --> JS["SOAP · Spring-WS / Tomcat · 8103"]
    C --> JG["GraphQL · Spring for GraphQL / Tomcat · 8102"]
    C --> JC["gRPC · grpc-java / Netty · 50052"]
    PR & PS & PG & PC --> P["app.service.invoke → Repository → SQLAlchemy / psycopg"]
    JR & JS & JG & JC --> J["MusicService.invoke → MusicRepository → Spring JDBC / HikariCP"]
    P & J --> DB[("PostgreSQL 17.11 · db:5432")]
    S["scripts.seed · Base.metadata"] --> DB
```

## 2. Classes Python

```mermaid
classDiagram
    class Repository {
        Session session
        get(resource, id)
        list(resource)
        add(resource, values)
        remove(resource, id)
        related(operation, id)
        validate_musicas(ids)
        replace_links(playlist, ids)
    }
    class Base
    class Usuario {
        int id
        str nome
        int idade
        str email
        bool ativo
        datetime criado_em
    }
    class Musica {
        int id
        str nome
        str artista
        str album
        str genero
        int duracao_segundos
        int ano_lancamento
    }
    class Playlist {
        int id
        str nome
        str descricao
        bool publica
        datetime criada_em
        int usuario_id
        list vinculos
        musica_ids
    }
    class PlaylistMusica {
        int playlist_id
        int musica_id
        int posicao
    }
    class PlaylistCriar
    class PlaylistAtualizar
    class PlaylistInput {
        musicas_unicas()
    }
    Base <|-- Usuario
    Base <|-- Musica
    Base <|-- Playlist
    Base <|-- PlaylistMusica
    PlaylistInput <|-- PlaylistCriar
    PlaylistInput <|-- PlaylistAtualizar
    Playlist "1" *-- "1..*" PlaylistMusica : vínculos válidos
    Repository ..> Base : sessão ORM
```

O domínio Python está nas funções `invoke` e `execute` de [service.py](../../../app/service.py). A dependência do repositório em relação a `Base` representa o conjunto de modelos ORM que ele manipula.

## 3. Classes Java

```mermaid
classDiagram
    class RestApi {
        obterUsuario(String id)
    }
    class SoapApi {
        obterUsuario(Element payload)
    }
    class GraphqlApi {
        operations(MusicService service)
    }
    class GrpcApi {
        obterUsuario(IdRequest request, StreamObserver observer)
    }
    class MusicService {
        MusicRepository repository
        InputValidator validator
        invoke(Operation operation, Long id, Map input)
    }
    class MusicRepository {
        NamedParameterJdbcTemplate jdbc
        get(Resource resource, long id)
        list(Resource resource)
        related(Operation operation, long id)
        replaceLinks(long playlistId, List ids)
    }
    class InputValidator {
        validate(Operation operation, Map values)
        parseId(String value)
    }
    class Operation {
        <<enumeration>>
        resource()
        action()
        reads()
    }
    class Resource {
        <<enumeration>>
        USUARIO
        MUSICA
        PLAYLIST
    }
    RestApi --> MusicService
    SoapApi --> MusicService
    GraphqlApi ..> MusicService
    GrpcApi --> MusicService
    MusicService --> MusicRepository
    MusicService --> InputValidator
    MusicService ..> Operation
    MusicRepository ..> Resource
    Operation --> Resource
```

As consultas Java retornam registros em `Map<String, Object>`. Os tipos de mensagem do gRPC são gerados a partir do [.proto](../../../protos/music_service.proto).

## 4. Modelo entidade-relacionamento

```mermaid
erDiagram
    usuarios ||--o{ playlists : possui
    playlists ||--|{ playlist_musicas : contem
    musicas ||--o{ playlist_musicas : integra
    usuarios {
        bigint id PK
        varchar nome
        integer idade
        varchar email UK
        boolean ativo
        timestamptz criado_em
    }
    musicas {
        bigint id PK
        varchar nome
        varchar artista
        varchar album
        varchar genero
        integer duracao_segundos
        integer ano_lancamento
    }
    playlists {
        bigint id PK
        bigint usuario_id FK
        varchar nome
        varchar descricao
        boolean publica
        timestamptz criada_em
    }
    playlist_musicas {
        bigint playlist_id PK, FK
        bigint musica_id PK, FK
        integer posicao
    }
```

A cardinalidade mínima de uma música vale para uma playlist válida no domínio. O PostgreSQL impõe as FKs, a chave composta e a unicidade de `(playlist_id, posicao)`. [Modelos ORM](../../../app/models.py)

## 5. Fluxo de requisição

```mermaid
sequenceDiagram
    participant C as Cliente
    participant A as Adaptador selecionado
    participant S as app.service.invoke ou MusicService.invoke
    participant R as Repository ou MusicRepository
    participant D as PostgreSQL
    C->>A: Requisição no contrato de transporte
    A->>S: Operação, ID e campos presentes
    S->>S: Validação de domínio
    S->>R: Operação dentro da transação
    R->>D: SELECT ou escrita parametrizada
    D-->>R: Linhas ou restrição violada
    R-->>S: Dados ou erro de persistência
    S-->>A: Resultado após transação ou erro de domínio
    A-->>C: Resposta serializada ou erro do protocolo
```

## 6. Campanha

```mermaid
flowchart TB
    A["multilang_campaign.make_plan · 72 IDs"] --> B["Conferir imagens, hashes, pilotos e validação"]
    B --> C{"complete.json existe?"}
    C -- Sim --> D["Preservar rodada"]
    C -- Não --> E["Arquivar parcial em incomplete/"]
    E --> F["scripts.seed · reset principal · iniciar uma API"]
    F --> G["benchmark.common · rampa e 15 s de aquecimento"]
    G --> H["45 s de medição · amostras e docker stats"]
    H --> I["Validar observações e escritas · complete.json"]
    D & I --> J["checkpoint · manifesto SHA-256"]
    J --> K{"Há outro ID no plano?"}
    K -- Sim --> C
    K -- Não --> L["multilang_analysis · CSVs, gráficos e audit.json"]
    L --> M["audit_multilang · reapuração independente"]
```
