"""Renderiza o overview de nove páginas e o guia de defesa a partir da evidência."""
import argparse
import json
from pathlib import Path
import re
from xml.sax.saxutils import escape

import matplotlib
from PIL import Image as Raster
from reportlab.graphics.shapes import Drawing, Line, Rect, String
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from presentation.multilang.prepare_evidence import fmt

INK = colors.HexColor("#0B1020")
BLUE = colors.HexColor("#134F9D")
MUTED = colors.HexColor("#415475")
PAPER = colors.HexColor("#F3F7FF")
LINE = colors.HexColor("#CBD9EB")
CYAN = colors.HexColor("#00D9FF")
TTF = Path(matplotlib.get_data_path()) / "fonts/ttf"
pdfmetrics.registerFont(TTFont("Music", str(TTF / "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont("MusicBold", str(TTF / "DejaVuSans-Bold.ttf")))
pdfmetrics.registerFontFamily("Music", normal="Music", bold="MusicBold")

TITLE = "Trabalho 6 — Comparação de tecnologias de invocação remota em Python e Java"
WIDTH = A4[0] - 92
STYLES = {
    "title": ParagraphStyle("Title", fontName="MusicBold", fontSize=23, leading=29, textColor=INK, spaceAfter=16),
    "head": ParagraphStyle("Head", fontName="MusicBold", fontSize=13, leading=19, textColor=BLUE, spaceBefore=14, spaceAfter=6),
    "body": ParagraphStyle("Body", fontName="Music", fontSize=11, leading=17, textColor=INK, spaceAfter=11),
    "meta": ParagraphStyle("Meta", fontName="MusicBold", fontSize=9, leading=14, textColor=BLUE, spaceAfter=10),
    "caption": ParagraphStyle("Caption", fontName="Music", fontSize=8, leading=11, textColor=MUTED, spaceAfter=10),
    "cell": ParagraphStyle("Cell", fontName="Music", fontSize=8.3, leading=11.3, textColor=INK),
    "white": ParagraphStyle("White", fontName="MusicBold", fontSize=8.3, leading=11.3, textColor=colors.white),
    "cover": ParagraphStyle("Cover", fontName="MusicBold", fontSize=29, leading=37, textColor=PAPER, spaceAfter=19),
    "cover_text": ParagraphStyle("Cover text", fontName="Music", fontSize=12, leading=19, textColor=PAPER, spaceAfter=13),
    "cover_meta": ParagraphStyle("Cover meta", fontName="MusicBold", fontSize=10, leading=16, textColor=CYAN, spaceAfter=14),
}

IMPLEMENTATIONS = [
    ("REST", "FastAPI · 8001", "Spring Web · 8101", "GET /usuarios/1"),
    ("SOAP 1.1", "Spyne · 8003", "Spring-WS · 8103", "obterUsuario(id=1)"),
    ("GraphQL", "Strawberry · 8002", "Spring for GraphQL · 8102", "usuario(id: \"1\")"),
    ("gRPC", "grpcio · 50051", "grpc-java · 50052", "ObterUsuario"),
]


def p(value, style="body"):
    return Paragraph(escape(value).replace("\n", "<br/>"), STYLES[style])


def grid(header, rows, widths):
    cells = [[p(column, "white") for column in header]]
    cells.extend([p(str(column), "cell") for column in row] for row in rows)
    table = Table(cells, colWidths=widths, repeatRows=1, hAlign="LEFT")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), INK),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, PAPER]),
        ("LINEBELOW", (0, 0), (-1, -1), .3, LINE),
        ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return table


def chart(evidence, metric, note):
    path = evidence["charts"].get(metric)
    if not path:
        return [p("Métrica sem amostras consolidadas.", "caption")]
    with Raster.open(path) as raster:
        ratio = raster.height / raster.width
    return [Image(path, width=WIDTH, height=WIDTH * ratio), p(note, "caption")]


def sections(items):
    return [flow for label, detail in items for flow in (p(label, "head"), p(detail))]


def page(title, content):
    return [p(title, "title"), *content]


