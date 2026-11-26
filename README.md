# Music Service · Trabalho 6 de Computação Distribuída

Universidade de Fortaleza · Prof. Nabor C. Mendonça

Serviço de gerenciamento de usuários, músicas e playlists em Python e Java. REST, SOAP 1.1, GraphQL e gRPC expõem as mesmas 18 operações em cada implementação. Cada linguagem usa um domínio compartilhado entre seus quatro servidores e o mesmo schema PostgreSQL. Consulte o [contrato funcional nas oito interfaces](docs/multilang/contrato-funcional.md) e a [arquitetura](docs/multilang/arquitetura.md).

```mermaid
flowchart LR
    clientes["Clientes Python, pytest e Locust"] --> rest["REST · FastAPI"]
    clientes --> soap["SOAP 1.1 · Spyne"]
    clientes --> gql["GraphQL · Strawberry"]
    clientes --> grpc["gRPC · grpcio"]
    clientes --> java["Java · REST, SOAP, GraphQL e gRPC"]
    rest --> dominio["Serviço de domínio"]
    soap --> dominio
    gql --> dominio
    grpc --> dominio
    dominio --> repo["Repositório SQLAlchemy"]
    repo --> pg[("PostgreSQL 17")]
    java --> jdominio["Domínio Java e Spring JDBC"]
    jdominio --> pg
```

## Início rápido

- **Windows** · Docker Desktop com backend WSL2 e contêineres Linux. Rode os comandos no PowerShell.
- **Linux** · Docker Engine 25 ou posterior e plugin Compose 2.20.2 ou posterior. Rode os comandos no terminal.
- **macOS** · Docker Desktop. Rode os comandos no terminal.
- O orquestrador de carga também exige Python 3.11 ou posterior no host. A execução integrada foi validada no Windows com Docker Desktop e WSL2. O Compose foi projetado para Linux e macOS. Esses hosts não foram testados.

Na raiz, copie `.env.example` para `.env` se desejar sobrescrever portas ou a senha local. Use `Copy-Item .env.example .env` no PowerShell e `cp .env.example .env` em Linux/macOS.

```sh
docker compose -p music-tb6-multilang --profile java --profile tools config --quiet
docker compose -p music-tb6-multilang --profile tools build rest tools java-rest
docker compose -p music-tb6-multilang up -d --wait db
docker compose -p music-tb6-multilang run --rm --no-deps tools python -m scripts.seed funcional --reset-experimental
docker compose -p music-tb6-multilang up -d --wait rest soap graphql grpc java-rest java-soap java-graphql java-grpc
docker compose -p music-tb6-multilang --profile java ps
```

O reset explícito substitui apenas as quatro tabelas do Music Service no banco experimental `music_tb6` do usuário `music`. Para uma base vazia, use `python -m scripts.init_db` no mesmo contêiner. As APIs são publicadas em loopback e compartilham a rede privada do projeto.

