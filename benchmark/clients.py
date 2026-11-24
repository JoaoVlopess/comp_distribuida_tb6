"""Clientes de rede e normalização usada pelos testes e pelo Locust."""
import os
from datetime import datetime, timezone
from functools import lru_cache

import grpc
import requests
from google.protobuf.empty_pb2 import Empty
from zeep import Client
from zeep.exceptions import Fault
from zeep.helpers import serialize_object
from zeep.transports import Transport
from zeep.xsd import Nil

from app.contract import BY_NAME
from app.errors import DomainError
from protos import music_service_pb2 as pb
from protos import music_service_pb2_grpc as rpc

PROTOCOLS = ("rest", "soap", "graphql", "grpc")
TIMEOUT = 10


def camel_case(name):
    first, *remaining = name.split("_")
    return first + "".join(word.title() for word in remaining)


def timestamp(value):
    if isinstance(value, str):
        value = datetime.fromisoformat(value)
    return value.astimezone(timezone.utc).isoformat(timespec="microseconds")


class RemoteError(DomainError):
    def __init__(self, code, message, size=None):
        super().__init__(code, message)
        self.size = size


class HttpClient:
    def __init__(self):
        self.session = requests.Session()
        self.session.trust_env = False
        self.session.headers["Accept-Encoding"] = "identity"

    def close(self):
        self.session.close()

    @staticmethod
    def reject(response, body):
        if not response.ok:
            raise RemoteError(body.get("code", "HTTP_ERROR"),
                              body.get("message", response.reason), len(response.content))


class RestClient(HttpClient):
    def __init__(self):
        super().__init__()
        self.url = os.getenv("REST_URL", "http://127.0.0.1:8001").rstrip("/")

    def wire(self, operation, id, inputs):
        path = operation.path.format(id=id)
        response = self.session.request(
            operation.method, self.url + path, json=inputs, timeout=TIMEOUT,
        )
        if response.status_code == 204 and operation.action == "remover":
            return True, 0
        body = response.json()
        self.reject(response, body)
        expected = 201 if operation.action == "criar" else 200
        if response.status_code != expected:
            raise RemoteError("HTTP_ERROR", f"Status inesperado: {response.status_code}",
                              len(response.content))
        return body, len(response.content)


@lru_cache
def graphql_document(operation):
    selection = ""
    if operation.action != "remover":
        selection = "{" + " ".join(camel_case(key) for key in operation.resource.output.model_fields) + "}"
    args, declarations = [], []
    if operation.has_id:
        declarations.append("$id: ID!")
        args.append("id: $id")
    if operation.input:
        declarations.append(f"$input: {operation.input.__name__}!")
        args.append("input: $input")
    variables = "(" + ", ".join(declarations) + ")" if declarations else ""
    field_args = "(" + ", ".join(args) + ")" if args else ""
    kind = "query" if operation.method == "GET" else "mutation"
    return f"{kind} Operacao{variables} {{ {operation.graphql}{field_args} {selection} }}"


class GraphqlClient(HttpClient):
    def __init__(self):
        super().__init__()
        self.url = os.getenv("GRAPHQL_URL", "http://127.0.0.1:8002/graphql")

    def wire(self, operation, id, inputs):
        variables = {"id": str(id)} if operation.has_id else {}
        if operation.input:
            variables["input"] = {
                camel_case(key): value for key, value in (inputs or {}).items()
            }
            for field in ("usuarioId", "musicaIds"):
                value = variables["input"].get(field)
                if value is not None:
                    variables["input"][field] = (
                        [str(item) for item in value] if field == "musicaIds" else str(value)
                    )
        response = self.session.post(self.url, json={
            "query": graphql_document(operation), "variables": variables,
        }, timeout=TIMEOUT)
        body = response.json()
        if body.get("errors"):
            error = body["errors"][0]
            raise RemoteError(error.get("extensions", {}).get("code", "INVALID_ARGUMENT"),
                              error["message"], len(response.content))
        self.reject(response, body)
        return body["data"][operation.graphql], len(response.content)


class MeasuredTransport(Transport):
    size = None

    def post(self, address, message, headers):
        response = super().post(address, message, headers)
        self.size = len(response.content)
        return response


@lru_cache
def soap_definition(url):
    with requests.Session() as session:
        session.trust_env = False
        return Client(url + "?wsdl", transport=Transport(session=session, timeout=TIMEOUT)).wsdl


