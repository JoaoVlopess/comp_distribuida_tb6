# Trabalho 6 — Comparação de Tecnologias de Invocação de Serviços Remotos

> **Guia de execução, do zero à entrega**  
> Disciplina: Computação Distribuída — Prof. Nabor C. Mendonça  
> Documento-base: *Trabalho 6 – Comparação de Tecnologias de Invocação de Serviços Remotos* (PDF de 7 páginas)  
> Versão deste guia: 1.0 — 23/11/2026  
> Projeto proposto: **Music Service — REST × SOAP × GraphQL × gRPC**

---

## Como usar este guia

Este documento foi elaborado para permitir que a equipe realize o trabalho **parte por parte**, em uma sequência na qual cada etapa tem tarefas, verificações e um resultado concreto. Marque os itens `[ ]` à medida que forem concluídos.

**Legenda de prioridade:**

- **[OBRIGATÓRIO — PDF]**: requisito expresso no enunciado do professor, com a página indicada.
- **[RECOMENDADO]**: decisão de engenharia sugerida para executar e apresentar bem o trabalho; **não** está determinada pelo professor.
- **[OPCIONAL]**: aprimoramento que não deve atrasar a entrega.

**Regra de ouro:** o sistema possui **uma lógica funcional equivalente** e **quatro interfaces de comunicação diferentes**. A comparação precisa refletir operações equivalentes e dados equivalentes.

### Mapa de execução

| Parte | Objetivo | Produto verificável |
|---|---|---|
| **1** | Interpretar os requisitos e fechar o escopo | Checklist de requisitos e contrato funcional |
| **2** | Definir entidades, relacionamentos e regras | Modelo de dados e operações documentadas |
| **3** | Preparar ambiente e arquitetura | Repositório, dependências e PostgreSQL funcionando |
| **4** | Implementar o núcleo compartilhado | CRUD e consultas testados sem depender das APIs |
| **5** | Criar a interface REST | REST operando com todas as funcionalidades |
| **6** | Criar a interface SOAP | SOAP/WSDL operando com as mesmas funcionalidades |
| **7** | Criar a interface GraphQL | Queries e mutations equivalentes funcionando |
| **8** | Criar a interface gRPC | Arquivo `.proto`, servidor e cliente funcionando |
| **9** | Verificar equivalência e corrigir erros | Bateria de testes funcionais aprovada |
| **10** | Executar testes de carga | Dados experimentais brutos e rastreáveis |
| **11** | Analisar resultados | Tabelas, gráficos e análise crítica |
| **12** | Produzir e revisar a entrega | Slides compartilhados no Google Drive |

> **Sugestão de organização:** trate cada parte como uma atividade separada no Trello, GitHub Projects ou lista de tarefas. Não comece os testes de carga antes de concluir a Parte 9.

---

# PARTE 1 — Requisitos oficiais e delimitação do escopo

## 1.1. Objetivo acadêmico

**[OBRIGATÓRIO — PDF, páginas 2 e 3]** Comparar **SOAP, REST, GraphQL e gRPC**, considerando:

1. Origem de cada tecnologia.
2. Principais características.
3. Vantagens e desvantagens.
4. Semelhanças e diferenças na especificação e implementação de um mesmo serviço.
5. Comportamento sob **diferentes cargas de trabalho**.

O professor determina **equipes de 2 a 3 alunos** (página 3).

## 1.2. O software solicitado

**[OBRIGATÓRIO — PDF, página 5]** Implementar um **serviço de streaming de músicas** que permita **criação, consulta, alteração e remoção** de:

- Usuários;
- Músicas;
- Playlists.

As três entidades devem respeitar os relacionamentos mostrados na página 5.

**[OBRIGATÓRIO — PDF, página 6]** Os clientes devem ser capazes de:

1. Listar os dados de todos os usuários.
2. Listar os dados de todas as músicas.
3. Listar todas as playlists de um usuário.
4. Listar todas as músicas de uma playlist.
5. Listar todas as playlists que contêm uma música.

> **Atenção:** apesar do nome “streaming”, o PDF **não exige** tocar áudio, transmitir arquivos MP3, subir capas, implementar player, autenticação, assinatura ou interface web. O escopo funcional descrito é o **gerenciamento de usuários, músicas e playlists**.

## 1.3. Entregável exigido pelo professor

**[OBRIGATÓRIO — PDF, página 4]** Uma **apresentação de slides compartilhada no Google Drive**, contendo:

- [ ] Identificação de todos os integrantes.
- [ ] Origem, características, vantagens e desvantagens de SOAP.
- [ ] Origem, características, vantagens e desvantagens de REST.
- [ ] Origem, características, vantagens e desvantagens de GraphQL.
- [ ] Origem, características, vantagens e desvantagens de gRPC.
- [ ] Exemplos de código **na mesma linguagem de programação** para as quatro tecnologias.
- [ ] Análise crítica da experiência real de implementação de cada tecnologia.
- [ ] Análise crítica fundamentada nos resultados dos testes de carga.
- [ ] **Gráficos** dos resultados dos testes de carga.

**O PDF não define:** prazo, quantidade de slides, linguagem obrigatória, framework obrigatório, banco de dados obrigatório, instrumento de benchmark, métricas específicas, entrega de repositório ou formato adicional de relatório. Não apresente nenhuma dessas sugestões como imposição do professor.

**[RECOMENDADO]** Manter também um repositório Git organizado e um `README.md` com instruções de execução. Isso é um apoio técnico e evidencia as implementações, mas **não substitui os slides**.

## 1.4. Matriz de rastreabilidade dos requisitos

| ID | Requisito | Origem | Evidência a produzir |
|---|---|---|---|
| R01 | Grupo de 2–3 alunos | Página 3 | Identificação da equipe |
| R02 | Estudo das quatro tecnologias | Página 3 | Síntese comparativa e referências |
| R03 | Serviço com usuários, músicas e playlists | Página 5 | Modelo e banco populado |
| R04 | CRUD dos três recursos | Página 5 | Operações testadas em cada API |
| R05 | Cinco consultas indicadas | Página 6 | Testes e exemplos de chamada |
| R06 | Implementar as quatro tecnologias | Página 3 | Quatro serviços/interfaces executáveis |
| R07 | Testar diferentes cargas | Página 3 | Plano de teste e resultados |
| R08 | Código na mesma linguagem | Página 4 | Exemplos Python dos quatro mecanismos |
| R09 | Análise crítica da implementação | Página 4 | Comparação fundamentada |
| R10 | Análise crítica do desempenho | Página 4 | Métricas e interpretação |
| R11 | Gráficos dos testes | Página 4 | Gráficos legíveis nos slides |
| R12 | Slides no Google Drive | Página 4 | Link de compartilhamento validado |

### Checklist de conclusão da Parte 1

- [ ] Todos os integrantes leram as páginas 3 a 6 do PDF.
- [ ] Foi confirmado que serão desenvolvidas **quatro interfaces**.
- [ ] A equipe compreendeu que reproduzir áudio não é requisito expresso.
- [ ] Todos concordaram com a linguagem e as regras de comparação.
- [ ] Cada requisito R01–R12 possui um responsável.

**Resultado:** escopo fechado; a equipe sabe exatamente o que será implementado e apresentado.

---

# PARTE 2 — Modelagem funcional, banco de dados e contrato das operações

## 2.1. Entidades e campos

**[OBRIGATÓRIO — PDF, página 5]** Os campos apresentados pelo professor são:

| Entidade | Campos |
|---|---|
| Usuário | `id`, `nome`, `idade` |
| Música | `id`, `nome`, `artista` |
| Playlist | `id`, `nome` |

**[RECOMENDADO]** Internamente, a playlist terá também `usuario_id` (dono) e uma tabela associativa ligando playlist e música. Esses campos de relacionamento são necessários para materializar o diagrama, mesmo que não apareçam como atributos na caixa “Playlist”.

## 2.2. Cardinalidades e regras de domínio

Interpretação do diagrama da página 5:

1. **Usuário → Playlist:** cada playlist pertence a **um único usuário**; um usuário pode ter **zero ou várias playlists**.
2. **Playlist ↔ Música:** uma playlist deve ter **uma ou mais músicas**; uma música pode estar em **zero ou várias playlists**.
3. O sistema deve permitir percorrer a relação nos **dois sentidos**: músicas de uma playlist e playlists que contêm uma música.

```mermaid
erDiagram
    USUARIOS ||--o{ PLAYLISTS : possui
    PLAYLISTS ||--|{ PLAYLIST_MUSICAS : contem
    MUSICAS ||--o{ PLAYLIST_MUSICAS : participa
    USUARIOS {
        int id PK
        string nome
        int idade
    }
    MUSICAS {
        int id PK
        string nome
        string artista
    }
    PLAYLISTS {
        int id PK
        string nome
        int usuario_id FK
    }
    PLAYLIST_MUSICAS {
        int playlist_id FK
        int musica_id FK
        int posicao
    }
```

> A tabela `PLAYLIST_MUSICAS` e a coluna `posicao` são escolhas recomendadas de implementação. A coluna de posição não é exigida pelo PDF; ela permite preservar uma ordem estável de músicas.

## 2.3. Regras de validação — decisões recomendadas

Para não deixar interpretações diferentes entre os quatro servidores, estabeleça uma política **única**:

