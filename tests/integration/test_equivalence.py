from functools import partial
import os

import pytest
from lxml import etree

from benchmark.clients import CLIENTS, PROTOCOLS, RemoteError, call, timestamp
from benchmark.targets import LANGUAGES, client_environment
from scripts.seed import FIXED_TIME, reset, synthetic_rows

pytestmark = pytest.mark.network

STAMP = timestamp(FIXED_TIME)
USERS, TRACKS, LISTS, LINKS = synthetic_rows("funcional")
USERS = [dict(row, id=id, criado_em=STAMP) for id, row in enumerate(USERS, 1)]
TRACKS = [dict(row, id=id) for id, row in enumerate(TRACKS, 1)]
LISTS = [dict(row, id=id, criada_em=STAMP, musica_ids=[id, id + 1])
         for id, row in enumerate(LISTS, 1)]
NEW_USER = dict(nome="Carla", idade=0, email="carla@example.com", ativo=False)
NEW_TRACK = dict(nome="Nova música", artista="Artista X", genero="MPB",
                 album="Álbum X", duracao_segundos=182, ano_lancamento=2026)
NEW_LIST = dict(nome="Viagem", descricao="Seleção", publica=False, usuario_id=1, musica_ids=[3, 1])
MISSING = 8_000_000_000


TARGETS = ([(language, protocol) for language in LANGUAGES for protocol in PROTOCOLS]
           if os.getenv("TEST_MULTILANG") == "1" else [("python", protocol) for protocol in PROTOCOLS])


@pytest.fixture(scope="module", params=TARGETS, ids=[
    f"{language}-{protocol}" if os.getenv("TEST_MULTILANG") == "1" else protocol
    for language, protocol in TARGETS
])
def service(request):
    reset("funcional")
    language, protocol = request.param
    with client_environment(language, protocol):
        client = CLIENTS[protocol]()
    try:
        yield partial(call, client, protocol)
    finally:
        client.close()


def rejected(service, code, name, id=None, **inputs):
    with pytest.raises(RemoteError) as error:
        service(name, id, **inputs)
    assert error.value.code == code


def erase(service, resource, id):
    assert service(f"remover_{resource}", id) is True
    rejected(service, "NOT_FOUND", f"obter_{resource}", id)


def soap_invalid_request(service, body):
    client = service.args[0]
    response = client.session.post(client.url, timeout=5, data=(
        '<soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/" '
        'xmlns:m="urn:music:service:v1"><soap:Body>' + body + '</soap:Body></soap:Envelope>'
    ).encode(), headers={"Content-Type": "text/xml; charset=utf-8"})
    assert response.status_code == 500
    assert etree.fromstring(response.content).findtext(".//faultcode").endswith("SchemaValidationError")


def test_F01_criar_usuario(service):
    new = service("criar_usuario", **dict(NEW_USER, email="  CARLA@EXAMPLE.COM "))
    try:
        assert new == {**NEW_USER, "id": new["id"], "criado_em": new["criado_em"]}
        assert new["id"] > 2 and new["criado_em"] > STAMP
        assert service("obter_usuario", new["id"]) == new
    finally:
        erase(service, "usuario", new["id"])


def test_F02_listar_usuarios(service):
    assert service("listar_usuarios") == USERS


def test_F03_obter_usuario(service):
    assert service("obter_usuario", 2) == USERS[1]


def test_F04_atualizar_usuario(service):
    new = service("criar_usuario", **NEW_USER)
    try:
        updated = service("atualizar_usuario", new["id"], nome="Carla Lima", idade=22, ativo=True)
        assert updated == dict(new, nome="Carla Lima", idade=22, ativo=True)
        assert service("obter_usuario", new["id"]) == updated
    finally:
        erase(service, "usuario", new["id"])


def test_F05_remover_usuario(service):
    erase(service, "usuario", service("criar_usuario", **NEW_USER)["id"])


def test_F06_criar_musica(service):
    new = service("criar_musica", **NEW_TRACK)
    try:
        assert new == dict(NEW_TRACK, id=new["id"]) and new["id"] > 3
        assert service("obter_musica", new["id"]) == new
    finally:
        erase(service, "musica", new["id"])


def test_F07_listar_musicas(service):
    assert service("listar_musicas") == TRACKS


def test_F08_obter_musica(service):
    assert service("obter_musica", 2) == TRACKS[1]


def test_F09_atualizar_musica(service):
    new = service("criar_musica", **NEW_TRACK)
    try:
        updated = service("atualizar_musica", new["id"], nome="Editada", duracao_segundos=200)
        assert updated == dict(new, nome="Editada", duracao_segundos=200)
        assert service("obter_musica", new["id"]) == updated
    finally:
        erase(service, "musica", new["id"])


def test_F10_remover_musica(service):
    erase(service, "musica", service("criar_musica", **NEW_TRACK)["id"])


def test_F11_criar_playlist(service):
    new = service("criar_playlist", **NEW_LIST)
    try:
        assert new == dict(NEW_LIST, id=new["id"], criada_em=new["criada_em"])
        assert new["id"] > 2 and new["criada_em"] > STAMP
        assert service("listar_musicas_playlist", new["id"]) == [TRACKS[2], TRACKS[0]]
    finally:
        erase(service, "playlist", new["id"])


def test_F12_listar_playlists(service):
    assert service("listar_playlists") == LISTS


def test_F13_obter_playlist(service):
    assert service("obter_playlist", 2) == LISTS[1]


def test_F14_atualizar_playlist(service):
    new = service("criar_playlist", **NEW_LIST)
    try:
        updated = service("atualizar_playlist", new["id"], nome="Volta", musica_ids=[2, 3])
        assert updated == dict(new, nome="Volta", musica_ids=[2, 3])
        assert service("obter_playlist", new["id"]) == updated
        assert service("listar_musicas_playlist", new["id"]) == TRACKS[1:]
    finally:
        erase(service, "playlist", new["id"])