def architecture():
    graph = Drawing(WIDTH - 12, 164)
    rows = [
        (111, 122, 269, "Locust e clientes Python", INK, PAPER),
        (0, 70, 232, "Python • domínio e SQLAlchemy", BLUE, PAPER),
        (260, 70, 231, "Java • domínio e Spring JDBC", colors.HexColor("#155C58"), PAPER),
        (111, 18, 269, "PostgreSQL 17.11", INK, PAPER),
    ]
    for x, y, width, label, fill, foreground in rows:
        graph.add(Rect(x, y, width, 34, fillColor=fill, strokeColor=None))
        graph.add(String(x + width / 2, y + 13, label, textAnchor="middle", fontName="MusicBold",
                         fontSize=9.3, fillColor=foreground))
    for x, top, base in ((117, 122, 104), (375, 122, 104), (117, 70, 52), (375, 70, 52)):
        graph.add(Line(x, top, x, base, strokeColor=BLUE))
    return graph


def compare_table(evidence, subset=None):
    rows = [row for row in evidence["pairs"] if subset is None or row[0] == subset]
    if not rows:
        return p("Nenhum par consolidado para esta seleção.")
    return grid(["Cen.", "Protocolo", "VUs", "P50 ms", "P95 ms", "Sucessos/s", "MiB"],
                rows, [47, 68, 34, 91, 91, 88, WIDTH - 419])


def count_line(evidence):
    return (f"{evidence['coverage']} · {evidence['completed']}/{evidence['planned']} rodadas · "
            f"{fmt(evidence['total'], 0)} tentativas · {fmt(evidence['successes'], 0)} sucessos · "
            f"{fmt(evidence['failures'], 0)} falhas ({fmt(evidence['failure_rate'], 3)}%) · "
            f"{fmt(evidence['timeouts'], 0)} timeouts")


def cover(evidence, subtitle):
    return [
        Spacer(1, 62), p("UNIVERSIDADE DE FORTALEZA · COMPUTAÇÃO DISTRIBUÍDA", "cover_meta"),
        p(TITLE, "cover"), p(subtitle.upper() + " / VERSÃO MULTILÍNGUE", "cover_meta"),
        p("Prof. Nabor C. Mendonça · Equipe a confirmar", "cover_text"),
        Spacer(1, 25),
        p("Python e Java implementam o mesmo serviço de músicas, playlists e usuários. "
          "Quatro transportes por linguagem entregam 144 exposições das 18 operações.", "cover_text"),
        p(count_line(evidence), "cover_text"),
        p(f"Identificador da campanha {evidence['id']}", "cover_meta"),
    ]