| Regra | Decisão sugerida |
|---|---|
| IDs | Inteiros positivos, gerados pelo banco |
| Nome de usuário | Obrigatório e não vazio após `strip()` |
| Idade | Inteiro entre 0 e 120 (limite sugerido, não exigido) |
| Nome e artista da música | Obrigatórios e não vazios |
| Nome da playlist | Obrigatório e não vazio |
| Dono da playlist | `usuario_id` deve existir |
| Música em playlist | `musica_id` deve existir |
| Criação de playlist | Recebe pelo menos um `musica_id` válido |
| Músicas duplicadas na mesma playlist | Não permitir repetições (simplificação sugerida) |
| Exclusão de usuário com playlists | Rejeitar até remover as playlists, para evitar exclusão implícita |
| Exclusão de música associada | Rejeitar até desvincular a música das playlists |
| Atualização de playlist | Substituir a lista de músicas de forma atômica, mantendo ao menos uma |

**Importante:** o PDF define os recursos e relacionamentos, mas não especifica essas regras de erro/exclusão. São decisões **da equipe**, que precisam ser implementadas identicamente nas quatro interfaces. Outra política coerente pode ser adotada, desde que seja documentada e não viole a cardinalidade mínima.

## 2.4. Modelo relacional recomendado

```sql
CREATE TABLE usuarios (
    id BIGSERIAL PRIMARY KEY,
    nome VARCHAR(150) NOT NULL,
    idade INTEGER NOT NULL CHECK (idade BETWEEN 0 AND 120)
);

CREATE TABLE musicas (
    id BIGSERIAL PRIMARY KEY,
    nome VARCHAR(200) NOT NULL,
    artista VARCHAR(200) NOT NULL
);

CREATE TABLE playlists (
    id BIGSERIAL PRIMARY KEY,
    nome VARCHAR(150) NOT NULL,
    usuario_id BIGINT NOT NULL REFERENCES usuarios(id)
);

CREATE TABLE playlist_musicas (
    playlist_id BIGINT NOT NULL REFERENCES playlists(id) ON DELETE CASCADE,
    musica_id BIGINT NOT NULL REFERENCES musicas(id),
    posicao INTEGER NOT NULL CHECK (posicao >= 0),
    PRIMARY KEY (playlist_id, musica_id),
    UNIQUE (playlist_id, posicao)
);

CREATE INDEX idx_playlist_usuario ON playlists(usuario_id);
CREATE INDEX idx_playlist_musicas_musica ON playlist_musicas(musica_id);
```

**Observação técnica:** essa estrutura SQL garante chaves e relacionamentos, mas **não garante sozinha** que cada playlist tenha ao menos uma música. A regra de cardinalidade mínima deve ser aplicada **nas transações do serviço** (ou também com mecanismos adicionais no banco, se a equipe escolher). Crie a playlist e as associações dentro da **mesma transação**, com commit apenas depois de validar tudo.

Se usar SQLAlchemy para criar as tabelas, não é necessário executar o script manualmente: ele serve de referência para a modelagem.

## 2.5. Contrato funcional comum às quatro tecnologias

Defina as seguintes **18 operações** com nomes internos padronizados:

| Operação de domínio | Entrada | Saída esperada |
|---|---|---|
| `criar_usuario` | nome, idade | usuário criado |
| `listar_usuarios` | — | lista de usuários |
| `obter_usuario` | id | usuário |
| `atualizar_usuario` | id, nome, idade | usuário atualizado |
| `remover_usuario` | id | confirmação |
| `criar_musica` | nome, artista | música criada |
| `listar_musicas` | — | lista de músicas |
| `obter_musica` | id | música |
| `atualizar_musica` | id, nome, artista | música atualizada |
| `remover_musica` | id | confirmação |
| `criar_playlist` | nome, usuario_id, musica_ids | playlist criada |
| `listar_playlists` | — | lista de playlists |
| `obter_playlist` | id | playlist |
| `atualizar_playlist` | id, nome, musica_ids | playlist atualizada |
| `remover_playlist` | id | confirmação |
| `listar_playlists_usuario` | usuario_id | playlists do usuário |
| `listar_musicas_playlist` | playlist_id | músicas da playlist |
| `listar_playlists_musica` | musica_id | playlists contendo a música |

**Por que 18?** O CRUD completo dos três recursos pode ser explicitado como `criar + listar + obter por ID + atualizar + remover` (15 operações), mais as três consultas de relacionamentos (3 operações). O professor não obriga esses nomes exatos; são um contrato recomendado que **cobre o enunciado**.

**[RECOMENDADO]** Adote uma mesma **representação canônica** de domínio, por exemplo:

```json
{
  "id": 10,
  "nome": "Favoritas",
  "usuario_id": 1,
  "musica_ids": [2, 3, 4]
}
```

As interfaces podem serializar essa informação de formas diferentes (JSON, XML, GraphQL, Protobuf), mas os **significados** dos campos e o conteúdo funcional devem ser equivalentes.

## 2.6. Cenário base de dados para testes funcionais

Cadastre inicialmente:

- Usuário `Ana`, idade `22`.
- Usuário `Bruno`, idade `25`.
- Música `Música A`, artista `Artista 1`.
- Música `Música B`, artista `Artista 2`.
- Música `Música C`, artista `Artista 3`.
- Playlist `Estudos`, da Ana, com Música A e Música B.
- Playlist `Treino`, do Bruno, com Música B e Música C.

**Resultados esperados:**

- Listar playlists de Ana → somente `Estudos`.
- Listar músicas de `Estudos` → `Música A` e `Música B`.
- Listar playlists da `Música B` → `Estudos` e `Treino`.
- Listar playlists da `Música A` → somente `Estudos`.

Evite usar IDs absolutos em testes sem antes confirmar o que foi inserido. Nos testes automatizados, capture os IDs devolvidos pela criação, ou utilize um seed determinístico após recriar a base.

### Checklist de conclusão da Parte 2

- [ ] Entidades e relações modeladas.
- [ ] Política de validação e exclusão acordada.
- [ ] Contrato de 18 operações documentado.
- [ ] Casos funcionais básicos e relacionais definidos.
- [ ] Decidido como representar uma playlist e suas músicas.

**Resultado:** especificação única para evitar divergências entre REST, SOAP, GraphQL e gRPC.

---

# PARTE 3 — Stack, ambiente e arquitetura

## 3.1. Escolha da linguagem

**[OBRIGATÓRIO — PDF, página 4]** Exemplos de código das quatro tecnologias devem usar uma **mesma linguagem**.

**[RECOMENDADO]** Python 3.11+ para todos os serviços e clientes, por permitir utilizar bibliotecas adequadas às quatro tecnologias sem alternar linguagens.

## 3.2. Tecnologias recomendadas

| Papel | Ferramenta | Justificativa |
|---|---|---|
| REST | FastAPI + Uvicorn | Endpoints HTTP e documentação automática |
| SOAP | Spyne + servidor WSGI | Serviço SOAP e geração de WSDL |
| GraphQL | Strawberry + FastAPI | Schema tipado, queries e mutations |
| gRPC | `grpcio` + `grpcio-tools` | Métodos RPC e código gerado de Protobuf |
| Banco | PostgreSQL | Dados relacionais e consistência |
| Persistência | SQLAlchemy 2.x + psycopg | Camada compartilhada de dados |
| Testes funcionais | pytest + requests/httpx + zeep | Exercitar interfaces e validar resultados |
| Testes de carga | Locust | Diferentes cenários, inclusive gRPC com cliente customizado |
| Análise | pandas + matplotlib | Produzir gráficos e tabelas |
| Execução | Docker Compose | Levantar serviços de forma reproduzível |
| Controle de versão | Git | Rastrear mudanças |

**Nota sobre SOAP:** a documentação principal do Spyne exemplifica **SOAP 1.1**; o PDF cita, na bibliografia, a especificação SOAP 1.2, mas **não impõe explicitamente versão**. Se a equipe usar Spyne/Soap11, declarar **SOAP 1.1** no trabalho. Confirmar compatibilidade do cliente e WSDL em um pequeno protótipo antes de investir no serviço completo.

## 3.3. Arquitetura proposta

```mermaid
flowchart TB
    C[Clientes funcionais e clientes de carga]
    C --> R[API REST]
    C --> S[API SOAP]
    C --> Q[API GraphQL]
    C --> G[API gRPC]
    R --> N[Serviços de domínio compartilhados]
    S --> N
    Q --> N
    G --> N
    N --> P[Repositórios SQLAlchemy]
    P --> DB[(PostgreSQL)]
```

A lógica de negócio e o repositório de dados devem ser os mesmos para todas as interfaces. As portas e servidores de cada tecnologia serão isolados para permitir execução e medição individual.

**[RECOMENDADO]** Iniciar uma interface por vez; nos benchmarks, testar **somente uma interface por rodada**. Usar a mesma máquina e banco, mas não executar quatro testes pesados simultaneamente.

## 3.4. Organização das pastas

```text
trabalho6-remotos/
├── README.md
├── .gitignore
├── .env.example
├── requirements.txt
├── Dockerfile
├── compose.yaml
├── app/
│   ├── __init__.py
│   ├── config.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── errors.py
│   ├── repositories/
│   │   ├── __init__.py
│   │   ├── usuarios.py
│   │   ├── musicas.py
│   │   └── playlists.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── usuarios.py
│   │   ├── musicas.py
│   │   └── playlists.py
│   └── adapters/
│       ├── __init__.py
│       ├── rest/
│       │   ├── __init__.py
│       │   └── main.py
│       ├── soap/
│       │   ├── __init__.py
│       │   └── main.py
│       ├── graphql/
│       │   ├── __init__.py
│       │   └── main.py
│       └── grpc_api/
│           ├── __init__.py
│           └── main.py
├── protos/
│   ├── __init__.py
│   └── music_service.proto
├── scripts/
│   ├── seed.py
│   ├── reset_db.py
│   └── smoke_test.py
├── tests/
│   ├── unit/
│   └── integration/
│       ├── test_rest.py
│       ├── test_soap.py
│       ├── test_graphql.py
│       └── test_grpc.py
├── benchmark/
│   ├── locust_rest.py
│   ├── locust_soap.py
│   ├── locust_graphql.py
│   ├── locust_grpc.py
│   ├── scenarios.md
│   └── run_benchmarks.py
├── results/
│   ├── raw/
│   ├── processed/
│   └── charts/
└── presentation/
    ├── roteiro.md
    └── referencias.md
```

