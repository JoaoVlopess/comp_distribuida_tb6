package musicservice.domain;

import jakarta.validation.Validation;
import jakarta.validation.ValidatorFactory;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.Test;

import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

import static musicservice.domain.Operation.*;
import static org.junit.jupiter.api.Assertions.*;

class InputValidatorTest {
    private static final ValidatorFactory FACTORY = Validation.buildDefaultValidatorFactory();
    private final InputValidator validator = new InputValidator(FACTORY.getValidator());

    @AfterAll
    static void close() {
        FACTORY.close();
    }

    @Test
    void contractHasEighteenOperations() {
        assertEquals(18, Operation.values().length);
        assertEquals(9, Arrays.stream(Operation.values()).filter(Operation::reads).count());
    }

    @Test
    void normalizesEmailAndPreservesFalseAndZero() {
        var item = validator.validate(CRIAR_USUARIO,
                Map.of("nome", " Carla ", "idade", 0, "email", " CARLA@EXAMPLE.COM ", "ativo", false));
        assertEquals(Map.of("nome", "Carla", "idade", 0, "email", "carla@example.com", "ativo", false), item);
    }

    @Test
    void normalizesInternationalDomainsUsingTheirCanonicalUnicodeForm() {
        assertEquals("ana@faß.de", validator.validate(ATUALIZAR_USUARIO, Map.of("email", "Ana <ANA@faß.de>")).get("email"));
        assertEquals("ana@faß.de", validator.validate(ATUALIZAR_USUARIO, Map.of("email", "ana@xn--fa-hia.de")).get("email"));
        assertEquals("ana@lab.example", validator.validate(ATUALIZAR_USUARIO, Map.of("email", "ana@lab.example")).get("email"));
        assertThrows(DomainException.class, () -> validator.validate(ATUALIZAR_USUARIO, Map.of("email", "ana@lab.123")));
    }

    @Test
    void distinguishesNullAbsenceAndFalse() {
        var request = new HashMap<String, Object>();
        request.put("descricao", null);
        request.put("publica", false);
        var fields = validator.validate(ATUALIZAR_PLAYLIST, request);
        assertTrue(fields.containsKey("descricao"));
        assertNull(fields.get("descricao"));
        assertFalse(fields.containsKey("musica_ids"));
        assertEquals(false, fields.get("publica"));
    }

    @Test
    void rejectsMissingWrongAndImmutableFields() {
        assertThrows(DomainException.class, () -> validator.validate(CRIAR_USUARIO, Map.of("nome", "Ana")));
        assertThrows(DomainException.class, () -> validator.validate(ATUALIZAR_USUARIO, Map.of("ativo", 0)));
        assertThrows(DomainException.class, () -> validator.validate(ATUALIZAR_USUARIO, Map.of("email", "a@localhost")));
        assertThrows(DomainException.class, () -> validator.validate(ATUALIZAR_USUARIO, Map.of("idade", 121)));
        assertThrows(DomainException.class, () -> validator.validate(ATUALIZAR_PLAYLIST, Map.of("usuario_id", 1)));
        assertThrows(DomainException.class, () -> validator.validate(ATUALIZAR_PLAYLIST, Map.of()));
    }

    @Test
    void requiresNonemptyUniqueOrderedIds() {
        for (List<?> invalid : List.of(List.of(), List.of(1L, 1L), List.of(1, -1), List.of(1, "2"))) {
            assertThrows(DomainException.class, () -> validator.validate(ATUALIZAR_PLAYLIST, Map.of("musica_ids", invalid)));
        }
        assertEquals(List.of(Long.MAX_VALUE, 1L), validator.validate(ATUALIZAR_PLAYLIST,
                Map.of("musica_ids", List.of(Long.MAX_VALUE, 1))).get("musica_ids"));
    }
}
