package musicservice.domain;

import static musicservice.domain.Operation.Action.*;
import static musicservice.domain.Resource.*;

public enum Operation {
    CRIAR_USUARIO(CREATE, USUARIO, "criarUsuario"),
    LISTAR_USUARIOS(LIST, USUARIO, "usuarios"),
    OBTER_USUARIO(GET, USUARIO, "usuario"),
    ATUALIZAR_USUARIO(UPDATE, USUARIO, "atualizarUsuario"),
    REMOVER_USUARIO(DELETE, USUARIO, "removerUsuario"),
    CRIAR_MUSICA(CREATE, MUSICA, "criarMusica"),
    LISTAR_MUSICAS(LIST, MUSICA, "musicas"),
    OBTER_MUSICA(GET, MUSICA, "musica"),
    ATUALIZAR_MUSICA(UPDATE, MUSICA, "atualizarMusica"),
    REMOVER_MUSICA(DELETE, MUSICA, "removerMusica"),
    CRIAR_PLAYLIST(CREATE, PLAYLIST, "criarPlaylist"),
    LISTAR_PLAYLISTS(LIST, PLAYLIST, "playlists"),
    OBTER_PLAYLIST(GET, PLAYLIST, "playlist"),
    ATUALIZAR_PLAYLIST(UPDATE, PLAYLIST, "atualizarPlaylist"),
    REMOVER_PLAYLIST(DELETE, PLAYLIST, "removerPlaylist"),
    LISTAR_PLAYLISTS_USUARIO(RELATED, PLAYLIST, "playlistsDoUsuario", USUARIO),
    LISTAR_MUSICAS_PLAYLIST(RELATED, MUSICA, "musicasDaPlaylist", PLAYLIST),
    LISTAR_PLAYLISTS_MUSICA(RELATED, PLAYLIST, "playlistsDaMusica", MUSICA);

    public enum Action { CREATE, LIST, GET, UPDATE, DELETE, RELATED }

    private final Action action;
    private final Resource resource;
    private final String graphql;
    private final Resource parent;

    Operation(Action action, Resource resource, String graphql) {
        this(action, resource, graphql, null);
    }

    Operation(Action action, Resource resource, String graphql, Resource parent) {
        this.action = action;
        this.resource = resource;
        this.graphql = graphql;
        this.parent = parent;
    }

    public Action action() { return action; }
    public Resource resource() { return resource; }
    public Resource parent() { return parent; }
    public String graphql() { return graphql; }
    public boolean hasId() { return action != CREATE && action != LIST; }
    public boolean hasInput() { return action == CREATE || action == UPDATE; }
    public boolean reads() { return action == LIST || action == RELATED || action == GET; }
    public boolean collection() { return action == LIST || action == RELATED; }
}
