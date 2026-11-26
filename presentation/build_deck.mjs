import fs from "node:fs/promises";
import path from "node:path";
import { pathToFileURL } from "node:url";

const root = process.cwd();
const runtime = process.env.RUNTIME_NODE_MODULES;
if (!runtime) throw new Error("Defina RUNTIME_NODE_MODULES para o runtime de apresentações.");
const { Presentation, PresentationFile } = await import(pathToFileURL(
  path.join(runtime, "@oai/artifact-tool/dist/artifact_tool.mjs"),
).href);
const input = process.argv[2];
const output = process.argv[3];
const preview = process.argv[4];
const data = input === "draft" ? null : JSON.parse(await fs.readFile(input, "utf8"));
const deck = Presentation.create({ slideSize: { width: 1280, height: 720 } });
const ink = "#0B1020", paper = "#F3F7FF", blue = "#3478FF";
const cyan = "#00D9FF", muted = "#435475", pale = "#AABAD5";
const protocols = [
  ["rest", "REST", "#2477D9"], ["soap", "SOAP", "#C05A19"],
  ["graphql", "GraphQL", "#9C3DA6"], ["grpc", "gRPC", "#008979"],
];
const scenarios = [["C1", "Leitura de usuários"], ["C2", "Músicas da playlist"], ["C3", "Criação de usuário"]];
const noLine = { fill: "none", width: 0 };
const f = new Intl.NumberFormat("pt-BR", { maximumFractionDigits: 1 });
const n = (value) => value == null ? "indisp." : f.format(value);

function text(slide, value, x, y, w, h, options = {}) {
  const shape = slide.shapes.add({
    name: options.name ?? value.split("\n")[0].slice(0, 65),
    geometry: "textbox",
    position: { left: x, top: y, width: w, height: h },
    fill: "none", line: noLine,
  });
  shape.text = value;
  shape.text.style = {
    typeface: options.code ? "Consolas" : "Aptos",
    fontSize: `${options.size ?? 23}pt`,
    bold: options.bold ?? false, color: options.color ?? ink,
    alignment: options.align ?? "left",
    verticalAlignment: options.valign ?? "top",
    autoFit: "none", wrap: "wrap", insets: 0,
  };
  return shape;
}

function block(slide, x, y, w, h, color, name) {
  return slide.shapes.add({
    name, geometry: "rect",
    position: { left: x, top: y, width: w, height: h },
    fill: color, line: noLine,
  });
}

function base(title, section, notes, dark = false) {
  const slide = deck.slides.add();
  slide.background.fill = dark ? ink : paper;
  const main = dark ? paper : ink;
  const subdued = dark ? pale : muted;
  text(slide, section.toUpperCase(), 64, 44, 850, 30, {
    size: 12, color: dark ? cyan : "#074EB1", bold: true,
  });
  text(slide, title, 64, 83, 1152, 80, { size: 38, bold: true, color: main });
  block(slide, 64, 654, 1152, 1, dark ? "#526080" : "#BDCBE0", "Linha de rodapé");
  text(slide, "MUSIC SERVICE  /  COMPUTAÇÃO DISTRIBUÍDA", 64, 669, 900, 24, {
    size: 10, color: subdued, bold: true,
  });
  text(slide, String(deck.slides.items.length).padStart(2, "0"), 1152, 666, 64, 25, {
    size: 12, color: subdued, align: "right",
  });
  slide.speakerNotes.text = notes ?? "";
  return slide;
}

function points(slide, rows, width = 1140, y = 172, step = 112) {
  for (const [i, [label, detail]] of rows.entries()) {
    const top = y + i * step;
    text(slide, label, 64, top, width, 37, { size: 23, bold: true });
    text(slide, detail, 64, top + 43, width, step - 45, { size: 19, color: muted });
  }
}