Os arquivos são uma **estrutura-alvo**. Eles ainda precisam ser criados e preenchidos ao longo das partes; esta árvore não significa que o código já foi implementado.

## 3.5. Instalação inicial — ambiente local

```bash
mkdir trabalho6-remotos
cd trabalho6-remotos
python3 -m venv .venv
source .venv/bin/activate            # Linux/macOS
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```

Arquivo `requirements.txt` proposto:

```text
fastapi
uvicorn[standard]
spyne
lxml
strawberry-graphql[fastapi]
grpcio
grpcio-tools
sqlalchemy>=2.0
psycopg[binary]
pydantic
python-dotenv
httpx
requests
zeep
pytest
locust
pandas
matplotlib
```

Instale:

```bash
python -m pip install -r requirements.txt
```

**[RECOMENDADO]** Após validar o conjunto de dependências, salve as versões efetivamente utilizadas (por exemplo `pip freeze > requirements-lock.txt`). Compatibilidades e assinaturas de bibliotecas podem mudar; use as documentações oficiais referenciadas ao final do guia.

## 3.6. Banco em Docker Compose

Exemplo mínimo de **somente PostgreSQL** (primeiro marco de infraestrutura):

```yaml
# compose.yaml
services:
  db:
    image: postgres:16
    environment:
      POSTGRES_DB: music_service
      POSTGRES_USER: music
      POSTGRES_PASSWORD: music_dev
    ports:
      - "5432:5432"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U music -d music_service"]
      interval: 5s
      timeout: 5s
      retries: 10
    volumes:
      - music_data:/var/lib/postgresql/data

volumes:
  music_data:
```

```bash
docker compose up -d db
docker compose ps
```

`.env.example`:

```dotenv
DATABASE_URL=postgresql+psycopg://music:music_dev@localhost:5432/music_service
REST_PORT=8001
GRAPHQL_PORT=8002
SOAP_PORT=8003
GRPC_PORT=50051
```

**Importante:** o hostname `localhost` acima vale para aplicativos rodando **fora** do Docker. Ao containerizar os serviços, usar o hostname da rede Compose (`db`) e configurar a URL por ambiente. Credenciais acima são **somente de desenvolvimento local**.

## 3.7. Padrão de inicialização

Reservar portas distintas:

| Interface | Endereço sugerido |
|---|---|
| REST | `http://localhost:8001` |
| GraphQL | `http://localhost:8002/graphql` |
| SOAP | `http://localhost:8003/?wsdl` (verificar a rota da implantação) |
| gRPC | `localhost:50051` |

**Não** criar processos que executem todas as quatro interfaces desnecessariamente durante o benchmark: deixar a implantação previsível e documentar a quantidade de processos/workers.

### Checklist de conclusão da Parte 3

- [ ] Repositório Git criado.
- [ ] Ambiente virtual e bibliotecas instalados.
- [ ] PostgreSQL acessível.
- [ ] Estrutura inicial de pastas criada.
- [ ] Arquivos de configuração e exemplo de variáveis preparados.
- [ ] Documentado como iniciar cada interface.

**Resultado:** ambiente repetível para toda a equipe.

---

# PARTE 4 — Núcleo compartilhado: dados, regras e testes unitários

## 4.1. Objetivo

Implementar todas as funcionalidades **antes** de conectá-las a qualquer uma das quatro tecnologias de invocação. Assim, o protocolo não determina o comportamento do domínio.

## 4.2. Componentes mínimos

1. **Modelos SQLAlchemy:** `Usuario`, `Musica`, `Playlist`, `PlaylistMusica`.
2. **Conexão e sessões:** módulo `database.py` com `engine` e uma fábrica de sessões.
3. **Repositórios:** consultas e persistência, sem HTTP, SOAP, GraphQL ou gRPC.
4. **Serviços:** as 18 operações da Parte 2, com validação e transações.
5. **Erros do domínio:** por exemplo `NaoEncontrado`, `EntradaInvalida`, `Conflito`.
6. **Fixtures e seed:** criação e reset controlado de registros de exemplo.

## 4.3. Diretriz de implementação dos serviços

Exemplo **conceitual** de assinatura; não é um módulo pronto para executar:

```python
class PlaylistService:
    def criar_playlist(self, nome: str, usuario_id: int,
                       musica_ids: list[int]) -> dict: ...

    def listar_playlists_usuario(self, usuario_id: int) -> list[dict]: ...

    def listar_musicas_playlist(self, playlist_id: int) -> list[dict]: ...

    def listar_playlists_musica(self, musica_id: int) -> list[dict]: ...

    def atualizar_playlist(self, playlist_id: int, nome: str,
                           musica_ids: list[int]) -> dict: ...
```

**Regras para os métodos reais:**

- Validar entradas antes de alterar o estado.
- Verificar chaves estrangeiras antes de criar associações.
- Usar uma **transação** para criar a playlist e inserir suas músicas.
- Nunca retornar objetos de sessão ORM já fechada sem converter os dados necessários.
- Ordenar listas por `id`, e músicas de uma playlist por `posicao`, para respostas previsíveis.
- Tratar recursos inexistentes e conflitos de relacionamento de forma idêntica nas quatro interfaces.
- Garantir que conexões/sessões sejam liberadas em caso de sucesso ou falha.
- Não introduzir chamadas externas, autenticação ou regras extras que não pertençam ao problema.

## 4.4. Estratégia para sessões de banco

**[RECOMENDADO]** Usar SQLAlchemy síncrono em todos os adaptadores na primeira versão. Ele simplifica a integração com Spyne (WSGI) e com o servidor gRPC síncrono.

- Criar uma `Session` **por operação** (ou por solicitação) e nunca compartilhar uma instância global entre threads.
- No servidor REST, usar endpoints síncronos quando o código de acesso ao banco for síncrono, evitando bloquear intencionalmente o event loop.
- No GraphQL, garantir que os resolvers síncronos não causem bloqueio acidental do event loop; usar o mecanismo de execução adequado do framework ou migrar toda a camada a async de maneira consistente, se necessário.
- Registrar `pool_size`, `max_overflow`, número de workers e configuração de concorrência; esses fatores influenciam o benchmark.

## 4.5. Testes unitários antes das APIs

Criar testes para:

- [ ] Criar e recuperar usuário.
- [ ] Listar usuários.
- [ ] Atualizar e excluir usuário sem playlists.
- [ ] Criar e recuperar música.
- [ ] Listar músicas.
- [ ] Atualizar e excluir música não vinculada.
- [ ] Criar playlist com dono e pelo menos uma música.
- [ ] Rejeitar playlist sem música.
- [ ] Rejeitar playlist com usuário inexistente.
- [ ] Rejeitar playlist com música inexistente.
- [ ] Consultar playlists de um usuário.
- [ ] Consultar músicas de uma playlist.
- [ ] Consultar playlists que contêm uma música.
- [ ] Atualizar playlist e seus vínculos sem violar cardinalidades.
- [ ] Excluir playlist e suas associações.
- [ ] Tratar IDs inexistentes com erro de domínio consistente.

Comando de referência:

```bash
python -m pytest tests/unit -q
```

**Critério de aprovação:** as regras principais funcionam **sem** chamar endpoints ou depender de transporte de rede.

### Checklist de conclusão da Parte 4

- [ ] Modelos e banco operacionais.
- [ ] Todas as 18 operações de domínio implementadas.
- [ ] Validação, exclusão e transações consistentes.
- [ ] Seed e reset reprodutíveis.
- [ ] Testes unitários passando.

**Resultado:** núcleo estável que será reutilizado por quatro interfaces.

---

# PARTE 5 — Interface REST

## 5.1. Papel da etapa

Expor o serviço por meio de **recursos HTTP** com FastAPI. A interface traduz requisições HTTP/JSON em chamadas aos métodos compartilhados, sem duplicar a lógica de negócio.

## 5.2. Contrato de endpoints sugerido

| Método | Rota | Ação |
|---|---|---|
| POST | `/usuarios` | Criar usuário |
| GET | `/usuarios` | Listar usuários |
| GET | `/usuarios/{id}` | Consultar usuário |
| PUT | `/usuarios/{id}` | Atualizar usuário |
| DELETE | `/usuarios/{id}` | Excluir usuário |
| POST | `/musicas` | Criar música |
| GET | `/musicas` | Listar músicas |
| GET | `/musicas/{id}` | Consultar música |
| PUT | `/musicas/{id}` | Atualizar música |
| DELETE | `/musicas/{id}` | Excluir música |
| POST | `/playlists` | Criar playlist |
| GET | `/playlists` | Listar playlists |
| GET | `/playlists/{id}` | Consultar playlist |
| PUT | `/playlists/{id}` | Atualizar playlist |
| DELETE | `/playlists/{id}` | Excluir playlist |
| GET | `/usuarios/{id}/playlists` | Listar playlists do usuário |
| GET | `/playlists/{id}/musicas` | Listar músicas da playlist |
| GET | `/musicas/{id}/playlists` | Listar playlists com a música |

### Corpos JSON de referência

**Criar usuário**

```http
POST /usuarios
Content-Type: application/json

{"nome": "Ana", "idade": 22}
```

**Criar música**

```http
POST /musicas
Content-Type: application/json

{"nome": "Música A", "artista": "Artista 1"}
```

**Criar playlist**

```http
POST /playlists
Content-Type: application/json

{"nome": "Estudos", "usuario_id": 1, "musica_ids": [1, 2]}
```

