import logging
from concurrent.futures import ThreadPoolExecutor

import grpc
from grpc_health.v1 import health, health_pb2, health_pb2_grpc

from app.config import THREADS
from app.contract import OPERATIONS
from app.errors import DomainError
from app.service import invoke
from protos import music_service_pb2 as pb
from protos import music_service_pb2_grpc as rpc

logger = logging.getLogger("music")


def to_inputs(message):
    values = {}
    for field, value in message.ListFields():
        if field.name.endswith("_nulo"):
            values[field.name.removesuffix("_nulo")] = None
        elif field.name == "musica_ids":
            values[field.name] = list(value.ids)
        else:
            values[field.name] = value
    return values


def to_wire(resource, item):
    message = getattr(pb, resource.singular.title())()
    for key, value in item.model_dump().items():
        if key in {"criado_em", "criada_em"}:
            getattr(message, key).FromDatetime(value)
        elif key == "musica_ids":
            message.musica_ids.extend(value)
        elif value is not None:
            setattr(message, key, value)
    return message


def handler(operation):
    def execute(self, request, context):
        try:
            id = request.id if operation.has_id and request.HasField("id") else None
            values = to_inputs(request.dados) if operation.input else None
            result = invoke(operation, id, values)
        except DomainError as error:
            context.abort(getattr(grpc.StatusCode, error.code), str(error))
        except Exception:
            logger.exception("Falha inesperada em %s", operation.name)
            context.abort(grpc.StatusCode.INTERNAL, "Erro interno")

        if operation.collection:
            output = getattr(pb, f"Lista{operation.resource.plural.title()}")
            return output(items=[to_wire(operation.resource, item) for item in result])
        if operation.action == "remover":
            return pb.Confirmacao(ok=result)
        return to_wire(operation.resource, result)

    return execute


class MusicService(rpc.MusicServiceServicer):
    pass


for operation in OPERATIONS:
    setattr(MusicService, operation.rpc, handler(operation))


def serve_grpc(port):
    with ThreadPoolExecutor(max_workers=THREADS) as executor:
        server = grpc.server(executor)
        rpc.add_MusicServiceServicer_to_server(MusicService(), server)
        health_service = health.HealthServicer(experimental_non_blocking=False)
        health_pb2_grpc.add_HealthServicer_to_server(health_service, server)
        health_service.set("", health_pb2.HealthCheckResponse.SERVING)
        server.add_insecure_port(f"0.0.0.0:{port}")
        server.start()
        logger.info("gRPC ouvindo na porta %d", port)
        try:
            server.wait_for_termination()
        finally:
            server.stop(grace=3).wait()