function protocol(title, color, items, code, notes) {
  const slide = base(title, "Tecnologias de invocação", notes);
  for (const [i, [label, detail]] of items.entries()) {
    text(slide, label, 64, 172 + i * 145, 510, 32, { size: 21, bold: true, color });
    text(slide, detail, 64, 210 + i * 145, 530, 86, { size: 18.5 });
  }
  block(slide, 638, 177, 578, 350, ink, "Fundo do exemplo Python");
  text(slide, "PYTHON  /  CONSULTAR USUÁRIO 1", 663, 202, 525, 29, {
    size: 11, color: cyan, bold: true,
  });
  text(slide, code, 663, 246, 540, 264, { size: 15, color: paper, code: true });
  text(slide, "Mesma operação de domínio nas quatro interfaces.", 638, 545, 570, 50,
    { size: 15, color: muted });
}

function diagramNode(slide, label, x, y, w, h, foreground, background) {
  block(slide, x, y, w, h, background, "Nó " + label);
  text(slide, label, x + 8, y, w - 16, h, {
    color: foreground, size: 17, bold: true, align: "center", valign: "middle",
  });
}

function table(slide, rows, widths, x, y, lineHeight = 64, size = 16) {
  const object = slide.tables.add({
    rows: rows.length, columns: rows[0].length,
    left: x, top: y, width: widths.reduce((a, b) => a + b), height: rows.length * lineHeight,
    columnWidths: widths, values: rows,
  });
  for (const [i, row] of rows.entries()) {
    object.rows[i].height = lineHeight;
    for (const j of row.keys()) {
      const cell = object.getCell(i, j);
      cell.fill = i === 0 ? "#152442" : i % 2 ? "#FDFEFF" : "#E4ECF8";
      cell.text.style = {
        typeface: "Aptos", fontSize: `${size}pt`, color: i === 0 ? paper : ink,
        bold: i === 0 || j === 0, insets: { left: 12, right: 10, top: 8, bottom: 6 },
        verticalAlignment: "middle",
      };
    }
  }
  return object;
}

const cover = deck.slides.add();
cover.background.fill = ink;
block(cover, 64, 76, 7, 453, cyan, "Faixa de capa");
text(cover, "UNIVERSIDADE DE FORTALEZA", 96, 76, 1080, 34, {
  size: 15, bold: true, color: cyan,
});
text(cover, "TRABALHO 6 —\nCOMPUTAÇÃO DISTRIBUÍDA", 96, 142, 1110, 214, {
  size: 49, bold: true, color: paper,
});
text(cover, "Comparação de tecnologias de invocação de serviços remotos:\nREST, SOAP, GraphQL e gRPC", 100, 376, 1070, 98, {
  size: 24, color: pale,
});
text(cover, "Prof. Nabor C. Mendonça", 100, 515, 1010, 40, {
  size: 19, color: paper, bold: true,
});
text(cover, "Integrantes e matrículas: preenchimento pendente", 100, 573, 1060, 44, {
  size: 17, color: pale,
});
cover.speakerNotes.text = "Identifique os integrantes e apresente o objetivo da comparação.";

const objective = base("Um serviço com quatro interfaces", "Objetivo acadêmico",
  "O enunciado exige quatro implementações, gerenciamento dos três recursos e testes sob diferentes cargas. O Music Service implementa 18 operações de negócio, que produzem 72 exposições ao todo.");
points(objective, [
  ["Recursos e relações", "Criar, consultar, atualizar e remover usuários, músicas e playlists. Consultar as relações em ambos os sentidos."],
  ["Equivalência", "Expor as mesmas 18 operações com o mesmo banco, regras, atributos e ordem de resultados."],
  ["Comparação experimental", "Medir latência, vazão, falhas, corpo da resposta e recursos em três cargas de trabalho."],
], 1130, 177, 137);

const model = base("Modelo de dados ampliado", "Music Service",
  "O enunciado definiu atributos mínimos. A equipe ampliou os campos. A playlist pertence a um usuário, contém ao menos uma música e preserva a ordem da associação. A tabela de ligação tem chave composta e uma posição única por playlist.");