## 5.3. Status HTTP sugeridos

| Situação | Status |
|---|---|
| Criado | `201 Created` |
| Consulta ou atualização bem-sucedida | `200 OK` |
| Exclusão sem corpo | `204 No Content` |
| JSON ou parâmetros inválidos | `400 Bad Request` ou `422 Unprocessable Content` (padronizar) |
| Recurso inexistente | `404 Not Found` |
| Violação de vínculo/regra de conflito | `409 Conflict` |
| Erro inesperado | `500 Internal Server Error` |

**Não confundir** códigos HTTP com regras de negócio: outros protocolos terão erros equivalentes em representações diferentes.

## 5.4. Exemplo estrutural de endpoint

```python
# Trecho ilustrativo: requer schemas, injeção de serviço e camada de erros.
from fastapi import FastAPI

app = FastAPI(title="Music Service - REST")

@app.get("/usuarios")
def listar_usuarios():
    # Obtém serviço pela dependência/factory por requisição no código real.
    return usuario_service.listar_usuarios()
```

No código final, usar dependências apropriadas para construir o serviço e abrir/fechar a sessão; o exemplo mostra apenas o **ponto de integração**.

## 5.5. Execução e testes

Depois de implementar `app/adapters/rest/main.py`:

```bash
uvicorn app.adapters.rest.main:app --host 127.0.0.1 --port 8001
```

Em outro terminal:

```bash
curl http://localhost:8001/usuarios
curl http://localhost:8001/musicas
curl http://localhost:8001/docs
```

**Provas de conclusão:**

- [ ] Todas as 18 operações disponíveis.
- [ ] CRUD testado pelo menos uma vez para cada entidade.
- [ ] Consultas de relacionamento retornam os resultados do seed.
- [ ] Respostas JSON e erros estão padronizados.
- [ ] Documentação OpenAPI acessível.

**Resultado:** primeira interface totalmente funcional; ela servirá de referência para conferir as demais.

---

# PARTE 6 — Interface SOAP

## 6.1. Papel da etapa

Expor as mesmas operações como **métodos de um serviço SOAP**, usando mensagens XML e contrato WSDL. SOAP não será implementado como “REST que devolve XML”: deve haver operações SOAP reais.

## 6.2. Biblioteca e decisão de versão

**[RECOMENDADO]** Testar `Spyne` com `Soap11` e `WsgiApplication`. Se usar SOAP 1.1, declarar isso nos slides, sem afirmar suporte a 1.2.

**Pré-tarefa técnica:** criar primeiro uma operação pequena (`listarUsuarios`) e validar que o WSDL é gerado e pode ser consumido por um cliente SOAP como Zeep.

## 6.3. Operações SOAP

Mapear os 18 nomes funcionais para operações SOAP equivalentes, por exemplo:

```text
criarUsuario
listarUsuarios
obterUsuario
atualizarUsuario
removerUsuario

criarMusica
listarMusicas
obterMusica
atualizarMusica
removerMusica

criarPlaylist
listarPlaylists
obterPlaylist
atualizarPlaylist
removerPlaylist

listarPlaylistsUsuario
listarMusicasPlaylist
listarPlaylistsMusica
```

É possível usar `snake_case` em vez de `camelCase`; **consistência** é mais importante do que o estilo do nome.

## 6.4. Modelos de mensagens

Criar tipos estruturados compatíveis com o framework para representar:

- `Usuario` (`id`, `nome`, `idade`);
- `Musica` (`id`, `nome`, `artista`);
- `Playlist` (`id`, `nome`, `usuario_id`, `musica_ids`);
- Listas/arrays desses tipos;
- Tipos de entrada para criação e atualização.

Para cada operação, documentar os parâmetros de entrada, retorno e erros. As classes de contrato SOAP **não devem ser as entidades SQLAlchemy** diretamente: realizar conversão para objetos simples, evitando vazamento de infraestrutura.

## 6.5. Exemplo conceitual de operação SOAP

```python
# Trecho ilustrativo: adaptar os tipos do Spyne e o serviço de domínio real.
from spyne import ServiceBase, rpc, Unicode

class MusicSoapService(ServiceBase):
    @rpc(_returns=Unicode)
    def ping(ctx):
        return "ok"
```

O `ping` serve apenas para verificar o servidor e o WSDL. Depois, substituí-lo ou complementá-lo pelas 18 operações reais. **Não** considerar a etapa concluída com apenas `ping`.

## 6.6. Verificação do WSDL e chamadas

- Inicializar o servidor SOAP na porta `8003`.
- Abrir o WSDL no navegador ou com `curl` (normalmente `?wsdl`, dependendo da rota).
- Verificar se o WSDL lista as operações esperadas.
- Executar operações pelo cliente SOAP (`zeep`) e validar o resultado.

Exemplo **após** definir e disponibilizar o WSDL correto:

```python
from zeep import Client

client = Client("http://localhost:8003/?wsdl")
usuarios = client.service.listarUsuarios()
print(usuarios)
```

O caminho e o nome da operação precisam coincidir com a implementação real.

## 6.7. Tratamento de erros SOAP

Traduzir erros do domínio para **SOAP Fault** apropriado. Por exemplo, recurso inexistente e violação de regra de negócio não devem surgir como tracebacks indiscriminados.

### Checklist de conclusão da Parte 6

- [ ] Servidor SOAP acessível.
- [ ] WSDL gerado e validado.
- [ ] As mesmas 18 operações expostas.
- [ ] Tipos XML coerentes com os dados do domínio.
- [ ] Cliente SOAP exercita CRUD e as três consultas de relacionamento.
- [ ] Erros tratados e testes funcionando.

**Resultado:** segunda interface concluída, com invocação SOAP real e WSDL demonstrável.

---

# PARTE 7 — Interface GraphQL

## 7.1. Papel da etapa

Expor os mesmos recursos por meio de um **schema GraphQL**, com:

- **Queries** para leitura;
- **Mutations** para criação, atualização e remoção;
- **Tipos** para usuário, música e playlist;
- **Inputs** para mutações.

**[RECOMENDADO]** Utilizar `Strawberry` integrado ao FastAPI em um processo separado do REST, para configurar e medir cada interface individualmente.

## 7.2. Schema GraphQL sugerido

O trecho abaixo é uma **especificação do contrato**, em sintaxe GraphQL SDL. Ele poderá ser reproduzido com tipos e resolvers Strawberry:

```graphql
type Usuario {
  id: ID!
  nome: String!
  idade: Int!
}

type Musica {
  id: ID!
  nome: String!
  artista: String!
}

type Playlist {
  id: ID!
  nome: String!
  usuarioId: ID!
  musicaIds: [ID!]!
}

input UsuarioInput {
  nome: String!
  idade: Int!
}

input MusicaInput {
  nome: String!
  artista: String!
}

input PlaylistInput {
  nome: String!
  usuarioId: ID!
  musicaIds: [ID!]!
}

input PlaylistUpdateInput {
  nome: String!
  musicaIds: [ID!]!
}

type Query {
  usuarios: [Usuario!]!
  usuario(id: ID!): Usuario
  musicas: [Musica!]!
  musica(id: ID!): Musica
  playlists: [Playlist!]!
  playlist(id: ID!): Playlist
  playlistsDoUsuario(usuarioId: ID!): [Playlist!]!
  musicasDaPlaylist(playlistId: ID!): [Musica!]!
  playlistsDaMusica(musicaId: ID!): [Playlist!]!
}

type Mutation {
  criarUsuario(input: UsuarioInput!): Usuario!
  atualizarUsuario(id: ID!, input: UsuarioInput!): Usuario!
  removerUsuario(id: ID!): Boolean!

  criarMusica(input: MusicaInput!): Musica!
  atualizarMusica(id: ID!, input: MusicaInput!): Musica!
  removerMusica(id: ID!): Boolean!

  criarPlaylist(input: PlaylistInput!): Playlist!
  atualizarPlaylist(id: ID!, input: PlaylistUpdateInput!): Playlist!
  removerPlaylist(id: ID!): Boolean!
}
```

**Observações:** `ID` GraphQL pode ser transmitido como string. Converter para inteiro no adaptador antes de chamar o serviço e validar IDs. A escolha de nomes e retornos nulos/erros é recomendada; o PDF não fixa um schema.

## 7.3. Exemplo de query

```graphql
query {
  musicasDaPlaylist(playlistId: "1") {
    id
    nome
    artista
  }
}
```

## 7.4. Exemplo de mutation

```graphql
mutation {
  criarUsuario(input: {nome: "Ana", idade: 22}) {
    id
    nome
    idade
  }
}
```

## 7.5. Integração dos resolvers

Cada resolver deve chamar a **mesma camada de serviços** utilizada pelo REST e pelo SOAP. Evitar implementar SQL ou regras de negócio dentro de resolvers.

Como GraphQL permite selecionar subconjuntos de campos e executar consultas aninhadas, tomar cuidado com consultas **N+1**. Para o benchmark, começar por consultas de mesmo conteúdo semântico e mesmo volume de resultados que as outras tecnologias; otimizações próprias de GraphQL podem ser analisadas **em uma comparação separada**.

## 7.6. Inicialização e verificação

```bash
uvicorn app.adapters.graphql.main:app --host 127.0.0.1 --port 8002
```

Consultar `http://localhost:8002/graphql` e executar as operações no playground, se habilitado; alternativamente, enviar HTTP POST com um corpo JSON contendo `query` e, se necessário, `variables`.

**Importante para testes de carga:** muitas respostas GraphQL têm HTTP **200** mesmo quando o corpo contém uma lista `errors`. O gerador de carga precisa inspecionar o corpo e contar essas falhas como erros funcionais.

### Checklist de conclusão da Parte 7

