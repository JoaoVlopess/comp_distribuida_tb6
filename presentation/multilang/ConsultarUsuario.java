import io.grpc.ManagedChannelBuilder;
import music.v1.MusicServiceGrpc;
import music.v1.MusicServiceOuterClass.IdRequest;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;
import java.util.concurrent.TimeUnit;

class ConsultarUsuario {
    private static final Duration TIMEOUT = Duration.ofSeconds(10);

    public static void main(String[] args) throws Exception {
        if (args.length != 0 && args.length != 4) {
            throw new IllegalArgumentException("Informe os quatro destinos: REST SOAP GraphQL gRPC");
        }
        String[] urls = args.length == 0 ? new String[]{
                "http://127.0.0.1:8101/usuarios/1", "http://127.0.0.1:8103/",
                "http://127.0.0.1:8102/graphql", "127.0.0.1:50052",
        } : args;
        var http = HttpClient.newBuilder().connectTimeout(TIMEOUT).version(HttpClient.Version.HTTP_1_1).build();

        print(http, "REST", HttpRequest.newBuilder(URI.create(urls[0])).timeout(TIMEOUT).GET().build());
        var envelope = """
                <soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/"
                               xmlns:m="urn:music:service:v1">
                  <soap:Body><m:obterUsuario><m:id>1</m:id></m:obterUsuario></soap:Body>
                </soap:Envelope>
                """;
        print(http, "SOAP 1.1", HttpRequest.newBuilder(URI.create(urls[1])).timeout(TIMEOUT)
                .header("Content-Type", "text/xml; charset=utf-8")
                .POST(HttpRequest.BodyPublishers.ofString(envelope)).build());
        var query = """
                {"query":"{ usuario(id: \\"1\\") { id nome idade email ativo criadoEm } }"}
                """;
        print(http, "GraphQL", HttpRequest.newBuilder(URI.create(urls[2])).timeout(TIMEOUT)
                .header("Content-Type", "application/json")
                .POST(HttpRequest.BodyPublishers.ofString(query)).build());

        var channel = ManagedChannelBuilder.forTarget(urls[3]).usePlaintext().build();
        try {
            var request = IdRequest.newBuilder().setId(1).build();
            var usuario = MusicServiceGrpc.newBlockingStub(channel).withDeadlineAfter(10, TimeUnit.SECONDS)
                    .obterUsuario(request);
            System.out.println("gRPC\n" + usuario);
        } finally {
            channel.shutdownNow();
        }
    }

    private static void print(HttpClient client, String protocol, HttpRequest request) throws Exception {
        var response = client.send(request, HttpResponse.BodyHandlers.ofString());
        if (response.statusCode() != 200) {
            throw new IllegalStateException(protocol + " retornou HTTP " + response.statusCode());
        }
        System.out.println(protocol + "\n" + response.body());
    }
}