table(model, [
  ["Entidade", "Campos do modelo", "Regra de relacionamento"],
  ["Usuário", "id, nome, idade, e-mail, ativo, criado_em", "Pode possuir 0 ou mais playlists"],
  ["Playlist", "id, nome, descrição, pública, criada_em, usuario_id", "Tem 1 dono e pelo menos 1 música"],
  ["Música", "id, nome, artista, álbum, gênero, duração, ano", "Pode pertencer a 0 ou mais playlists"],
  ["Playlist–música", "playlist_id, musica_id, posição", "Chave composta e posição única"],
], [220, 530, 402], 64, 172, 73, 16);

const architecture = base("Arquitetura compartilhada", "Music Service",
  "Cada adaptador traduz entrada e saída. invoke abre uma transação SQLAlchemy por chamada e o repositório executa consultas comuns. Cada rodada mantém uma API ativa. A cota de uma CPU limita tempo de processamento do contêiner.",
  true);
diagramNode(architecture, "Clientes Python e Locust", 64, 176, 1152, 63, paper, "#172542");
for (const [i, [, label, color]] of protocols.entries()) {
  const x = 64 + i * 294;
  block(architecture, x + 132, 239, 3, 30, pale, "Ligação cliente");
  diagramNode(architecture, label, x, 270, 270, 64, paper, color);
  block(architecture, x + 132, 334, 3, 30, pale, "Ligação adaptador");
}
diagramNode(architecture, "Contrato e serviço de domínio", 64, 365, 1152, 66, ink, cyan);
block(architecture, 638, 431, 3, 31, pale, "Ligação domínio");
diagramNode(architecture, "Repositório SQLAlchemy  →  PostgreSQL", 64, 462, 1152, 75, paper, "#172542");
text(architecture, "Transação, validação e consultas compartilhadas", 64, 565, 1152, 42, {
  size: 17, color: pale, align: "center",
});

protocol("REST", "#155BA9", [
  ["Origem", "Roy Fielding formalizou o estilo arquitetural para sistemas hipermídia distribuídos em 2000."],
  ["Implementação", "Recursos e métodos HTTP/1.1, JSON, códigos HTTP e OpenAPI gerado pelo FastAPI."],
  ["Vantagem e custo", "Integra bem com clientes HTTP. A representação fixa pode devolver campos além dos necessários."],
], `import requests

res = requests.get(
    "http://localhost:8001/usuarios/1",
    timeout=10,
)
usuario = res.json()`, "Fonte: Fielding, cap. 5 (https://ics.uci.edu/~fielding/pubs/dissertation/rest_arch_style.htm). Neste projeto, OpenAPI documenta as rotas. A implementação explora recursos e métodos HTTP. Hipermídia para navegação está fora do escopo.");

protocol("SOAP 1.1", "#A24D13", [
  ["Origem", "A nota do W3C de 2000 descreve o protocolo SOAP 1.1 e seu envelope XML."],
  ["Implementação", "Spyne gera WSDL e XSD. Zeep interpreta o contrato. Waitress serve SOAP sobre HTTP/1.1."],
  ["Vantagem e custo", "WSDL e tipos XML facilitam integração contratual. Envelopes e parsing aumentam volume e trabalho."],
], `from zeep import Client

base = "http://localhost:8003/"
soap = Client(base + "?wsdl")
binding = next(iter(soap.wsdl.bindings))
svc = soap.create_service(binding, base)
usuario = svc.obterUsuario(id=1)`, "Fontes: W3C SOAP 1.1 (https://www.w3.org/TR/soap11/) e SOAP 1.2 (https://www.w3.org/TR/soap12/). A versão 1.2 aparece no enunciado como referência. A implementação usa 1.1. O endereço explícito do binding funciona com a porta publicada no Compose.");

