package musicservice.adapters.graphql;

import graphql.GraphQLContext;
import graphql.GraphQLError;
import graphql.GraphqlErrorBuilder;
import graphql.schema.Coercing;
import graphql.schema.DataFetchingEnvironment;
import graphql.schema.GraphQLScalarType;
import graphql.schema.PropertyDataFetcher;
import musicservice.domain.DomainException;
import musicservice.domain.Operation;
import musicservice.service.MusicService;
import org.slf4j.LoggerFactory;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.context.annotation.Profile;
import org.springframework.graphql.execution.DataFetcherExceptionResolver;
import org.springframework.graphql.execution.DataFetcherExceptionResolverAdapter;
import org.springframework.graphql.execution.RuntimeWiringConfigurer;

import java.time.Instant;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

import static musicservice.domain.InputValidator.parseId;

@Configuration(proxyBeanMethods = false)
@Profile("graphql")
class GraphqlApi {
    @Bean
    RuntimeWiringConfigurer operations(MusicService service) {
        return builder -> {
            for (Operation operation : Operation.values()) {
                builder.type(operation.reads() ? "Query" : "Mutation",
                        type -> type.dataFetcher(operation.graphql(), environment -> {
                            Long id = operation.hasId() ? parseId(environment.getArgument("id")) : null;
                            return service.invoke(operation, id, input(environment.getArgument("input")));
                        }));
            }
            builder.type("Usuario", type -> type.dataFetcher("criadoEm", PropertyDataFetcher.fetching("criado_em")));
            builder.type("Musica", type -> type
                    .dataFetcher("duracaoSegundos", PropertyDataFetcher.fetching("duracao_segundos"))
                    .dataFetcher("anoLancamento", PropertyDataFetcher.fetching("ano_lancamento")));
            builder.type("Playlist", type -> type
                    .dataFetcher("criadaEm", PropertyDataFetcher.fetching("criada_em"))
                    .dataFetcher("usuarioId", PropertyDataFetcher.fetching("usuario_id"))
                    .dataFetcher("musicaIds", PropertyDataFetcher.fetching("musica_ids")));
            builder.scalar(GraphQLScalarType.newScalar().name("DateTime")
                    .coercing(new Coercing<Instant, String>() {
                        @Override
                        public String serialize(Object value, GraphQLContext context, Locale locale) {
                            return ((Instant) value).toString();
                        }
                    }).build());
        };
    }

    private Map<String, Object> input(Map<String, Object> fields) {
        if (fields == null) {
            return null;
        }
        var converted = new LinkedHashMap<String, Object>();
        fields.forEach((name, value) -> {
            switch (name) {
                case "usuarioId" -> converted.put("usuario_id", value == null ? null : parseId((String) value));
                case "musicaIds" -> converted.put("musica_ids", value == null ? null
                        : ((List<?>) value).stream().map(item -> parseId((String) item)).toList());
                case "duracaoSegundos" -> converted.put("duracao_segundos", value);
                case "anoLancamento" -> converted.put("ano_lancamento", value);
                default -> converted.put(name, value);
            }
        });
        return converted;
    }

    @Bean
    DataFetcherExceptionResolver domainErrors() {
        return new DataFetcherExceptionResolverAdapter() {
            @Override
            protected GraphQLError resolveToSingleError(Throwable error, DataFetchingEnvironment environment) {
                if (error instanceof DomainException domain) {
                    return GraphqlErrorBuilder.newError(environment).message(domain.getMessage())
                            .extensions(Map.of("code", domain.code().name())).build();
                }
                LoggerFactory.getLogger(GraphqlApi.class).error("Falha GraphQL", error);
                return GraphqlErrorBuilder.newError(environment).message("Erro interno")
                        .extensions(Map.of("code", "INTERNAL")).build();
            }
        };
    }
}
