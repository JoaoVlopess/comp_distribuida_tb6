package musicservice.adapters.rest;

import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import musicservice.domain.Operation;
import musicservice.service.MusicService;
import org.springframework.context.annotation.Profile;
import org.springframework.core.io.Resource;
import org.springframework.core.io.ClassPathResource;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;

import java.util.Map;

import static musicservice.domain.DomainException.invalid;
import static musicservice.domain.InputValidator.parseId;
import static musicservice.domain.Operation.*;

@RestController
@Profile("rest")
class RestApi {
    private final MusicService service;
    private final ObjectMapper json;

    RestApi(MusicService service, ObjectMapper json) {
        this.service = service;
        this.json = json;
    }

    @GetMapping(value = "/openapi.json", produces = "application/json")
    Resource openApi() {
        return new ClassPathResource("contracts/openapi.json");
    }

    @PostMapping("/usuarios")
    @ResponseStatus(HttpStatus.CREATED)
    Object criarUsuario(@RequestBody JsonNode body) { return write(CRIAR_USUARIO, null, body); }

    @GetMapping("/usuarios")
    Object listarUsuarios() { return service.invoke(LISTAR_USUARIOS, null, null); }

    @GetMapping("/usuarios/{id}")
    Object obterUsuario(@PathVariable String id) { return read(OBTER_USUARIO, id); }

    @PutMapping("/usuarios/{id}")
    Object atualizarUsuario(@PathVariable String id, @RequestBody JsonNode body) {
        return write(ATUALIZAR_USUARIO, id, body);
    }

    @DeleteMapping("/usuarios/{id}")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    void removerUsuario(@PathVariable String id) { read(REMOVER_USUARIO, id); }

    @PostMapping("/musicas")
    @ResponseStatus(HttpStatus.CREATED)
    Object criarMusica(@RequestBody JsonNode body) { return write(CRIAR_MUSICA, null, body); }

    @GetMapping("/musicas")
    Object listarMusicas() { return service.invoke(LISTAR_MUSICAS, null, null); }

    @GetMapping("/musicas/{id}")
    Object obterMusica(@PathVariable String id) { return read(OBTER_MUSICA, id); }

    @PutMapping("/musicas/{id}")
    Object atualizarMusica(@PathVariable String id, @RequestBody JsonNode body) {
        return write(ATUALIZAR_MUSICA, id, body);
    }

    @DeleteMapping("/musicas/{id}")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    void removerMusica(@PathVariable String id) { read(REMOVER_MUSICA, id); }

    @PostMapping("/playlists")
    @ResponseStatus(HttpStatus.CREATED)
    Object criarPlaylist(@RequestBody JsonNode body) { return write(CRIAR_PLAYLIST, null, body); }

    @GetMapping("/playlists")
    Object listarPlaylists() { return service.invoke(LISTAR_PLAYLISTS, null, null); }

    @GetMapping("/playlists/{id}")
    Object obterPlaylist(@PathVariable String id) { return read(OBTER_PLAYLIST, id); }

    @PutMapping("/playlists/{id}")
    Object atualizarPlaylist(@PathVariable String id, @RequestBody JsonNode body) {
        return write(ATUALIZAR_PLAYLIST, id, body);
    }

    @DeleteMapping("/playlists/{id}")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    void removerPlaylist(@PathVariable String id) { read(REMOVER_PLAYLIST, id); }

    @GetMapping("/usuarios/{id}/playlists")
    Object listarPlaylistsUsuario(@PathVariable String id) { return read(LISTAR_PLAYLISTS_USUARIO, id); }

    @GetMapping("/playlists/{id}/musicas")
    Object listarMusicasPlaylist(@PathVariable String id) { return read(LISTAR_MUSICAS_PLAYLIST, id); }

    @GetMapping("/musicas/{id}/playlists")
    Object listarPlaylistsMusica(@PathVariable String id) { return read(LISTAR_PLAYLISTS_MUSICA, id); }

    private Object read(Operation operation, String id) {
        return service.invoke(operation, parseId(id), null);
    }

    private Object write(Operation operation, String id, JsonNode body) {
        if (!body.isObject()) {
            throw invalid("Os dados devem ser um objeto JSON");
        }
        Map<String, Object> input = json.convertValue(body, new TypeReference<>() {});
        return service.invoke(operation, operation.hasId() ? parseId(id) : null, input);
    }
}
