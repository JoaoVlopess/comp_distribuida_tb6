from datetime import datetime

import strawberry
from graphql import GraphQLError
from starlette.concurrency import run_in_threadpool
from strawberry.fastapi import GraphQLRouter

from app.adapters.http_common import build_app, logger
from app.contract import OPERATIONS
from app.errors import DomainError
from app.service import invoke


@strawberry.type
class Usuario:
    id: strawberry.ID
    nome: str
    idade: int
    email: str
    ativo: bool
    criado_em: datetime


@strawberry.type
class Musica:
    id: strawberry.ID
    nome: str
    artista: str
    album: str | None
    genero: str
    duracao_segundos: int
    ano_lancamento: int | None


@strawberry.type
class Playlist:
    id: strawberry.ID
    nome: str
    descricao: str | None
    publica: bool
    criada_em: datetime
    usuario_id: strawberry.ID
    musica_ids: list[strawberry.ID]


@strawberry.input
class UsuarioCriar:
    nome: str
    idade: int
    email: str
    ativo: bool


@strawberry.input
class UsuarioAtualizar:
    nome: str | None = strawberry.UNSET
    idade: int | None = strawberry.UNSET
    email: str | None = strawberry.UNSET
    ativo: bool | None = strawberry.UNSET


@strawberry.input
class MusicaCriar:
    nome: str
    artista: str
    genero: str
    duracao_segundos: int
    album: str | None = strawberry.UNSET
    ano_lancamento: int | None = strawberry.UNSET


@strawberry.input
class MusicaAtualizar:
    nome: str | None = strawberry.UNSET
    artista: str | None = strawberry.UNSET
    genero: str | None = strawberry.UNSET
    duracao_segundos: int | None = strawberry.UNSET
    album: str | None = strawberry.UNSET
    ano_lancamento: int | None = strawberry.UNSET


@strawberry.input
class PlaylistCriar:
    nome: str
    publica: bool
    usuario_id: strawberry.ID
    musica_ids: list[strawberry.ID]
    descricao: str | None = strawberry.UNSET


@strawberry.input
class PlaylistAtualizar:
    nome: str | None = strawberry.UNSET
    publica: bool | None = strawberry.UNSET
    musica_ids: list[strawberry.ID] | None = strawberry.UNSET
    descricao: str | None = strawberry.UNSET


OUTPUTS = {"usuario": Usuario, "musica": Musica, "playlist": Playlist}
INPUTS = {
    "UsuarioCriar": UsuarioCriar, "UsuarioAtualizar": UsuarioAtualizar,
    "MusicaCriar": MusicaCriar, "MusicaAtualizar": MusicaAtualizar,
    "PlaylistCriar": PlaylistCriar, "PlaylistAtualizar": PlaylistAtualizar,
}


def as_int(value):
    if value is None:
        return None
    try:
        return int(value)
    except ValueError as error:
        raise DomainError("INVALID_ARGUMENT", "ID deve ser inteiro") from error


def values_of(inputs):
    if inputs is None:
        return None
    values = {key: value for key, value in vars(inputs).items() if value is not strawberry.UNSET}
    if "usuario_id" in values:
        values["usuario_id"] = as_int(values["usuario_id"])
    if values.get("musica_ids") is not None:
        values["musica_ids"] = [as_int(id) for id in values["musica_ids"]]
    return values


def output_of(output, item):
    values = item.model_dump()
    values["id"] = str(values["id"])
    if "usuario_id" in values:
        values["usuario_id"] = str(values["usuario_id"])
        values["musica_ids"] = [str(id) for id in values["musica_ids"]]
    return output(**values)


def resolver(operation):
    output = OUTPUTS[operation.resource.singular]
    return_type = bool if operation.action == "remover" else list[output] if operation.collection else output

    async def run(id=None, input=None):
        try:
            result = await run_in_threadpool(invoke, operation, as_int(id), values_of(input))
        except DomainError as error:
            raise GraphQLError(str(error), extensions={"code": error.code}) from error
        except Exception as error:
            logger.exception("Falha inesperada em %s", operation.name)
            raise GraphQLError("Erro interno", extensions={"code": "INTERNAL"}) from error
        if operation.collection:
            return [output_of(output, item) for item in result]
        if operation.action == "remover":
            return result
        return output_of(output, result)

    if operation.has_id and operation.input:
        async def execute(id: strawberry.ID, input):
            return await run(id, input)
    elif operation.has_id:
        async def execute(id: strawberry.ID):
            return await run(id)
    elif operation.input:
        async def execute(input):
            return await run(input=input)
    else:
        async def execute():
            return await run()

    execute.__name__ = operation.name
    execute.__annotations__["return"] = return_type
    if operation.input:
        execute.__annotations__["input"] = INPUTS[operation.input.__name__]
    return strawberry.field(resolver=execute, name=operation.graphql)


def root_type(name, methods):
    fields = {
        operation.name: resolver(operation)
        for operation in OPERATIONS if operation.method in methods
    }
    return strawberry.type(type(name, (), fields))


schema = strawberry.Schema(
    query=root_type("Query", {"GET"}),
    mutation=root_type("Mutation", {"POST", "PUT", "DELETE"}),
)
app = build_app("Music Service GraphQL")
app.include_router(GraphQLRouter(schema), prefix="/graphql")
