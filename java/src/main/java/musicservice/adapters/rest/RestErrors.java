package musicservice.adapters.rest;

import musicservice.domain.DomainException;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.context.annotation.Profile;
import org.springframework.http.ResponseEntity;
import org.springframework.http.converter.HttpMessageNotReadableException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;

import java.util.Map;

@RestControllerAdvice(assignableTypes = RestApi.class)
@Profile("rest")
class RestErrors {
    private static final Logger log = LoggerFactory.getLogger(RestErrors.class);

    @ExceptionHandler(DomainException.class)
    ResponseEntity<Map<String, String>> domain(DomainException error) {
        int status = switch (error.code()) {
            case INVALID_ARGUMENT -> 422;
            case NOT_FOUND -> 404;
            case ALREADY_EXISTS, FAILED_PRECONDITION -> 409;
            case INTERNAL -> 500;
        };
        return response(status, error.code().name(), error.getMessage());
    }

    @ExceptionHandler(HttpMessageNotReadableException.class)
    ResponseEntity<Map<String, String>> malformed() {
        return response(422, "INVALID_ARGUMENT", "Dados JSON ausentes ou inválidos");
    }

    @ExceptionHandler(Exception.class)
    ResponseEntity<Map<String, String>> internal(Exception error) {
        log.error("Falha REST", error);
        return response(500, "INTERNAL", "Erro interno");
    }

    private ResponseEntity<Map<String, String>> response(int status, String code, String message) {
        return ResponseEntity.status(status).body(Map.of("code", code, "message", message));
    }
}
