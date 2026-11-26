"""Produz o guia técnico de defesa em PDF com a campanha já auditada."""
import argparse
import json
from pathlib import Path
from xml.sax.saxutils import escape

import matplotlib
from PIL import Image as RasterImage
from reportlab.graphics.shapes import Drawing, Line, Rect, String
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Image, PageBreak, Paragraph, Preformatted, SimpleDocTemplate, Spacer, Table, TableStyle,
)

from presentation.prepare_evidence import fmt

W, H = A4
INK = colors.HexColor("#0B1020")
BLUE = colors.HexColor("#134F9D")
MUTED = colors.HexColor("#415475")
PAPER = colors.HexColor("#F3F7FF")
LINE = colors.HexColor("#CBD9EB")
CYAN = colors.HexColor("#00D9FF")
FONT = Path(matplotlib.get_data_path()) / "fonts" / "ttf"
pdfmetrics.registerFont(TTFont("Guide", str(FONT / "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont("GuideBold", str(FONT / "DejaVuSans-Bold.ttf")))
pdfmetrics.registerFont(TTFont("GuideCode", str(FONT / "DejaVuSansMono.ttf")))

styles = {
    "meta": ParagraphStyle("Meta", fontName="GuideBold", fontSize=9, leading=13, textColor=BLUE,
                           spaceAfter=9),
    "title": ParagraphStyle("Title", fontName="GuideBold", fontSize=25, leading=31, textColor=INK,
                            spaceAfter=18),
    "body": ParagraphStyle("Body", fontName="Guide", fontSize=10.1, leading=15.2,
                           textColor=INK, spaceAfter=10, alignment=TA_LEFT),
    "h2": ParagraphStyle("H2", fontName="GuideBold", fontSize=12.5, leading=17,
                         textColor=BLUE, spaceBefore=13, spaceAfter=6),
    "small": ParagraphStyle("Small", fontName="Guide", fontSize=8.5, leading=12.5,
                            textColor=MUTED, spaceAfter=6),
    "cell": ParagraphStyle("Cell", fontName="Guide", fontSize=8.4, leading=12.2, textColor=INK),
    "th": ParagraphStyle("TH", fontName="GuideBold", fontSize=8.4, leading=12.2,
                         textColor=colors.white),
    "code": ParagraphStyle("Code", fontName="GuideCode", fontSize=8.9, leading=13.2,
                           textColor=INK, backColor=PAPER, borderPadding=10,
                           spaceBefore=6, spaceAfter=14),
    "cover": ParagraphStyle("Cover", fontName="GuideBold", fontSize=35, leading=42,
                            textColor=colors.white, spaceAfter=22),
    "cover_sub": ParagraphStyle("Cover Sub", fontName="Guide", fontSize=13, leading=21,
                                textColor=colors.HexColor("#DAE8FE"), spaceAfter=12),
    "cover_meta": ParagraphStyle("Cover Meta", fontName="GuideBold", fontSize=10.5, leading=16,
                                 textColor=CYAN, spaceAfter=20),
}

QUESTIONS = [
    ("Onde definimos o alvo do Locust?", "benchmark/clients.py", "CLIENTS e construtores",
     "O protocolo seleciona o cliente. REST_URL, SOAP_URL, GRAPHQL_URL e GRPC_TARGET apontam para a rede Compose."),
    ("Onde configuramos a carga?", "benchmark/run_benchmarks.py", "make_plan",
     "O plano oficial fixa 10, 50 e 100 usuários e ceil(usuários/5) como taxa de subida."),
    ("Onde está o usuário virtual?", "benchmark/common.py", "MusicUser",
     "Cada instância mantém cliente persistente, agenda tarefas e espera 50 ms após cada chamada."),
    ("Onde está o volume da base?", "scripts/seed.py", "SIZES e synthetic_rows",
     "O perfil principal gera 1.000 usuários, 10.000 músicas, 2.000 playlists e 40.000 vínculos."),
    ("O que impede editar o dono?", "app/schemas.py", "PlaylistAtualizar",
     "O campo usuario_id fica fora do modelo de patch e entradas extras são rejeitadas."),
    ("Onde estão as cardinalidades?", "app/models.py e app/schemas.py", "Playlist, PlaylistMusica e PlaylistInput",
     "FK para o dono, PK composta de vínculo e pelo menos um ID validado no serviço."),
    ("Onde estão as 18 operações?", "app/contract.py", "OPERATIONS",
     "A tabela de operações alimenta a exposição em REST, SOAP, GraphQL e gRPC."),
    ("Onde está o contrato REST?", "app/adapters/rest.py", "app.add_api_route",
     "FastAPI usa os schemas Pydantic e as operações para gerar OpenAPI."),
    ("Onde está o contrato SOAP?", "app/adapters/soap.py", "Application e xml_type",
     "O Spyne declara os tipos XSD e gera WSDL. A implementação usa versão 1.1."),
    ("Onde está o contrato gRPC?", "protos/music_service.proto", "service MusicService",
     "18 RPCs unários. Um compilador gera classes de mensagem e stubs Python."),
    ("Onde está o schema GraphQL?", "app/adapters/graphql.py", "root_type, schema",
     "Nove queries e nove mutations tipadas. Nomes públicos usam camelCase."),
    ("Onde é limitada a CPU?", "compose.yaml", "x-service",
     "Cada API tem cota de 1 vCPU e 512 MiB. Banco e gerador possuem cotas próprias."),
    ("Onde estão processos e threads?", "main.py e app/adapters/", "serve, serve_grpc, build_app",
     "Um processo por API. AnyIO, Waitress e o executor gRPC se limitam a 16 threads de trabalho."),
    ("Como o pool é controlado?", "app/database.py", "create_engine",
     "Pool de 16 conexões por API, overflow zero, pré-teste e timeout de oito segundos."),
    ("Como se mantém atomicidade?", "app/service.py e app/repository.py", "invoke, get, replace_links",
     "Uma transação valida e regrava associações. A atualização bloqueia a playlist."),
    ("Como são evitados duplicados?", "app/schemas.py e app/models.py", "musicas_unicas e constraints",
     "Validação de entrada mais PK composta e unicidade de posição no banco."),
    ("Como funcionam as exclusões?", "app/models.py e app/service.py", "FKs e IntegrityError",
     "FK restringe usuário/música vinculados. Excluir playlist aciona cascata de associações."),
    ("Como GraphQL evita bloquear SQL?", "app/adapters/graphql.py", "resolver",
     "O resolver assíncrono aguarda run_in_threadpool para executar a camada síncrona."),
    ("Como preservar false e zero?", "protos/music_service.proto", "optional e ListFields",
     "Campos com presença continuam presentes mesmo quando o valor é o padrão do tipo."),
    ("Como o SOAP distingue nulos?", "app/adapters/soap.py", "present_values",
     "O adaptador verifica quais elementos vieram no XML e preserva o valor de xsi:nil."),
    ("Onde está a rampa e a janela?", "benchmark/common.py", "run",
     "A janela de coleta inicia após a rampa/aquecimento. Classifica-se pela hora de início de cada chamada."),
    ("Onde é medido o payload?", "benchmark/clients.py", "wire e MeasuredTransport",
     "len(response.content) para HTTP e ByteSize() para a mensagem Protobuf."),
    ("Por que inicializar gevent gRPC?", "benchmark/common.py", "init_gevent",
     "O transporte nativo se integra ao agendador do Locust antes da abertura de canais."),
    ("Onde a latência começa e termina?", "benchmark/common.py", "MusicUser.music",
     "perf_counter envolve o método wire. Validação semântica e espera ficam do lado de fora."),
    ("Como é auditado o P95?", "benchmark/analyze_results.py", "summarize e main",
     "Calcula-se o percentil nas amostras individuais, com percentil agrupado a partir das amostras combinadas."),
    ("Onde estão os CSVs e figuras?", "results/official/<máquina>/<campanha>/", "raw, processed e charts",
     "Amostras gzip, consolidação por rodada e figuras PNG ficam junto da auditoria."),
    ("Como comparar o estado de C3?", "benchmark/run_benchmarks.py", "run_round e writes.json",
     "O total final de usuários é reconciliado com criações informadas pelo cliente, inclusive no aquecimento."),
    ("Por que o resultado pode cruzar?", "docs/analise-desempenho.md", "Comportamentos entre cargas",
     "Cada cenário muda trabalho e filas. Curvas cruzadas em uma repetição motivam confirmação pareada."),
    ("Por que a API pode usar 100%?", "compose.yaml e resources.json", "cpus e CPUPerc",
     "100% no Docker equivale aproximadamente a uma CPU lógica ocupada durante a amostra."),
    ("Onde investigar uma falha?", "results/official/.../raw/<id>/", "locust.log, api.log e samples.csv.gz",
     "Correlacione motivo, tempo, usuários e recurso. Depois compare com o estado da base e do contêiner."),
]


class Guide:
    def __init__(self, data, output):
        self.data = data
        self.output = output
        self.story = []
        self.pages = 0

    def p(self, text, style="body"):
        self.story.append(Paragraph(escape(str(text)), styles[style]))

    def sub(self, text):
        self.p(text, "h2")

    def code(self, text):
        self.story.append(Preformatted(text, styles["code"]))

    def page(self, group, title):
        if self.pages:
            self.story.append(PageBreak())
        self.pages += 1
        self.p(group.upper(), "meta")
        self.p(title, "title")

    def table(self, rows, widths):
        wrapped = [[Paragraph(escape(str(cell)), styles["th" if i == 0 else "cell"])
                    for cell in row] for i, row in enumerate(rows)]
        table = Table(wrapped, colWidths=widths, repeatRows=1, hAlign="LEFT")
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), INK),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, PAPER]),
            ("LINEBELOW", (0, 0), (-1, 0), 0.7, BLUE),
            ("LINEBELOW", (0, 1), (-1, -1), 0.4, LINE),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("TOPPADDING", (0, 0), (-1, -1), 7),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ]))
        self.story.extend([table, Spacer(1, 10)])

    def figure(self, key):
        png = Path(self.data["campaign"]) / "charts" / f"{key}.png"
        with RasterImage.open(png) as raster:
            width, height = raster.size
        pic = Image(str(png), width=499, height=499 * height / width)
        self.story.extend([pic, Spacer(1, 5)])

    def architecture(self):
        drawing = Drawing(499, 244)

        def node(x, y, width, label, color):
            drawing.add(Rect(x, y, width, 38, fillColor=color, strokeColor=None))
            drawing.add(String(x + width / 2, y + 14, label, fontName="GuideBold",
                               fontSize=10, fillColor=colors.white, textAnchor="middle"))

        def connection(x, bottom, top):
            drawing.add(Line(x, bottom, x, top, strokeColor=MUTED, strokeWidth=1.2))

        node(0, 195, 499, "Clientes Python, pytest e Locust", INK)
        adapters = [("REST", "#2477D9"), ("SOAP", "#A24D13"),
                    ("GraphQL", "#873291"), ("gRPC", "#006C61")]
        for i, (label, color) in enumerate(adapters):
            left = i * 127
            node(left, 137, 118, label, colors.HexColor(color))
            connection(left + 59, 175, 195)
            connection(left + 59, 116, 137)
        node(0, 78, 499, "Contrato e serviço de domínio", BLUE)
        connection(249.5, 57, 78)
        node(0, 19, 499, "Repositório SQLAlchemy e PostgreSQL", INK)
        self.story.append(drawing)

    def result(self, key, graphs=None):
        finding = self.data["findings"][key]
        self.page("Resultados", finding["title"])
        for metric in (finding["metrics"] if graphs is None else graphs):
            self.figure(metric)
        self.sub("Fato medido")
        self.p(finding["observed"])
        self.sub("Interpretação")
        self.p(finding["explanation"])
        self.p(finding["conclusion"])
        self.sub("Fala para a defesa")
        self.p(finding["speech"], "small")

    def cover(self):
        self.pages += 1
        self.story.append(Spacer(1, 73))
        self.p("UNIVERSIDADE DE FORTALEZA  /  COMPUTAÇÃO DISTRIBUÍDA", "cover_meta")
        self.p("Trabalho 6", "cover")
        self.p("Guia de defesa", "cover")
        self.p("Music Service e comparação de REST, SOAP 1.1, GraphQL e gRPC", "cover_sub")
        self.p("Prof. Nabor C. Mendonça", "cover_sub")
        self.story.append(Spacer(1, 28))
        audit = self.data["audit"]
        self.p(f"{audit['completed']} rodadas oficiais  ·  {fmt(audit['requests'], 0)} chamadas medidas",
               "cover_meta")
        self.p(f"Máquina {self.data['environment']['machine_id']}  ·  {self.data['local_dates']}", "cover_sub")
        self.p("Integrantes e matrículas pendentes de confirmação.", "cover_sub")

    def curves(self, scenario):
        names = {"rest": "REST", "soap": "SOAP", "graphql": "GraphQL", "grpc": "gRPC"}
        metrics = {"p95_ms": "P95 (ms)", "success_rps": "Sucessos/s",
                   "api_cpu_pct": "CPU da API (%)", "api_mem_mib": "RAM da API (MiB)"}
        rows = [["API", *metrics.values()]]
        for protocol, name in names.items():
            values = sorted((row for row in self.data["rounds"]
                             if row["scenario"] == scenario and row["protocol"] == protocol),
                            key=lambda row: row["users"])
            rows.append([name, *[" / ".join(fmt(row[metric], 1) for row in values) for metric in metrics]])
        self.table(rows, [69, 115, 105, 105, 105])

    def audit_notes(self):
        review = self.data["review"]
        soap = review["soap"]
        self.page("Auditoria experimental", "C1 e o colapso do SOAP")
        self.p("Cada célula segue a ordem 10, 50 e 100 usuários. As figuras anteriores mostram "
               "média, mediana, P95 e P99 com a mesma direção de crescimento nas quatro APIs.")
        self.curves("C1")
        self.sub("Sucessos e timeouts a 100 usuários")
        self.p(f"Das {soap['total']} tentativas, {soap['success_latency']['n']} retornaram com sucesso "
               f"e {soap['failures']} atingiram o timeout de leitura de 10 s. A média dos sucessos foi "
               f"{fmt(soap['success_latency']['mean']/1000, 2)} s e a dos timeouts foi "
               f"{fmt(soap['failure_latency']['mean']/1000, 2)} s. A taxa total foi "
               f"{fmt(soap['rps'], 2)} tentativas/s e a taxa útil caiu para {fmt(soap['success_rps'], 2)}.")
        self.sub("Fila, cota e custo de XML")
        self.p(f"O log do Waitress registrou {soap['depth_log_entries']} avisos de fila e pico de "
               f"{soap['depth_max']} tarefas na rodada. A CPU média foi "
               f"{fmt(soap['api_cpu_pct'],2)}% na API, {fmt(soap['load_cpu_pct'],2)}% no cliente "
               f"e {fmt(soap['db_cpu_pct'],2)}% no PostgreSQL. Os registros sustentam fila no servidor "
               "e pressão de CPU. A parcela exata de espera, Spyne, Zeep, XML e I/O exige instrumentação por fase.")
        self.p("A vazão total do SOAP ficou perto de 9,5/s em 50 e 100 usuários. O salto ocorreu nas falhas. "
               "REST perdeu vazão com carga crescente, gRPC recuperou parte aos 100 e GraphQL ficou entre "
               "22 e 23/s. A cota esteve perto de 100% em todo o C1. O gRPC entregou o menor corpo, "
               "mas apresentou mediana maior que REST a 10 usuários. Cada ponto é de uma única execução.")
        self.p("Fonte local: raw/soap-c1-100-r1/{samples.csv.gz,api.log,resources.json}.", "small")

        self.page("Auditoria experimental", "C2 e C3 sob carga")
        self.sub("C2 · Músicas da playlist")
        self.curves("C2")
        self.p("REST e gRPC ganharam vazão de 10 a 50 usuários e recuaram aos 100, com CPU próxima da cota. "
               "O P95 aumentou nas quatro APIs. SOAP perdeu vazão já aos 50, com serialização XML de "
               "cerca de 5,1 kB por corpo e seis timeouts aos 100. GraphQL subiu de 120,8 para "
               "131,6 sucessos/s e recuou a 117,4. A CPU média do banco por rodada ficou abaixo de 13%.")
        self.sub("C3 · Criação de usuário")
        self.curves("C3")
        self.p("REST cresceu de 172,9 para 299,4 sucessos/s. SOAP ficou perto de 227/s após 50 usuários. "
               "GraphQL e gRPC perderam vazão entre 50 e 100, com latência crescente. O corpo gRPC é "
               "menor e o REST liderou a maior carga. Validação do e-mail, índice único e commit são "
               "trabalho comum por criação. CPU amostrada do banco baixa não descarta esperas por I/O ou WAL.")
        self.p("A RAM média aumentou com a carga nas quatro APIs. O corpo manteve ordem de grandeza por "
               "cenário. Em C2 variam os registros selecionados e em C3 variam IDs, timestamps e e-mails. "
               "Essas tendências têm uma repetição por ponto.", "small")

    def build(self):
        data = self.data
        audit = data["audit"]
        env = data["environment"]
        seed = data["seed"]
        self.cover()

        self.page("Visão executiva", "Resumo e navegação")
        self.p("O Music Service expõe 18 operações por interface. As quatro implementações compartilham "
               "validação, transações, dados e índices. A comparação cobre uma leitura de coleção, "
               "uma consulta de relacionamentos e uma escrita.")
        self.table([
            ["Evidência", "Resultado"],
            ["Equivalência", "16 testes unitários e 124 casos de integração pela rede. 140 aprovados."],
            ["Cobertura oficial", f"{audit['completed']}/{audit['planned']} rodadas. "
                                 f"{fmt(audit['requests'], 0)} chamadas e {fmt(audit['failures'], 0)} falhas."],
            ["Seed", f"{seed['counts']['usuarios']} usuários, {seed['counts']['musicas']} músicas, "
                     f"{seed['counts']['playlists']} playlists, {seed['counts']['playlist_musicas']} vínculos."],
            ["Ambiente", f"{env['cpu_model']}. Docker Desktop e WSL2. PostgreSQL 17.11."],
        ], [152, 347])
        self.sub("Onde consultar")
        self.p("Páginas 3–7: enunciado, dados, arquitetura, Compose e núcleo. Páginas 8–12: interfaces "
               "e banco. Páginas 13–16: testes, Locust, ambiente e auditoria. Páginas 17–23: gráficos, "
               "interpretação e limites. " + ("Páginas 24–25: investigação das curvas. Páginas 26–28: "
               "perguntas de defesa. Página 29: conclusão e referências." if "review" in data else
               "Páginas 24–26: perguntas de defesa. Página 27: conclusão e referências."))

        self.page("Escopo", "Requisitos do professor")
        self.p("O enunciado pede um serviço remoto de gerenciamento de músicas, usuários e playlists "
               "por quatro tecnologias, testes sob cargas diferentes e slides compartilhados no Google Drive. "
               "A pesquisa deve cobrir origem, características, vantagens, desvantagens, código em uma "
               "linguagem comum e análise crítica baseada na experiência da equipe.")
        self.table([
            ["Obrigação", "Evidência"],
            ["CRUD dos três recursos", "15 operações comuns, testadas nas quatro interfaces."],
            ["Listagens e relações", "Usuários, músicas, playlists por dono, músicas por playlist, playlists por música."],
            ["Múltiplas cargas", "Três cenários em 10, 50 e 100 usuários a partir da mesma massa."],
            ["Entrega formal", "PPTX com gráficos oficiais, roteiro e notas. Dados da equipe e publicação pendentes."],
        ], [176, 323])
        self.sub("Decisões de engenharia")
        self.p("Python, PostgreSQL, Docker, Locust, os atributos ampliados, o desenho de índices, "
               "a instrumentação e as regras de erro foram escolhidos para materializar e comparar o serviço.")

        self.page("Modelagem", "Entidades e cardinalidades")
        self.table([
            ["Entidade", "Campos", "Identidade e vínculos"],
            ["Usuário", "id, nome, idade, email, ativo, criado_em", "BIGINT, e-mail único e idade entre 0 e 120."],
            ["Música", "id, nome, artista, album, genero, duracao_segundos, ano_lancamento",
             "Duração positiva. Álbum e ano aceitam ausência."],
            ["Playlist", "id, nome, descricao, publica, criada_em, usuario_id", "Dono único e imutável."],
            ["playlist_musicas", "playlist_id, musica_id, posicao", "PK composta e posição única por playlist."],
        ], [105, 202, 192])
        self.sub("Vínculos")
        self.p("Usuário tem zero ou mais playlists. Uma playlist contém uma ou mais músicas. "
               "Uma música pode aparecer em várias playlists. A API mantém a cardinalidade mínima por "
               "validação e transação. A remoção de playlist é cascateada aos vínculos no PostgreSQL.")
        self.sub("Estado versus visibilidade")
        self.p("Os campos ativo e publica são retornados em todas as consultas equivalentes. Eles descrevem "
               "estado e não restringem a visibilidade no MVP.")
        self.p("Localização: app/models.py e app/schemas.py.", "small")

        self.page("Arquitetura", "Do cliente à transação")
        self.architecture()
        self.p("O servidor valida o formato e adapta tipos, presença e nomes. O domínio valida as regras "
               "que independem do transporte e abre uma transação da operação. O repositório executa "
               "consultas e alterações. Os adaptadores convertem DTOs no formato de resposta da interface.")
        self.sub("Uma API isolada por rodada")
        self.p("O orquestrador mantém apenas a API testada no ar durante a janela de carga. O banco é "
               "compartilhado e restaurado, e o contêiner de ferramentas executa Locust na rede privada.")
        self.p("Localização: app/contract.py, app/service.py, app/repository.py, compose.yaml.", "small")

        self.page("Infraestrutura", "Docker Compose")
        self.table([
            ["Serviço", "Porta publicada", "Cota e configuração"],
            ["REST / GraphQL", "8001 / 8002", "1 vCPU, 512 MiB, Uvicorn com um processo e 16 threads AnyIO."],
            ["SOAP", "8003", "1 vCPU, 512 MiB, Waitress com 16 threads."],
            ["gRPC", "50051", "1 vCPU, 512 MiB, ThreadPoolExecutor com 16 threads."],
            ["db", "55432", "2 vCPUs, 1 GiB, volume próprio, 100 conexões máximas."],
            ["tools", "Rede interna", "2 vCPUs e 1 GiB. Testes, seed e Locust."],
        ], [123, 109, 267])
        self.p("As portas são publicadas em 127.0.0.1. Dentro da rede Compose, db identifica o banco. "
               "A aplicação usa credenciais locais fictícias. A saúde das APIs depende do transporte e "
               "do schema. A saúde inicial do banco é verificada por pg_isready.")
        self.sub("Ambiente de reprodução")
        self.p("Python 3.11.13 no Docker e PostgreSQL 17.11. O host validado usa Windows e WSL2. "
               "Compose resolve criação da rede, aplicação dos limites e comunicação entre nomes.")

        self.page("Núcleo", "Validação e atomicidade")
        self.code("with Session.begin() as session:\n"
                  "    repo = Repository(session)\n"
                  "    return execute(repo, operation, id, values)")
        self.p("O bloco é de app/service.py::invoke, na versão histórica medida. Uma falha desfaz alterações não confirmadas. "
               "O UPDATE de playlist bloqueia sua linha com FOR UPDATE antes de alterar atributos e "
               "vínculos. A substituição valida IDs, remove vínculos anteriores e insere novas posições.")
        self.sub("Concorrência")
        self.p("Restrições do banco preservam unicidade e integridade mesmo quando requisições chegam "
               "juntas. A atualização de usuário ou música também bloqueia a linha antes de aplicar campos. "
               "A exclusão usa DELETE. Violações de FK e unicidade são convertidas em erros de domínio.")
        self.sub("Representação canônica")
        self.p("Tipos de entrada, saída, validação de campos opcionais e datas UTC estão em app/schemas.py. "
               "O domínio devolve DTOs antes do encerramento da sessão. O cliente de testes normaliza "
               "cada representação de rede e compara o mesmo conjunto de campos.")
        if "review" in data:
            self.p("A auditoria corrigiu a consistência de consultas com dois SELECTs. A versão atual "
                   "seleciona ReadSession para GET, com REPEATABLE READ e um instantâneo por invocação. "
                   "As duas regressões estão em tests/integration/test_read_snapshot.py.")

        self.page("Interface 01", "REST com FastAPI")
        self.p("Roy Fielding formalizou REST como estilo arquitetural de hipermídia distribuída em 2000. "
               "O serviço usa recursos com URLs, métodos HTTP e representações JSON. O FastAPI gera "
               "OpenAPI e o Swagger oferece uma interface de demonstração.")
        self.code('import requests\n'
                  'res = requests.get("http://localhost:8001/usuarios/1", timeout=10)\n'
                  'usuario = res.json()')
        self.p("Os endpoints síncronos chamam invoke. Schemas de entrada documentam tamanho, tipo e "
               "presença. O adaptador seleciona status 200, 201 ou 204 para sucesso e 422, 404, 409 "
               "ou 500 para falhas.")
        self.sub("Integração")
        self.p("Compatibilidade com clientes HTTP e tooling de OpenAPI facilita adoção. Uma representação "
               "fixa pode transferir campos dispensáveis ao chamador. O experimento compara as "
               "representações completas de recursos.")
        self.p("Localização: app/adapters/rest.py e app/adapters/http_common.py.", "small")

        self.page("Interface 02", "SOAP 1.1 com Spyne")
        self.p("SOAP 1.1 foi publicado pelo W3C como nota em 2000. O contrato usa envelope XML, "
               "namespaces e mensagens estruturadas com WSDL e XSD. O Spyne gera os descritores. "
               "O Waitress entrega HTTP/1.1 pelo WSGI.")
        self.code('from zeep import Client\n'
                  'base = "http://localhost:8003/"\n'
                  'soap = Client(base + "?wsdl")\n'
                  'svc = soap.create_service(next(iter(soap.wsdl.bindings)), base)\n'
                  'usuario = svc.obterUsuario(id=1)')
        self.sub("O que foi observado")
        self.p("Spyne 2.14.0 falhou ao importar em Python 3.13.6. O protótipo em Python 3.11.13 "
               "respondeu a WSDL e ping via Zeep. Em dois casos negativos, Zeep rejeitou a entrada "
               "antes de enviá-la. O teste com envelope direto confirmou a resposta Fault do servidor.")
        self.p("O contrato explícito favorece integração com quem usa XML e WSDL. Tags e etapas de "
               "validação e parsing acrescentam custo possível. O WSDL foi carregado antes da medição.")
        self.p("Localização: app/adapters/soap.py e scripts/soap_prototype.py.", "small")

        self.page("Interface 03", "GraphQL com Strawberry")
        self.p("Criado no Facebook em 2012 e aberto em 2015, GraphQL combina linguagem e runtime. "
               "O schema tipado permite ao cliente selecionar atributos e navegar pelos campos disponíveis. "
               "O projeto oferece nove queries e nove mutations via HTTP/1.1.")
        self.code('import requests\n'
                  'q = \'{ usuario(id: "1") { id nome idade email ativo criadoEm } }\'\n'
                  'url = "http://localhost:8002/graphql"\n'
                  'usuario = requests.post(url, json={"query": q}, timeout=10).json()')
        self.sub("Conversão e concorrência")
        self.p("UNSET preserva ausência em inputs. O resolver chama SQL síncrono em uma threadpool. "
               "IDs são strings serializadas no GraphQL e inteiros BIGINT no banco. O benchmark "
               "seleciona todos os atributos e trata errors como falha, inclusive em HTTP 200.")
        self.p("O cliente ganha controle da projeção. O servidor precisa controlar custo de resolução "
               "e evitar consultas N+1. O adaptador acrescenta conversão de tipos e controle de presença.")
        self.p("Localização: app/adapters/graphql.py e benchmark/clients.py::graphql_document.", "small")

        self.page("Interface 04", "gRPC com Protocol Buffers")
        self.p("O Google abriu gRPC em 2015. O framework usa HTTP/2 e RPCs tipados. O código Python "
               "é gerado do arquivo .proto, e os experimentos usam RPCs unários, com canais persistentes "
               "no cliente de carga.")
        self.code('import grpc\n'
                  'from protos import music_service_pb2 as pb\n'
                  'from protos import music_service_pb2_grpc as rpc\n\n'
                  'with grpc.insecure_channel("localhost:50051") as channel:\n'
                  '    stub = rpc.MusicServiceStub(channel)\n'
                  '    usuario = stub.ObterUsuario(pb.IdRequest(id=1), timeout=10)')
        self.sub("Presença e interoperabilidade")
        self.p("optional diferencia campos ausentes e valores escalares padrão. oneof e NullValue "
               "representam limpeza de campos. O adaptador normaliza Timestamp em UTC e converte erros "
               "para códigos gRPC. Stubs e Protobuf favorecem integrações tipadas, com dependência de "
               "tooling e suporte apropriado ao cliente.")
        self.p("Localização: app/adapters/grpc_api.py e protos/music_service.proto.", "small")

        self.page("Persistência", "PostgreSQL e massa de dados")
        self.table([
            ["Configuração", "Valor ou regra na campanha"],
            ["Banco e driver", "PostgreSQL 17.11 e psycopg 3.3.3. Sessões SQLAlchemy 2.0.48."],
            ["Massa e semente", f"{seed['profile']} com semente {seed['seed']} e "
                               f"{seed['links_per_playlist']} músicas por playlist."],
            ["Integridade", "IDs BIGINT, e-mail único, FKs RESTRICT e CASCADE, PK composta."],
            ["Consultas", "ID ordena coleções. Um índice por dono e outro por música auxiliam as relações."],
            ["Tamanho inicial de exemplo", f"{fmt(seed['database_bytes'] / 1024**2, 2)} MiB medidos por pg_database_size."],
        ], [154, 345])
        self.sub("Seed identificado por SHA-256")
        self.p(seed["sha256"], "small")
        self.p("O reset explicita base e usuário, executa TRUNCATE nas tabelas do serviço e reinicia "
               "as identidades. O seed fixa timestamps e relações. O estado gravado antes/depois "
               "registra contagens, intervalos de IDs, índices e bytes alocados.")
        self.p("Localização: app/database.py, app/models.py, app/repository.py e scripts/seed.py.", "small")

        self.page("Validação", "Equivalência entre protocolos")
        self.p("A suíte de rede restaura a base funcional para cada protocolo. Zeep, requests e stubs "
               "grpcio passam pelo transporte real na rede Docker. As respostas são normalizadas para "
               "IDs inteiros, timestamps UTC e campos semanticamente idênticos.")
        self.table([
            ["Grupo", "O que mede"],
            ["F01–F15", "CRUD completo em três entidades e persistência dos campos ampliados."],
            ["F16–F18", "Consultas relacionais nos dois sentidos e ordem da playlist."],
            ["F19–F23", "IDs ausentes, playlist vazia, dono inexistente e exclusões restritas."],
            ["F24–F31", "E-mail duplicado, limites, nulo e false, dono imutável e atomicidade."],
            ["Evidências", "140 testes aprovados, além de capturas e contratos em results/validation/."],
        ], [147, 352])
        self.p("A massa de demonstração tem Ana, Bruno, três músicas e duas playlists. A música B "
               "aparece em Estudos e Treino. As mesmas respostas foram capturadas para obter_usuario(1).")

        self.page("Carga", "Operações do Locust")
        self.table([
            ["Cenário", "Invocação", "Volume e controle"],
            ["C1", "listar_usuarios", "1.000 usuários e todos os atributos, sem paginação."],
            ["C2", "listar_musicas_playlist", "20 músicas ordenadas por posição. IDs sorteados de modo determinístico."],
            ["C3", "criar_usuario", "E-mail único por rodada, VU e iteração, com reset entre rodadas."],
        ], [85, 170, 244])
        self.p("Um objeto MusicUser usa sessão HTTP ou canal gRPC persistente. A integração gevent do "
               "gRPC é inicializada antes do primeiro canal. O WSDL é carregado antes dos usuários virtuais. "
               "Chamadas em voo e usuários com amostras sustentam a verificação de concorrência.")
        self.sub("Limites do relógio")
        self.p("perf_counter mede a chamada do cliente até a resposta desserializada. Validação "
               "semântica e espera de 50 ms ficam fora. A janela separa 15 s de rampa/aquecimento "
               "e 45 s de medição. Chamadas iniciadas na janela podem terminar na drenagem.")
        self.p("Localização: benchmark/common.py, benchmark/clients.py e benchmark/scenarios.py.", "small")

        self.page("Experimento", "Ambiente e planejamento")
        self.table([
            ["Item", "Descrição de coleta"],
            ["Máquina", f"{env['machine_id']} · {env['cpu_model']} · {env['host_os']}"],
            ["Memória do host", f"{fmt(env['host']['memory_bytes']/1024**3, 2)} GiB visíveis ao SO."
             if "memory_bytes" in env["host"] else "Indisponível no inventário do host."],
            ["VM Docker", f"{env['docker']['KernelVersion']}. "
                          f"{fmt(int(env['docker']['MemTotal'])/1024**3, 2)} GiB para o daemon."],
            ["Versões", f"{env['python']}. Docker {env['docker']['ServerVersion']}. Compose {env['compose']}. "
                        "Locust 2.46.3."],
            ["Plano", "12 pilotos e 36 combinações oficiais por repetição. 10, 50 e 100 usuários."],
            ["Coleta", data["local_dates"]],
        ], [152, 347])
        self.p("A ordem dos protocolos foi sorteada em cada grupo de carga e cenário. O orquestrador "
               "observa o gerador e os contêineres. As cotas do Compose limitam uso de CPU e memória "
               "sem atribuir afinidade a núcleo físico. Identificadores de imagens e os hashes do código "
               "estão em environment.json.")
        if "review" in data:
            self.p("O host tem 16 GiB físicos instalados. No inventário inicial, o Windows reportou "
                   f"{fmt(env['host']['available_bytes']/1024**3,2)} GiB disponíveis. O valor do daemon "
                   "representa capacidade da VM. A memória livre da VM por rodada ficou fora da telemetria.")

        self.page("Rastreabilidade", "Da amostra ao gráfico")
        self.table([
            ["Camada", "Arquivo e checagem"],
            ["Parâmetros", "plan.csv e parameters.json. Protocolo, carga, duração, repetição e ordem."],
            ["Dados primários", "samples.csv.gz, timing.json e locust_stats.json. Amostras e somas reconciliadas."],
            ["Telemetria", "resources.json. CPU e memória da API, banco e gerador."],
            ["Estado", "database_before.json, database_after.json e writes.json para operações de escrita."],
            ["Processamento", "rounds.csv e comparison.csv. Percentis calculados nas amostras observadas."],
            ["Integridade", "manifest.json e audit.json. Hashes, rodadas ausentes, totais e causas de falha."],
        ], [136, 363])
        self.p("Taxa de falhas = 100 × falhas / chamadas. Vazão de sucesso = sucessos / segundos da "
               "janela. Percentil combinado usa amostras combinadas. Médias de P95 por rodada são "
               "estatísticas de rodada e exigem rótulo próprio.")
        if "review" in data:
            self.p(f"O recálculo contou {fmt(data['review']['drained'],0)} chamadas que começaram na "
                   "janela e terminaram na drenagem. A classificação usa o início. Os timeouts HTTP "
                   "medem espera de rede e o gRPC usa prazo da chamada. O relógio inclui o cálculo do "
                   "tamanho Protobuf e a desserialização de cada cliente.")
        self.p(f"Campanha: {data['campaign']}", "small")

        for key in ("latency", "tail", "throughput", "failures", "resources", "payload"):
            self.result(key)
        self.result("anomalies")
        self.sub("Limites de interpretação")
        self.p(data["findings"]["limits"]["observed"])
        self.p(data["findings"]["limits"]["explanation"])
        if "review" in data:
            self.audit_notes()

        for start in range(0, len(QUESTIONS), 10):
            self.page("Defesa oral", f"Perguntas de defesa {start + 1:02d}–{start + 10:02d}")
            self.table(
                [("Pergunta do professor", "Arquivo", "Função ou configuração", "Resposta técnica"),
                 *QUESTIONS[start:start + 10]],
                [104, 101, 103, 191],
            )

        self.page("Conclusão", "O que os resultados sustentam")
        self.p(data["findings"]["conclusion"]["observed"])
        self.p(data["findings"]["conclusion"]["explanation"])
        self.p(data["findings"]["conclusion"]["conclusion"])
        self.sub("Referências principais")
        references = [
            ("Fielding (2000), dissertação, capítulo 5", "https://ics.uci.edu/~fielding/pubs/dissertation/rest_arch_style.htm"),
            ("W3C (2000), Simple Object Access Protocol 1.1", "https://www.w3.org/TR/soap11/"),
            ("W3C (2007), SOAP 1.2, segunda edição", "https://www.w3.org/TR/soap12/"),
            ("Lee Byron (2015), abertura do GraphQL", "https://www.graphql.org/blog/2015-09-14-graphql/"),
            ("Google Developers (2015), introdução ao gRPC", "https://developers.googleblog.com/en/introducing-grpc-a-new-open-source-http2-rpc-framework/"),
            ("Brito e Valente (2020), REST vs GraphQL", "https://arxiv.org/abs/2003.04761"),
            ("Locust, instrumentação de outros protocolos", "https://docs.locust.io/en/stable/testing-other-systems.html"),
        ]
        for label, url in references:
            self.story.append(Paragraph(f'<link href="{escape(url)}" color="#134F9D">{escape(label)}</link>',
                                        styles["body"]))
        self.p("Bibliotecas e referências complementares constam em presentation/referencias.md.", "small")

        supplemental = [key for key in ("p50_ms_log", "p95_ms_log", "mean_bytes_log")
                        if (Path(data["campaign"]) / "charts" / f"{key}.png").exists()]
        if supplemental:
            self.page("Apêndice", "Escala logarítmica")
            self.p("Cada painel mantém a unidade original. Distâncias verticais representam razões "
                   "entre valores, facilitando a leitura de diferenças de ordem de grandeza.")
            for key in supplemental:
                self.figure(key)

        doc = SimpleDocTemplate(str(self.output), pagesize=A4, leftMargin=48, rightMargin=48,
                                topMargin=49, bottomMargin=49, title="Trabalho 6 — Guia de Defesa Técnica",
                                author="Music Service · Universidade de Fortaleza")
        doc.build(self.story, onFirstPage=self.decorate, onLaterPages=self.decorate)

    def decorate(self, canvas, doc):
        canvas.saveState()
        if doc.page == 1:
            canvas.setFillColor(INK)
            canvas.rect(0, 0, W, H, fill=1, stroke=0)
            canvas.setFillColor(CYAN)
            canvas.rect(48, H-110, 499, 3, fill=1, stroke=0)
        canvas.setStrokeColor(LINE)
        canvas.line(48, 42, W-48, 42)
        canvas.setFillColor(colors.white if doc.page == 1 else MUTED)
        canvas.setFont("Guide", 8)
        canvas.drawString(48, 27, "MUSIC SERVICE   /   TRABALHO 6   /   GUIA DE DEFESA")
        canvas.drawRightString(W-48, 27, f"{doc.page:02d}")
        canvas.restoreState()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    Guide(json.loads(args.data.read_text(encoding="utf-8")), args.output).build()
