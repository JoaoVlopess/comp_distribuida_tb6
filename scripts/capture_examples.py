"""Registra obter_usuario(1), WSDL, OpenAPI e uma mutation real."""
import argparse
import json
from pathlib import Path

from lxml import etree
from zeep.plugins import HistoryPlugin

from app.contract import BY_NAME
from benchmark.clients import CLIENTS, normalize


def write_json(folder, name, value):
    (folder / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n",
                               encoding="utf-8")


def capture(folder):
    folder.mkdir(parents=True, exist_ok=True)
    op = BY_NAME["obter_usuario"]
    normalized = {}
    for protocol, constructor in CLIENTS.items():
        client = constructor()
        try:
            trace = []
            if hasattr(client, "session"):
                client.session.hooks["response"].append(lambda response, **kwargs: trace.append(response))
            if protocol == "soap":
                history = HistoryPlugin()
                client.client.plugins.append(history)
            wire, size = client.wire(op, 1, None)
            normalized[protocol] = normalize(protocol, op, wire)
            if trace:
                response = trace[-1]
                body = response.request.body
                if isinstance(body, bytes):
                    body = body.decode()
                write_json(folder, f"{protocol}-obter-usuario.json", {
                    "url": response.url, "method": response.request.method, "request": body,
                    "status": response.status_code, "response": response.text, "body_bytes": size,
                })
            if protocol == "soap":
                for label, message in (("request", history.last_sent), ("response", history.last_received)):
                    (folder / f"soap-{label}.xml").write_bytes(etree.tostring(
                        message["envelope"], pretty_print=True, encoding="utf-8", xml_declaration=True,
                    ))
                wsdl = client.session.get(client.url + "?wsdl", timeout=10)
                wsdl.raise_for_status()
                (folder / "music.wsdl").write_bytes(wsdl.content)
            if protocol == "rest":
                spec = client.session.get(client.url + "/openapi.json", timeout=10)
                spec.raise_for_status()
                (folder / "openapi.json").write_bytes(spec.content)
            if protocol == "grpc":
                (folder / "grpc-obter-usuario.pb").write_bytes(wire.SerializeToString())
                (folder / "grpc-obter-usuario.txt").write_text(str(wire), encoding="utf-8")
            if protocol == "graphql":
                mutation = BY_NAME["criar_usuario"]
                reply, _ = client.wire(mutation, None, {
                    "nome": "Demonstração", "idade": 24, "email": "demo-rede@example.com", "ativo": False,
                })
                try:
                    evidence = trace[-1]
                    write_json(folder, "graphql-mutation.json", {
                        "status": evidence.status_code, "body": evidence.json(),
                        "request": json.loads(evidence.request.body),
                    })
                finally:
                    client.wire(BY_NAME["remover_usuario"], int(reply["id"]), None)
        finally:
            client.close()
    if any(value != normalized["rest"] for value in normalized.values()):
        raise ValueError("Respostas de obter_usuario diferem entre as interfaces")
    write_json(folder, "equivalencia-exemplo.json", normalized)
    print("Quatro respostas equivalentes gravadas em", folder)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    capture(parser.parse_args().folder)