- [ ] Schema GraphQL definido.
- [ ] 9 queries de leitura existentes (2 de usuário, 2 de música, 2 de playlist, 3 relacionais).
- [ ] 9 mutations de escrita existentes (3 por entidade).
- [ ] Todas chamam os serviços compartilhados.
- [ ] CRUD e consultas relacionais testados.
- [ ] Tratamento de erros semânticos padronizado.

**Resultado:** terceira interface concluída, com demonstração de queries e mutations.

---

# PARTE 8 — Interface gRPC

## 8.1. Papel da etapa

Definir um **contrato Protocol Buffers (`.proto`)** e implementar o servidor/cliente gRPC. Para este trabalho, **RPCs unários (uma requisição → uma resposta)** bastam para o CRUD e consultas do enunciado.

**Não é necessário** implementar fluxo contínuo de áudio, *server streaming* ou *bidirectional streaming*, pois o PDF não exige essas operações.

## 8.2. Contrato `.proto` sugerido

O exemplo abaixo cobre as **18 operações**. Salvar como `protos/music_service.proto`:

```proto
syntax = "proto3";

package music;

service MusicService {
  rpc CriarUsuario (CriarUsuarioRequest) returns (Usuario);
  rpc ListarUsuarios (Vazio) returns (ListaUsuarios);
  rpc ObterUsuario (IdRequest) returns (Usuario);
  rpc AtualizarUsuario (AtualizarUsuarioRequest) returns (Usuario);
  rpc RemoverUsuario (IdRequest) returns (ResultadoRemocao);

  rpc CriarMusica (CriarMusicaRequest) returns (Musica);
  rpc ListarMusicas (Vazio) returns (ListaMusicas);
  rpc ObterMusica (IdRequest) returns (Musica);
  rpc AtualizarMusica (AtualizarMusicaRequest) returns (Musica);
  rpc RemoverMusica (IdRequest) returns (ResultadoRemocao);

  rpc CriarPlaylist (CriarPlaylistRequest) returns (Playlist);
  rpc ListarPlaylists (Vazio) returns (ListaPlaylists);
  rpc ObterPlaylist (IdRequest) returns (Playlist);
  rpc AtualizarPlaylist (AtualizarPlaylistRequest) returns (Playlist);
  rpc RemoverPlaylist (IdRequest) returns (ResultadoRemocao);

  rpc ListarPlaylistsUsuario (IdRequest) returns (ListaPlaylists);
  rpc ListarMusicasPlaylist (IdRequest) returns (ListaMusicas);
  rpc ListarPlaylistsMusica (IdRequest) returns (ListaPlaylists);
}

message Vazio {}
message IdRequest { int64 id = 1; }
message ResultadoRemocao { bool sucesso = 1; }

message Usuario {
  int64 id = 1;
  string nome = 2;
  int32 idade = 3;
}
message Musica {
  int64 id = 1;
  string nome = 2;
  string artista = 3;
}
message Playlist {
  int64 id = 1;
  string nome = 2;
  int64 usuario_id = 3;
  repeated int64 musica_ids = 4;
}

message ListaUsuarios { repeated Usuario itens = 1; }
message ListaMusicas { repeated Musica itens = 1; }
message ListaPlaylists { repeated Playlist itens = 1; }

message CriarUsuarioRequest {
  string nome = 1;
  int32 idade = 2;
}
message AtualizarUsuarioRequest {
  int64 id = 1;
  string nome = 2;
  int32 idade = 3;
}
message CriarMusicaRequest {
  string nome = 1;
  string artista = 2;
}
message AtualizarMusicaRequest {
  int64 id = 1;
  string nome = 2;
  string artista = 3;
}
message CriarPlaylistRequest {
  string nome = 1;
  int64 usuario_id = 2;
  repeated int64 musica_ids = 3;
}
message AtualizarPlaylistRequest {
  int64 id = 1;
  string nome = 2;
  repeated int64 musica_ids = 3;
}
```

> Em Protocol Buffers, campos escalares sem `optional` possuem valores-padrão (`0`, `""` etc.) quando ausentes. Como o contrato acima usa entradas completas para `PUT`/atualizações, **validar valores no serviço**. Se futuramente forem desejadas atualizações parciais, modelar explicitamente presença dos campos; não presumir semântica de `PATCH`.

## 8.3. Gerar o código Python

Execute a partir da raiz do repositório:

```bash
python -m grpc_tools.protoc \
  -I . \
  --python_out=. \
  --grpc_python_out=. \
  protos/music_service.proto
```

Serão gerados, conforme a versão das ferramentas:

```text
protos/music_service_pb2.py
protos/music_service_pb2_grpc.py
```

Garanta a existência de `protos/__init__.py` para importar os módulos de maneira previsível.

## 8.4. Implementar servidor e cliente

**Servidor:**

1. Criar classe que implemente `MusicServiceServicer`.
2. Implementar os 18 RPCs.
3. Converter mensagens Protobuf em parâmetros dos serviços compartilhados.
4. Converter resultados do domínio em mensagens Protobuf.
5. Subir um servidor `grpc.server(...)` com executor configurado e registrar a implementação.
6. Escutar na porta `50051`.

**Cliente:**

1. Abrir `grpc.insecure_channel("localhost:50051")` **somente para desenvolvimento local**.
2. Construir `MusicServiceStub`.
3. Invocar os RPCs e verificar resultados.
4. Tratar `grpc.RpcError` de forma controlada.
5. Fechar o canal corretamente após os testes.

**Exemplo de cliente (após gerar e implementar):**

```python
import grpc
from protos import music_service_pb2 as pb2
from protos import music_service_pb2_grpc as pb2_grpc

with grpc.insecure_channel("localhost:50051") as channel:
    stub = pb2_grpc.MusicServiceStub(channel)
    resposta = stub.ListarUsuarios(pb2.Vazio())
    for usuario in resposta.itens:
        print(usuario.id, usuario.nome, usuario.idade)
```

## 8.5. Tratamento de erros gRPC

Mapear erros de domínio para códigos de status, por exemplo:

- `NOT_FOUND`: recurso inexistente;
- `INVALID_ARGUMENT`: entrada inválida;
- `FAILED_PRECONDITION`: regra de relacionamento impedindo a operação;
- `INTERNAL`: falha inesperada.

Para o benchmark, contabilizar **status gRPC não-OK** como falhas. Não usar `insecure_channel` em redes não confiáveis; TLS pode ser tratado como configuração adicional, fora do escopo mínimo.

### Checklist de conclusão da Parte 8

- [ ] Arquivo `.proto` válido.
- [ ] Código Python gerado sem erro.
- [ ] Servidor ouvindo em `50051`.
- [ ] Os 18 RPCs implementados.
- [ ] Cliente executa CRUD e consultas de relacionamento.
- [ ] Erros semânticos corretamente traduzidos para status gRPC.

**Resultado:** quarta e última interface concluída.

---

# PARTE 9 — Testes funcionais de equivalência

## 9.1. Objetivo

Provar que as quatro interfaces conseguem realizar o **mesmo trabalho**. Sem esta fase, a comparação de desempenho pode ser inválida: duas interfaces poderiam devolver dados diferentes ou executar regras diferentes.

## 9.2. Matriz mínima de testes

Criar testes automatizados nas quatro interfaces para cada caso:

| Caso | Solicitação | Resultado esperado |
|---|---|---|
| F01 | Criar usuário | Registro e ID gerados |
| F02 | Listar usuários | Lista correta |
| F03 | Consultar usuário por ID | Dados corretos |
| F04 | Atualizar usuário | Dados persistidos |
| F05 | Remover usuário sem playlists | Registro ausente |
| F06 | Criar música | Registro e ID gerados |
| F07 | Listar músicas | Lista correta |
| F08 | Consultar música por ID | Dados corretos |
| F09 | Atualizar música | Dados persistidos |
| F10 | Remover música sem vínculos | Registro ausente |
| F11 | Criar playlist válida | Dono e músicas relacionados |
| F12 | Listar playlists | Lista correta |
| F13 | Consultar playlist por ID | Nome, dono e músicas corretos |
| F14 | Atualizar playlist | Relações substituídas corretamente |
| F15 | Remover playlist | Playlist e seus vínculos removidos |
| F16 | Playlists de um usuário | Apenas playlists do dono |
| F17 | Músicas de uma playlist | Apenas músicas associadas |
| F18 | Playlists de uma música | Todas as playlists que a contêm |
| F19 | Consultar ID inexistente | Erro correspondente ao protocolo |
| F20 | Criar playlist sem músicas | Operação rejeitada |
| F21 | Criar playlist com dono inexistente | Operação rejeitada |
| F22 | Excluir usuário com playlists | Conflito, conforme política escolhida |
| F23 | Excluir música vinculada | Conflito, conforme política escolhida |

**[RECOMENDADO]** Testar também entradas vazias, IDs inválidos, duplicações na mesma playlist e atualização que tenta deixar playlist vazia.

## 9.3. Como comparar as respostas

Não compare os bytes brutos de XML, JSON e Protobuf: os formatos são diferentes. Normalize para uma representação comum:

```python
{
    "id": 1,
    "nome": "Estudos",
    "usuario_id": 1,
    "musica_ids": [1, 2]
}
```

Depois compare campos e relações; considere ordenação apenas quando o contrato a exigir.

### Estratégia de execução

1. Recriar base isolada de testes, ou restaurar um seed inicial conhecido.
2. Executar a bateria da interface REST.
3. Restaurar o mesmo estado inicial.
4. Executar SOAP, depois restaurar.
5. Executar GraphQL, depois restaurar.
6. Executar gRPC, depois restaurar.
7. Consolidar sucesso/falha por caso e tecnologia.

**Evite:** executar os quatro conjuntos de testes que criam/excluem registros na mesma base simultaneamente. Isso introduz interferência e resultados imprevisíveis.

