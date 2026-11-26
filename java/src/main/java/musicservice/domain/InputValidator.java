package musicservice.domain;

import com.ibm.icu.text.IDNA;
import jakarta.validation.Validator;
import jakarta.validation.constraints.Email;
import org.springframework.stereotype.Component;

import java.nio.charset.StandardCharsets;
import java.text.Normalizer;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.function.Function;
import java.util.regex.Pattern;

import static musicservice.domain.DomainException.invalid;

@Component
public class InputValidator {
    private static final Pattern SPACE_EDGES = Pattern.compile("(?U)^\\s+|\\s+$");
    private static final String NAME_WORD = "[\\p{L}\\p{N}_!#$%&'*+\\-/=?^`{|}~]+";
    private static final Pattern DISPLAY_NAME =
            Pattern.compile("(?U)(?:(?:" + NAME_WORD + "\\s+)*" + NAME_WORD + "|\"[^\"]+\")?\\s*<(.+)>");
    private static final Pattern UNSAFE_EMAIL = Pattern.compile("[\\p{C}\\p{Z}]");
    private static final Pattern TLD = Pattern.compile("[a-z]$");
    private static final Set<String> RESERVED_TLDS = Set.of("arpa", "invalid", "local", "localhost", "onion", "test");
    private static final IDNA IDNA2008 = IDNA.getUTS46Instance(IDNA.USE_STD3_RULES | IDNA.CHECK_BIDI
            | IDNA.CHECK_CONTEXTJ | IDNA.CHECK_CONTEXTO | IDNA.NONTRANSITIONAL_TO_ASCII | IDNA.NONTRANSITIONAL_TO_UNICODE);
    private final Validator validator;
    private final Map<Resource, Map<String, Field>> fields;

    private record Field(Function<Object, Object> parse, boolean nullable) {
        static Field required(Function<Object, Object> parse) { return new Field(parse, false); }
        static Field optional(Function<Object, Object> parse) { return new Field(parse, true); }
    }

    private record Address(@Email String value) {}

    public InputValidator(Validator validator) {
        this.validator = validator;
        fields = Map.of(
                Resource.USUARIO, Map.of(
                        "nome", Field.required(value -> text(value, 1, 150)),
                        "idade", Field.required(value -> integer(value, 0, 120)),
                        "email", Field.required(this::email),
                        "ativo", Field.required(InputValidator::bool)),
                Resource.MUSICA, Map.of(
                        "nome", Field.required(value -> text(value, 1, 200)),
                        "artista", Field.required(value -> text(value, 1, 200)),
                        "album", Field.optional(value -> text(value, 1, 200)),
                        "genero", Field.required(value -> text(value, 1, 80)),
                        "duracao_segundos", Field.required(InputValidator::positiveInt),
                        "ano_lancamento", Field.optional(InputValidator::positiveInt)),
                Resource.PLAYLIST, Map.of(
                        "nome", Field.required(value -> text(value, 1, 150)),
                        "descricao", Field.optional(value -> text(value, 0, 500)),
                        "publica", Field.required(InputValidator::bool),
                        "usuario_id", Field.required(InputValidator::id),
                        "musica_ids", Field.required(InputValidator::musicIds)));
    }

    public Map<String, Object> validate(Operation operation, Map<String, Object> values) {
        if (!operation.hasInput()) {
            return new LinkedHashMap<>();
        }
        if (values == null) {
            throw invalid("Informe os dados da operação");
        }
        boolean create = operation.action() == Operation.Action.CREATE;
        if (!create && values.isEmpty()) {
            throw invalid("Informe ao menos um campo para atualizar");
        }
        var permitted = fields.get(operation.resource());
        if (create) {
            permitted.forEach((name, field) -> {
                if (!field.nullable() && !values.containsKey(name)) {
                    throw invalid(name + ": campo obrigatório");
                }
            });
        }
        var validated = new LinkedHashMap<String, Object>();
        values.forEach((name, value) -> {
            Field field = permitted.get(name);
            if (field == null || (!create && name.equals("usuario_id"))) {
                throw invalid(name + ": campo adicional não permitido");
            }
            if (value == null && field.nullable()) {
                validated.put(name, null);
                return;
            }
            try {
                validated.put(name, field.parse().apply(value));
            } catch (DomainException error) {
                throw invalid(name + ": " + error.getMessage());
            }
        });
        return validated;
    }

    public static long id(Object value) {
        if ((value instanceof Long || value instanceof Integer) && ((Number) value).longValue() > 0) {
            return ((Number) value).longValue();
        }
        throw invalid("ID deve ser um inteiro positivo de 64 bits");
    }

    public static long parseId(String value) {
        try {
            return id(Long.valueOf(value.strip()));
        } catch (NumberFormatException error) {
            throw invalid("ID deve ser um inteiro positivo de 64 bits");
        }
    }

    private static Object bool(Object value) {
        if (value instanceof Boolean) {
            return value;
        }
        throw invalid("deve ser booleano");
    }

    private static String text(Object value, int min, int max) {
        if (value instanceof String raw) {
            String trimmed = SPACE_EDGES.matcher(raw).replaceAll("");
            int length = trimmed.codePointCount(0, trimmed.length());
            if (length >= min && length <= max) {
                return trimmed;
            }
        }
        throw invalid("texto deve ter entre " + min + " e " + max + " caracteres");
    }

    private static int integer(Object value, int min, int max) {
        if ((value instanceof Integer || value instanceof Long)
                && ((Number) value).longValue() >= min && ((Number) value).longValue() <= max) {
            return ((Number) value).intValue();
        }
        throw invalid("deve ser inteiro entre " + min + " e " + max);
    }

    private static int positiveInt(Object value) {
        return integer(value, 1, Integer.MAX_VALUE);
    }

    private static List<Long> musicIds(Object value) {
        if (!(value instanceof List<?> items) || items.isEmpty()) {
            throw invalid("a playlist deve conter pelo menos uma música");
        }
        var ids = items.stream().map(InputValidator::id).toList();
        if (new HashSet<>(ids).size() != ids.size()) {
            throw invalid("a playlist não pode repetir músicas");
        }
        return ids;
    }

    private String email(Object value) {
        String address = text(value, 1, 2048).toLowerCase(Locale.ROOT);
        var display = DISPLAY_NAME.matcher(address);
        if (display.matches()) {
            address = SPACE_EDGES.matcher(display.group(1)).replaceAll("");
        }
        int at = address.lastIndexOf('@');
        if (at < 1 || at == address.length() - 1 || address.getBytes(StandardCharsets.UTF_8).length > 254
                || UNSAFE_EMAIL.matcher(address).find()) {
            throw invalid("e-mail inválido");
        }
        String local = Normalizer.normalize(address.substring(0, at), Normalizer.Form.NFC);
        var asciiInfo = new IDNA.Info();
        String domain = IDNA2008.nameToASCII(address.substring(at + 1), new StringBuilder(), asciiInfo).toString();
        int lastDot = domain.lastIndexOf('.');
        String asciiAddress = local + "@" + domain;
        if (asciiInfo.hasErrors() || lastDot < 0 || !TLD.matcher(domain).find()
                || RESERVED_TLDS.contains(domain.substring(lastDot + 1))
                || asciiAddress.getBytes(StandardCharsets.UTF_8).length > 254
                || local.startsWith("\"") || local.contains("..")
                || !validator.validate(new Address(asciiAddress)).isEmpty()) {
            throw invalid("e-mail inválido");
        }
        var unicodeInfo = new IDNA.Info();
        return local + "@" + IDNA2008.nameToUnicode(domain, new StringBuilder(), unicodeInfo);
    }
}
