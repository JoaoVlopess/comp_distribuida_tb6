from pathlib import Path

import grpc_tools
from grpc_tools import protoc


if __name__ == "__main__":
    include = Path(grpc_tools.__file__).with_name("_proto")
    raise SystemExit(protoc.main([
        "protoc", "-I.", f"-I{include}", "--python_out=.", "--grpc_python_out=.",
        "protos/music_service.proto",
    ]))
