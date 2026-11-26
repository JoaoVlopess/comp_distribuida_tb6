"""Testes de interoperabilidade com os clientes originais em Python."""
from contextlib import ExitStack
from functools import partial
import os
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from uuid import uuid4

import pytest

from benchmark.clients import CLIENTS, PROTOCOLS, RemoteError, call
from benchmark.targets import LANGUAGES, client_environment
from scripts.seed import reset

pytestmark = [
    pytest.mark.network,
    pytest.mark.skipif(os.getenv("TEST_MULTILANG") != "1", reason="requer oito APIs iniciadas"),
]


def connect(stack, language, protocol):
    with client_environment(language, protocol):
        client = CLIENTS[protocol]()
    stack.callback(client.close)
    return partial(call, client, protocol)


def test_interoperabilidade_e_respostas_equivalentes():
    reset("funcional")
    with ExitStack() as stack:
        clients = {(language, protocol): connect(stack, language, protocol)
                   for language in LANGUAGES for protocol in PROTOCOLS}
        for args in (("listar_usuarios",), ("obter_usuario", 1), ("listar_musicas",), ("obter_musica", 2),
                     ("listar_playlists",), ("obter_playlist", 2), ("listar_playlists_usuario", 1),
                     ("listar_musicas_playlist", 1), ("listar_playlists_musica", 2)):
            reference = clients["python", "rest"](*args)
            assert all(invoke(*args) == reference for invoke in clients.values())

        created = clients["java", "grpc"]("criar_usuario", nome="Interoperável", idade=0,
                                        email=" INTEROP@EXAMPLE.COM ", ativo=False)
        assert created["email"] == "interop@example.com"
        assert all(invoke("obter_usuario", created["id"]) == created for invoke in clients.values())
        assert clients["python", "soap"]("remover_usuario", created["id"]) is True
        for invoke in clients.values():
            with pytest.raises(RemoteError) as error:
                invoke("obter_usuario", created["id"])
            assert error.value.code == "NOT_FOUND"


def test_edicao_concorrente_da_playlist_entre_linguagens():
    reset("funcional")
    with ExitStack() as stack:
        first = connect(stack, "python", "rest")
        second = connect(stack, "java", "grpc")
        barrier = Barrier(2, timeout=10)

        def replace(client, name, ids):
            barrier.wait()
            return client("atualizar_playlist", 1, nome=name, musica_ids=ids)

        with ThreadPoolExecutor(max_workers=2) as pool:
            a = pool.submit(replace, first, "Python", [3, 2])
            b = pool.submit(replace, second, "Java", [2, 1])
            python_result, java_result = a.result(), b.result()
        assert (python_result["nome"], python_result["musica_ids"]) == ("Python", [3, 2])
        assert (java_result["nome"], java_result["musica_ids"]) == ("Java", [2, 1])
        final = first("obter_playlist", 1)
        assert final in (python_result, java_result)
        assert second("obter_playlist", 1) == final


def test_unicidade_concorrente_entre_linguagens():
    reset("funcional")
    with ExitStack() as stack:
        first = connect(stack, "python", "grpc")
        second = connect(stack, "java", "rest")
        email = f"audit-{uuid4().hex}@example.com"
        barrier = Barrier(2, timeout=10)

        def create(client):
            barrier.wait()
            try:
                return client("criar_usuario", nome="Concorrência", idade=0, email=email, ativo=False)
            except RemoteError as error:
                return error.code

        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(create, (first, second)))
        conflicts = [result for result in results if isinstance(result, str)]
        users = [result for result in results if isinstance(result, dict)]
        assert conflicts == ["ALREADY_EXISTS"]
        assert len(users) == 1 and users[0]["email"] == email
        assert first("remover_usuario", users[0]["id"])


def test_normalizacao_internacional_entre_linguagens():
    reset("funcional")
    with ExitStack() as stack:
        python = connect(stack, "python", "rest")
        java = connect(stack, "java", "rest")
        data = dict(nome="Ana", idade=0, ativo=False)
        created = python("criar_usuario", **data, email="Ana <ANA@faß.de>")
        try:
            assert created["email"] == "ana@faß.de"
            assert java("obter_usuario", created["id"]) == created
            with pytest.raises(RemoteError) as duplicate:
                java("criar_usuario", **data, email="ana@xn--fa-hia.de")
            assert duplicate.value.code == "ALREADY_EXISTS"
            for client in (python, java):
                with pytest.raises(RemoteError) as invalid:
                    client("criar_usuario", **data, email="ana@lab.123")
                assert invalid.value.code == "INVALID_ARGUMENT"
        finally:
            assert java("remover_usuario", created["id"])
