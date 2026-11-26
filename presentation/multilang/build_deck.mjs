import fs from "node:fs/promises";
import path from "node:path";
import { pathToFileURL } from "node:url";

const workspace = process.cwd();
const [input, output, staging] = process.argv.slice(2).map(file => path.resolve(file));
const modules = process.env.RUNTIME_NODE_MODULES;
const skill = process.env.PRESENTATIONS_SKILL;
const python = process.env.PRESENTATIONS_PYTHON;
if (!modules || !skill || !python) {
  throw new Error("Defina RUNTIME_NODE_MODULES, PRESENTATIONS_SKILL e PRESENTATIONS_PYTHON.");
}
const { Presentation, PresentationFile } = await import(pathToFileURL(
  path.join(modules, "@oai/artifact-tool/dist/artifact_tool.mjs"),
).href);

const d = JSON.parse(await fs.readFile(input, "utf8"));
const deck = Presentation.create({ slideSize: { width: 1280, height: 720 } });
const ink = "#0B1020", paper = "#F3F7FF", cyan = "#00D9FF", blue = "#134F9D";
const muted = "#435475", pale = "#BBCBE5", light = "#D7E3F6";
const noLine = { fill: "none", width: 0 };
const br = new Intl.NumberFormat("pt-BR", { maximumFractionDigits: 1 });
const color = { REST: "#2477D9", SOAP: "#C05A19", GraphQL: "#9C3DA6", gRPC: "#008979" };
const protocols = { rest: "REST", soap: "SOAP", graphql: "GraphQL", grpc: "gRPC" };
const tableSlides = [];
const chartSlides = [];

function rect(slide, x, y, w, h, fill, name) {
  return slide.shapes.add({
    name, geometry: "rect", position: { left: x, top: y, width: w, height: h }, fill, line: noLine,
  });
}

function txt(slide, value, x, y, w, h, options = {}) {
  const element = slide.shapes.add({
    name: options.name ?? value.split("\n")[0].slice(0, 70), geometry: "textbox",
    position: { left: x, top: y, width: w, height: h }, fill: "none", line: noLine,
  });
  element.text = value;
  element.text.style = {
    typeface: options.code ? "Consolas" : "Aptos",
    fontSize: (options.size ?? 22) + "pt", bold: options.bold ?? false,
    color: options.color ?? ink, alignment: options.align ?? "left",
    verticalAlignment: options.valign ?? "top", wrap: "wrap", autoFit: "none", insets: 0,
  };
  return element;
}

function base(title, notes, dark = false) {
  const slide = deck.slides.add();
  slide.background.fill = dark ? ink : paper;
  const main = dark ? paper : ink;
  const secondary = dark ? pale : muted;
  txt(slide, title, 64, 63, 1152, 76, { size: 36, color: main, bold: true });
  rect(slide, 64, 652, 1152, 1, dark ? "#526080" : "#BDCBE0", "Linha de rodapé");
  txt(slide, "MUSIC SERVICE  /  COMPUTAÇÃO DISTRIBUÍDA", 64, 672, 900, 20,
      { size: 9, color: secondary, bold: true });
  txt(slide, String(deck.slides.items.length).padStart(2, "0"), 1140, 669, 76, 25,
      { size: 11, color: secondary, align: "right" });
  slide.speakerNotes.text = notes;
  return slide;
}

function points(title, bullets, notes, dark = false) {
  const slide = base(title, notes, dark);
  const step = bullets.length === 4 ? 116 : 140;
  bullets.forEach(([label, description], index) => {
    const y = 158 + index * step;
    txt(slide, label, 64, y, 1140, 40,
        { size: 22, bold: true, color: dark ? cyan : blue });
    txt(slide, description, 64, y + 42, 1135, step - 46,
        { size: 18.5, color: dark ? paper : ink });
  });
  return slide;
}

