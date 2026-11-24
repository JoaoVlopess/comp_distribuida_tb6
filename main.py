import argparse

from app.config import PORTS, THREADS


def serve(protocol):
    port = PORTS[protocol]
    if protocol == "grpc":
        from app.adapters.grpc_api import serve_grpc
        serve_grpc(port)
    elif protocol == "soap":
        from waitress import serve
        from app.adapters.soap import application
        serve(application, host="0.0.0.0", port=port, threads=THREADS)
    else:
        import uvicorn
        uvicorn.run(
            f"app.adapters.{protocol}:app", host="0.0.0.0", port=port,
            http="h11", workers=1, access_log=False, timeout_keep_alive=30,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Music Service")
    parser.add_argument("protocol", choices=PORTS)
    serve(parser.parse_args().protocol)
