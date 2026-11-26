# Contrato funcional nas oito interfaces

Cada coluna de transporte se aplica às duas linguagens. O [contrato Python](../contrato-funcional.md) descreve os detalhes históricos do domínio. [Casos F01–F31](../../tests/integration/test_equivalence.py) são o oráculo executável compartilhado.

| Operação | REST | SOAP 1.1 | GraphQL | gRPC |
|---|---|---|---|---|
| Criar usuário | POST /usuarios | criarUsuario | criarUsuario | CriarUsuario |
| Listar usuários | GET /usuarios | listarUsuarios | usuarios | ListarUsuarios |
| Consultar usuário | GET /usuarios/{id} | obterUsuario | usuario | ObterUsuario |
| Atualizar usuário | PUT /usuarios/{id} | atualizarUsuario | atualizarUsuario | AtualizarUsuario |
| Remover usuário | DELETE /usuarios/{id} | removerUsuario | removerUsuario | RemoverUsuario |
| Criar música | POST /musicas | criarMusica | criarMusica | CriarMusica |
| Listar músicas | GET /musicas | listarMusicas | musicas | ListarMusicas |
| Consultar música | GET /musicas/{id} | obterMusica | musica | ObterMusica |
| Atualizar música | PUT /musicas/{id} | atualizarMusica | atualizarMusica | AtualizarMusica |
| Remover música | DELETE /musicas/{id} | removerMusica | removerMusica | RemoverMusica |
| Criar playlist | POST /playlists | criarPlaylist | criarPlaylist | CriarPlaylist |
| Listar playlists | GET /playlists | listarPlaylists | playlists | ListarPlaylists |
| Consultar playlist | GET /playlists/{id} | obterPlaylist | playlist | ObterPlaylist |
| Atualizar playlist | PUT /playlists/{id} | atualizarPlaylist | atualizarPlaylist | AtualizarPlaylist |
| Remover playlist | DELETE /playlists/{id} | removerPlaylist | removerPlaylist | RemoverPlaylist |
| Playlists do usuário | GET /usuarios/{id}/playlists | listarPlaylistsUsuario | playlistsDoUsuario | ListarPlaylistsUsuario |
| Músicas da playlist | GET /playlists/{id}/musicas | listarMusicasPlaylist | musicasDaPlaylist | ListarMusicasPlaylist |
| Playlists da música | GET /musicas/{id}/playlists | listarPlaylistsMusica | playlistsDaMusica | ListarPlaylistsMusica |

ID é BIGINT positivo. A idade pode ser zero e o valor booleano `false` deve ser preservado. E-mail é normalizado e único. O timestamp de criação vem de PostgreSQL e é exposto em UTC. `album`, `ano_lancamento` e `descricao` aceitam nulo. Em atualização, ausência preserva o campo e nulo explícito limpa um campo opcional. O dono é imutável. IDs e posições têm ordem estável. Uma playlist exige músicas existentes e distintas. Remover playlist exclui os vínculos por cascata e a FK restringe excluir usuários e músicas vinculados.

| Domínio | HTTP | SOAP | GraphQL | gRPC |
|---|---:|---|---|---|
| INVALID_ARGUMENT | 422 | Client.INVALID_ARGUMENT ou Client.SchemaValidationError | validação do schema ou extensions.code | INVALID_ARGUMENT |
| NOT_FOUND | 404 | Client.NOT_FOUND | extensions.code | NOT_FOUND |
| ALREADY_EXISTS | 409 | Client.ALREADY_EXISTS | extensions.code | ALREADY_EXISTS |
| FAILED_PRECONDITION | 409 | Client.FAILED_PRECONDITION | extensions.code | FAILED_PRECONDITION |
| INTERNAL | 500 | Server.INTERNAL | extensions.code | INTERNAL |

Criação REST tem HTTP 201, remoção 204 e demais respostas bem-sucedidas 200. O [OpenAPI capturado](../../results/validation/openapi.json) é publicado em `/openapi.json` pelo Java. FastAPI gera a referência Python na execução.

SOAP Java publica o [WSDL capturado de Spyne](../../results/validation/music.wsdl) em `/?wsdl`, com somente o endereço ajustado ao endpoint que atende o GET. Spring-WS usa o XSD embutido para validar a entrada. XML admite prefixos equivalentes, campos opcionais e `xsi:nil`. O Zeep recebe `resultado` e falhas SOAP das duas pilhas.

O [schema Java](../../java/src/main/resources/graphql/music.graphqls) e o [schema Strawberry](../../app/adapters/graphql.py) têm nove queries e nove mutations, IDs como `ID`, campos camelCase e a mesma seleção usada pelos clientes. O [proto compartilhado](../../protos/music_service.proto) preserva `optional`, `oneof` para nulos, listas e timestamps. A [normalização dos clientes](../../benchmark/clients.py) compara conteúdo independente de envelope, chaves e representação de timestamp.

## Rastreabilidade com o enunciado

Os itens da p. 6 correspondem a `listar_usuarios`, `listar_musicas`, `listar_playlists_usuario`, `listar_musicas_playlist` e `listar_playlists_musica`. As duas primeiras consultas já integram o CRUD. A listagem de todas as playlists é a terceira listagem de coleção disponível. São 18 operações por API, resultando em 144 exposições. O caso de leitura concorrente verifica o snapshot. Os casos cruzados verificam escrita em um transporte e leitura por uma pilha diferente. [Matriz funcional](../../results/multilang/validation/functional-matrix.csv) · [Testes entre pilhas](../../tests/integration/test_multilang.py)

Os limites referenciais e a unicidade ficam no schema. A cardinalidade mínima de uma música em uma playlist válida fica nos serviços Python e Java. O WSDL e o Protobuf são compartilhados entre linguagens. OpenAPI e os dois schemas GraphQL documentam representações compatíveis. [Arquitetura e diagramas](arquitetura.md)