protocol("GraphQL", "#873291", [
  ["Origem", "Criado no Facebook em 2012 para aplicações clientes e aberto em 2015."],
  ["Implementação", "Linguagem e runtime com schema tipado. Strawberry executa nove queries e nove mutations sobre HTTP/1.1."],
  ["Vantagem e custo", "O cliente escolhe campos. A execução da seleção e o controle de custo de resolvers exigem atenção."],
], `import requests

q = """{ usuario(id: "1") {
  id nome idade email ativo criadoEm
} }"""
url = "http://localhost:8002/graphql"
usuario = requests.post(
    url, json={"query": q}, timeout=10,
).json()["data"]["usuario"]`, "Fontes: GraphQL, anúncio de 2015 (https://www.graphql.org/blog/2015-09-14-graphql/) e Strawberry (https://strawberry.rocks/docs/integrations/fastapi). No benchmark foram selecionados todos os atributos. O cliente registra como falha qualquer presença de errors.");

protocol("gRPC", "#006C61", [
  ["Origem", "O Google abriu o framework gRPC em 2015, a partir da experiência com o Stubby."],
  ["Implementação", "RPC unário sobre HTTP/2, mensagens Protobuf e stubs gerados a partir de music_service.proto."],
  ["Vantagem e custo", "Contrato e mensagens compactas ajudam serviços internos. Clientes precisam de geração e suporte gRPC."],
], `import grpc
from protos import music_service_pb2 as pb
from protos import music_service_pb2_grpc as rpc

with grpc.insecure_channel(
    "localhost:50051"
) as channel:
    stub = rpc.MusicServiceStub(channel)
    usuario = stub.ObterUsuario(
        pb.IdRequest(id=1), timeout=10)`, "Fontes: anúncio do gRPC (https://developers.googleblog.com/en/introducing-grpc-a-new-open-source-http2-rpc-framework/) e tutorial Python (https://grpc.io/docs/languages/python/basics/). O benchmark reutiliza um canal por usuário virtual.");

const comparison = base("Contratos, transporte e erros", "Comparação",
  "REST atende bem ecossistemas HTTP. SOAP é útil em integrações que exigem WSDL e XML. GraphQL favorece diferentes seleções por cliente. gRPC favorece serviços com contrato gerado. Comparar esses contextos separa ergonomia do desempenho deste experimento.");
table(comparison, [
  ["Interface", "Contrato", "Mensagem e transporte", "Erro no cliente"],
  ["REST", "OpenAPI", "JSON · HTTP/1.1", "Status HTTP e código"],
  ["SOAP 1.1", "WSDL e XSD", "Envelope XML · HTTP/1.1", "SOAP Fault"],
  ["GraphQL", "Schema tipado", "Documento GraphQL e JSON · HTTP/1.1", "Campo errors"],
  ["gRPC", ".proto e stubs", "Protobuf · HTTP/2", "Status gRPC"],
], [187, 264, 422, 279], 64, 175, 77);

const demo = base("Equivalência pela rede", "Validação funcional",
  "Mostre o mesmo usuário fictício retornado por uma das quatro interfaces. Os casos F01–F23 vêm do guia. F24–F31 ampliam erro e integridade. Os testes conferem todos os campos e a ordem das relações em formato canônico.");
points(demo, [
  ["124 casos de integração", "F01–F31 em cada interface, via HTTP, Zeep ou stubs reais. Mais 16 testes unitários."],
  ["Cenário de demonstração", "Usuário 1 é Ana. A playlist Estudos contém Música A e Música B nessa ordem."],
  ["Integridade e presença", "Criação, exclusão, e-mail duplicado, NULL, false e 0, timestamp e atualização atômica."],
], 1140, 177, 135);

const engineering = base("Experiência de implementação", "Comparação",
  "O primeiro protótipo do Spyne falhou ao importar no Python 3.13. Em Docker, Python 3.11.13 passou WSDL e ping via Zeep. GraphQL exige retirar acesso síncrono ao banco do loop. Presença no Protobuf e xsi:nil no SOAP foram essenciais para representar atualizações.");
