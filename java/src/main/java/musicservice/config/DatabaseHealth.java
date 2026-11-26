package musicservice.config;

import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Component;

@Component
public class DatabaseHealth {
    private final JdbcTemplate jdbc;

    public DatabaseHealth(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    public void check() {
        jdbc.queryForList("SELECT 1 FROM usuarios LIMIT 1");
    }
}