## 9.4. Registro de evidências

Guardar:

- Relatório `pytest`;
- Exemplos de chamadas funcionais reais de cada interface;
- Uma captura do WSDL;
- Uma captura da documentação REST;
- Uma consulta e uma mutation GraphQL;
- Exemplo do `.proto` e da execução do cliente gRPC.

### Checklist de conclusão da Parte 9

- [ ] Todos os casos F01–F23 foram executados por tecnologia.
- [ ] Regras de exclusão e conflitos equivalentes.
- [ ] Consultas de relacionamento corretas.
- [ ] Falhas inesperadas corrigidas.
- [ ] Evidências organizadas.

**Resultado:** APIs comparáveis e prontas para testes de carga.

---

# PARTE 10 — Planejamento e execução de testes de carga

## 10.1. O que o professor exige

**[OBRIGATÓRIO — PDF, página 3]** Executar testes de carga comparando as tecnologias sob **diferentes cargas de trabalho**. **[OBRIGATÓRIO — PDF, página 4]** Apresentar os resultados por **gráficos** e incorporá-los à análise crítica.

O PDF **não define** ferramenta, número de usuários, volume de dados, tempo de execução nem indicadores. O experimento abaixo é uma **metodologia recomendada**, não uma regra oficial.

## 10.2. Perguntas de pesquisa

Propor questões objetivas:

- QP1: qual implementação apresenta menor latência nas consultas simples?
- QP2: qual implementação sustenta maior vazão com concorrência crescente?
- QP3: como muda o desempenho em consultas com relacionamentos?
- QP4: há diferença expressiva de taxa de erro em cargas elevadas?
- QP5: como as diferenças técnicas e de implementação ajudam a explicar os resultados?

**Não partir do pressuposto de que gRPC vencerá, SOAP perderá ou GraphQL será necessariamente lento.** Resultados dependem de implementação, transporte, consulta, payload, configuração e ambiente.

## 10.3. Ambiente experimental

Registrar antes de testar:

```text
Data/hora: ___________________
Sistema operacional: _________
CPU/modelo/núcleos: __________
RAM: _________________________
Python: ______________________
Versão de FastAPI: ___________
Versão de Spyne: _____________
Versão de Strawberry: ________
Versão de grpcio: ____________
Versão PostgreSQL: ___________
Versão Locust: ______________
Servidor e workers: __________
Pool de conexões: ____________
Latência de rede: ____________
Banco local/container/remoto: _
Tamanho da base: _____________
```

**[RECOMENDADO]** Executar gerador de carga e servidores de preferência em máquinas separadas quando houver recursos. Se tudo rodar no mesmo computador, **informar** essa limitação e monitorar CPU do gerador de carga também.

## 10.4. Massa de dados controlada

Criar um script `scripts/seed.py` reproduzível com semente fixa. Cenários de volume sugeridos:

| Massa | Usuários | Músicas | Playlists | Músicas por playlist |
|---|---:|---:|---:|---:|
| P — pequena | 100 | 1.000 | 200 | 10 |
| M — média | 1.000 | 10.000 | 2.000 | 20 |

Esses são valores **sugeridos**, podendo ser ajustados à máquina disponível; não são números exigidos pelo professor. É preferível ter **dois tamanhos bem executados** a muitos cenários mal medidos.

Para simplificar, escolha uma massa fixa (por exemplo M) como experimento principal e use a segunda como extensão, se houver tempo.

### Regras para seed

- Usar gerador determinístico (`random.seed(...)`).
- Garantir ao menos uma música por playlist.
- Distribuir playlists entre usuários com dados relacionais válidos.
- Guardar IDs válidos em arquivo (ou escolher IDs após consultar o banco).
- Gerar as mesmas relações antes de cada rodada comparável.
- Criar índices necessários **antes** do experimento; não alterar esquema entre protocolos.

## 10.5. Cargas e duração

Matriz principal sugerida:

| Carga | Clientes concorrentes | Aquecimento | Medição | Repetições |
|---|---:|---:|---:|---:|
| Leve | 1 | 15 s | 60 s | 3 |
| Baixa | 10 | 15 s | 60 s | 3 |
| Média | 50 | 15 s | 60 s | 3 |
| Alta | 100 | 15 s | 60 s | 3 |

Para cada combinação **tecnologia × operação × carga**, repetir ao menos **3 vezes** se o tempo e a máquina permitirem. Com 4 tecnologias × 3 operações × 4 cargas × 3 repetições, são **144 rodadas medidas**; por isso automatizar a execução. Se for inviável, reduza de maneira explícita e consistente, sem atribuir a redução ao professor.

O aquecimento deve ocorrer **antes** do período contabilizado. Pode-se usar execuções de aquecimento separadas seguidas de execuções medidas. Com Locust, o tempo efetivo de subida de usuários deve ser considerado: atingir o número configurado não é instantâneo. Documentar a *spawn rate* e preferir medir uma janela estável, após a rampa.

## 10.6. Operações de benchmark

### Cenário C1 — Consulta simples

Listar **todos os usuários** (uma das consultas exigidas na página 6).

**Controle:** mesmo conjunto de usuários e mesmos campos. Uma interface não pode usar paginação e outra devolver toda a base sem declarar essa diferença.

### Cenário C2 — Consulta com relacionamento

Listar **todas as músicas de uma playlist** (página 6).

**Controle:** escolher playlist(s) com o mesmo número de músicas, mesmos campos e ordem equivalente. Se escolher IDs diferentes em sequência aleatória, usar a mesma distribuição em todos os protocolos.

### Cenário C3 — Operação de escrita

Criar um usuário com nome e idade válidos (CRUD da página 5).

**Controle:** as gravações alteram o banco. Use base restaurada por rodada, identificadores novos e ausência de conflito. A massa deve ser reiniciada entre tecnologias para não acumular linhas em uma delas.

### Cenário C4 — Consulta reversa (opcional, mas útil)

Listar playlists que contêm determinada música (página 6). Esse cenário exercita o caminho reverso do relacionamento N:M.

**[RECOMENDADO]** Apresentar pelo menos C1, C2 e C3, que exercitam leitura simples, leitura relacional e escrita. O documento do professor não fixa categorias específicas de carga.

## 10.7. Métricas recomendadas

| Métrica | Unidade | Como interpretar |
|---|---|---|
| Latência média | ms | Menor é melhor, mas sensível a distribuição |
| Mediana (p50) | ms | Resposta típica |
| p95 | ms | 95% das respostas foram tão rápidas quanto ou mais rápidas |
| p99 | ms | Cauda de latência mais extrema |
| Vazão (*throughput*) | req/s | Solicitações concluídas por segundo |
| Taxa de falha | % | Solicitações com erro técnico ou semântico |
| Uso de CPU | % | Recurso consumido durante a rodada |
| Uso de memória | MiB | Memória utilizada durante a rodada |
| Payload | bytes | Tamanho das mensagens de resposta, quando comparável |

**Não misturar** métricas de um teste de carga aberta (taxa fixa de chegadas) com métricas de usuários concorrentes do Locust como se fossem a mesma modalidade. Neste guia, a carga principal é de **clientes concorrentes**.

## 10.8. Locust nas quatro tecnologias

- REST: cliente HTTP padrão do Locust.
- GraphQL: cliente HTTP do Locust com `POST /graphql` e validação de `errors`.
- SOAP: cliente HTTP/XML ou `zeep`, medindo a chamada completa, inclusive serialização/deserialização conforme definição de métrica adotada.
- gRPC: `grpcio` com instrumentação customizada integrada aos eventos do Locust. A documentação do Locust explica como medir sistemas não HTTP.

**Defina claramente o que será cronometrado:** por exemplo, desde antes da invocação pelo cliente até a conclusão da resposta e sua desserialização. Use o **mesmo critério conceitual** nos quatro clientes. Reaproveite conexões/canais durante a rodada em todos os protocolos, ou documente outro critério uniforme.

### Esqueleto de cliente REST de carga

```python
# benchmark/locust_rest.py (exemplo mínimo do cenário C1)
from locust import HttpUser, task, constant

class RestUser(HttpUser):
    wait_time = constant(0)  # Carga sem pausa: declarar no experimento.

    @task
    def listar_usuarios(self):
        with self.client.get("/usuarios", name="C1_listar_usuarios",
                             catch_response=True) as response:
            if response.status_code != 200:
                response.failure(f"HTTP {response.status_code}")
```

O exemplo cobre apenas C1. As demais operações e as outras três tecnologias exigem arquivos próprios. Para um benchmark real, **não copiar `constant(0)` automaticamente** para todos os cenários sem analisar saturação do gerador: carga sem pausa maximiza a pressão do número de clientes e pode atingir limites rapidamente.

Exemplo de execução **após** implementar o arquivo:

```bash
locust -f benchmark/locust_rest.py \
  --headless \
  --host http://localhost:8001 \
  -u 10 -r 10 -t 60s \
  --csv results/raw/rest_C1_u10_r1
```

**Atenção:** esse comando mede uma janela de 60s incluindo a rampa inicial; para seguir rigorosamente a metodologia, faça aquecimento separado ou implemente um orquestrador que só contabilize a janela estável. Para SOAP, GraphQL e gRPC, usar scripts de carga específicos.

## 10.9. Cuidados para uma comparação justa

