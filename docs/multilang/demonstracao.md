# Demonstração das oito APIs

## Preparação

Use o projeto Compose `music-tb6-multilang` com a massa funcional. O seed substitui os dados do laboratório. Termine qualquer coleta ativa antes de iniciar os serviços da demonstração. [Início rápido](../../README.md#início-rápido) · [Reprodução](reproducao.md)

```powershell
docker compose -p music-tb6-multilang --profile java --profile tools ps
```

Confirme os estados de saúde e o encaminhamento de portas. Para o demo local, os endereços padrão são REST 8001/8101, GraphQL 8002/8102, SOAP 8003/8103 e gRPC 50051/50052, na ordem Python/Java.

## Leitura comum

1. Abra `/docs` de FastAPI e `/openapi.json` de Java. Chame `GET /usuarios/1` nas duas portas.
2. Mostre `/?wsdl` nas portas SOAP. O namespace, as 18 operações e os tipos são comuns. O endereço do binding acompanha o serviço. Use a operação `obterUsuario` com o Zeep.
3. No GraphiQL, use `{ usuario(id: "1") { id nome idade email ativo criadoEm } }` nas duas pilhas.
4. Para gRPC, use `ObterUsuario` com `IdRequest` de ID 1 nas duas portas. Mostre a declaração no `.proto`.

O [roteiro executável](../../presentation/multilang/roteiro.md#mesma-operação-em-oito-servidores) inclui os clientes Python e Java. As oito chamadas devem produzir o mesmo registro normalizado. Os envelopes da rede diferem.

## Escrita cruzada

Execute o trecho em um Python do host com as dependências do repositório, com a massa funcional carregada. Ele cria um usuário usando gRPC Java, confirma a leitura em REST Python e remove o mesmo usuário em SOAP Python. O e-mail único permite repetir a demonstração.

```python
from uuid import uuid4

from benchmark.clients import CLIENTS, call
from benchmark.targets import client_environment

def request(language, protocol, operation, *args, **kwargs):
    with client_environment(language, protocol):
        client = CLIENTS[protocol]()
    try:
        return call(client, protocol, operation, *args, **kwargs)
    finally:
        client.close()

user = request(
    "java", "grpc", "criar_usuario",
    nome="Demonstração", idade=22, email=f"demo-{uuid4().hex}@example.com", ativo=False,
)
try:
    read = request("python", "rest", "obter_usuario", user["id"])
    assert read == user
    print(read)
finally:
    request("python", "soap", "remover_usuario", user["id"])
```

Se houver conflito de porta, ajuste as variáveis `REST_URL`, `SOAP_URL`, `GRAPHQL_URL`, `GRPC_TARGET` e os nomes equivalentes com prefixo `JAVA_`. Demonstre a partir do [teste automatizado](../../tests/integration/test_multilang.py) e dos [XMLs de validação](../../results/multilang/validation/) quando a banca pedir a prova registrada de interoperabilidade.