function table(slide, values, widths, height = 68) {
  tableSlides.push(deck.slides.items.length);
  const grid = slide.tables.add({
    rows: values.length, columns: values[0].length, left: 64, top: 160,
    width: widths.reduce((sum, value) => sum + value, 0), height: values.length * height,
    columnWidths: widths, values,
  });
  values.forEach((row, index) => {
    grid.rows[index].height = height;
    row.forEach((_, column) => {
      const cell = grid.getCell(index, column);
      cell.fill = index === 0 ? "#152442" : index % 2 ? "#FDFEFF" : "#E4ECF8";
      cell.text.style = {
        typeface: "Aptos", fontSize: "16pt", color: index ? ink : paper, bold: !index || !column,
        insets: { left: 12, right: 10, top: 8, bottom: 6 }, verticalAlignment: "middle",
      };
    });
  });
}

function codeSlide(name, endpoint, py, java, notes, badge = name) {
  const slide = base(name + " · consultar usuário 1", notes);
  txt(slide, endpoint, 64, 145, 1152, 48, { size: 19, color: color[badge], bold: true });
  for (const [i, content] of [["Servidor Python", py], ["Servidor Java", java]].entries()) {
    const x = 64 + 586 * i;
    rect(slide, x, 208, 566, 356, ink, "Painel de código " + content[0]);
    txt(slide, content[0], x + 22, 229, 530, 32, { size: 16, color: cyan, bold: true });
    txt(slide, content[1], x + 22, 280, 522, 257, { size: 13.5, code: true, color: paper });
  }
  txt(slide, "O domínio devolve id, nome, idade, email, ativo e data de criação em UTC.", 65, 581, 1150, 40,
      { size: 15, color: muted });
}

async function figure(title, metric, unit, caption, notes, preferNative = true) {
  const slide = base(title, notes);
  const source = d.charts[metric + "_log"] ?? d.charts[metric];
  const scenarios = Object.entries(d.chart_data[metric]);
  const completeChart = scenarios.every(([, series]) => series.every(row => row.values.every(v => v !== null)));
  if (preferNative && completeChart) {
    const categories = d.loads.map(String);
    const tickStyle = { typeface: "Aptos", fontSize: 15, fill: muted };
    chartSlides.push(deck.slides.items.length);
    for (const [index, [scenario, series]] of scenarios.entries()) {
      const x = 64 + index * 391;
      const label = { C1: "C1 · Usuários", C2: "C2 · Músicas da playlist", C3: "C3 · Criação de usuário" }[scenario];
      txt(slide, label, x, 152, 370, 30, { size: 16, bold: true });
      slide.charts.add("line", {
        position: { left: x, top: 192, width: 370, height: 300 },
        categories, hasLegend: false, chartFill: paper, plotAreaFill: paper, lineOptions: { smooth: false },
        xAxis: { textStyle: tickStyle, majorGridlines: null },
        yAxis: {
          min: 0, ...(metric === "failure_pct" ? { max: 100 } : {}),
          numberFormatCode: "#,##0.##", textStyle: tickStyle,
          majorGridlines: { style: "solid", fill: "#DCE5F1", width: 1 },
        },
        series: series.map(row => {
          const label = protocols[row.protocol];
          const java = row.language === "java";
          return {
            name: label + (java ? " Java" : " Python"), categories,
            values: row.values.map(value => Number(value.toPrecision(12))),
            line: { style: java ? "dashed" : "solid", fill: color[label], width: 3 },
            marker: { symbol: java ? "diamond" : "circle", size: 5, fill: color[label] },
          };
        }),
      });
    }
    for (const [index, label] of Object.values(protocols).entries()) {
      txt(slide, label, 64 + index * 120, 511, 119, 28, { size: 16, color: color[label], bold: true });
    }
    txt(slide, "● Python contínua    ◆ Java tracejada", 572, 511, 644, 30, { size: 16, color: muted });
    txt(slide, unit + " · eixo horizontal em usuários virtuais", 64, 548, 1152, 32,
        { size: 15, color: muted, bold: true });
  } else if (source) {
    const bytes = await fs.readFile(source);
    slide.images.add({
      blob: bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength),
      contentType: "image/png", alt: title, fit: "contain",
      position: { left: 64, top: 139, width: 1152, height: 425 },
    });
  } else {
    txt(slide, "Métrica sem amostras consolidadas.", 64, 200, 1152, 75, { size: 24, color: muted });
  }
  txt(slide, caption, 64, 578, 1140, 62, { size: 16, color: muted });
}