class SoapClient(HttpClient):
    def __init__(self):
        super().__init__()
        self.url = os.getenv("SOAP_URL", "http://127.0.0.1:8003/").rstrip("/") + "/"
        self.transport = MeasuredTransport(
            session=self.session, timeout=TIMEOUT, operation_timeout=TIMEOUT,
        )
        wsdl = soap_definition(self.url)
        self.client = Client(wsdl, transport=self.transport)
        self.service = self.client.create_service(next(iter(wsdl.bindings)), self.url)

    def wire(self, operation, id, inputs):
        arguments = {"id": id} if operation.has_id else {}
        if operation.input:
            arguments["dados"] = {
                key: ({"long": value} if key == "musica_ids" and value is not None
                      else Nil if value is None else value)
                for key, value in (inputs or {}).items()
            }
        self.transport.size = None
        try:
            body = getattr(self.service, operation.camel)(**arguments)
        except Fault as error:
            code = error.code.rsplit(".", 1)[-1]
            if code in {"SchemaValidationError", "ValidationError", "Client"}:
                code = "INVALID_ARGUMENT"
            raise RemoteError(code, str(error), self.transport.size) from error
        return body, self.transport.size


class GrpcClient:
    def __init__(self):
        target = os.getenv("GRPC_TARGET", "127.0.0.1:50051")
        self.channel = grpc.insecure_channel(target)
        self.stub = rpc.MusicServiceStub(self.channel)

    def close(self):
        self.channel.close()

    def wire(self, operation, id, inputs):
        if operation.input:
            req_type = getattr(pb, operation.rpc + "Request")
            request = req_type()
            if operation.has_id and id is not None:
                request.id = id
            for key, value in (inputs or {}).items():
                if value is None:
                    if key + "_nulo" in request.dados.DESCRIPTOR.fields_by_name:
                        setattr(request.dados, key + "_nulo", 0)
                    elif operation.action == "atualizar" or key not in {"album", "descricao", "ano_lancamento"}:
                        raise RemoteError("INVALID_ARGUMENT", f"Campo {key} não aceita nulo")
                elif key == "musica_ids":
                    request.dados.musica_ids.SetInParent()
                    request.dados.musica_ids.ids.extend(value)
                elif key in request.dados.DESCRIPTOR.fields_by_name:
                    setattr(request.dados, key, value)
                else:
                    raise RemoteError("INVALID_ARGUMENT", f"Campo desconhecido: {key}")
        elif operation.has_id:
            request = pb.IdRequest(id=id) if id is not None else pb.IdRequest()
        else:
            request = Empty()
        try:
            reply = getattr(self.stub, operation.rpc)(request, timeout=TIMEOUT)
        except grpc.RpcError as error:
            raise RemoteError(error.code().name, error.details()) from error
        return reply, reply.ByteSize()


CLIENTS = dict(zip(PROTOCOLS, (RestClient, SoapClient, GraphqlClient, GrpcClient), strict=True))


def wire_items(protocol, result):
    if protocol == "grpc":
        return result.items
    if protocol == "soap" and result is None:
        return []
    return result


def normalize_item(protocol, resource, item):
    fields = resource.output.model_fields
    if protocol == "graphql":
        data = {key: item[camel_case(key)] for key in fields}
    elif protocol == "rest":
        data = {key: item[key] for key in fields}
    elif protocol == "soap":
        obj = serialize_object(item)
        data = {key: obj[key] for key in fields}
        if "musica_ids" in data:
            data["musica_ids"] = data["musica_ids"]["long"]
    else:
        data = {key: getattr(item, key) for key in fields}
        for key in ("album", "ano_lancamento", "descricao"):
            if key in data and not item.HasField(key):
                data[key] = None
        for key in ("criado_em", "criada_em"):
            if key in data:
                data[key] = data[key].ToDatetime(tzinfo=timezone.utc)
    for key in ("id", "usuario_id"):
        if key in data:
            data[key] = int(data[key])
    if "musica_ids" in data:
        data["musica_ids"] = list(map(int, data["musica_ids"]))
    for key in ("criado_em", "criada_em"):
        if key in data:
            data[key] = timestamp(data[key])
    return data


def normalize(protocol, operation, result):
    if operation.action == "remover":
        return result.ok if protocol == "grpc" else result
    if operation.collection:
        return [normalize_item(protocol, operation.resource, item)
                for item in wire_items(protocol, result)]
    return normalize_item(protocol, operation.resource, result)


def call(client, protocol, name, id=None, **inputs):
    operation = BY_NAME[name]
    result, _ = client.wire(operation, id, inputs or None)
    return normalize(protocol, operation, result)
