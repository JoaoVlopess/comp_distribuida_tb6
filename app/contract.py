from dataclasses import dataclass

from app import models, schemas


@dataclass(frozen=True)
class Resource:
    singular: str
    plural: str
    model: type
    create: type
    update: type
    output: type


USUARIO = Resource("usuario", "usuarios", models.Usuario, schemas.UsuarioCriar,
                   schemas.UsuarioAtualizar, schemas.UsuarioOut)
MUSICA = Resource("musica", "musicas", models.Musica, schemas.MusicaCriar,
                  schemas.MusicaAtualizar, schemas.MusicaOut)
PLAYLIST = Resource("playlist", "playlists", models.Playlist, schemas.PlaylistCriar,
                    schemas.PlaylistAtualizar, schemas.PlaylistOut)


@dataclass(frozen=True)
class Operation:
    name: str
    action: str
    resource: Resource
    method: str
    path: str
    graphql: str
    parent: Resource | None = None

    @property
    def camel(self):
        first, *rest = self.name.split("_")
        return first + "".join(part.title() for part in rest)

    @property
    def rpc(self):
        return self.camel[0].upper() + self.camel[1:]

    @property
    def has_id(self):
        return "{id}" in self.path

    @property
    def input(self):
        return {"criar": self.resource.create, "atualizar": self.resource.update}.get(self.action)

    @property
    def collection(self):
        return self.action in {"listar", "relacao"}


def crud(resource):
    s, p = resource.singular, resource.plural
    return (
        Operation(f"criar_{s}", "criar", resource, "POST", f"/{p}", f"criar{s.title()}"),
        Operation(f"listar_{p}", "listar", resource, "GET", f"/{p}", p),
        Operation(f"obter_{s}", "obter", resource, "GET", f"/{p}/{{id}}", s),
        Operation(f"atualizar_{s}", "atualizar", resource, "PUT", f"/{p}/{{id}}", f"atualizar{s.title()}"),
        Operation(f"remover_{s}", "remover", resource, "DELETE", f"/{p}/{{id}}", f"remover{s.title()}"),
    )


OPERATIONS = (
    *crud(USUARIO), *crud(MUSICA), *crud(PLAYLIST),
    Operation("listar_playlists_usuario", "relacao", PLAYLIST, "GET",
              "/usuarios/{id}/playlists", "playlistsDoUsuario", USUARIO),
    Operation("listar_musicas_playlist", "relacao", MUSICA, "GET",
              "/playlists/{id}/musicas", "musicasDaPlaylist", PLAYLIST),
    Operation("listar_playlists_musica", "relacao", PLAYLIST, "GET",
              "/musicas/{id}/playlists", "playlistsDaMusica", MUSICA),
)
BY_NAME = {operation.name: operation for operation in OPERATIONS}