1. **Mesmo domínio:** todos chamam os mesmos métodos compartilhados.
2. **Mesmo banco e mesmas tabelas:** mesma versão, índices e massa de dados.
3. **Mesma semântica de resposta:** mesmas entidades, relações e campos relevantes.
4. **Mesma política de conexão:** conexão persistente quando aplicável, sem abrir canal novo a cada chamada em apenas uma tecnologia.
5. **Mesmo ambiente:** mesma CPU/RAM, versões registradas e ausência de outros processos pesados.
6. **Mesma configuração de concorrência, quando equivalente:** explicitar diferenças entre ASGI, WSGI e gRPC; não prometer igualdade perfeita.
7. **Rodadas sequenciais:** evitar quatro cargas competindo pelo mesmo banco/CPU ao mesmo tempo.
8. **Aquecimento:** rodar e descartar aquecimento, reduzindo efeito de inicialização e caches.
9. **Ordem alternada:** alternar a ordem dos protocolos entre repetições para reduzir viés de temperatura/caches/atividade externa.
10. **Falhas detectadas:** erros SOAP Fault, GraphQL `errors`, HTTP 4xx/5xx indevidos e gRPC não-OK devem ser contabilizados.
11. **Medição do gerador:** verificar se o gerador de carga não virou gargalo.
12. **Payload:** se a seleção de campos de GraphQL reduzir o payload em relação às outras interfaces, analisar o fato como diferença arquitetural **separada**, sem afirmar uma comparação estritamente equivalente.

> **Limitação metodológica inevitável:** o experimento compara *implementações concretas* (bibliotecas, servidores, serialização e transporte), não mede uma propriedade universal e isolada de REST, SOAP, GraphQL ou gRPC. Essa distinção deve aparecer na análise crítica.

## 10.10. Formato dos resultados brutos

Salvar **uma linha por rodada medida** em `results/processed/benchmark.csv`, por exemplo:

```csv
tecnologia,cenario,usuarios_concorrentes,repeticao,duracao_s,total_requisicoes,falhas,latencia_media_ms,p50_ms,p95_ms,p99_ms,rps
REST,C1,10,1,60,0,0,,,,,
```

Os valores `0` e colunas vazias acima são **placeholders**. Preencher exclusivamente com dados **medidos**, nunca com valores ilustrativos. Preservar também os arquivos brutos do Locust e logs correspondentes.

### Checklist de conclusão da Parte 10

- [ ] Máquina, versões e configuração registradas.
- [ ] Seed determinístico gerado.
- [ ] Cenários C1, C2 e C3 implementados em quatro clientes.
- [ ] Medição de erro consistente (inclusive GraphQL e gRPC).
- [ ] Aquecimento e janela de medição documentados.
- [ ] Mesmas condições para as quatro tecnologias.
- [ ] Rodadas concluídas e arquivos brutos preservados.
- [ ] Resultados consolidados em tabela.

**Resultado:** dados experimentais reais, auditáveis e utilizáveis na apresentação.

---

# PARTE 11 — Tratamento dos resultados, gráficos e análise crítica

## 11.1. Preparar dados para análise

Usar `pandas` para reunir os resultados. Para cada combinação `tecnologia × cenário × carga`, calcular:

- Média das repetições;
- Desvio-padrão da latência média e/ou do RPS;
- Mediana ou p95 das rodadas, deixando claro se o valor é média de percentis por rodada;
- Taxa de falhas.

**Atenção estatística:** a média dos p95 das rodadas **não é** necessariamente o p95 combinado de todas as requisições. Se apresentar média dos p95, rotular corretamente como tal; se quiser p95 global, agregar amostras individuais ou histogramas compatíveis.

## 11.2. Gráficos recomendados

**G1 — Latência média por tecnologia e nível de concorrência**  
Eixo X: clientes concorrentes. Eixo Y: milissegundos. Uma curva por tecnologia, para C1.

**G2 — Vazão por tecnologia e nível de concorrência**  
Eixo X: clientes concorrentes. Eixo Y: req/s. Uma curva por tecnologia, para C1.

**G3 — p95 por tecnologia e nível de concorrência**  
Comparação da cauda de latência de C2, idealmente sem misturar consultas diferentes no mesmo gráfico.

**G4 — Taxa de erro por tecnologia e carga**  
Evidencia se houve saturação ou falhas sob maior concorrência.

**G5 — Comparação de operações (opcional)**  
Agrupar C1 (leitura simples), C2 (relacionamento) e C3 (escrita), mas **sem misturar unidades** e usando escalas legíveis.

### Exemplo de script de gráfico

```python
# Fragmento ilustrativo; espera benchmark.csv com colunas preenchidas.
import pandas as pd
import matplotlib.pyplot as plt

resultados = pd.read_csv("results/processed/benchmark.csv")
filtrado = resultados[resultados["cenario"] == "C1"]
agregado = (
    filtrado.groupby(["tecnologia", "usuarios_concorrentes"], as_index=False)
    ["latencia_media_ms"].mean()
)

for tecnologia, grupo in agregado.groupby("tecnologia"):
    grupo = grupo.sort_values("usuarios_concorrentes")
    plt.plot(grupo["usuarios_concorrentes"],
             grupo["latencia_media_ms"], marker="o", label=tecnologia)

plt.xlabel("Clientes concorrentes")
plt.ylabel("Latência média (ms)")
plt.title("C1 — Listagem de usuários")
plt.legend()
plt.grid(True, alpha=0.25)
plt.tight_layout()
plt.savefig("results/charts/c1_latencia_media.png", dpi=200)
plt.close()
```

O script **não gera** dados de teste: apenas representa medidas reais existentes no CSV.

## 11.3. Como fazer a análise crítica exigida

Criar uma matriz com observações reais de implementação:

| Critério | REST | SOAP | GraphQL | gRPC |
|---|---|---|---|---|
| Facilidade de configurar | Registrar experiência | Registrar experiência | Registrar experiência | Registrar experiência |
| Quantidade/complexidade de contratos | Observação própria | Observação própria | Observação própria | Observação própria |
| Serialização | JSON | XML | JSON | Protobuf |
| Ferramentas e documentação | Observação própria | Observação própria | Observação própria | Observação própria |
| Esforço de criar cliente | Observação própria | Observação própria | Observação própria | Observação própria |
| Latência medida | Dados reais | Dados reais | Dados reais | Dados reais |
| RPS medido | Dados reais | Dados reais | Dados reais | Dados reais |
| Falhas/saturação | Dados reais | Dados reais | Dados reais | Dados reais |

**Perguntas que o texto final precisa responder:**

1. Qual interface foi mais simples de implementar, **na experiência da equipe**, e por quê?
2. Qual exigiu mais configuração, tipos ou código adicional?
3. Quais recursos do protocolo facilitaram ou dificultaram consumir o serviço?
4. Como latência e vazão mudaram com o número de clientes?
5. Qual cenário demonstrou diferenças mais expressivas? Há explicações plausíveis?
6. Alguma tecnologia teve erros ou atingiu saturação mais cedo?
7. Os resultados correspondem às expectativas? Quais hipóteses não foram confirmadas?
8. Quais são as **limitações** do experimento (máquina, payload, framework, banco compartilhado, número de rodadas etc.)?
9. Em que contextos **vocês escolheriam** cada tecnologia, reconhecendo que a recomendação depende do uso?

## 11.4. Modelo de parágrafo de conclusão (a preencher)

> “Nas condições do experimento — [ambiente], [operações], [massa de dados] e [cargas] — a implementação [X] apresentou [resultado numérico] em [cenário]. Esse resultado pode estar associado a [hipótese técnica], embora o estudo não isole completamente o efeito do protocolo em relação ao framework, à serialização e ao servidor. Em contrapartida, a implementação [Y] demonstrou [observação]. Durante o desenvolvimento, a equipe verificou [dificuldade/facilidade concreta]. Portanto, para [situação de uso], consideramos [recomendação condicionada às evidências].”

**Não preencher esse modelo com resultados esperados ou imaginados.**

### Checklist de conclusão da Parte 11

- [ ] CSV consolidado sem valores fictícios.
- [ ] Métricas agregadas e verificadas.
- [ ] Pelo menos gráficos de latência, vazão e erros, com título, unidade e legenda.
- [ ] Gráficos reproduzíveis por script.
- [ ] Discussão das diferenças de implementação documentada.
- [ ] Conclusões apoiadas nos dados; sem afirmações universais.
- [ ] Limitações metodológicas explicitadas.

**Resultado:** comparativo técnico com evidência, que será o núcleo da apresentação.

---

# PARTE 12 — Slides e entrega oficial

## 12.1. O que vai para o Google Drive

**[OBRIGATÓRIO — PDF, página 4]** A entrega formal é a **apresentação de slides compartilhada no Google Drive**. Enviar um link com as permissões corretas, conforme as orientações da disciplina.

**[RECOMENDADO]** Manter também um repositório Git e links para código, CSV e gráficos, caso o professor queira conferir, mas o PDF não os lista como entregáveis formais.

## 12.2. Roteiro proposto — 16 slides

A quantidade é **sugestão da equipe**, não exigência do enunciado.

| Slide | Título | Conteúdo-chave |
|---|---|---|
| 01 | Capa | Trabalho, disciplina, professor e integrantes |
| 02 | Problema e objetivo | Por que comparar mecanismos de invocação remota |
| 03 | Escopo do sistema | Usuários, músicas, playlists e consultas |
| 04 | Arquitetura | Quatro interfaces → núcleo compartilhado → banco |
| 05 | REST | Origem, características, prós, contras e trecho de código |
| 06 | SOAP | Origem, características, prós, contras, WSDL e código |
| 07 | GraphQL | Origem, características, prós, contras, query/mutation e código |
| 08 | gRPC | Origem, características, prós, contras, `.proto` e código |
| 09 | Comparação conceitual | Tabela de diferenças: contrato, transporte, formato, consumo |
| 10 | Experiência de implementação | Dificuldades/facilidades reais de cada interface |
| 11 | Metodologia experimental | Máquina, dados, cenários, cargas, aquecimento, repetições |
| 12 | Gráfico: latência | Resultado medido de C1/C2, com legenda |
| 13 | Gráfico: vazão | Resultado medido por carga |
| 14 | Gráfico: p95/erros | Estabilidade e saturação |
| 15 | Análise crítica e conclusão | Interpretação dos resultados e limitações |
| 16 | Referências | Fontes e documentação consultada |

