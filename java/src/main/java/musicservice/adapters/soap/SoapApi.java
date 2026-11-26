package musicservice.adapters.soap;

import musicservice.domain.Operation;
import musicservice.domain.Resource;
import musicservice.service.MusicService;
import org.springframework.context.annotation.Profile;
import org.springframework.ws.server.endpoint.annotation.Endpoint;
import org.springframework.ws.server.endpoint.annotation.PayloadRoot;
import org.springframework.ws.server.endpoint.annotation.RequestPayload;
import org.springframework.ws.server.endpoint.annotation.ResponsePayload;
import org.w3c.dom.Element;
import org.xml.sax.SAXException;

import javax.xml.XMLConstants;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Locale;

import static musicservice.adapters.soap.SoapContract.*;
import static musicservice.domain.Operation.*;

@Endpoint
@Profile("soap")
class SoapApi {
    private static final Map<Resource, List<String>> OUTPUTS = Map.of(
            Resource.USUARIO, List.of("id", "nome", "idade", "email", "ativo", "criado_em"),
            Resource.MUSICA, List.of("id", "nome", "artista", "album", "genero", "duracao_segundos", "ano_lancamento"),
            Resource.PLAYLIST, List.of("id", "nome", "descricao", "publica", "usuario_id", "musica_ids", "criada_em"));

    private final MusicService service;
    private final SoapContract contract;

    SoapApi(MusicService service, SoapContract contract) {
        this.service = service;
        this.contract = contract;
    }

    @PayloadRoot(namespace = NS, localPart = "criarUsuario")
    @ResponsePayload
    Element criarUsuario(@RequestPayload Element payload) throws SAXException {
        return invoke(CRIAR_USUARIO, "criarUsuario", payload);
    }

    @PayloadRoot(namespace = NS, localPart = "listarUsuarios")
    @ResponsePayload
    Element listarUsuarios(@RequestPayload Element payload) throws SAXException {
        return invoke(LISTAR_USUARIOS, "listarUsuarios", payload);
    }

    @PayloadRoot(namespace = NS, localPart = "obterUsuario")
    @ResponsePayload
    Element obterUsuario(@RequestPayload Element payload) throws SAXException {
        return invoke(OBTER_USUARIO, "obterUsuario", payload);
    }

    @PayloadRoot(namespace = NS, localPart = "atualizarUsuario")
    @ResponsePayload
    Element atualizarUsuario(@RequestPayload Element payload) throws SAXException {
        return invoke(ATUALIZAR_USUARIO, "atualizarUsuario", payload);
    }

    @PayloadRoot(namespace = NS, localPart = "removerUsuario")
    @ResponsePayload
    Element removerUsuario(@RequestPayload Element payload) throws SAXException {
        return invoke(REMOVER_USUARIO, "removerUsuario", payload);
    }

    @PayloadRoot(namespace = NS, localPart = "criarMusica")
    @ResponsePayload
    Element criarMusica(@RequestPayload Element payload) throws SAXException {
        return invoke(CRIAR_MUSICA, "criarMusica", payload);
    }

    @PayloadRoot(namespace = NS, localPart = "listarMusicas")
    @ResponsePayload
    Element listarMusicas(@RequestPayload Element payload) throws SAXException {
        return invoke(LISTAR_MUSICAS, "listarMusicas", payload);
    }

    @PayloadRoot(namespace = NS, localPart = "obterMusica")
    @ResponsePayload
    Element obterMusica(@RequestPayload Element payload) throws SAXException {
        return invoke(OBTER_MUSICA, "obterMusica", payload);
    }

    @PayloadRoot(namespace = NS, localPart = "atualizarMusica")
    @ResponsePayload
    Element atualizarMusica(@RequestPayload Element payload) throws SAXException {
        return invoke(ATUALIZAR_MUSICA, "atualizarMusica", payload);
    }

    @PayloadRoot(namespace = NS, localPart = "removerMusica")
    @ResponsePayload
    Element removerMusica(@RequestPayload Element payload) throws SAXException {
        return invoke(REMOVER_MUSICA, "removerMusica", payload);
    }

    @PayloadRoot(namespace = NS, localPart = "criarPlaylist")
    @ResponsePayload
    Element criarPlaylist(@RequestPayload Element payload) throws SAXException {
        return invoke(CRIAR_PLAYLIST, "criarPlaylist", payload);
    }

