package musicservice.service;

import jakarta.validation.Validation;
import musicservice.domain.DomainException;
import musicservice.domain.InputValidator;
import musicservice.domain.Operation;
import musicservice.repository.MusicRepository;
import org.junit.jupiter.api.condition.EnabledIfEnvironmentVariable;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.EnumSource;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.jdbc.datasource.DataSourceTransactionManager;
import org.springframework.jdbc.datasource.DriverManagerDataSource;
import org.springframework.transaction.TransactionDefinition;
import org.springframework.transaction.support.TransactionTemplate;

import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicBoolean;

import static musicservice.domain.Operation.*;
import static org.junit.jupiter.api.Assertions.*;

@EnabledIfEnvironmentVariable(named = "TEST_POSTGRES_URL", matches = "jdbc:postgresql:.*")
class PlaylistSnapshotTest {
    @ParameterizedTest
    @EnumSource(value = Operation.class, names = {"OBTER_PLAYLIST", "LISTAR_MUSICAS_PLAYLIST"})
    void preservesSnapshotAfterConcurrentDelete(Operation operation) {
        var source = new DriverManagerDataSource(System.getenv("TEST_POSTGRES_URL"),
                System.getenv().getOrDefault("POSTGRES_USER", "music"),
                System.getenv().getOrDefault("POSTGRES_PASSWORD", "music_local"));
        var manager = new DataSourceTransactionManager(source);
        var writer = new TransactionTemplate(manager);
        writer.setPropagationBehavior(TransactionDefinition.PROPAGATION_REQUIRES_NEW);
        var deleted = new AtomicBoolean();
        var jdbc = new NamedParameterJdbcTemplate(source) {
            @Override
            public List<Map<String, Object>> queryForList(String sql, Map<String, ?> params) {
                var rows = super.queryForList(sql, params);
                // The first SELECT has completed. Commit a deletion on another connection before the next SELECT.
                if (sql.matches("SELECT (?:\\*|id) FROM playlists WHERE id = :id")
                        && !rows.isEmpty() && deleted.compareAndSet(false, true)) {
                    writer.executeWithoutResult(status -> assertEquals(1, new JdbcTemplate(source)
                            .update("DELETE FROM playlists WHERE id = ?", params.get("id"))));
                }
                return rows;
            }
        };
        try (var factory = Validation.buildDefaultValidatorFactory()) {
            var validator = new InputValidator(factory.getValidator());
            var regular = new MusicService(new MusicRepository(new NamedParameterJdbcTemplate(source)), validator, manager);
            var audited = new MusicService(new MusicRepository(jdbc), validator, manager);
            Long owner = id(regular.invoke(CRIAR_USUARIO, null, Map.of("nome", "Auditoria", "idade", 22,
                    "email", "audit-" + UUID.randomUUID() + "@example.com", "ativo", false)));
            Long song = id(regular.invoke(CRIAR_MUSICA, null,
                    Map.of("nome", "Faixa", "artista", "Artista", "genero", "MPB", "duracao_segundos", 210)));
            Long playlist = id(regular.invoke(CRIAR_PLAYLIST, null,
                    Map.of("nome", "Instantâneo", "publica", false, "usuario_id", owner, "musica_ids", List.of(song))));
            try {
                Object snapshot = audited.invoke(operation, playlist, null);
                assertTrue(deleted.get());
                if (operation == OBTER_PLAYLIST) {
                    assertEquals(List.of(song), ((Map<?, ?>) snapshot).get("musica_ids"));
                } else {
                    assertEquals(List.of(song), ((List<?>) snapshot).stream().map(PlaylistSnapshotTest::id).toList());
                }
                assertEquals(DomainException.Code.NOT_FOUND,
                        assertThrows(DomainException.class, () -> regular.invoke(OBTER_PLAYLIST, playlist, null)).code());
            } finally {
                if (!deleted.get()) {
                    regular.invoke(REMOVER_PLAYLIST, playlist, null);
                }
                regular.invoke(REMOVER_MUSICA, song, null);
                regular.invoke(REMOVER_USUARIO, owner, null);
            }
        }
    }

    private static Long id(Object reply) {
        return (Long) ((Map<?, ?>) reply).get("id");
    }
}
