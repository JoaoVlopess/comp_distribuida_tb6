package musicservice.repository;

import musicservice.domain.DomainException;
import musicservice.domain.Operation;
import musicservice.domain.Resource;
import org.springframework.jdbc.core.namedparam.MapSqlParameterSource;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.stereotype.Repository;

import java.sql.Timestamp;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeSet;
import java.util.stream.Collectors;

import static musicservice.domain.DomainException.Code.NOT_FOUND;
import static musicservice.domain.DomainException.missing;

@Repository
public class MusicRepository {
    private static final int LINK_BATCH_SIZE = 500;
    private final NamedParameterJdbcTemplate jdbc;

    public MusicRepository(NamedParameterJdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    public Map<String, Object> get(Resource resource, long id) {
        var rows = jdbc.queryForList("SELECT * FROM " + resource.table() + " WHERE id = :id", Map.of("id", id));
        if (rows.isEmpty()) {
            throw missing(resource, id);
        }
        return hydrate(resource, rows).getFirst();
    }

    public void require(Resource resource, long id, boolean lock) {
        String sql = "SELECT id FROM " + resource.table() + " WHERE id = :id" + (lock ? " FOR UPDATE" : "");
        if (jdbc.queryForList(sql, Map.of("id", id)).isEmpty()) {
            throw missing(resource, id);
        }
    }

    public List<Map<String, Object>> list(Resource resource) {
        return hydrate(resource, jdbc.queryForList("SELECT * FROM " + resource.table() + " ORDER BY id", Map.of()));
    }

    public List<Map<String, Object>> related(Operation operation, long id) {
        require(operation.parent(), id, false);
        String sql = switch (operation.parent()) {
            case USUARIO -> "SELECT * FROM playlists WHERE usuario_id = :id ORDER BY id";
            case PLAYLIST -> """
                    SELECT m.* FROM musicas m JOIN playlist_musicas v ON v.musica_id = m.id
                    WHERE v.playlist_id = :id ORDER BY v.posicao
                    """;
            case MUSICA -> """
                    SELECT p.* FROM playlists p JOIN playlist_musicas v ON v.playlist_id = p.id
                    WHERE v.musica_id = :id ORDER BY p.id
                    """;
        };
        return hydrate(operation.resource(), jdbc.queryForList(sql, Map.of("id", id)));
    }

    public Map<String, Object> insert(Resource resource, Map<String, Object> values) {
        String columns = String.join(", ", values.keySet());
        String parameters = values.keySet().stream().map(key -> ":" + key).collect(Collectors.joining(", "));
        return jdbc.queryForMap("INSERT INTO " + resource.table() + " (" + columns + ") VALUES ("
                + parameters + ") RETURNING *", values);
    }

    public Map<String, Object> update(Resource resource, long id, Map<String, Object> values) {
        if (values.isEmpty()) {
            return jdbc.queryForMap("SELECT * FROM " + resource.table() + " WHERE id = :id", Map.of("id", id));
        }
        String assignments = values.keySet().stream().map(key -> key + " = :" + key).collect(Collectors.joining(", "));
        return jdbc.queryForMap("UPDATE " + resource.table() + " SET " + assignments + " WHERE id = :id RETURNING *",
                new MapSqlParameterSource(values).addValue("id", id));
    }

    public void remove(Resource resource, long id) {
        if (jdbc.update("DELETE FROM " + resource.table() + " WHERE id = :id", Map.of("id", id)) == 0) {
            throw missing(resource, id);
        }
    }

    public void replaceLinks(long playlistId, List<Long> ids) {
        var missing = new TreeSet<>(ids);
        for (int first = 0; first < ids.size(); first += LINK_BATCH_SIZE) {
            var batch = ids.subList(first, Math.min(ids.size(), first + LINK_BATCH_SIZE));
            missing.removeAll(jdbc.queryForList("SELECT id FROM musicas WHERE id IN (:ids)", Map.of("ids", batch), Long.class));
        }
        if (!missing.isEmpty()) {
            throw new DomainException(NOT_FOUND, "Músicas inexistentes: " + missing);
        }
        jdbc.update("DELETE FROM playlist_musicas WHERE playlist_id = :id", Map.of("id", playlistId));
        var parameters = new MapSqlParameterSource[ids.size()];
        for (int position = 0; position < ids.size(); position++) {
            parameters[position] = new MapSqlParameterSource()
                    .addValue("playlistId", playlistId).addValue("musicaId", ids.get(position)).addValue("position", position);
        }
        jdbc.batchUpdate("""
                INSERT INTO playlist_musicas (playlist_id, musica_id, posicao)
                VALUES (:playlistId, :musicaId, :position)
                """, parameters);
    }

    public Map<String, Object> output(Resource resource, Map<String, Object> row) {
        return hydrate(resource, List.of(row)).getFirst();
    }

    private List<Map<String, Object>> hydrate(Resource resource, List<Map<String, Object>> rows) {
        String timestamp = switch (resource) {
            case USUARIO -> "criado_em";
            case PLAYLIST -> "criada_em";
            case MUSICA -> null;
        };
        if (timestamp != null) {
            rows.forEach(row -> row.computeIfPresent(timestamp, (name, value) -> ((Timestamp) value).toInstant()));
        }
        if (resource == Resource.PLAYLIST) {
            loadLinks(rows);
        }
        return rows;
    }

    private void loadLinks(List<Map<String, Object>> rows) {
        var links = new LinkedHashMap<Long, List<Long>>();
        for (var row : rows) {
            var ids = new ArrayList<Long>();
            links.put((Long) row.get("id"), ids);
            row.put("musica_ids", ids);
        }
        var ids = new ArrayList<>(links.keySet());
        for (int first = 0; first < ids.size(); first += LINK_BATCH_SIZE) {
            var batch = ids.subList(first, Math.min(ids.size(), first + LINK_BATCH_SIZE));
            jdbc.query("""
                    SELECT playlist_id, musica_id FROM playlist_musicas
                    WHERE playlist_id IN (:ids) ORDER BY playlist_id, posicao
                    """, Map.of("ids", batch), rs -> {
                links.get(rs.getLong("playlist_id")).add(rs.getLong("musica_id"));
            });
        }
    }
}
