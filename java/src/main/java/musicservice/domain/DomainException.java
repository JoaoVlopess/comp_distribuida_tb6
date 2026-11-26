package musicservice.domain;

public class DomainException extends RuntimeException {
    public enum Code { INVALID_ARGUMENT, NOT_FOUND, ALREADY_EXISTS, FAILED_PRECONDITION, INTERNAL }

    private final Code code;

    public DomainException(Code code, String message) {
        super(message);
        this.code = code;
    }

    public Code code() {
        return code;
    }

    public static DomainException invalid(String message) {
        return new DomainException(Code.INVALID_ARGUMENT, message);
    }

    public static DomainException missing(Resource resource, long id) {
        return new DomainException(Code.NOT_FOUND, resource.singular() + " " + id + " inexistente");
    }
}