def overview(evidence):
    return [
        cover(evidence, "Overview"),
        page("Onde fica cada implementação", [
            grid(["Tecnologia", "Python", "Java", "Exemplo"], IMPLEMENTATIONS, [75, 118, 167, WIDTH - 360]),
            *sections([
                ("Servidores Python", "app/adapters/ tem rest.py, soap.py, graphql.py e grpc_api.py. "
                 "main.py inicia o adaptador selecionado."),
                ("Servidores Java", "java/src/main/java/musicservice/adapters/ tem rest, soap, graphql e grpc. "
                 "Um perfil Spring ou o perfil Netty identifica o processo."),
                ("Como os clientes escolhem o destino", "benchmark/targets.py identifica nomes e portas internos. "
                 "benchmark/run_benchmarks.py::run_round repassa o destino ao Locust. .env.example mostra portas publicadas."),
            ]),
        ]),
        page("Arquitetura e banco", [architecture(), *sections([
            ("Duas pilhas independentes", "Os clientes Locust e pytest invocam o servidor selecionado. "
             "Cada adaptador chama o núcleo de domínio da própria linguagem e consulta o mesmo PostgreSQL."),
            ("Acesso ao PostgreSQL", "app/database.py usa SQLAlchemy e psycopg. MusicRepository.java usa Spring JDBC, "
             "HikariCP e pgJDBC. O schema de app/models.py é aplicado pelo seed. Java tem DDL automático desativado."),
            ("Modelo relacional", "Usuário 1:N Playlist. Playlist N:M Música. playlist_musicas guarda o ID dos dois "
             "lados e a posição, com integridade referencial, ordenação e unicidade."),
            ("Instantâneo por leitura", "O serviço inicia REPEATABLE READ e usa um snapshot entre a leitura do pai e "
             "as leituras de associações. A alteração da playlist bloqueia a linha e confirma tudo em uma transação."),
        ])]),
        page("Contratos e equivalência", sections([
            ("REST / SOAP", "results/validation/openapi.json documenta a API REST. O WSDL em results/validation/music.wsdl "
             "tem 18 operações SOAP 1.1, namespace urn:music:service:v1 e tipos XSD."),
            ("GraphQL / gRPC", "app/adapters/graphql.py e java/src/main/resources/graphql/music.graphqls definem "
             "nove queries e nove mutations. protos/music_service.proto gera os stubs das duas linguagens."),
            ("Representações", "JSON, XML, GraphQL e Protobuf representam presença de formas próprias. "
             "O cliente normaliza atributos, listas, UTC e códigos semânticos. False e zero permanecem valores explícitos."),
            ("Banco e regras", "O usuário proprietário é imutável. Músicas associadas são distintas. Apagar playlist remove "
             "associações em cascata. Apagar recursos vinculados gera FAILED_PRECONDITION."),
        ])),
        page("CPU, memória e banco", sections([
            ("Onde configurar os limites", "compose.yaml::x-service e x-java-service fixam 1 vCPU e 512 MiB por API. "
             "O serviço db e o gerador tools têm 2 vCPU e 1.024 MiB cada."),
            ("Concorrência e pool", "SERVER_THREADS e DB_POOL_SIZE valem 16 nas oito APIs. O banco tem 100 conexões máximas. "
             "O benchmark mantém uma API em execução por rodada."),
            ("Limite da JVM", "JAVA_TOOL_OPTIONS anuncia um processador. Serial GC, heap inicial de 10% e máximo de 50% "
             "da memória do contêiner. O log de GC fica nos dados brutos."),
            ("Onde configurar o banco", "compose.yaml::db e .env.example. scripts/seed.py define massa principal, índice, "
             "pontos de conferência e semente 602026."),
        ])),
        page("Usuários e janela de medição", sections([
            ("Onde configurar usuários e cenários", "benchmark/multilang_campaign.py::make_plan define 10, 50 e 100 usuários "
             "e as operações C1 usuários, C2 músicas da playlist e C3 novo usuário."),
            ("Tempo e conexões", "O aquecimento de 15 s inclui rampa. A janela oficial dura 45 s, a espera por usuário é 50 ms "
             "e o timeout é 10 s. Consulte benchmark/clients.py::TIMEOUT e benchmark/common.py::run. "
             "Sessões HTTP e canais gRPC persistem por usuário."),
            ("Reset e instrumentação", "Restaure a mesma massa antes da rodada. Observe CPU e memória de API, banco e gerador. "
             "Reconcilie inserções de C3 com successful requests e o banco em writes.json."),
            ("Campanha histórica", "A campanha Python de 36 rodadas, 224.276 tentativas e 403 timeouts antecede a correção "
             "de snapshot. A expansão escreve no diretório results/multilang."),
        ])),
        page("Testes e rastreabilidade", sections([
            ("Onde ficam os testes", "tests/integration/test_equivalence.py tem os 31 casos executados por interface. "
             "test_multilang.py compara leituras e escrita cruzada, concorrência de playlists e unicidade."),
            ("Regressão de concorrência Java", "java/src/test/java/musicservice/service/PlaylistSnapshotTest.java "
             "exclui playlist após o primeiro SELECT em uma segunda conexão. Os vínculos continuam visíveis no snapshot."),
            ("Onde ficam os CSVs", "results/multilang contém plan.csv, processed/rounds.csv, processed/paired.csv, "
             "manifestos e auditoria independente. O diretório validation tem testes e a matriz funcional."),
            ("Onde ficam os gráficos", "charts/geral, charts/python e charts/java, além de charts/protocolo-* por campanha."),
        ])),
        page("Comportamento observado", [
            p(count_line(evidence), "meta"), *chart(evidence, "success_rps", "Vazão de respostas validadas por cenário e carga."),
            *chart(evidence, "failure_pct", "Percentual de tentativas com falha por rodada."),
            *[p(entry, "caption") for entry in evidence["leaders"][:6]],
        ]),
        page("SOAP, aquecimento e limitações", [
            *[p(entry) for entry in evidence["soap"]],
            *[p(entry, "caption") for entry in evidence["soap_telemetry"]],
            *sections([
                ("Inicialização", "Prontidão mediana. " + ", ".join(f"{name} {value} s" for name, value in evidence["startups"].items())
                 + ". Startup separado da janela de latência."),
                ("Interpretação", "A mesma carga, massa e instrumento permitem comparar as pilhas. "
                 "Framework, threads de I/O, driver, serializador, JIT e caches influenciam. "
                 "Uma repetição por célula não mede variabilidade entre rodadas."),
                ("Reprodução", "docs/multilang/reproducao.md. O relatório de análise, a auditoria e as amostras identificam os dados citados."),
            ]),
        ]),
        page("O que o professor pode perguntar", sections([
            ("A segunda linguagem é requisito?", "Cada conjunto de quatro APIs usa uma única linguagem, conforme o "
             "enunciado. A implementação Java amplia o estudo para duas pilhas com o mesmo contrato funcional."),
            ("O que é obrigatório no serviço?", "CRUD de usuários, músicas e playlists, incluindo cinco consultas "
             "de listagem e relação. Cada playlist válida pertence a um usuário e referencia pelo menos uma música."),
            ("Por que um PostgreSQL e um Locust?", "Schema, massa, gerador e critérios de resposta são compartilhados. "
             "Assim é possível trocar a API sem trocar a fonte de dados nem a instrumentação do cliente."),
            ("Por que SOAP falhou nas duas linguagens?", "A mesma listagem de 1.000 usuários, a cota de uma CPU "
             "e o timeout de leitura de 10 s permaneceram. Fila, CPU e GC ajudam a investigar a pressão na API."),
            ("Qual pilha teve melhor desempenho?", "Informe operação, usuários e métrica. A maior vazão de sucesso "
             "observada foi " + evidence["extrema"]["success_rps"] + ". Cada célula foi executada uma vez."),
            ("O que consta da entrega formal?", "O enunciado pede teoria das quatro tecnologias, código em uma "
             "mesma linguagem, análise crítica, gráficos e equipe identificada em slides compartilhados."),
        ])),
    ]