const cover = deck.slides.add();
cover.background.fill = ink;
rect(cover, 64, 102, 6, 436, cyan, "Faixa de capa");
txt(cover, "UNIVERSIDADE DE FORTALEZA", 95, 103, 1100, 33, { size: 14, color: cyan, bold: true });
txt(cover, "TRABALHO 6 — COMPARAÇÃO DE\nTECNOLOGIAS DE INVOCAÇÃO REMOTA\nEM PYTHON E JAVA",
    94, 166, 1120, 260, { size: 39, bold: true, color: paper });
txt(cover, "REST, SOAP 1.1, GraphQL e gRPC", 96, 439, 1120, 65, { size: 24, color: light });
txt(cover, "Prof. Nabor C. Mendonça\nEquipe e matrículas a confirmar", 96, 530, 1120, 85, { size: 17, color: pale });
cover.speakerNotes.text = "Abra com a disciplina, o objetivo e os nomes e matrículas confirmados pela equipe.";

points("Um serviço, oito implementações", [
  ["Usuários, músicas e playlists", "CRUD completo e três consultas relacionais. O contrato define 18 operações de negócio."],
  ["144 exposições funcionais", "Cada linguagem oferece REST, SOAP 1.1, GraphQL e gRPC com domínio próprio."],
  ["Interoperabilidade e comparação", "O mesmo cliente Python invoca as duas pilhas. PostgreSQL, massa e operações são compartilhados."],
], "Fonte: docs/multilang/contrato-funcional.md e docs/multilang/arquitetura.md.");

points("REST e SOAP", [
  ["REST · Fielding, 2000", "Estilo arquitetural de interface uniforme. A API mapeia recursos para URIs e operações para métodos HTTP."],
  ["Vantagem e custo em REST", "Ferramentas HTTP e OpenAPI facilitam inspeção. Respostas fixas podem trazer campos além dos usados pelo cliente."],
  ["SOAP 1.1 · nota W3C de 2000", "Mensagens com envelope XML, tipos XSD, operação descrita no WSDL e SOAP Fault."],
  ["Vantagem e custo em SOAP", "O contrato permite gerar ou vincular clientes e validar mensagens. Envelope e objetos XML acrescentam trabalho."],
], "O enunciado cita SOAP 1.2 como referência. O laboratório implementa SOAP 1.1. Fontes primárias\n"
   + "https://ics.uci.edu/~fielding/pubs/dissertation/rest_arch_style.htm\nhttps://www.w3.org/TR/soap11/");

points("GraphQL e gRPC", [
  ["GraphQL · Facebook, 2012; abertura em 2015", "Schema tipado, queries e mutations. O cliente escolhe a projeção dos campos."],
  ["Vantagem e custo em GraphQL", "A projeção pode reduzir dados transferidos. O servidor valida e executa a consulta, e precisa controlar sua complexidade."],
  ["gRPC · publicação do Google em 2015", "RPC tipado sobre HTTP/2. O .proto orienta a geração de stubs e a serialização com Protocol Buffers."],
  ["Vantagem e custo em gRPC", "Mensagens binárias compactas e contrato comum. Inspeção manual e uso direto em navegador exigem ferramentas próprias."],
], "O benchmark gRPC usa RPCs unários. Fontes primárias\nhttps://www.graphql.org/blog/2015-09-14-graphql/\n"
   + "https://opensource.googleblog.com/2015/02/");

table(base("Modelo relacional", "Fonte: app/models.py. Esclareça que o serviço garante cardinalidade mínima e o banco impõe as FKs."), [
  ["Entidade", "Campos", "Regra"],
  ["Usuário", "id, nome, idade, email, ativo, criado_em", "Email único"],
  ["Música", "id, nome, artista, album, genero, duração, ano", "Pode pertencer a várias playlists"],
  ["Playlist", "id, nome, descricao, publica, criada_em, usuario_id", "Um dono e pelo menos uma música"],
  ["Playlist–música", "playlist_id, musica_id, posicao", "Chave composta e posição única"],
], [225, 501, 426]);

