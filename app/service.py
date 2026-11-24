from pydantic import TypeAdapter, ValidationError
from sqlalchemy.exc import IntegrityError

from app.contract import PLAYLIST, USUARIO
from app.database import ReadSession, Session
from app.errors import DomainError
from app.repository import Repository
from app.schemas import Id

ID = TypeAdapter(Id)


def invoke(operation, id=None, inputs=None):
    """Execute uma chamada de domínio com uma única transação."""
    try:
        if operation.has_id:
            id = ID.validate_python(id, strict=True)
        values = (
            operation.input.model_validate(inputs).model_dump(exclude_unset=True)
            if operation.input else {}
        )
    except ValidationError as error:
        details = error.errors(include_url=False, include_input=False)
        message = ", ".join(
            f"{'.'.join(map(str, item['loc']))}: {item['msg']}" if item["loc"] else item["msg"]
            for item in details
        )
        raise DomainError("INVALID_ARGUMENT", message) from error

    try:
        sessions = ReadSession if operation.method == "GET" else Session
        with sessions.begin() as session:
            repo = Repository(session)
            return execute(repo, operation, id, values)
    except IntegrityError as error:
        constraint = error.orig.diag.constraint_name
        if constraint == "uq_usuario_email":
            raise DomainError("ALREADY_EXISTS", "E-mail já cadastrado") from error
        if constraint in {"fk_playlist_usuario", "fk_vinculo_musica"}:
            if operation.action == "remover":
                raise DomainError("FAILED_PRECONDITION", "Recurso vinculado a uma playlist") from error
            raise DomainError("NOT_FOUND", "Referência removida durante a operação") from error
        raise


def execute(repo, operation, id, values):
    resource, action = operation.resource, operation.action
    output = resource.output.model_validate
    if action == "listar":
        return [output(row) for row in repo.list(resource)]
    if action == "relacao":
        return [output(row) for row in repo.related(operation, id)]
    if action == "obter":
        return output(repo.get(resource, id))
    if action == "remover":
        repo.remove(resource, id)
        return True

    ids = values.pop("musica_ids", None)
    if action == "criar":
        if resource == PLAYLIST:
            repo.get(USUARIO, values["usuario_id"])
        entity = repo.add(resource, values)
    else:
        entity = repo.get(resource, id, lock=True, include_links=False)
        for field, value in values.items():
            setattr(entity, field, value)
    if ids is not None:
        repo.replace_links(entity, ids)
    return output(entity)