def questions():
    source = Path("presentation/multilang/defesa.md").read_text(encoding="utf-8")
    entries = []
    for section in re.split(r"(?m)^### ", source)[1:]:
        heading, _, body = section.partition("\n")
        fields = re.findall(r"(?m)^- \*\*([^*]+)\*\* (.+)$", body)
        entries.append((heading, [(label, value.replace("`", "")) for label, value in fields]))
    if len(entries) < 30 or any(not {"Resposta oral", "Fundamentação", "Código"} <= {key for key, _ in fields}
                               for _, fields in entries):
        raise ValueError("Cada pergunta de defesa exige resposta, fundamentação e código.")
    return entries


TECHNICAL_PAGES = [
    ("REST e SOAP", [
        ("REST · HTTP/JSON", "Python registra as rotas com endpoint(operation) e add_api_route. Java usa "
         "RestApi com @GetMapping ou @PostMapping. RestErrors e os handlers de FastAPI traduzem "
         "falhas de domínio para status HTTP. O Java publica o OpenAPI capturado em results/validation/openapi.json."),
        ("SOAP 1.1 · XML / WSDL / XSD", "Spyne monta tipos com xml_type e endpoints com endpoint. "
         "present_values distingue campos ausentes de xsi:nil. SoapContract.java carrega a captura do WSDL, "
         "troca o endereço e fornece o XSD. SoapApi.invoke valida o payload, chama MusicService e escreve a resposta. "
         "SoapConfiguration.soapFaults mapeia falhas de entrada e domínio."),
        ("Análise crítica", "REST facilita chamadas manuais e navegação por recurso. O WSDL oferece contrato explícito "
         "e interoperabilidade. O trabalho da pilha XML inclui envelope, validação, materialização e serialização."),
    ]),
    ("GraphQL e gRPC", [
        ("GraphQL · projeção com schema", "Strawberry constrói queries e mutations com root_type e resolver. "
         "O resolver delega domínio síncrono ao thread pool. No Java, GraphqlApi.operations registra os data fetchers "
         "do schema music.graphqls. A seleção de atributos é a mesma nas duas pilhas."),
        ("gRPC · contrato binário", "protos/music_service.proto descreve 18 RPCs unários. generate_proto.py "
         "gera os stubs Python e o POM gera os Java. O Python instala as operações em MusicServiceServicer "
         "por setattr. GrpcApi.invoke traduz presença, valores e erros para mensagens e status gRPC."),
        ("Análise crítica", "A projeção GraphQL pode reduzir o que chega ao cliente. Avaliar a consulta "
         "e resolver campos acrescenta trabalho. gRPC usa mensagens Protobuf compactas e stubs tipados. "
         "A depuração exige ferramentas que interpretem o protocolo e as mensagens."),
    ]),
    ("Domínio, validações e transações", [
        ("Python", "service.invoke valida ID e dados com Pydantic, então abre Session ou ReadSession. "
         "execute distingue listagem, relação, consulta, exclusão e escrita. Repository utiliza ORM e "
         "preserva ordem por ID ou posição. IntegrityError usa o nome da restrição do PostgreSQL."),
        ("Java", "MusicService.invoke escolhe TransactionTemplate de leitura ou escrita. InputValidator.validate "
         "confere presença, limites, e-mail e vínculos. MusicRepository usa NamedParameterJdbcTemplate e "
         "converte registros em mapas. Consultas de vínculos são agrupadas em lotes de até 500 playlists."),
        ("Concorrência", "REPEATABLE READ preserva o snapshot nas leituras com múltiplos comandos. Na escrita, "
         "SELECT FOR UPDATE trava a linha em alteração. Vínculos e entidade confirmam na mesma transação. "
         "O banco impõe FKs e unicidade entre processos Python e Java."),
    ]),
    ("Orquestração, reset e telemetria", [
        ("Planejamento", "multilang_campaign.make_plan sorteia pares de mesma tecnologia, cenário e carga. "
         "run_round restaura a massa antes de cada API, mede a prontidão, inicia o Locust e amostra os contêineres."),
        ("Classificação", "benchmark.common registra início e tempo da chamada até decodificar a resposta. "
         "Workload.validate decide sucesso. A janela é definida pelo início da tentativa, com drenagem "
         "de requisições pendentes após os 45 s."),
        ("Verificação", "complete.json preserva a rodada. O manifesto registra SHA-256 das fontes e dos resultados. "
         "multilang_analysis consolida métricas. audit_multilang reconta eventos e usa biblioteca padrão "
         "para comparar quantis, contagens, bytes, CPU, memória, massa, índices, erros e CSV pareado."),
    ]),
]