    @PayloadRoot(namespace = NS, localPart = "listarPlaylists")
    @ResponsePayload
    Element listarPlaylists(@RequestPayload Element payload) throws SAXException {
        return invoke(LISTAR_PLAYLISTS, "listarPlaylists", payload);
    }

    @PayloadRoot(namespace = NS, localPart = "obterPlaylist")
    @ResponsePayload
    Element obterPlaylist(@RequestPayload Element payload) throws SAXException {
        return invoke(OBTER_PLAYLIST, "obterPlaylist", payload);
    }

    @PayloadRoot(namespace = NS, localPart = "atualizarPlaylist")
    @ResponsePayload
    Element atualizarPlaylist(@RequestPayload Element payload) throws SAXException {
        return invoke(ATUALIZAR_PLAYLIST, "atualizarPlaylist", payload);
    }

    @PayloadRoot(namespace = NS, localPart = "removerPlaylist")
    @ResponsePayload
    Element removerPlaylist(@RequestPayload Element payload) throws SAXException {
        return invoke(REMOVER_PLAYLIST, "removerPlaylist", payload);
    }

    @PayloadRoot(namespace = NS, localPart = "listarPlaylistsUsuario")
    @ResponsePayload
    Element listarPlaylistsUsuario(@RequestPayload Element payload) throws SAXException {
        return invoke(LISTAR_PLAYLISTS_USUARIO, "listarPlaylistsUsuario", payload);
    }

    @PayloadRoot(namespace = NS, localPart = "listarMusicasPlaylist")
    @ResponsePayload
    Element listarMusicasPlaylist(@RequestPayload Element payload) throws SAXException {
        return invoke(LISTAR_MUSICAS_PLAYLIST, "listarMusicasPlaylist", payload);
    }

    @PayloadRoot(namespace = NS, localPart = "listarPlaylistsMusica")
    @ResponsePayload
    Element listarPlaylistsMusica(@RequestPayload Element payload) throws SAXException {
        return invoke(LISTAR_PLAYLISTS_MUSICA, "listarPlaylistsMusica", payload);
    }

    private Element invoke(Operation operation, String method, Element payload) throws SAXException {
        contract.validate(payload);
        Long id = null;
        Map<String, Object> input = null;
        for (Element element : children(payload)) {
            if ("id".equals(element.getLocalName())) {
                id = Long.valueOf(element.getTextContent().trim());
            } else {
                input = new LinkedHashMap<>();
                for (Element field : children(element)) {
                    input.put(field.getLocalName(), value(field));
                }
            }
        }
        var result = service.invoke(operation, id, input);
        var doc = document();
        var root = doc.createElementNS(NS, "m:" + method + "Response");
        root.setAttributeNS(XMLConstants.XMLNS_ATTRIBUTE_NS_URI, "xmlns:m", NS);
        doc.appendChild(root);
        var output = append(root, "resultado");
        if (result instanceof Boolean bool) {
            output.setTextContent(bool.toString());
        } else if (result instanceof List<?> rows) {
            var singular = operation.resource().singular();
            String type = singular.substring(0, 1).toUpperCase(Locale.ROOT) + singular.substring(1);
            for (Object row : rows) {
                write(append(output, type), operation.resource(), (Map<?, ?>) row);
            }
        } else {
            write(output, operation.resource(), (Map<?, ?>) result);
        }
        return root;
    }

    private static Object value(Element field) {
        String nil = field.getAttributeNS(XMLConstants.W3C_XML_SCHEMA_INSTANCE_NS_URI, "nil").trim();
        if ("true".equals(nil) || "1".equals(nil)) {
            return null;
        }
        return switch (field.getLocalName()) {
            case "ativo", "publica" -> {
                String text = field.getTextContent().trim();
                yield "true".equals(text) || "1".equals(text);
            }
            case "idade", "duracao_segundos", "ano_lancamento" -> Integer.valueOf(field.getTextContent().trim());
            case "usuario_id" -> Long.valueOf(field.getTextContent().trim());
            case "musica_ids" -> children(field).stream().map(id -> Long.valueOf(id.getTextContent().trim())).toList();
            default -> field.getTextContent();
        };
    }

    private static void write(Element parent, Resource resource, Map<?, ?> row) {
        for (String name : OUTPUTS.get(resource)) {
            Object value = row.get(name);
            if (value == null) {
                continue;
            }
            var element = append(parent, name);
            if (value instanceof List<?> ids) {
                ids.forEach(id -> append(element, "long").setTextContent(id.toString()));
            } else {
                element.setTextContent(value.toString());
            }
        }
    }
}