const architecture = base("Dois núcleos sobre o mesmo PostgreSQL",
  "Fonte: compose.yaml, app/service.py e MusicService.java. As oito interfaces usam processos separados.", true);
for (const [x, y, w, h, fill, caption, textColor] of [
  [260, 145, 760, 54, "#1D2A46", "Locust e clientes de integração em Python", paper],
  [64, 235, 556, 82, "#164E9D", "Python\nFastAPI · Spyne · Strawberry · grpcio", paper],
  [660, 235, 556, 82, "#155C58", "Java\nSpring Web · Spring-WS · GraphQL · grpc-java", paper],
  [64, 347, 556, 89, "#1D2A46", "Domínio Python\nSQLAlchemy e psycopg", paper],
  [660, 347, 556, 89, "#1D2A46", "Domínio Java\nSpring JDBC, HikariCP e pgJDBC", paper],
  [260, 488, 760, 60, cyan, "PostgreSQL 17.11 · mesmas tabelas e índices", ink],
]) {
  rect(architecture, x, y, w, h, fill, caption.split("\n")[0]);
  txt(architecture, caption, x + 10, y, w - 20, h,
      { size: 18, color: textColor, bold: true, align: "center", valign: "middle" });
}
for (const [x, y, w, h] of [[639, 199, 2, 17], [341, 213, 598, 2], [341, 214, 2, 21], [938, 214, 2, 21],
                             [341, 317, 2, 30], [938, 317, 2, 30], [341, 436, 2, 52], [938, 436, 2, 52]]) {
  rect(architecture, x, y, w, h, pale, "Ligação entre camadas");
}

codeSlide("REST", "GET /usuarios/1 · HTTP 200 e JSON",
  'elif operation.has_id:\n    def execute(id: int = Path(gt=0, le=MAX_ID)):\n        result = invoke(operation, id)\n        return Response(status_code=204) if (\n            operation.action == "remover"\n        ) else result',
  '@GetMapping("/usuarios/{id}")\nObject obterUsuario(@PathVariable String id) {\n    return read(OBTER_USUARIO, id);\n}',
  "Fonte: app/adapters/rest.py, RestApi.java e results/validation/openapi.json. Consulte Java na porta 8101.");

codeSlide("SOAP 1.1", "obterUsuario · WSDL, envelope XML e tipos XSD",
  'elif operation.has_id:\n    def execute(ctx, id):\n        return run(ctx, id)\n    params = [REQUIRED_ID]\n\n# Em run(), o adaptador chama o domínio.\nresult = invoke(\n    operation, id, present_values(ctx, dados)\n)',
  '@PayloadRoot(namespace = NS,\n             localPart = "obterUsuario")\n@ResponsePayload\nElement obterUsuario(@RequestPayload Element payload)\n        throws SAXException {\n    return invoke(OBTER_USUARIO,\n                  "obterUsuario", payload);\n}',
  "Fontes: app/adapters/soap.py::endpoint, SoapApi.java::obterUsuario e music.wsdl. Cliente Zeep atende as duas portas.", "SOAP");

codeSlide("GraphQL", "usuario · a mesma seleção de campos nas duas pilhas",
  'elif operation.has_id:\n    async def execute(id: strawberry.ID):\n        return await run(id)\n\n# Registro do resolver sob o nome do contrato.\nreturn strawberry.field(\n    resolver=execute, name=operation.graphql\n)',
  'type.dataFetcher(operation.graphql(), environment -> {\n    Long id = operation.hasId()\n        ? parseId(environment.getArgument("id"))\n        : null;\n    return service.invoke(operation, id,\n        input(environment.getArgument("input")));\n});',
  "Fonte: app/adapters/graphql.py, GraphqlApi.java e music.graphqls. O trecho Java mostra o fetcher da consulta de usuário.");

