import logging

from spyne import Application, Array, Boolean, ComplexModel, DateTime, Fault, Integer32, Integer64
from spyne import ServiceBase, Unicode, rpc
from spyne.protocol.soap import Soap11
from spyne.server.wsgi import WsgiApplication

from app.contract import OPERATIONS
from app.errors import DomainError
from app.service import invoke

NAMESPACE = "urn:music:service:v1"
logger = logging.getLogger("music")
FIELD_TYPES = {
    "id": Integer64, "nome": Unicode, "idade": Integer32, "email": Unicode,
    "ativo": Boolean, "criado_em": DateTime, "artista": Unicode, "album": Unicode,
    "genero": Unicode, "duracao_segundos": Integer32, "ano_lancamento": Integer32,
    "descricao": Unicode, "publica": Boolean, "criada_em": DateTime,
    "usuario_id": Integer64, "musica_ids": Array(Integer64, type_name="IdsMusicas"),
}
REQUIRED_ID = Integer64(min_occurs=1, nillable=False)


def xml_type(name, schema, output=False):
    fields = {}
    for field, info in schema.model_fields.items():
        nullable = field in {"album", "descricao", "ano_lancamento"}
        required = info.is_required() if not output else not nullable
        fields[field] = FIELD_TYPES[field].customize(min_occurs=int(required), nillable=not required)
    return type(name, (ComplexModel,), {"__namespace__": NAMESPACE, **fields})


OUTPUTS = {}
INPUTS = {}
for spec in OPERATIONS:
    resource = spec.resource
    if resource.singular not in OUTPUTS:
        OUTPUTS[resource.singular] = xml_type(resource.singular.title(), resource.output, output=True)
    if spec.input:
        INPUTS[spec.input] = xml_type(spec.input.__name__, spec.input)


def present_values(ctx, dados):
    if dados is None:
        return {}
    # O XML preserva a diferença entre elemento ausente e elemento xsi:nil.
    wrapper = next(node for node in ctx.in_body_doc if node.tag.rsplit("}", 1)[-1] == "dados")
    return {
        key: getattr(dados, key)
        for node in wrapper
        if isinstance(node.tag, str)
        for key in [node.tag.rsplit("}", 1)[-1]]
    }


def endpoint(operation):
    output = OUTPUTS[operation.resource.singular]
    return_type = (Boolean if operation.action == "remover"
                   else Array(output, type_name=f"Lista{operation.resource.plural.title()}")
                   if operation.collection else output)

    def run(ctx, id=None, dados=None):
        try:
            result = invoke(operation, id, present_values(ctx, dados))
        except DomainError as error:
            raise Fault(faultcode=f"Client.{error.code}", faultstring=str(error)) from error
        except Exception as error:
            logger.exception("Falha inesperada em %s", operation.name)
            raise Fault(faultcode="Server.INTERNAL", faultstring="Erro interno") from error
        if operation.collection:
            return [output(**item.model_dump()) for item in result]
        if operation.action == "remover":
            return result
        return output(**result.model_dump())

    params = []
    if operation.has_id and operation.input:
        def execute(ctx, id, dados):
            return run(ctx, id, dados)
        params = [REQUIRED_ID, INPUTS[operation.input].customize(min_occurs=1, nillable=False)]
    elif operation.has_id:
        def execute(ctx, id):
            return run(ctx, id)
        params = [REQUIRED_ID]
    elif operation.input:
        def execute(ctx, dados):
            return run(ctx, dados=dados)
        params = [INPUTS[operation.input].customize(min_occurs=1, nillable=False)]
    else:
        def execute(ctx):
            return run(ctx)
    execute.__name__ = operation.camel
    return rpc(*params, _returns=return_type, _out_variable_name="resultado")(execute)


Service = type("MusicServiceSOAP", (ServiceBase,), {
    operation.camel: endpoint(operation) for operation in OPERATIONS
})
application = WsgiApplication(Application(
    [Service], NAMESPACE, name="MusicService",
    in_protocol=Soap11(validator="lxml"), out_protocol=Soap11(),
))
