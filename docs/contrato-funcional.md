# Contrato funcional do Music Service

## Entidades

| Tipo | Campos obrigatórios na criação | Campos opcionais | Somente resposta |
|---|---|---|---|
| Usuário | `nome` texto até 150, `idade` inteiro 0–120, `email` válido até 254, `ativo` booleano | — | `id` BIGINT, `criado_em` UTC |
| Música | `nome` e `artista` texto até 200, `genero` até 80, `duracao_segundos` inteiro positivo | `album` texto até 200, `ano_lancamento` inteiro positivo | `id` BIGINT |
| Playlist | `nome` texto até 150, `publica` booleano, `usuario_id` BIGINT existente, `musica_ids` lista ordenada com pelo menos um BIGINT existente | `descricao` texto até 500 | `id` BIGINT, `criada_em` UTC |

- IDs variam de 1 a 2⁶³ − 1. Inteiros positivos de música usam limite de 32 bits com sinal.
- Nomes, artista e gênero devem conter texto depois de retirar espaços das pontas. E-mails usam `strip().lower()` e são únicos. Os dados da entrega são fictícios.
- Atualizações aceitam um ou mais campos alteráveis. Ausência mantém o valor. Nulo limpa `album`, `ano_lancamento` e `descricao`. Outros campos rejeitam nulo. `false` e `0` em campos válidos são valores presentes.
- Identidade, timestamps e dono de playlist são imutáveis. Uma atualização de `musica_ids` substitui a lista inteira de forma atômica.
- Um usuário pode possuir zero ou mais playlists. Cada playlist tem exatamente um dono e ao menos uma música. Uma música pode participar de zero ou mais playlists. A PK composta impede duplicação, a restrição única (playlist, posição) preserva uma posição por música, e as FKs restringem exclusões.
- Listas são ordenadas por ID, exceto músicas de uma playlist, que seguem a posição registrada. `ativo` e `publica` são informativos. Uma coleção sem itens retorna lista vazia quando o pai existe.

## Operações e saídas

| Domínio | REST | SOAP (operação) | GraphQL | gRPC | Saída |
|---|---|---|---|---|---|
| criar_usuario | POST /usuarios | criarUsuario | criarUsuario | CriarUsuario | Usuário |
| listar_usuarios | GET /usuarios | listarUsuarios | usuarios | ListarUsuarios | [Usuário] |
| obter_usuario | GET /usuarios/{id} | obterUsuario | usuario | ObterUsuario | Usuário |
| atualizar_usuario | PUT /usuarios/{id} | atualizarUsuario | atualizarUsuario | AtualizarUsuario | Usuário |
| remover_usuario | DELETE /usuarios/{id} | removerUsuario | removerUsuario | RemoverUsuario | Confirmação |
| criar_musica | POST /musicas | criarMusica | criarMusica | CriarMusica | Música |
| listar_musicas | GET /musicas | listarMusicas | musicas | ListarMusicas | [Música] |
| obter_musica | GET /musicas/{id} | obterMusica | musica | ObterMusica | Música |
| atualizar_musica | PUT /musicas/{id} | atualizarMusica | atualizarMusica | AtualizarMusica | Música |
| remover_musica | DELETE /musicas/{id} | removerMusica | removerMusica | RemoverMusica | Confirmação |
| criar_playlist | POST /playlists | criarPlaylist | criarPlaylist | CriarPlaylist | Playlist |
| listar_playlists | GET /playlists | listarPlaylists | playlists | ListarPlaylists | [Playlist] |
| obter_playlist | GET /playlists/{id} | obterPlaylist | playlist | ObterPlaylist | Playlist |
| atualizar_playlist | PUT /playlists/{id} | atualizarPlaylist | atualizarPlaylist | AtualizarPlaylist | Playlist |
| remover_playlist | DELETE /playlists/{id} | removerPlaylist | removerPlaylist | RemoverPlaylist | Confirmação |
| listar_playlists_usuario | GET /usuarios/{id}/playlists | listarPlaylistsUsuario | playlistsDoUsuario | ListarPlaylistsUsuario | [Playlist] |
| listar_musicas_playlist | GET /playlists/{id}/musicas | listarMusicasPlaylist | musicasDaPlaylist | ListarMusicasPlaylist | [Música] |
| listar_playlists_musica | GET /musicas/{id}/playlists | listarPlaylistsMusica | playlistsDaMusica | ListarPlaylistsMusica | [Playlist] |

O `id` das consultas relacionais identifica o **pai**. A criação recebe os campos de entrada, e a atualização recebe ID mais o conjunto de campos alterados. REST usa JSON e 201 para criação, 204 sem corpo para remoção e 200 nas demais operações. SOAP usa `dados` e `resultado` no namespace `urn:music:service:v1`, com `xsi:nil` para nulo. GraphQL usa `input`, campos camelCase e `ID` serializado como string. Protobuf usa `dados`, campos `optional`, wrappers para presença de listas, `oneof` com `NullValue` para limpar campos e `Timestamp` em UTC.

## Erros

| Domínio | REST | SOAP Fault | GraphQL | gRPC |
|---|---|---|---|---|
| `INVALID_ARGUMENT` | 422 | Client.INVALID_ARGUMENT ou SchemaValidationError | Erro de validação ou `extensions.code` | INVALID_ARGUMENT |
| `NOT_FOUND` | 404 | Client.NOT_FOUND | `extensions.code` | NOT_FOUND |
| `ALREADY_EXISTS` | 409 | Client.ALREADY_EXISTS | `extensions.code` | ALREADY_EXISTS |
| `FAILED_PRECONDITION` | 409 | Client.FAILED_PRECONDITION | `extensions.code` | FAILED_PRECONDITION |
| `INTERNAL` | 500 | Server.INTERNAL | `extensions.code` | INTERNAL |

Remover usuário com playlists ou música vinculada resulta em `FAILED_PRECONDITION`. Remover playlist apaga as associações por cascata. Um erro GraphQL pode coexistir com HTTP 200. O cliente compara o código semântico.

## Fluxo e implementação

`app/contract.py` declara as operações. Cada adaptador desserializa, adapta presença/tipos e chama `app/service.py::invoke`. Uma sessão SQLAlchemy com transação por chamada valida e executa ações de persistência em `app/repository.py`. Consultas de playlists carregam associações via select-in, em lotes, para evitar N+1. A revisão de auditoria unifica o instantâneo de todos os comandos SQL de uma leitura com `REPEATABLE READ`. A substituição de vínculos bloqueia a linha de playlist, valida as referências e aplica as mudanças na mesma transação. Restrições do PostgreSQL preservam integridade em concorrência. As respostas são convertidas para os DTOs de saída antes de fechar a sessão.

Uvicorn faz ASGI com um processo e limite de 16 chamadas síncronas nas threads AnyIO. O resolver Strawberry transfere I/O síncrono de banco para a threadpool. SOAP usa Waitress/WSGI com 16 threads. gRPC usa um executor de 16 threads. Cada API tem pool SQLAlchemy de 16 conexões sem overflow e cota de 1 vCPU e 512 MiB. Conexões ao PostgreSQL usam a rede interna do Compose. Os healthchecks verificam o transporte e a existência do schema.
