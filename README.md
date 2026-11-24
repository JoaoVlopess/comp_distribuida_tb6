# Music Service · Trabalho 6 de Computação Distribuída

Universidade de Fortaleza · Prof. Nabor C. Mendonça

Serviço de gerenciamento de usuários, músicas e playlists em Python. REST, SOAP 1.1, GraphQL e gRPC expõem as mesmas 18 operações em processos separados, com domínio compartilhado e PostgreSQL. O escopo acadêmico está no [levantamento dos requisitos](docs/01-requisitos-e-escopo.md) e no [contrato funcional](docs/contrato-funcional.md).

```mermaid
flowchart LR
    clientes["Clientes Python, pytest e Locust"] --> rest["REST · FastAPI"]
    clientes --> soap["SOAP 1.1 · Spyne"]
    clientes --> gql["GraphQL · Strawberry"]
    clientes --> grpc["gRPC · grpcio"]
    rest --> dominio["Serviço de domínio"]
    soap --> dominio
    gql --> dominio
    grpc --> dominio
    dominio --> repo["Repositório SQLAlchemy"]
    repo --> pg[("PostgreSQL 17")]
```

## Início rápido

- **Windows** · Docker Desktop com backend WSL2 e contêineres Linux. Rode os comandos no PowerShell.
- **Linux** · Docker Engine 25 ou posterior e plugin Compose 2.20.2 ou posterior. Rode os comandos no terminal.
- **macOS** · Docker Desktop. Rode os comandos no terminal.
- O orquestrador de carga também exige Python 3.11 ou posterior no host. A execução integrada foi validada no Windows com Docker Desktop e WSL2. O Compose foi projetado para Linux e macOS. Esses hosts não foram testados.

Na raiz, copie `.env.example` para `.env` se desejar sobrescrever portas ou a senha local. Use `Copy-Item .env.example .env` no PowerShell e `cp .env.example .env` em Linux/macOS.

```sh
docker compose config --quiet
docker compose --profile tools build rest tools
docker compose up -d --wait db
docker compose run --rm --no-deps tools python -m scripts.seed funcional --reset-experimental
docker compose up -d --wait rest soap graphql grpc
docker compose ps
```

O reset explícito substitui apenas as quatro tabelas do Music Service na base experimental `music_tb6` do usuário `music`. Para uma base vazia, use `python -m scripts.init_db` no mesmo contêiner. As APIs são publicadas em loopback e compartilham a rede privada `music-tb6_default`.

| Serviço | Porta | Contrato ou interface |
|---|---:|---|
| REST | 8001 | [Swagger](http://localhost:8001/docs) e [OpenAPI](http://localhost:8001/openapi.json) |
| SOAP 1.1 | 8003 | [WSDL](http://localhost:8003/?wsdl) |
| GraphQL | 8002 | [GraphiQL](http://localhost:8002/graphql) |
| gRPC | 50051 | [music_service.proto](protos/music_service.proto) |
| PostgreSQL | 55432 | Banco experimental `music_tb6` |

Com as quatro interfaces no ar, a mesma consulta `obter_usuario(1)` é demonstrada em Python no [roteiro](presentation/roteiro.md) e nas [capturas de rede](results/validation). Exemplo REST, também válido no PowerShell com `curl.exe`:

```sh
curl http://localhost:8001/usuarios/1
```

Exemplo GraphQL para o GraphiQL:

```graphql
query {
  usuario(id: "1") { id nome idade email ativo criadoEm }
}
```

## Testes e benchmark

```sh
docker compose run --rm --no-deps tools python -m scripts.soap_prototype
docker compose run --rm --no-deps tools python -m pytest -q -m "not network"
docker compose run --rm --no-deps tools python -m pytest -q --junitxml=results/validation/pytest.xml
python -m benchmark.run_benchmarks pilots
python -m benchmark.run_benchmarks official --pilot-dir results/pilots/<maquina>/<campanha>
```

Os testes integrados também substituem a base experimental. Execute testes ou campanhas sequencialmente. A campanha exige os 12 pilotos correspondentes aprovados. O [guia de reprodução](docs/reproducao-benchmark.md) detalha auditoria, métricas, retomada e geração dos gráficos. O [registro de execução](docs/STATUS-EXECUCAO.md) identifica a campanha desta entrega e as evidências.

## Entrega acadêmica

- [Apresentação PPTX](presentation/TRABALHO6_COMPUTACAO_DISTRIBUIDA.pptx) e [roteiro oral](presentation/roteiro.md).
- [Análise da campanha](docs/analise-desempenho.md) e [guia técnico de defesa](docs/TRABALHO6_GUIA_DEFESA_TECNICA.pdf).
- [Campanha oficial auditada](results/official/9d10f1cf65d0/20261124T012040Z/audit.json), com 36 rodadas a 10, 50 e 100 usuários.
- [Auditoria final independente](docs/AUDITORIA_FINAL_TRABALHO6.md), com rastreabilidade, regressões corrigidas e comandos de preparação para publicação.

## Encerrar o laboratório

```sh
docker compose stop
```

`docker compose down` remove os contêineres e a rede do projeto, preservando o volume local.

## Diagnóstico

- **Porta em uso** · Altere a publicação em `.env`. Os clientes no Compose usam os nomes dos serviços e as portas internas originais.
- **Serviço sem healthcheck aprovado** · Verifique `docker compose logs <serviço>` e confirme que o schema foi aplicado. `docker compose logs db` mostra a inicialização do PostgreSQL.
- **Spyne falha no Python do host** · Use a imagem Python 3.11.13 do projeto. O Spyne 2.14.0 não importou corretamente no Python 3.13.6 durante a auditoria.
- **Cliente SOAP local** · Use o endereço publicado explicitamente com `create_service` se a localização declarada no WSDL se referir ao contêiner.
- **gRPC** · Gere stubs após editar o contrato com `python -m scripts.generate_proto` em ambiente gravável com `grpcio-tools==1.78.0`. Os stubs usados pela entrega já estão versionáveis no repositório.