codeSlide("gRPC", "ObterUsuario · mesmo .proto e mensagens Protobuf em HTTP/2",
  'class MusicService(rpc.MusicServiceServicer):\n    pass\n\nfor operation in OPERATIONS:\n    setattr(MusicService, operation.rpc,\n            handler(operation))',
  '@Override\npublic void obterUsuario(IdRequest request,\n        StreamObserver<Usuario> observer) {\n    invoke(OBTER_USUARIO, request,\n            Usuario.newBuilder(), observer);\n}',
  "Fonte: protos/music_service.proto, GrpcApi.java e benchmark/clients.py. A porta Java é 50052.");

table(base("Contratos e representação", "Fonte: docs/multilang/contrato-funcional.md. Mostre null, ausência e false."), [
  ["Tecnologia", "Contrato", "Representação", "Erros"],
  ["REST", "OpenAPI", "HTTP e JSON", "Status e code"],
  ["SOAP 1.1", "WSDL e XSD", "XML, dados, resultado, xsi:nil", "SOAP Fault"],
  ["GraphQL", "Schema tipado", "Query, mutation e mapa de campos", "errors / extensions.code"],
  ["gRPC", "music_service.proto", "Protobuf, optional, oneof, Timestamp", "Status gRPC"],
], [204, 226, 405, 317]);

points("Equivalência exercitada pela rede", [
  ["248 casos F01–F31", "CRUD, relações, erros, null, false, timestamps e rollback nas oito interfaces."],
  ["Interoperabilidade entre pilhas", "Crie por gRPC Java, leia pelas oito APIs e remova por SOAP Python."],
  ["Exclusão concorrente reproduzida", "Em duas regressões JDBC, outro cliente exclui a playlist após o primeiro SELECT. A leitura mantém o snapshot."],
], "Fonte: results/multilang/validation, tests/integration/test_multilang.py e PlaylistSnapshotTest.java.");

table(base("Recursos controlados no Compose", "Fonte: compose.yaml, application.properties, main.py e GrpcServer.java."), [
  ["Recurso", "Python", "Java"],
  ["API", "1 vCPU · 512 MiB", "1 vCPU · 512 MiB"],
  ["Concorrência", "Até 16 workers de execução", "Tomcat 16 ou Netty com executor 16"],
  ["Banco e pool", "SQLAlchemy · máximo 16 conexões", "HikariCP · máximo 16 conexões"],
  ["Runtime", "Python 3.11.13", "Temurin 21.0.9 · Serial GC · heap até 50%"],
], [247, 438, 467]);

points("Metodologia experimental", [
  ["C1, C2 e C3", "Listar 1.000 usuários, listar 20 músicas de uma playlist e criar usuário. A massa é restaurada a cada rodada."],
  ["10, 50 e 100 usuários virtuais", "15 s de aquecimento, 45 s medidos, espera de 50 ms por usuário e timeout de 10 s."],
  ["Uma API por rodada", "72 combinações planejadas, pares em ordem sorteada e semente 602026. SOAP C1 a 100 VUs abre a campanha."],
], "Fonte: benchmark/multilang_campaign.py e docs/multilang/reproducao.md. A prontidão do Spring antecede a janela de medição.");

const count = d.coverage + " · " + d.completed + "/" + d.planned + " rodadas · " + br.format(d.total) + " tentativas";
await figure("Latência mediana das tentativas", "p50_ms", "ms", count,
  "Fonte: " + d.campaign + "/processed/rounds.csv. A mediana inclui as tentativas com falha.");
await figure("Latência média das tentativas", "mean_ms", "ms", "As chamadas mais longas influenciam a média.",
  "Fonte: " + d.campaign + "/processed/rounds.csv. Consulte a visão logarítmica no PDF de defesa.");
await figure("Vazão de sucesso", "success_rps", "respostas validadas/s", "SOAP C1 apresenta zero sucessos/s a 100 usuários nas duas pilhas.",
  "Fonte: " + d.campaign + "/processed/rounds.csv. Cruze vazão com p95 e taxa de falhas.");