def defense(evidence):
    pages = overview(evidence)[:7]
    pages[0] = cover(evidence, "Guia técnico de defesa")
    for heading, details in TECHNICAL_PAGES:
        pages.append(page(heading, sections(details)))
    pages.append(page("Rastreabilidade da campanha", [
        p(count_line(evidence), "meta"), p(f"Identificador {evidence['id']}"),
        p(evidence["campaign"], "caption"),
        p("A auditoria independente reconcilia latência, percentis, falhas, usuários, CPU, memória, bytes, "
          "hashes, massa e IDs. RPS é tentativas por segundo. RPS de sucesso contabiliza respostas validadas."),
        *[p(entry) for entry in evidence["leaders"]],
    ]))
    for scenario in ("C1", "C2", "C3"):
        pages.append(page(f"{scenario} · comparação pareada", [
            p("Maior carga disponível nas duas pilhas. Cada célula de métrica segue a ordem Python / Java. "
              "P50 e P95 incluem todas as tentativas."),
            compare_table(evidence, scenario),
            *[p(entry) for entry in evidence["curves"] if entry.startswith(scenario)],
            *([p(evidence["scaling"][scenario])] if scenario in evidence["scaling"] else []),
        ]))
    for heading, metrics, note in (
        ("Centro da distribuição de latência", ("mean_ms", "p50_ms"),
         "A média responde ao tamanho da cauda. A mediana descreve o centro. Cada distribuição agrega tentativas "
         "bem e malsucedidas iniciadas dentro da janela."),
        ("Cauda da latência", ("p95_ms_log", "p99_ms_log"),
         "A escala log preserva os timeouts e torna as curvas rápidas visíveis. Caso a taxa de falhas cresça, "
         "compare os P95s de sucesso e de falha antes de atribuir a cauda a respostas válidas."),
        ("Latência por desfecho", ("success_p95_ms_log", "failure_p95_ms"),
         "A ausência de uma série indica falta de amostras daquele desfecho. Em C1 SOAP a 100, "
         "a cauda de falha fica próxima ao limite de 10 s e o P95 de sucesso é indisponível."),
        ("Vazão total e útil", ("rps", "success_rps"),
         "RPS total inclui falhas. O valor divide tentativas ou sucessos por 45 s. Mais concorrência eleva a "
         "demanda. A vazão estabiliza quando espera adicional consome o tempo dos usuários virtuais."),
        ("Taxa de falhas e tamanho da resposta", ("failure_pct", "mean_bytes_log"),
         "A série de falhas preserva os pontos de 100%. O tamanho mede corpo de sucesso. C1 devolve uma "
         "lista maior que C2, enquanto C3 devolve um registro."),
        ("Recursos da API", ("api_cpu_pct", "api_mem_mib"),
         "CPU indica percentual de um núcleo. Memória inclui o conjunto do contêiner. Cruze CPU próxima à "
         "cota com latência, falhas e vazão da mesma pilha."),
        ("PostgreSQL e gerador", ("db_cpu_pct", "load_cpu_pct"),
         "CPU agregada ajuda a localizar pressão. Pool, espera em SQL e parsing exigiriam instrumentação "
         "mais granular para medir contribuição causal."),
        ("Prontidão", ("startup_elapsed_s",),
         "O intervalo vai até a detecção de saúde pelo Compose. Java inicia runtime e contexto Spring. "
         "Compare esse tempo com o aquecimento e a latência em métricas separadas."),
    ):
        panels = [item for metric in metrics for item in chart(
            evidence, metric if metric in evidence["charts"] else metric.removesuffix("_log"),
            "Dados do CSV auditado da campanha.",
        )]
        pages.append(page(heading, [p(note), *panels]))
    for label, rows in evidence["pair_details"].items():
        if rows:
            pages.append(page(f"{label} · pares por carga", [
                p("O primeiro valor de cada célula é Python. O segundo é Java. O traço indica indisponibilidade."),
                p(evidence["protocol_findings"][label]),
                grid(["C", "VU", "Sucessos/s", "P50 suc. ms", "P95 suc. ms", "Falhas %",
                      "Payload B", "CPU API %", "API MiB"], rows, [28, 29, 63, 61, 69, 51, 76, 62, WIDTH - 439]),
            ]))
    for scenario in ("C1", "C2", "C3"):
        details = [row[1:] for row in evidence["flow_details"] if row[0] == scenario]
        if details:
            pages.append(page(f"{scenario} · evolução das oito pilhas", [
                p("As sequências seguem a ordem da coluna VUs. CPU indica percentual de um núcleo. "
                  "P95 inclui todas as tentativas."),
                grid(["Pilha", "VUs", "Sucessos/s", "P95 ms", "CPU API %", "CPU banco %", "Falhas %"],
                     details, [77, 53, 75, 83, 75, 73, WIDTH - 436]),
                *[p(entry, "caption") for entry in evidence["leaders"] if entry.startswith(scenario)],
            ]))
    pages.append(overview(evidence)[-2])
    pages.append(page("Interpretação dos timeouts SOAP", sections([
        ("Fatos", "ReadTimeout vem do cliente. Waitress registrou fila. A JVM registrou pausas de GC. "
         "Os tempos das rodadas sem sucesso são medidos entre tentativa e falha."),
        ("Inferência", "A CPU das APIs próxima à quota, baixa CPU do banco e do gerador e fila Waitress "
         "indicam pressão no atendimento da listagem. As duas pilhas mantêm a operação e o cliente Zeep."),
        ("Hipóteses", "Filas, processamento XML e GC podem aumentar a latência. O cliente pode passar tempo "
         "deserializando respostas que chegaram. Um ReadTimeout sozinho mede espera de leitura. "
         "Ocupação do pool e duração SQL ficaram sem medição específica."),
        ("Limitação", "O desenho compara pilhas completas, com uma execução por célula. A telemetria "
         "permite associar sinais e resultados, com atribuição causal isolada indeterminada."),
        ("Resposta oral", "Com 100 usuários, as duas APIs SOAP tiveram zero resposta validada em C1. "
         "A troca de runtime manteve a operação de 1.000 usuários, as quotas, o cliente e o limite de 10 s."),
    ])))
    pages.append(page("Conclusões para a defesa", [
        *sections([
            ("Vazão de sucesso", "O maior valor observado foi " + evidence["extrema"]["success_rps"] + "."),
            ("Latência de sucesso", "A menor mediana observada foi " + evidence["extrema"]["success_p50_ms"] + "."),
            ("Banco e API", "A maior média de CPU do banco foi " + evidence["db_peak"] + ". "
             "A maior média de CPU da API foi " + evidence["api_peak"] + "."),
            ("Validade", "As comparações são entre pilhas completas, volumes e configurações específicos. "
             "Uma repetição por célula impede estimar variabilidade entre rodadas. As fases de 24 e 26 de novembro "
             "separam a campanha pela interrupção registrada. Consulte a auditoria e as marcas de tempo."),
        ]),
        *[p(item, "caption") for item in evidence["outcomes"]],
        p("Referências primárias · capítulo 5 da tese de Fielding, W3C SOAP 1.1, especificação GraphQL, "
          "documentação gRPC, Docker, Requests e JDK 21. Links associados em docs/multilang/analise-desempenho.md "
          "e presentation/multilang/roteiro.md.", "caption"),
    ]))
    qa = questions()
    for start in range(0, len(qa), 3):
        items = []
        for heading, fields in qa[start:start + 3]:
            items.append(p(heading, "head"))
            items.extend(p(f"{label} · {value}", "caption" if label in {"Código", "Evidência"} else "body")
                         for label, value in fields)
        pages.append(page("Perguntas da banca", items))
    return pages


