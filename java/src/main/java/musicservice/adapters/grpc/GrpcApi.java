package musicservice.adapters.grpc;

import com.google.protobuf.Empty;
import com.google.protobuf.Message;
import com.google.protobuf.Timestamp;
import io.grpc.Status;
import io.grpc.stub.StreamObserver;
import music.v1.MusicServiceGrpc;
import music.v1.MusicServiceOuterClass.*;
import musicservice.domain.DomainException;
import musicservice.domain.Operation;
import musicservice.service.MusicService;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Component;

import java.time.Instant;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

import static musicservice.domain.Operation.*;

@Component
@Profile("grpc")
class GrpcApi extends MusicServiceGrpc.MusicServiceImplBase {
    private static final Logger log = LoggerFactory.getLogger(GrpcApi.class);
    private final MusicService service;

    GrpcApi(MusicService service) {
        this.service = service;
    }

    @Override
    public void criarUsuario(CriarUsuarioRequest request, StreamObserver<Usuario> observer) {
        invoke(CRIAR_USUARIO, request, Usuario.newBuilder(), observer);
    }

    @Override
    public void listarUsuarios(Empty request, StreamObserver<ListaUsuarios> observer) {
        invoke(LISTAR_USUARIOS, request, ListaUsuarios.newBuilder(), observer);
    }

    @Override
    public void obterUsuario(IdRequest request, StreamObserver<Usuario> observer) {
        invoke(OBTER_USUARIO, request, Usuario.newBuilder(), observer);
    }

    @Override
    public void atualizarUsuario(AtualizarUsuarioRequest request, StreamObserver<Usuario> observer) {
        invoke(ATUALIZAR_USUARIO, request, Usuario.newBuilder(), observer);
    }

    @Override
    public void removerUsuario(IdRequest request, StreamObserver<Confirmacao> observer) {
        invoke(REMOVER_USUARIO, request, Confirmacao.newBuilder(), observer);
    }

    @Override
    public void criarMusica(CriarMusicaRequest request, StreamObserver<Musica> observer) {
        invoke(CRIAR_MUSICA, request, Musica.newBuilder(), observer);
    }

    @Override
    public void listarMusicas(Empty request, StreamObserver<ListaMusicas> observer) {
        invoke(LISTAR_MUSICAS, request, ListaMusicas.newBuilder(), observer);
    }

    @Override
    public void obterMusica(IdRequest request, StreamObserver<Musica> observer) {
        invoke(OBTER_MUSICA, request, Musica.newBuilder(), observer);
    }

    @Override
    public void atualizarMusica(AtualizarMusicaRequest request, StreamObserver<Musica> observer) {
        invoke(ATUALIZAR_MUSICA, request, Musica.newBuilder(), observer);
    }

    @Override
    public void removerMusica(IdRequest request, StreamObserver<Confirmacao> observer) {
        invoke(REMOVER_MUSICA, request, Confirmacao.newBuilder(), observer);
    }

    @Override
    public void criarPlaylist(CriarPlaylistRequest request, StreamObserver<Playlist> observer) {
        invoke(CRIAR_PLAYLIST, request, Playlist.newBuilder(), observer);
    }

    @Override
    public void listarPlaylists(Empty request, StreamObserver<ListaPlaylists> observer) {
        invoke(LISTAR_PLAYLISTS, request, ListaPlaylists.newBuilder(), observer);
    }

    @Override
    public void obterPlaylist(IdRequest request, StreamObserver<Playlist> observer) {
        invoke(OBTER_PLAYLIST, request, Playlist.newBuilder(), observer);
    }

    @Override
    public void atualizarPlaylist(AtualizarPlaylistRequest request, StreamObserver<Playlist> observer) {
        invoke(ATUALIZAR_PLAYLIST, request, Playlist.newBuilder(), observer);
    }

    @Override
    public void removerPlaylist(IdRequest request, StreamObserver<Confirmacao> observer) {
        invoke(REMOVER_PLAYLIST, request, Confirmacao.newBuilder(), observer);
    }

    @Override
    public void listarPlaylistsUsuario(IdRequest request, StreamObserver<ListaPlaylists> observer) {
        invoke(LISTAR_PLAYLISTS_USUARIO, request, ListaPlaylists.newBuilder(), observer);
    }

    @Override
    public void listarMusicasPlaylist(IdRequest request, StreamObserver<ListaMusicas> observer) {
        invoke(LISTAR_MUSICAS_PLAYLIST, request, ListaMusicas.newBuilder(), observer);
    }

    @Override
    public void listarPlaylistsMusica(IdRequest request, StreamObserver<ListaPlaylists> observer) {
        invoke(LISTAR_PLAYLISTS_MUSICA, request, ListaPlaylists.newBuilder(), observer);
    }

    private <T extends Message> void invoke(Operation op, Message request, Message.Builder response,
                                             StreamObserver<T> observer) {
        try {
            Long id = null;
            if (op.hasId()) {
                var field = request.getDescriptorForType().findFieldByName("id");
                if (request.hasField(field)) {
                    id = (Long) request.getField(field);
                }
            }
            var fields = op.hasInput() ? input((Message) request.getField(
                    request.getDescriptorForType().findFieldByName("dados"))) : null;
            Object result = service.invoke(op, id, fields);
            if (op.collection()) {
                var items = response.getDescriptorForType().findFieldByName("items");
                for (Object row : (List<?>) result) {
                    response.addRepeatedField(items, output(response.newBuilderForField(items), (Map<?, ?>) row));
                }
            } else if (op.action() == Operation.Action.DELETE) {
                response.setField(response.getDescriptorForType().findFieldByName("ok"), result);
            } else {
                output(response, (Map<?, ?>) result);
            }
            @SuppressWarnings("unchecked")
            T reply = (T) response.build();
            observer.onNext(reply);
            observer.onCompleted();
        } catch (DomainException error) {
            observer.onError(Status.Code.valueOf(error.code().name()).toStatus()
                    .withDescription(error.getMessage()).asRuntimeException());
        } catch (Exception error) {
            log.error("Falha no RPC {}", op, error);
            observer.onError(Status.INTERNAL.withDescription("Erro interno").asRuntimeException());
        }
    }

    private static Map<String, Object> input(Message message) {
        var values = new LinkedHashMap<String, Object>();
        message.getAllFields().forEach((field, value) -> {
            String name = field.getName();
            if (name.endsWith("_nulo")) {
                values.put(name.substring(0, name.length() - "_nulo".length()), null);
            } else {
                values.put(name, value instanceof IdsMusicas ids ? ids.getIdsList() : value);
            }
        });
        return values;
    }

    private static Message output(Message.Builder builder, Map<?, ?> row) {
        for (var field : builder.getDescriptorForType().getFields()) {
            Object value = row.get(field.getName());
            if (value instanceof Instant time) {
                value = Timestamp.newBuilder().setSeconds(time.getEpochSecond()).setNanos(time.getNano()).build();
            }
            if (value != null) {
                builder.setField(field, value);
            }
        }
        return builder.build();
    }
}