table(engineering, [
  ["Interface", "Adaptação exercitada", "Aprendizado"],
  ["REST", "Schemas Pydantic e status HTTP", "OpenAPI facilita inspeção das entradas"],
  ["SOAP 1.1", "XSD, WSDL, arrays e xsi:nil", "Zeep valida o contrato antes de enviar"],
  ["GraphQL", "UNSET e pool para SQL síncrono", "HTTP 200 pode transportar falha"],
  ["gRPC", "optional, oneof e Timestamp", "Presença preserva false e zero"],
], [185, 498, 469], 64, 174, 75);

const method = base("Metodologia experimental", "Locust e PostgreSQL",
  `A rampa usa ceil(usuários/5) usuários por segundo. Validação e espera ficam fora da latência. A janela selecionou pelo início da chamada. ${data?.review ? data.review.drained + " chamadas completaram na drenagem. O host tinha 16 GiB instalados e 0,62 GiB de RAM disponível na captura inicial. O daemon tinha 7,44 GiB." : ""} Ambiente: ${data?.environment.cpu_model ?? "Intel Core Ultra 7 155H"}, Debian em Docker Desktop/WSL2, PostgreSQL 17.11.`);
points(method, [
  ["Três operações", "C1 lista 1.000 usuários. C2 lista as 20 músicas de uma playlist. C3 cria um usuário válido."],
  ["10, 50 e 100 usuários virtuais", "Aquecimento de 15 s e janela estável de 45 s. Espera de 50 ms por usuário. Ordem com semente fixa."],
  ["Recursos e estado inicial", data?.review
    ? "VM Docker com 7,44 GiB. Cada API recebeu 1 vCPU e 512 MiB. Seed idêntico e 12 pilotos separados."
    : "Uma API por vez, 1 vCPU e 512 MiB. Seed idêntico entre rodadas. 12 pilotos separados da coleta."],
], 1140, 177, 136);

function measured(title, metric, axisTitle, notesKey) {
  const slide = base(title, "Resultados da campanha oficial",
    data?.findings[notesKey]?.speech ?? "Resultado gerado a partir da campanha oficial auditada.");
  if (!data) return;
  const users = [...new Set(data.rounds.map((row) => row.users))].sort((a, b) => a - b);
  const chartStyle = { fontSize: 14, typeface: "Aptos", fill: muted };
  scenarios.forEach(([scenario, label], i) => {
    const x = 65 + 385 * i;
    text(slide, `${scenario}  ${label}`, x, 166, 370, 35, { size: 15, bold: true });
    const series = protocols.map(([key, name, color]) => ({
      name, fill: color, smooth: false, line: { fill: color, width: 2.4 },
      marker: { symbol: "circle", size: 5, fill: color },
      values: users.map((count) => data.rounds.find((row) =>
        row.scenario === scenario && row.protocol === key && row.users === count)?.[metric] ?? null),
    }));
    slide.charts.add("line", {
      position: { left: x, top: 205, width: 363, height: 277 },
      categories: users.map(String), series, hasLegend: false,
      lineOptions: { grouping: "standard", smooth: false },
      plotAreaFill: "#FFFFFF", chartFill: "#FFFFFF",
      xAxis: { textStyle: chartStyle },
      yAxis: { min: 0, textStyle: chartStyle, majorGridlines: { fill: "#DDE5F2", width: 1 } },
    });
  });
  text(slide, `${axisTitle} por quantidade de usuários virtuais. Escala vertical própria por cenário.`,
    65, 498, 1150, 36, { size: 14, color: muted });
  protocols.forEach(([, name, color], i) => {
    block(slide, 67 + 175 * i, 547, 23, 6, color, "Amostra de legenda " + name);
    text(slide, name, 98 + 175 * i, 536, 128, 31, { size: 15, bold: true });
  });
  text(slide, data.findings[notesKey].headline, 65, 584, 1150, 58, { size: 17, bold: true });
}