| Tecnologia | Python | Java |
|---|---|---|
| REST | 8001 · [Swagger](http://localhost:8001/docs) | 8101 · [OpenAPI](http://localhost:8101/openapi.json) |
| SOAP 1.1 | 8003 · [WSDL](http://localhost:8003/?wsdl) | 8103 · [WSDL](http://localhost:8103/?wsdl) |
| GraphQL | 8002 · [GraphiQL](http://localhost:8002/graphql) | 8102 · [GraphiQL](http://localhost:8102/graphiql) |
| gRPC | 50051 · [serviço Protobuf](protos/music_service.proto) | 50052 · mesmo serviço Protobuf |
| PostgreSQL | 55432 · banco compartilhado `music_tb6` | 55432 |

Com a massa funcional, a consulta `obter_usuario(1)` devolve o mesmo usuário nas oito interfaces. O [roteiro](presentation/multilang/roteiro.md) mostra a chamada e a validação. Exemplo REST para PowerShell:

```sh
curl.exe http://localhost:8001/usuarios/1
curl.exe http://localhost:8101/usuarios/1
```

Exemplo GraphQL para o GraphiQL:

```graphql
query {
  usuario(id: "1") { id nome idade email ativo criadoEm }
}
```

## Testes e benchmark

```sh
docker compose -p music-tb6-multilang run --rm --no-deps -e TEST_MULTILANG=1 tools python -m pytest -q --junitxml=results/multilang/validation/pytest.xml
python -m benchmark.multilang_campaign pilots
```

Os testes integrados também substituem a base experimental. Execute testes ou campanhas sequencialmente. O [guia de reprodução](docs/multilang/reproducao.md) inclui a regressão JDBC com JUnit, os 24 pilotos, a campanha de 72 rodadas, a reapuração dos CSVs e a geração de gráficos. A [auditoria da expansão](docs/multilang/auditoria.md) identifica a evidência disponível.

## Entrega acadêmica

- [Apresentação Python × Java](presentation/multilang/TRABALHO6_PYTHON_JAVA.pptx), com 32 slides, notas e 27 gráficos editáveis.
- [Overview de 10 páginas](docs/multilang/TRABALHO6_OVERVIEW_PYTHON_JAVA.pdf) · [Defesa técnica com 36 perguntas](docs/multilang/TRABALHO6_DEFESA_PYTHON_JAVA.pdf).
- [Roteiro oral Python × Java](presentation/multilang/roteiro.md) · [Guia de demonstração](docs/multilang/demonstracao.md) · [Perguntas de defesa](presentation/multilang/defesa.md).
- [Diagramas editáveis](docs/multilang/diagramas/README.md), em Draw.io e Mermaid.
- [Campanha oficial Python × Java](results/multilang/official/9d10f1cf65d0/20261124T130751Z/) · [Análise de desempenho](docs/multilang/analise-desempenho.md) · [Auditoria da expansão](docs/multilang/auditoria.md) · [Estado da execução](docs/STATUS-EXECUCAO.md).

A campanha concluiu 72/72 rodadas com 859.387 tentativas, 858.560 sucessos e 827 timeouts (0,09623%). SOAP C1 a 100 usuários teve zero respostas validadas nas duas linguagens. Os dados, gráficos e scripts de reprodução são versionáveis no mesmo repositório.

### Acervo Python

A [campanha Python](results/official/9d10f1cf65d0/20261124T012040Z/audit.json) tem 36 rodadas medidas antes da correção de leitura concorrente. Os [pilotos Python](results/pilots/9d10f1cf65d0/20261124T010854Z/audit.json) têm 12 rodadas. A [análise histórica](docs/analise-desempenho.md), o [guia de defesa Python](docs/TRABALHO6_GUIA_DEFESA_TECNICA.pdf) e a [primeira apresentação](presentation/TRABALHO6_COMPUTACAO_DISTRIBUIDA.pptx) descrevem essa versão. Cada coleta tem seus próprios totais.

## Encerrar o laboratório

```sh
docker compose -p music-tb6-multilang --profile java stop
```

`docker compose down` remove os contêineres e a rede do projeto, preservando o volume local.

## Diagnóstico

- **Porta em uso** · Altere a publicação em `.env`. Os clientes no Compose usam os nomes dos serviços e as portas internas originais.
- **Serviço sem healthcheck aprovado** · Verifique `docker compose logs <serviço>` e confirme que o schema foi aplicado. `docker compose logs db` mostra a inicialização do PostgreSQL.
- **Spyne falha no Python do host** · Use a imagem Python 3.11.13 do projeto. O Spyne 2.14.0 não importou corretamente no Python 3.13.6 durante a auditoria.
- **Cliente SOAP local** · Use o endereço publicado explicitamente com `create_service` se a localização declarada no WSDL se referir ao contêiner.
- **gRPC** · Gere stubs após editar o contrato com `python -m scripts.generate_proto` em ambiente gravável com `grpcio-tools==1.78.0`. Os stubs usados pela entrega já estão versionáveis no repositório.
