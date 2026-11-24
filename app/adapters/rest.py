from fastapi import Path, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.adapters.http_common import build_app
from app.contract import OPERATIONS
from app.errors import DomainError
from app.schemas import MAX_ID
from app.service import invoke

STATUS = {
    "INVALID_ARGUMENT": 422, "NOT_FOUND": 404,
    "ALREADY_EXISTS": 409, "FAILED_PRECONDITION": 409,
}
app = build_app("Music Service REST")


@app.exception_handler(DomainError)
async def domain_error(request, error):
    return JSONResponse(status_code=STATUS[error.code], content={
        "code": error.code, "message": str(error),
    })


@app.exception_handler(RequestValidationError)
async def request_error(request, error):
    return JSONResponse(status_code=422, content={
        "code": "INVALID_ARGUMENT", "message": "; ".join(
            f"{'.'.join(map(str, item['loc']))}: {item['msg']}" for item in error.errors()
        ),
    })


def endpoint(operation):
    if operation.has_id and operation.input:
        def execute(body, id: int = Path(gt=0, le=MAX_ID)):
            return invoke(operation, id, body)
    elif operation.has_id:
        def execute(id: int = Path(gt=0, le=MAX_ID)):
            result = invoke(operation, id)
            return Response(status_code=204) if operation.action == "remover" else result
    elif operation.input:
        def execute(body):
            return invoke(operation, inputs=body)
    else:
        def execute():
            return invoke(operation)
    if operation.input:
        execute.__annotations__["body"] = operation.input
    execute.__name__ = operation.name
    return execute


for operation in OPERATIONS:
    output = operation.resource.output
    status = {"criar": 201, "remover": 204}.get(operation.action, 200)
    response = None if status == 204 else list[output] if operation.collection else output
    app.add_api_route(
        operation.path, endpoint(operation), methods=[operation.method],
        response_model=response, status_code=status, operation_id=operation.name,
        tags=[operation.resource.plural],
    )
