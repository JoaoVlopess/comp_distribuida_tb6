"""Destinos comuns para os testes de rede e para o Locust."""
from contextlib import contextmanager
import os
from unittest.mock import patch

LANGUAGES = ("python", "java")
PYTHON_PORTS = {"rest": 8001, "graphql": 8002, "soap": 8003, "grpc": 50051}
JAVA_PORTS = {"rest": 8101, "graphql": 8102, "soap": 8103, "grpc": 50052}
ENV_KEYS = {"rest": "REST_URL", "graphql": "GRAPHQL_URL", "soap": "SOAP_URL", "grpc": "GRPC_TARGET"}
HTTP_PATHS = {"rest": "", "graphql": "/graphql", "soap": "/"}


def service_name(language, protocol):
    return protocol if language == "python" else f"java-{protocol}"


def destination(language, protocol, internal=False):
    port = (PYTHON_PORTS if language == "python" else JAVA_PORTS)[protocol]
    host = service_name(language, protocol) if internal else "127.0.0.1"
    address = f"{host}:{port}"
    return f"http://{address}{HTTP_PATHS[protocol]}" if protocol != "grpc" else address


def client_target(language, protocol):
    key = ENV_KEYS[protocol]
    override = key if language == "python" else f"JAVA_{key}"
    return os.environ.get(override, destination(language, protocol))


@contextmanager
def client_environment(language, protocol):
    with patch.dict(os.environ, {ENV_KEYS[protocol]: client_target(language, protocol)}):
        yield
