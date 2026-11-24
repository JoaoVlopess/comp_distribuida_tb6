from sqlalchemy import delete, insert, select
from sqlalchemy.orm import lazyload

from app.contract import MUSICA, PLAYLIST, USUARIO
from app.errors import DomainError
from app.models import Playlist, PlaylistMusica


class Repository:
    def __init__(self, session):
        self.session = session

    def get(self, resource, id, *, lock=False, include_links=True):
        query = select(resource.model).where(resource.model.id == id)
        if resource == PLAYLIST and not include_links:
            query = query.options(lazyload(Playlist.vinculos))
        if lock:
            query = query.with_for_update()
        entity = self.session.scalar(query)
        if entity is None:
            raise DomainError("NOT_FOUND", f"{resource.singular} {id} inexistente")
        return entity

    def list(self, resource):
        return self.session.scalars(select(resource.model).order_by(resource.model.id)).all()

    def add(self, resource, values):
        entity = resource.model(**values)
        self.session.add(entity)
        self.session.flush()
        return entity

    def remove(self, resource, id):
        table = resource.model
        result = self.session.execute(delete(table).where(table.id == id))
        if result.rowcount == 0:
            raise DomainError("NOT_FOUND", f"{resource.singular} {id} inexistente")

    def validate_musicas(self, ids):
        found = set(self.session.scalars(select(MUSICA.model.id).where(MUSICA.model.id.in_(ids))))
        if missing := set(ids) - found:
            raise DomainError("NOT_FOUND", f"Músicas inexistentes: {sorted(missing)}")

    def replace_links(self, playlist, ids):
        self.validate_musicas(ids)
        self.session.execute(delete(PlaylistMusica).where(PlaylistMusica.playlist_id == playlist.id))
        self.session.execute(insert(PlaylistMusica), [
            {"playlist_id": playlist.id, "musica_id": id, "posicao": position}
            for position, id in enumerate(ids)
        ])
        self.session.expire(playlist, ["vinculos"])

    def related(self, operation, id):
        self.get(operation.parent, id, include_links=False)
        if operation.parent == USUARIO:
            query = select(Playlist).where(Playlist.usuario_id == id).order_by(Playlist.id)
        elif operation.parent == PLAYLIST:
            query = (
                select(MUSICA.model).join(PlaylistMusica)
                .where(PlaylistMusica.playlist_id == id).order_by(PlaylistMusica.posicao)
            )
        else:
            query = (
                select(Playlist).join(PlaylistMusica)
                .where(PlaylistMusica.musica_id == id).order_by(Playlist.id)
            )
        return self.session.scalars(query).all()