def test_F15_remover_playlist_e_vinculos(service):
    new = service("criar_playlist", **NEW_LIST)
    erase(service, "playlist", new["id"])
    assert service("listar_playlists_musica", 3) == LISTS[1:]


def test_F16_playlists_usuario(service):
    assert service("listar_playlists_usuario", 1) == LISTS[:1]
    assert service("listar_playlists_usuario", 2) == LISTS[1:]
    new = service("criar_usuario", **NEW_USER)
    try:
        assert service("listar_playlists_usuario", new["id"]) == []
    finally:
        erase(service, "usuario", new["id"])


def test_F17_musicas_playlist(service):
    assert service("listar_musicas_playlist", 1) == TRACKS[:2]


def test_F18_playlists_musica(service):
    assert service("listar_playlists_musica", 2) == LISTS


def test_F19_id_bigint_inexistente(service):
    for name in ("obter_usuario", "listar_playlists_usuario", "listar_musicas_playlist", "listar_playlists_musica"):
        rejected(service, "NOT_FOUND", name, MISSING)


def test_F20_playlist_sem_musicas(service):
    rejected(service, "INVALID_ARGUMENT", "criar_playlist", **dict(NEW_LIST, musica_ids=[]))


def test_F21_dono_inexistente(service):
    rejected(service, "NOT_FOUND", "criar_playlist", **dict(NEW_LIST, usuario_id=MISSING))


def test_F22_excluir_usuario_vinculado(service):
    rejected(service, "FAILED_PRECONDITION", "remover_usuario", 1)
    assert service("obter_usuario", 1) == USERS[0]


def test_F23_excluir_musica_vinculada(service):
    rejected(service, "FAILED_PRECONDITION", "remover_musica", 2)
    assert service("obter_musica", 2) == TRACKS[1]


def test_F24_email_duplicado(service):
    rejected(service, "ALREADY_EXISTS", "criar_usuario", **dict(NEW_USER, email=" SEED-1@EXAMPLE.COM "))
    rejected(service, "ALREADY_EXISTS", "atualizar_usuario", 2, email="seed-1@example.com")
    assert service("obter_usuario", 2) == USERS[1]


def test_F25_campos_invalidos(service):
    rejected(service, "INVALID_ARGUMENT", "criar_usuario", **dict(NEW_USER, idade=121))
    rejected(service, "INVALID_ARGUMENT", "criar_usuario", **dict(NEW_USER, nome=" " * 3))
    rejected(service, "INVALID_ARGUMENT", "criar_usuario", **dict(NEW_USER, nome="x" * 151))
    rejected(service, "INVALID_ARGUMENT", "criar_usuario", **dict(NEW_USER, email="invalido"))
    rejected(service, "INVALID_ARGUMENT", "criar_musica", **dict(NEW_TRACK, duracao_segundos=0))
    if service.args[1] == "soap":
        soap_invalid_request(service, "<m:criarUsuario><m:dados><m:nome>Incompleto</m:nome>"
                             "</m:dados></m:criarUsuario>")
    else:
        rejected(service, "INVALID_ARGUMENT", "criar_usuario", nome="Sem demais campos")


def test_F26_ids_invalidos(service):
    for id in (0, -1):
        rejected(service, "INVALID_ARGUMENT", "obter_usuario", id)


def test_F27_musica_duplicada(service):
    rejected(service, "INVALID_ARGUMENT", "criar_playlist", **dict(NEW_LIST, musica_ids=[2, 2]))


def test_F28_atualizar_playlist_vazia(service):
    rejected(service, "INVALID_ARGUMENT", "atualizar_playlist", 1, musica_ids=[])
    assert service("obter_playlist", 1) == LISTS[0]


def test_F29_campos_nulos_e_ausentes(service):
    new = service("criar_musica", **NEW_TRACK)
    try:
        updated = service("atualizar_musica", new["id"], album=None, ano_lancamento=None)
        assert updated == dict(new, album=None, ano_lancamento=None)
        assert service("obter_musica", new["id"]) == updated
        rejected(service, "INVALID_ARGUMENT", "atualizar_musica", new["id"])
    finally:
        erase(service, "musica", new["id"])


def test_F30_booleanos_timestamps_e_dono(service):
    new = service("criar_playlist", **dict(NEW_LIST, publica=True))
    try:
        updated = service("atualizar_playlist", new["id"], publica=False, descricao=None)
        assert updated == dict(new, publica=False, descricao=None)
        if service.args[1] == "soap":
            soap_invalid_request(service, f"<m:atualizarPlaylist><m:id>{new['id']}</m:id>"
                                 "<m:dados><m:usuario_id>2</m:usuario_id></m:dados></m:atualizarPlaylist>")
        else:
            rejected(service, "INVALID_ARGUMENT", "atualizar_playlist", new["id"], usuario_id=2)
        assert service("obter_playlist", new["id"]) == updated
    finally:
        erase(service, "playlist", new["id"])


def test_F31_referencia_inexistente_e_atomicidade(service):
    rejected(service, "NOT_FOUND", "criar_playlist", **dict(NEW_LIST, musica_ids=[1, MISSING]))
    assert service("listar_playlists") == LISTS
    rejected(service, "NOT_FOUND", "atualizar_playlist", 1, nome="Não persistir", musica_ids=[3, MISSING])
    assert service("obter_playlist", 1) == LISTS[0]
    assert service("listar_musicas_playlist", 1) == TRACKS[:2]
    assert service("listar_playlists_musica", 3) == LISTS[1:]