await figure("Latência na cauda", "p95_ms", "ms", "P95 das tentativas. Timeouts deslocam a cauda perto de 10 s nas rodadas críticas.",
  "Fonte: " + d.campaign + "/independent-audit.json. Compare os percentis de sucesso e falha.");
await figure("P99 das tentativas", "p99_ms", "ms", "O P99 descreve a extremidade da distribuição.",
  "Fonte: " + d.campaign + "/independent-audit.json. Inclui as tentativas que falharam.");
await figure("Latência P95 das respostas de sucesso", "success_p95_ms", "ms", "As células sem resposta validada ficam sem ponto.",
  "Fonte: " + d.campaign + "/independent-audit.json. Os P95s de sucesso e de falha são calculados em conjuntos distintos.", false);
await figure("Vazão total", "rps", "tentativas/s", "Cada tentativa iniciada na janela contribui para a vazão total.",
  "Fonte: " + d.campaign + "/processed/rounds.csv. O denominador é 45 s.");
await figure("Taxa de falhas", "failure_pct", "%", "A proporção usa as tentativas da própria rodada.",
  "Fonte: " + d.campaign + "/independent-audit.json. A causa de cada falha vem das amostras.");
if (d.failed_rows.length) {
  table(base("Rodadas com falhas registradas",
    "Fonte: " + d.campaign + "/independent-audit.json. Reconciliação de C3 no aquecimento e medição. "
    + d.writes.join(" ")), [
    ["Cenário / VUs", "Pilha", "Tentativas", "Sucessos", "Falhas", "Falhas %"],
    ...d.failed_rows.map(row => [row[0] + " / " + row[1], row[2], ...row.slice(3, 6).map(value =>
      br.format(Number(value))), row[6] + "%"]),
  ], [175, 240, 190, 190, 180, 177]);
}
await figure("Tamanho da resposta", "mean_bytes", "bytes", "Bytes do corpo HTTP ou da mensagem gRPC nas chamadas que tiveram sucesso.",
  "Fonte: " + d.campaign + "/processed/rounds.csv. Cada protocolo devolve a mesma informação de domínio.");
await figure("CPU da API", "api_cpu_pct", "% de um núcleo", "Maior média de CPU da API observada · " + d.api_peak,
  "Fonte: " + d.campaign + "/processed/rounds.csv. Cruze com memória, CPU do banco e CPU externa.");
await figure("Memória da API", "api_mem_mib", "MiB", "Média das amostras do contêiner em cada rodada.",
  "Fonte: " + d.campaign + "/processed/rounds.csv. A medição abrange todo o contêiner, incluindo memória nativa.");

points("Destaques da comparação", [
  ["Vazão útil nos pares", d.outcomes[1] ?? "Pares indisponíveis."],
  ["Maior vazão de sucesso observada", d.extrema.success_rps],
  ["Menor mediana entre respostas de sucesso", d.extrema.success_p50_ms],
  ["Maior memória média da API observada", d.extrema.api_mem_mib],
], "Os máximos e mínimos indicam as células observadas. Leia o cenário e a carga. "
   + d.outcomes.join(" ") + "\nFonte: " + d.campaign + "/processed/rounds.csv.");

points("SOAP C1 com 100 usuários", [
  ...d.soap.slice(1).map((message, index) => [index === 0 ? "Python" : "Java",
    message.replace(/^[^·]+ · C1 \/ 100 VUs · /, "").split(", p50")[0] + "."]),
  ["Zero respostas validadas", "Vazão de sucesso de 0/s em ambas as pilhas. Latência e payload de sucesso indisponíveis."],
], d.soap.concat(d.soap_telemetry).join("\n") + "\nFontes: amostras, logs e auditorias de SOAP C1 a 100 usuários.");