**Observação:** quatro tecnologias **devem** ter exemplos de código na **mesma linguagem**, não apenas imagens da tela de cada API. Se os slides 05–08 ficarem cheios, redistribuir trechos entre slides extras, sem perder legibilidade.

## 12.3. Orientações para os gráficos

- Utilizar valores **medidos**, jamais números inventados.
- Mostrar unidade (`ms`, `req/s`, `%`).
- Identificar a operação testada (C1, C2 ou C3).
- Especificar número de clientes concorrentes.
- Incluir legenda com as quatro tecnologias.
- Usar gráficos legíveis e evitar misturar operações não equivalentes.
- Informar condições do experimento e limitações de forma sucinta.

## 12.4. Revisão final do arquivo compartilhado

- [ ] Nome e integrantes corretos.
- [ ] Origem, vantagens/desvantagens e características de cada uma das 4 tecnologias.
- [ ] Exemplos Python dos quatro mecanismos.
- [ ] Diagrama/modelo funcional.
- [ ] Explicação da metodologia e das condições dos testes.
- [ ] Gráficos de resultados reais.
- [ ] Conclusões sustentadas pelos resultados.
- [ ] Referências incluídas.
- [ ] Link do Google Drive acessível às pessoas designadas pelo professor.
- [ ] Apresentação abre corretamente em outro dispositivo/conta.

**Resultado:** o entregável formal está pronto e compartilhado.

---

# PLANO DE EXECUÇÃO — Ordem prática sem retrabalho

## Marcos e dependências

```mermaid
flowchart LR
    A[1. Requisitos] --> B[2. Modelo e contrato]
    B --> C[3. Ambiente]
    C --> D[4. Núcleo]
    D --> E[5. REST]
    E --> F[6. SOAP]
    F --> G[7. GraphQL]
    G --> H[8. gRPC]
    H --> I[9. Equivalência]
    I --> J[10. Carga]
    J --> K[11. Análise]
    K --> L[12. Slides]
```

A ordem acima favorece acompanhamento progressivo. As tecnologias SOAP, GraphQL e gRPC podem ser desenvolvidas **em paralelo depois do núcleo**, desde que cada integrante use o contrato comum e haja integração/revisão antes dos testes.

## Divisão de tarefas — equipe de 3 integrantes

| Papel | Responsabilidades iniciais | Responsabilidades finais |
|---|---|---|
| Integrante A | Modelagem, banco e serviço compartilhado | Seed, revisão de integridade e análise |
| Integrante B | REST e GraphQL | Clientes de carga HTTP/GraphQL e gráficos |
| Integrante C | SOAP e gRPC | Clientes de carga SOAP/gRPC e documentação |

**Todos:** participar da pesquisa teórica, validar testes funcionais, interpretar os resultados e revisar os slides. Não concentrar toda a parte experimental em um integrante sem revisão.

## Divisão de tarefas — equipe de 2 integrantes

| Papel | Responsabilidades iniciais | Responsabilidades finais |
|---|---|---|
| Integrante A | Banco, núcleo, REST, GraphQL | Clientes REST/GraphQL, gráficos |
| Integrante B | SOAP, gRPC, testes funcionais | Clientes SOAP/gRPC, metodologia |

**Ambos:** definir conjuntamente o contrato, executar experimentos, analisar resultados e criar os slides.

## Sugestão de commits/marcos Git

```text
chore: criar estrutura inicial do projeto
feat: modelar usuarios musicas e playlists
feat: implementar servicos e consultas compartilhadas
test: adicionar testes unitarios do dominio
feat: disponibilizar API REST
feat: disponibilizar API SOAP
feat: disponibilizar API GraphQL
feat: disponibilizar API gRPC
test: adicionar testes de equivalencia
perf: preparar cenarios de carga
perf: registrar resultados e gerar graficos
docs: documentar metodologia e apresentacao
```

---

# CRITÉRIOS DE PRONTO — Definição objetiva de conclusão

Marcar cada requisito quando **uma evidência concreta existir**.

## Implementação

- [ ] Python usado em todas as interfaces e exemplos.
- [ ] Usuários, músicas e playlists possuem CRUD.
- [ ] Relações condizem com o diagrama da página 5.
- [ ] Cinco consultas da página 6 estão cobertas.
- [ ] REST funciona.
- [ ] SOAP funciona por contrato real e WSDL.
- [ ] GraphQL funciona com queries e mutations reais.
- [ ] gRPC funciona por contrato `.proto` e cliente real.
- [ ] Regras de negócio comuns comprovadas por testes.

## Experimentação

- [ ] Diferentes níveis de carga medidos.
- [ ] Metodologia e ambiente documentados.
- [ ] Cargas e consultas equivalentes.
- [ ] Falhas tratadas corretamente.
- [ ] Resultados originais guardados.
- [ ] Gráficos gerados de dados reais.
- [ ] Limitações discutidas.

## Entrega

- [ ] Origem, características, prós e contras das quatro tecnologias.
- [ ] Exemplos de código Python para as quatro.
- [ ] Análise crítica da implementação.
- [ ] Análise crítica dos testes de carga.
- [ ] Gráficos claros.
- [ ] Integrantes identificados.
- [ ] Slides compartilhados no Google Drive.

**Somente quando os três grupos estiverem concluídos, o projeto está pronto para entrega.**

---

# RISCOS E ERROS COMUNS

| Risco | Consequência | Prevenção |
|---|---|---|
| Criar apenas REST | Trabalho incompleto | Implementar e validar os quatro mecanismos |
| Usar SOAP como XML genérico | Não demonstra SOAP real | Expor WSDL e operações SOAP |
| Fazer regras de negócio diferentes | Benchmark inválido | Núcleo comum e testes de equivalência |
| Playlist sem músicas | Viola a cardinalidade do diagrama | Criação/atualização atômicas com mínimo 1 música |
| Devolver todos os dados no REST e poucos campos no GraphQL | Payload e trabalho diferentes | Padronizar projeções em comparação estrita |
| Contar GraphQL HTTP 200 com `errors` como sucesso | Taxa de falha incorreta | Inspecionar `errors` no corpo |
| Executar 4 benchmarks simultaneamente | Interferência entre concorrentes | Rodadas sequenciais/isoladas |
| Medir cold start em apenas um protocolo | Viés de latência | Aquecimento consistente |
| Não registrar configurações de concorrência | Dificulta explicar diferença de vazão | Registrar workers, pool e executores |
| Publicar números de desempenho supostos | Análise acadêmica inválida | Usar somente logs e CSV medidos |
| Mostrar só conceitos nos slides | Falta experiência prática e comparação | Incluir código, gráficos e interpretação |
| Desenvolver frontend/player desnecessário | Atraso e dispersão | Respeitar o escopo das páginas 5 e 6 |

---

# REFERÊNCIAS

## Fontes indicadas pelo professor (PDF, página 7)

1. W3C — SOAP Version 1.2: https://www.w3.org/TR/soap12/
2. R. T. Fielding — *Architectural Styles and the Design of Network-Based Software Architectures* (2000): https://www.ics.uci.edu/~fielding/pubs/dissertation/top.htm
3. REST API Tutorial: https://restfulapi.net/
4. GraphQL: https://graphql.org/
5. gRPC: https://grpc.io/
6. Stowe, M. — *XML, SOAP, JSON, REST, GraphQL?*: https://www.slideshare.net/mikestowe/xml-soap-json-rest-graphql
7. Brito, G.; Valente, M. T. — *REST vs GraphQL: A Controlled Experiment* (ICSA, 2020): https://www.researchgate.net/publication/339413273_REST_vs_GraphQL_A_Controlled_Experiment

## Documentação técnica complementar (para implementar a stack recomendada)

- FastAPI / bancos SQL: https://fastapi.tiangolo.com/tutorial/sql-databases/
- FastAPI / integração GraphQL: https://fastapi.tiangolo.com/how-to/graphql/
- Spyne: https://spyne.io/
- Spyne / exemplo SOAP: https://spyne.io/docs/2.10/manual/02_helloworld.html
- Strawberry / FastAPI: https://strawberry.rocks/docs/integrations/fastapi
- gRPC / Python quick start: https://grpc.io/docs/languages/python/quickstart/
- gRPC / Python basics: https://grpc.io/docs/languages/python/basics/
- Locust / testes de outros protocolos: https://docs.locust.io/en/stable/testing-other-systems.html
- SQLAlchemy: https://docs.sqlalchemy.org/en/20/
- PostgreSQL: https://www.postgresql.org/docs/
- Docker Compose: https://docs.docker.com/compose/

---

# COMEÇAR AGORA — Próxima ação concreta

Comece pela **Parte 1** e avance até o final da **Parte 2**, sem implementar API ainda. O primeiro artefato do repositório deve ser um arquivo `docs/contrato-funcional.md` com:

1. Entidades e campos.
2. Cardinalidades.
3. Regras de validação/exclusão.
4. As 18 operações, suas entradas, saídas e erros.
5. Cenário de seed e resultados esperados.

**Critério de avanço:** outro integrante deve conseguir implementar REST **apenas lendo esse contrato**, sem precisar adivinhar regras. Depois disso, partir para a **Parte 3 (ambiente)** e **Parte 4 (núcleo)**.

> **Síntese:** o professor exige **quatro tecnologias + um serviço equivalente + testes de carga + slides com código, gráficos e análise crítica**. Todo o restante deste documento é uma estratégia técnica organizada para alcançar esse resultado com rastreabilidade.
