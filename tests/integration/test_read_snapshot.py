"""Regressões de consistência entre comandos SQL na mesma consulta de domínio."""
from uuid import uuid4

import pytest
from sqlalchemy import delete, event

from app.contract import BY_NAME
from app.database import engine
from app.errors import DomainError
from app.models import Playlist
from app.service import invoke

pytestmark = pytest.mark.network


@pytest.mark.parametrize("operation", ["obter_playlist", "listar_musicas_playlist"])
def test_playlist_read_survives_committed_deletion_after_first_select(operation):
    owner = invoke(BY_NAME["criar_usuario"], inputs={
        "nome": "Auditoria", "idade": 22, "email": f"audit-{uuid4().hex}@example.com", "ativo": True,
    })
    song = invoke(BY_NAME["criar_musica"], inputs={
        "nome": "Faixa de auditoria", "artista": "Artista", "genero": "MPB", "duracao_segundos": 210,
    })
    playlist = invoke(BY_NAME["criar_playlist"], inputs={
        "nome": "Instantâneo", "publica": False, "usuario_id": owner.id, "musica_ids": [song.id],
    })
    deleted = False

    def delete_between_reads(conn, cursor, statement, parameters, context, executemany):
        nonlocal deleted
        if deleted or not (statement.startswith("SELECT") and "FROM playlists" in statement):
            return
        deleted = True
        with engine.begin() as writer:
            writer.execute(delete(Playlist).where(Playlist.id == playlist.id))

    try:
        event.listen(engine, "after_cursor_execute", delete_between_reads)
        try:
            reply = invoke(BY_NAME[operation], playlist.id)
        finally:
            event.remove(engine, "after_cursor_execute", delete_between_reads)
        assert deleted
        if operation == "obter_playlist":
            assert reply.musica_ids == [song.id]
        else:
            assert [item.id for item in reply] == [song.id]
        with pytest.raises(DomainError, match="inexistente"):
            invoke(BY_NAME["obter_playlist"], playlist.id)
    finally:
        if not deleted:
            invoke(BY_NAME["remover_playlist"], playlist.id)
        invoke(BY_NAME["remover_musica"], song.id)
        invoke(BY_NAME["remover_usuario"], owner.id)
