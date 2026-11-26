package musicservice.domain;

public enum Resource {
    USUARIO("usuario", "usuarios"),
    MUSICA("musica", "musicas"),
    PLAYLIST("playlist", "playlists");

    private final String singular;
    private final String table;

    Resource(String singular, String table) {
        this.singular = singular;
        this.table = table;
    }

    public String singular() {
        return singular;
    }

    public String table() {
        return table;
    }
}