def write(path, subtitle, pages):
    def footer(canvas, document):
        width, height = A4
        first = document.page == 1
        if first:
            canvas.setFillColor(INK)
            canvas.rect(0, 0, width, height, fill=1, stroke=0)
        canvas.setFillColor(CYAN if first else BLUE)
        canvas.rect(46, height - 35, width - 92, 2, fill=1, stroke=0)
        canvas.setStrokeColor(LINE)
        canvas.line(46, 47, width - 46, 47)
        canvas.setFont("Music", 8)
        canvas.setFillColor(PAPER if first else MUTED)
        canvas.drawString(46, 32, "MUSIC SERVICE · " + subtitle.upper())
        canvas.drawRightString(width - 46, 32, str(document.page))

    flow = []
    for index, items in enumerate(pages):
        if index:
            flow.append(PageBreak())
        flow.extend(items)
    SimpleDocTemplate(str(path), pagesize=A4, topMargin=53, bottomMargin=58, leftMargin=46, rightMargin=46,
                      title=TITLE, subject=subtitle).build(flow, onFirstPage=footer, onLaterPages=footer)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    evidence = json.loads(args.evidence.read_text(encoding="utf-8"))
    write(args.output / "TRABALHO6_OVERVIEW_PYTHON_JAVA.pdf", "Overview", overview(evidence))
    write(args.output / "TRABALHO6_DEFESA_PYTHON_JAVA.pdf", "Guia de defesa", defense(evidence))


if __name__ == "__main__":
    main()