points("Evidência sobre os timeouts", [
  ["Fatos medidos", "CPU das duas APIs próxima à quota. Fila do Waitress registrada em log. Pausas Serial GC registradas na janela Java."],
  ["Inferência", "Os dados apontam para pressão no atendimento da API. As duas pilhas usam a mesma listagem ampla e o mesmo cliente SOAP."],
  ["Hipóteses e limites", "Fila, serialização, pausas e pool podem contribuir. O experimento não mediu essas parcelas isoladamente."],
], d.soap_telemetry.join("\n") + "\nO cliente registrou ReadTimeout. O profiler e as métricas de fila Tomcat, pool e SQL por chamada estavam ausentes.");

points("Prontidão e aquecimento", [
  ["Tempo até o primeiro healthcheck aprovado", Object.entries(d.startups).map(([name, value]) => name + " " + value + " s").join(" · ")],
  ["A medição começa depois da rampa", "O Locust grava janelas de 5 s no aquecimento. O log da JVM registra alocação e pausas de GC."],
  ["Causas concorrentes", "JIT, classe, pool, persistência de conexão e cache podem contribuir. Startup e latência figuram em medidas distintas."],
], "Fontes: compose.yaml, timing.json, complete.json e api.log da campanha " + d.id + ".");

points("Conclusões e limites", [
  [count, br.format(d.successes) + " sucessos, " + br.format(d.failures) + " falhas, "
    + br.format(d.timeouts) + " timeouts e " + br.format(d.semantic) + " falhas semânticas."],
  ["Desempenho varia com cenário e pilha", "Leia RPS de sucesso, P95 e memória no mesmo par. A tecnologia, a JVM ou Python, o framework, o banco e os drivers compõem o tratamento."],
  ["Uma repetição por combinação", "As medições são locais a Windows/WSL2. O histórico Python antecede a correção de concorrência e tem seu próprio conjunto de dados."],
], "Use docs/multilang/analise-desempenho.md para fundamentar comparações numéricas e limitações.", true);

points("Referências e reprodução", [
  ["Especificações", "Fielding, REST. W3C, SOAP 1.1. GraphQL Specification. Protocol Buffers e gRPC."],
  ["Ferramentas", "Python, Spring Boot 3.5, Spring Web Services, Spring for GraphQL, PostgreSQL e Locust."],
  ["Evidências do Trabalho 6", "docs/multilang/reproducao.md · matriz funcional · CSVs e auditorias em results/multilang."],
], [
  "https://ics.uci.edu/~fielding/pubs/dissertation/rest_arch_style.htm",
  "https://www.w3.org/TR/2000/NOTE-SOAP-20000508/",
  "https://spec.graphql.org/",
  "https://grpc.io/docs/languages/java/basics/",
  "https://docs.spring.io/spring-boot/3.5/system-requirements.html",
  "https://docs.locust.io/",
].join("\n"));

await fs.mkdir(staging, { recursive: true });
await fs.mkdir(path.dirname(output), { recursive: true });
const draft = path.join(staging, "candidate.pptx");
await (await PresentationFile.exportPptx(deck)).save(draft);
const validationTools = path.join(skill, "container_tools");
const { finalizePresentation } = await import(pathToFileURL(
  path.join(validationTools, "artifact_tool_utils.mjs"),
).href);
await finalizePresentation({
  workspaceDir: workspace, candidatePath: draft, finalPath: output,
  explicitTotalSlideCount: deck.slides.items.length,
  requiredNativeTableOwnerSlides: tableSlides, requiredNativeChartOwnerSlides: chartSlides,
  materializeLiteralChartWorkbooks: chartSlides.length > 0,
  fontPolicy: { basis: "design", families: ["Aptos", "Consolas"] },
  pythonExecutable: python,
  integrityValidatorPath: path.join(validationTools, "inspect_presentation_package_integrity.py"),
  layoutValidatorPath: path.join(validationTools, "inspect_presentation_layout_geometry.py"),
  layoutArgs: ["--expected-slide-size-emu", "12192000,6858000", "--validate-heading-fit",
    ...tableSlides.flatMap(number => ["--require-native-table-slide", String(number)])],
  verifyArtifactToolImport: true,
  receiptPath: path.join(staging, "validation.json"),
});