measured("Latência mediana", "p50_ms", "Milissegundos", "latency");
measured("Vazão de sucesso", "success_rps", "Sucessos por segundo", "throughput");
measured("Latência de cauda", "p95_ms", "P95 em milissegundos", "tail");

const sizes = base("Corpo da resposta", "Resultados da campanha oficial",
  data?.findings.payload.speech ?? "Tamanho serializado, sem bytes de transporte.");
if (data) {
  const referenceLoad = Math.min(...data.rounds.map((row) => row.users));
  scenarios.forEach(([scenario, label], i) => {
    const x = 65 + 385 * i;
    text(sizes, `${scenario}  ${label}`, x, 165, 370, 35, { size: 15, bold: true });
    const rows = protocols.map(([key]) => data.rounds.find((row) =>
      row.scenario === scenario && row.protocol === key && row.users === referenceLoad));
    sizes.charts.add("bar", {
      position: { left: x, top: 202, width: 363, height: 293 },
      categories: protocols.map(([, label]) => label),
      series: [{
        name: "Bytes por resposta", values: rows.map((row) => row?.mean_bytes ?? null),
        points: protocols.map(([, , fill], idx) => ({ idx, fill })),
      }],
      barOptions: { direction: "column", grouping: "clustered" },
      hasLegend: false, chartFill: "#FFFFFF",
      yAxis: { min: 0, textStyle: { fontSize: 12, typeface: "Aptos" },
        majorGridlines: { fill: "#DDE5F2", width: 1 } },
      xAxis: { textStyle: { fontSize: 12, typeface: "Aptos" } },
    });
  });
  text(sizes, `Bytes por corpo bem-sucedido a ${referenceLoad} usuários. Escala própria por cenário.`,
    65, 515, 1150, 37, { size: 15, color: muted });
  text(sizes, data.findings.payload.headline, 65, 574, 1150, 60, { size: 18, bold: true });
}

measured("CPU das APIs", "api_cpu_pct", "Percentual de uma CPU lógica", "resources");

const results = base("Falhas e comportamento observado", "Análise crítica",
  data?.review
    ? `${data.findings.failures.speech} O Waitress registrou fila máxima de ${data.review.soap.depth_max}. Média dos 39 sucessos 9,57 s. Média dos timeouts 10,01 s. A medição não separou os custos de fila, XML ou banco.`
    : data?.findings.failures.speech ?? "O percentual de falhas usa todas as chamadas iniciadas durante a janela estável.");
if (data) {
  const worst = data.rounds.reduce((a, b) => a.failure_pct >= b.failure_pct ? a : b);
  const users = [...new Set(data.rounds.map((row) => row.users))].sort((a, b) => a - b);
  text(results, `Taxa de falhas no cenário ${worst.scenario}`, 64, 171, 585, 44,
    { size: 20, bold: true });
  results.charts.add("line", {
    position: { left: 64, top: 215, width: 578, height: 305 },
    categories: users.map(String),
    series: protocols.map(([key, name, color]) => ({
      name, fill: color, smooth: false, line: { fill: color, width: 2.4 },
      marker: { symbol: "circle", size: 5, fill: color },
      values: users.map((count) => data.rounds.find((row) =>
        row.scenario === worst.scenario && row.protocol === key && row.users === count)?.failure_pct ?? null),
    })),
    lineOptions: { grouping: "standard", smooth: false },
    hasLegend: true, legend: { position: "bottom", textStyle: { typeface: "Aptos", fontSize: 13 } },
    chartFill: "#FFFFFF", plotAreaFill: "#FFFFFF",
    xAxis: { textStyle: { typeface: "Aptos", fontSize: 13 } },
    yAxis: { min: 0, max: 100, textStyle: { typeface: "Aptos", fontSize: 13 },
      majorGridlines: { fill: "#DDE5F2", width: 1 } },
  });
  text(results, "Percentual de falhas por usuários virtuais.", 64, 534, 560, 55,
    { size: 15, color: muted });
  text(results, `${n(data.audit.failures)} falhas em ${n(data.audit.requests)} chamadas`, 676, 172, 533, 74,
    { size: 22, bold: true });
  const worstLabel = protocols.find(([key]) => key === worst.protocol)[1];
  text(results, data.audit.failures
    ? data.review
      ? `SOAP em C1 a 100 usuários: 391/430 timeouts de leitura. API em 100,5% de CPU e fila registrada de até ${data.review.soap.depth_max}.`
      : `${worstLabel} a ${worst.users} usuários em ${worst.scenario} registrou ${n(worst.failure_pct)}% de falhas.`
    : "Todas as rodadas registraram zero falhas.", 676, 253, 540, 92, { size: 19, color: muted });
  text(results, "Variação entre cargas", 676, 370, 520, 42, { size: 20, bold: true });
  text(results, data.findings.anomalies.headline, 676, 418, 540, 144, { size: 18, color: muted });
}

