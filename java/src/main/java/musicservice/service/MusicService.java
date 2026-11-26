package musicservice.service;

import musicservice.domain.DomainException;
import musicservice.domain.InputValidator;
import musicservice.domain.Operation;
import musicservice.domain.Resource;
import musicservice.repository.MusicRepository;
import org.postgresql.util.PSQLException;
import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.stereotype.Service;
import org.springframework.transaction.PlatformTransactionManager;
import org.springframework.transaction.TransactionDefinition;
import org.springframework.transaction.support.TransactionTemplate;

import java.util.List;
import java.util.Map;

import static musicservice.domain.DomainException.Code.*;

@Service
public class MusicService {
    private final MusicRepository repository;
    private final InputValidator validator;
    private final TransactionTemplate reads;
    private final TransactionTemplate writes;

    public MusicService(MusicRepository repository, InputValidator validator, PlatformTransactionManager manager) {
        this.repository = repository;
        this.validator = validator;
        reads = new TransactionTemplate(manager);
        reads.setIsolationLevel(TransactionDefinition.ISOLATION_REPEATABLE_READ);
        reads.setReadOnly(true);
        writes = new TransactionTemplate(manager);
        writes.setIsolationLevel(TransactionDefinition.ISOLATION_READ_COMMITTED);
    }

    public Object invoke(Operation operation, Long id, Map<String, Object> input) {
        long key = operation.hasId() ? InputValidator.id(id) : 0;
        var values = validator.validate(operation, input);
        var transaction = operation.reads() ? reads : writes;
        try {
            return transaction.execute(status -> execute(operation, key, values));
        } catch (DataIntegrityViolationException error) {
            throw translate(operation, error);
        }
    }

    private Object execute(Operation operation, long id, Map<String, Object> values) {
        var resource = operation.resource();
        return switch (operation.action()) {
            case LIST -> repository.list(resource);
            case RELATED -> repository.related(operation, id);
            case GET -> repository.get(resource, id);
            case DELETE -> {
                repository.remove(resource, id);
                yield true;
            }
            case CREATE, UPDATE -> save(operation, id, values);
        };
    }

    private Map<String, Object> save(Operation operation, long id, Map<String, Object> values) {
        var resource = operation.resource();
        @SuppressWarnings("unchecked")
        List<Long> links = (List<Long>) values.remove("musica_ids");
        Map<String, Object> row;
        if (operation.action() == Operation.Action.CREATE) {
            if (resource == Resource.PLAYLIST) {
                repository.require(Resource.USUARIO, (Long) values.get("usuario_id"), false);
            }
            row = repository.insert(resource, values);
        } else {
            repository.require(resource, id, true);
            row = repository.update(resource, id, values);
        }
        if (links != null) {
            repository.replaceLinks((Long) row.get("id"), links);
        }
        return repository.output(resource, row);
    }

    private RuntimeException translate(Operation operation, DataIntegrityViolationException error) {
        // JDBC batch failures may wrap the PostgreSQL exception.
        Throwable cause = error;
        while (cause != null) {
            if (cause instanceof PSQLException sql && sql.getServerErrorMessage() != null) {
                String constraint = sql.getServerErrorMessage().getConstraint();
                if ("uq_usuario_email".equals(constraint)) {
                    return new DomainException(ALREADY_EXISTS, "E-mail já cadastrado");
                }
                if ("fk_playlist_usuario".equals(constraint) || "fk_vinculo_musica".equals(constraint)) {
                    if (operation.action() == Operation.Action.DELETE) {
                        return new DomainException(FAILED_PRECONDITION, "Recurso vinculado a uma playlist");
                    }
                    return new DomainException(NOT_FOUND, "Referência removida durante a operação");
                }
            }
            cause = cause.getCause();
        }
        return error;
    }
}
