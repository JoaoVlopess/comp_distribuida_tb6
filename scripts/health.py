import sys
from urllib.request import urlopen

from app.config import PORTS
from app.database import ready


def check(protocol, host="127.0.0.1"):
    port = PORTS[protocol]
    if protocol == "grpc":
        import grpc
        from grpc_health.v1 import health_pb2, health_pb2_grpc
        with grpc.insecure_channel(f"{host}:{port}") as channel:
            status = health_pb2_grpc.HealthStub(channel).Check(
                health_pb2.HealthCheckRequest(), timeout=2,
            ).status
            if status != health_pb2.HealthCheckResponse.SERVING:
                raise RuntimeError("Servidor gRPC indisponível")
    else:
        path = "/?wsdl" if protocol == "soap" else "/health"
        with urlopen(f"http://{host}:{port}{path}", timeout=2) as response:
            response.read()
    ready()


if __name__ == "__main__":
    check(sys.argv[1])