const limits = base("Limites da comparação", "Análise crítica",
  data?.findings.limits.speech ?? "A carga foi executada em ambiente Docker local. As bibliotecas e os servidores fazem parte do que foi medido.");
points(limits, [
  ["Um computador", "Banco, API e gerador compartilham o mesmo host Windows/WSL2. A cota limita CPU, sem reservar um núcleo físico."],
  [data?.repetitions > 1 ? "Dispersão experimental" : "Uma repetição por combinação", data?.repetitions > 1
    ? "A variação entre rodadas é relatada nos gráficos e CSVs. As figuras dos slides usam a mediana por configuração."
    : "Percentis descrevem as chamadas de uma rodada. A variabilidade entre rodadas ainda precisa de repetições."],
  ["Ambiente e escopo", "Rede de contêineres local, subconjunto de três operações e implementações Python específicas."],
], 1150, 176, 137);

const conclusion = base("Conclusões do Music Service", "Síntese",
  data?.findings.conclusion.speech ?? "O Music Service conclui a equivalência funcional. As comparações quantitativas vêm das rodadas oficiais auditadas.", true);
text(conclusion, "72 exposições funcionais", 64, 186, 1100, 78, { size: 42, color: cyan, bold: true });
text(conclusion, "O mesmo domínio, contratos e formatos de resposta diferentes.", 64, 280, 1100, 95, {
  size: 27, color: paper,
});
if (data) {
  text(conclusion, data.findings.conclusion.headline, 64, 399, 1100, 138, { size: 27, color: pale });
}

const refs = base("Referências", "Fontes primárias",
  "A bibliografia completa está em presentation/referencias.md. O estudo de Brito e Valente mediu esforço para implementar consultas e dá contexto à comparação de ergonomia.");
points(refs, [
  ["REST e SOAP", "Fielding (2000), dissertação, capítulo 5. W3C (2000), SOAP 1.1. W3C (2007), SOAP 1.2, segunda edição."],
  ["GraphQL e gRPC", "Byron (2015), anúncio do GraphQL. Google Developers (2015), anúncio do gRPC. Guias de Strawberry e grpcio."],
  ["Estudo e instrumentação", "Brito e Valente, REST vs GraphQL: A Controlled Experiment, ICSA 2020. Documentação do Locust."],
], 1150, 173, 138);

await fs.mkdir(path.dirname(output), { recursive: true });
const pptx = await PresentationFile.exportPptx(deck);
await pptx.save(output);
if (preview) {
  await fs.mkdir(preview, { recursive: true });
  for (const [i, slide] of deck.slides.items.entries()) {
    const png = await deck.export({ slide, format: "png", scale: 1 });
    await fs.writeFile(path.join(preview, `slide-${String(i + 1).padStart(2, "0")}.png`),
      new Uint8Array(await png.arrayBuffer()));
  }
}
console.log(`Exportados ${deck.slides.items.length} slides para ${path.relative(root, output)}`);
