"""Resume o CSV e as duas auditorias para a defesa, os slides e os PDFs."""
import argparse
import csv
import gzip
import json
import math
from collections import defaultdict
from datetime import datetime
from pathlib import Path
import re
from statistics import median

HISTORICAL = Path("results/official/9d10f1cf65d0/20261124T012040Z")
PROTOCOLS = {"rest": "REST", "soap": "SOAP", "graphql": "GraphQL", "grpc": "gRPC"}
LANGUAGES = {"python": "Python", "java": "Java"}
SCENARIOS = {"C1": "Listar 1.000 usuários", "C2": "Listar 20 músicas de uma playlist", "C3": "Criar um usuário"}
PLOT_METRICS = (
    "mean_ms", "p50_ms", "p95_ms", "p99_ms", "success_p95_ms", "failure_p95_ms", "rps",
    "success_rps", "failure_pct", "mean_bytes", "api_cpu_pct", "api_mem_mib", "db_cpu_pct",
    "db_mem_mib", "load_cpu_pct", "startup_elapsed_s",
)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def fmt(value, places=1):
    if value in (None, "") or not math.isfinite(float(value)):
        return "—"
    return f"{float(value):,.{places}f}".replace(",", "|").replace(".", ",").replace("|", ".")


def rounds(campaign):
    with (campaign / "processed/rounds.csv").open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def row_key(row):
    return row["scenario"], row["protocol"], int(row["users"]), row["language"]


def memory(row):
    return float(row["api_mem_mib"])


def line(row):
    if row is None:
        return "Amostra indisponível."
    return (f"{fmt(row['total'], 0)} tentativas, {fmt(row['failures'], 0)} falhas ({fmt(row['failure_pct'], 2)}%), "
            f"p50 das tentativas {fmt(row['p50_ms'])} ms, p95 {fmt(row['p95_ms'])} ms, "
            f"{fmt(row['success_rps'])} sucessos/s, {fmt(row['api_cpu_pct'])}% de CPU e "
            f"{fmt(row['api_mem_mib'])} MiB na API.")


def stack(row):
    return f"{PROTOCOLS[row['protocol']]} {LANGUAGES[row['language']]}"


def time_windows(rows, independent):
    windows = defaultdict(lambda: defaultdict(list))
    for row in rows:
        for sample in independent[row["id"]].get("warmup_windows", []):
            if sample["start_s"] < float(row["warmup_s"]):
                windows[row["language"]][sample["start_s"]].append(sample["mean_ms"])
    return {language: {str(begin): median(values) for begin, values in sorted(group.items())}
            for language, group in windows.items()}


def measured_drift(campaign, rows):
    shifts = defaultdict(list)
    for row in rows:
        duration = float(row["duration_effective_s"])
        if duration < 45 - 0.01:
            continue
        first, last = [], []
        with gzip.open(campaign / "raw" / row["id"] / "samples.csv.gz", "rt", encoding="utf-8") as stream:
            for sample in csv.DictReader(stream):
                if sample["ok"] == "0":
                    continue
                elapsed = float(sample["elapsed_s"])
                if elapsed < 15:
                    first.append(float(sample["latency_ms"]))
                elif elapsed >= duration - 15:
                    last.append(float(sample["latency_ms"]))
        if first and last:
            shifts[row["language"], row["scenario"]].append(100 * (median(last) / median(first) - 1))
    return [f"{LANGUAGES[lang]} {scenario} · {fmt(median(values))}% de variação em "
            f"{len(values)} rodadas comparáveis."
            for (lang, scenario), values in sorted(shifts.items())]


def java_gc_pauses(log, timing):
    start = datetime.fromisoformat(timing["wall_start_utc"])
    stop = datetime.fromisoformat(timing["wall_end_utc"])
    recorded = re.findall(r"\[([^\[\]]+\+0000)\]\[[^\]]+\]\[info\]\[gc\s*\].*Pause.*? ([0-9.]+)ms", log)
    return [float(ms) for stamp, ms in recorded if start <= datetime.fromisoformat(stamp) < stop]


def chart_data(table, loads):
    return {
        metric: {
            scenario: [
                {"protocol": protocol, "language": language, "values": [
                    float(row[metric]) if (row := table.get((scenario, protocol, load, language)))
                    and row.get(metric) else None for load in loads
                ]}
                for protocol in PROTOCOLS for language in LANGUAGES
            ]
            for scenario in SCENARIOS
        }
        for metric in PLOT_METRICS
    }


def paired_details(table):
    sections = {}
    for protocol, label in PROTOCOLS.items():
        rows = []
        for scenario in SCENARIOS:
            for load in sorted({key[2] for key in table}):
                pair = [table.get((scenario, protocol, load, language)) for language in LANGUAGES]
                if not all(pair):
                    continue
                rows.append([scenario, str(load), *(
                    " / ".join(fmt(row.get(metric)) for row in pair)
                    for metric in ("success_rps", "success_p50_ms", "success_p95_ms", "failure_pct",
                                   "mean_bytes", "api_cpu_pct", "api_mem_mib")
                )])
        sections[label] = rows
    return sections


def extrema(data, scenario=None, load=None):
    selection = [row for row in data if (scenario is None or row["scenario"] == scenario)
                 and (load is None or int(row["users"]) == load)]
    output = {}
    for metric, best, units in (("success_rps", max, "/s"), ("success_p50_ms", min, " ms"),
                                ("api_cpu_pct", max, "%"), ("api_mem_mib", max, " MiB"),
                                ("mean_bytes", min, " B"), ("failures", max, "")):
        candidates = [row for row in selection if row.get(metric)]
        if candidates:
            chosen = best(candidates, key=lambda row: float(row[metric]))
            value = float(chosen[metric])
            stacks = ", ".join(stack(row) for row in candidates if float(row[metric]) == value)
            if metric == "failures" and value == 0:
                stacks = "todas as pilhas"
            output[metric] = f"{stacks} · {fmt(value)}{units}"
            if scenario is None:
                output[metric] += f" ({chosen['scenario']}, {chosen['users']} VUs)"
    return output


def flow_details(table):
    result = []
    for scenario in SCENARIOS:
        for protocol in PROTOCOLS:
            for language in LANGUAGES:
                sequence = [table[scenario, protocol, load, language] for load in (10, 50, 100)
                            if (scenario, protocol, load, language) in table]
                if len(sequence) < 2:
                    continue
                values = [[fmt(row.get(name)) for row in sequence] for name in (
                    "success_rps", "p95_ms", "api_cpu_pct", "db_cpu_pct", "failure_pct",
                )]
                result.append([scenario, stack(sequence[0]), " → ".join(r["users"] for r in sequence),
                               *(" → ".join(group) for group in values)])
    return result


def scaling(table):
    comparisons = {}
    for scenario in SCENARIOS:
        candidates = []
        for protocol in PROTOCOLS:
            for language in LANGUAGES:
                before = table.get((scenario, protocol, 50, language))
                after = table.get((scenario, protocol, 100, language))
                if before and after and float(before["success_rps"]) > 0:
                    change = 100 * (float(after["success_rps"]) / float(before["success_rps"]) - 1)
                    candidates.append((change, after, before))
        if candidates:
            change, after, before = max(candidates, key=lambda record: record[0])
            comparisons[scenario] = (
                f"{stack(after)} teve a maior variação relativa de vazão útil de 50 a 100 VUs "
                f"({fmt(change)}%). Passou de {fmt(before['success_rps'])} a {fmt(after['success_rps'])} sucessos/s "
                f"e de {fmt(before['p95_ms'])} a {fmt(after['p95_ms'])} ms no P95 de tentativas."
            )
    return comparisons


def protocol_findings(table):
    findings = {}
    for protocol, label in PROTOCOLS.items():
        matched = []
        for scenario, technology, load, language in table:
            if technology == protocol and language == "python":
                python = table[scenario, protocol, load, language]
                java = table.get((scenario, protocol, load, "java"))
                if java:
                    matched.append((python, java))
        if matched:
            counts = defaultdict(int)
            for python, java in matched:
                a, b = (float(row["success_rps"]) for row in (python, java))
                counts["Python" if a > b else "Java" if b > a else "empate"] += 1
            findings[label] = (
                f"Em {len(matched)} pares, maior vazão de sucesso em Python em {counts['Python']} e "
                f"em Java em {counts['Java']}. Empates em {counts['empate']}."
            )
    return findings


def build(campaign, allow_partial=False):
    campaign = campaign.resolve().relative_to(Path.cwd().resolve())
    audit = read(campaign / "audit.json")
    audit2 = read(campaign / "independent-audit.json")
    if (audit["completed"], audit["requests"], audit["failures"]) != (audit2["completed"], audit2["total"], audit2["failures"]):
        raise ValueError("As auditorias divergem")
    environment = read(campaign / "environment.json")
    data = rounds(campaign)
    coverage = "Pilotos" if campaign.parent.parent.name == "pilots" else "Campanha oficial"
    if audit["completed"] < audit["planned"]:
        if not allow_partial:
            raise ValueError("A apresentação definitiva exige uma campanha completa e auditada.")
        coverage += " parcial"
    independent = {}
    for summary in audit2["rounds"]:
        timing = read(campaign / "raw" / summary["id"] / "timing.json")
        independent[summary["id"]] = {**summary, "warmup_windows": timing.get("warmup_windows", [])}
    for row in data:
        detail = independent[row["id"]]
        for outcome in ("success", "failure"):
            for metric in ("mean", "p50", "p95", "p99"):
                value = detail[f"{outcome}_latency"].get(metric)
                row.setdefault(f"{outcome}_{metric}_ms", "" if value is None else str(value))
    table = {row_key(row): row for row in data}
    historical = {("python", row["scenario"], row["protocol"], int(row["users"])): row
                  for row in rounds(HISTORICAL)}
    matches = [(row, table[scenario, protocol, users, "java"])
               for (scenario, protocol, users, language), row in table.items()
               if language == "python" and (scenario, protocol, users, "java") in table]
    outcomes = []
    for metric, label, preferred in (("mean_ms", "Menor latência média", min),
                                     ("success_rps", "Maior vazão de sucesso", max),
                                     ("api_mem_mib", "Maior memória média da API", max)):
        python_wins, java_wins, ties = 0, 0, 0
        for python, java in matches:
            a, b = float(python[metric]), float(java[metric])
            if a == b:
                ties += 1
            elif preferred(a, b) == a:
                python_wins += 1
            else:
                java_wins += 1
        if matches:
            tie_label = "empate" if ties == 1 else "empates"
            outcomes.append(f"{label} em {len(matches)} pares. Java em {java_wins}, Python em {python_wins} e {ties} {tie_label}.")
    writes = []
    for language, label in LANGUAGES.items():
        records = [independent[row["id"]]["writes"] for row in data
                   if row["language"] == language and row["scenario"] == "C3"]
        if records:
            db_rows = sum(item["delta_usuarios"] for item in records)
            acks = sum(item["sucessos_cliente"] for item in records)
            writes.append(f"{label} C3 · {fmt(db_rows, 0)} inserções em {len(records)} rodadas, com "
                          f"{fmt(acks, 0)} sucessos informados pelo cliente no aquecimento e na medição.")
    paired = []
    for scenario in SCENARIOS:
        for protocol, label in PROTOCOLS.items():
            common = [load for load in (100, 50, 10, 5)
                      if all((scenario, protocol, load, language) in table for language in LANGUAGES)]
            if common:
                load = common[0]
                python, java = (table[scenario, protocol, load, language] for language in LANGUAGES)
                paired.append([
                    scenario, label, str(load),
                    f"{fmt(python['p50_ms'])} / {fmt(java['p50_ms'])}",
                    f"{fmt(python['p95_ms'])} / {fmt(java['p95_ms'])}",
                    f"{fmt(python['success_rps'])} / {fmt(java['success_rps'])}",
                    f"{fmt(memory(python))} / {fmt(memory(java))}",
                ])
    soap = ["Histórico Python · C1 / 100 VUs · 430 tentativas, 391 timeouts, 39 sucessos, "
            "90,93% de falhas, 100,47% de CPU e fila Waitress de até 82 tarefas."]
    soap_telemetry = []
    soap_profile = []
    for (scenario, protocol, load, language), row in sorted(table.items()):
        if (scenario, protocol) != ("C1", "soap"):
            continue
        detail = independent[row["id"]]
        folder = campaign / "raw" / row["id"]
        timing = read(folder / "timing.json")
        api_log = (folder / "api.log").read_text(encoding="utf-8")
        pauses = java_gc_pauses(api_log, timing) if language == "java" else []
        soap_profile.append([
            LANGUAGES[language], str(load), fmt(row["success_rps"]), fmt(row["mean_bytes"], 0),
            fmt(row["api_cpu_pct"], 2), fmt(row["api_mem_mib"], 1), fmt(detail["depth_max"], 0),
            fmt(sum(pauses) / 1000, 2) if language == "java" else "—",
        ])
    pilot_soap = []
    if environment.get("pilot"):
        for row in rounds(Path(environment["pilot"])):
            if (row["scenario"], row["protocol"]) == ("C1", "soap"):
                pilot_soap.append(
                    f"{LANGUAGES[row['language']]} · 5 VUs · {row['successes']} sucessos e "
                    f"{fmt(row['mean_bytes'], 0)} B de corpo médio de sucesso."
                )
    for language, title in LANGUAGES.items():
        row = table.get(("C1", "soap", 100, language))
        if row:
            detail = independent[row["id"]]
            depth = detail["depth_max"]
            body = (f"{fmt(row['mean_bytes'], 0)} B por corpo de sucesso." if row["mean_bytes"] else
                    "Latência de sucesso e tamanho de corpo de sucesso indisponíveis.")
            folder = campaign / "raw" / row["id"]
            api_log = (folder / "api.log").read_text(encoding="utf-8")
            pauses = java_gc_pauses(api_log, read(folder / "timing.json")) if language == "java" else []
            causes = ", ".join(f"{fmt(count, 0)} {kind}" for kind, count in detail["failure_causes"].items())
            soap.append(f"{title} atual · C1 / 100 VUs · {line(row)} {body} "
                        f"Falhas por tipo · {causes or 'nenhuma'}.")
            soap_telemetry.append(
                f"{title} · API {fmt(row['api_cpu_pct'], 2)}%, banco {fmt(row['db_cpu_pct'], 2)}%, "
                f"Locust {fmt(row['load_cpu_pct'], 2)}% de um núcleo. P95 das falhas "
                f"{fmt(detail['failure_latency'].get('p95'), 1)} ms. "
                + (f"Log Waitress com fila de até {depth} tarefas durante a rodada." if depth is not None else
                   f"{len(pauses)} pausas Serial GC com timestamp na janela, "
                   f"{fmt(sum(pauses) / 1000, 2)} s somados." if language == "java" else
                   "Profundidade de fila indisponível.")
            )
        else:
            soap.append(f"{title} atual · C1 / 100 VUs · rodada sem observação consolidada.")
    startups, memory_med, totals = {}, {}, {}
    for language in LANGUAGES:
        group = [row for row in data if row["language"] == language]
        if group:
            startups[language] = median(float(row["startup_elapsed_s"]) for row in group)
            memory_med[language] = median(memory(row) for row in group)
            totals[language] = dict(rounds=len(group), requests=sum(int(row["total"]) for row in group),
                                    failures=sum(int(row["failures"]) for row in group))
    leaders = []
    for scenario in SCENARIOS:
        for language in LANGUAGES:
            candidates = [row for row in data if row["language"] == language and row["scenario"] == scenario]
            if not candidates:
                continue
            load = max(int(row["users"]) for row in candidates)
            layer = [row for row in candidates if int(row["users"]) == load]
            winner = max(layer, key=lambda row: float(row["success_rps"]))
            valid = [row for row in layer if row.get("success_p50_ms")]
            fastest = min(valid, key=lambda row: float(row["success_p50_ms"])) if valid else None
            conclusion = (f" Menor mediana de sucesso em {PROTOCOLS[fastest['protocol']]} "
                          f"({fmt(fastest['success_p50_ms'])} ms)." if fastest else "")
            leaders.append(f"{scenario} · {LANGUAGES[language]}, {load} VUs, {len(layer)}/4 tecnologias. "
                           f"Maior vazão de sucesso em {PROTOCOLS[winner['protocol']]} "
                           f"({fmt(winner['success_rps'])}/s).{conclusion}")
    curves = []
    for scenario, protocol, language in (("C1", "soap", "python"), ("C1", "soap", "java"),
                                         ("C1", "graphql", "python"), ("C1", "graphql", "java"),
                                         ("C3", "rest", "python"), ("C3", "rest", "java"),
                                         ("C2", "grpc", "python"), ("C2", "grpc", "java")):
        items = [table[scenario, protocol, load, language] for load in (10, 50, 100)
                 if (scenario, protocol, load, language) in table]
        if len(items) > 1:
            curves.append(f"{scenario} · {stack(items[0])}. "
                          + "; ".join(f"{r['users']} VUs: p95 {fmt(r['p95_ms'])} ms, {fmt(r['success_rps'])} sucessos/s"
                                      for r in items) + ".")
    db = max(data, key=lambda row: float(row["db_cpu_pct"]))
    api = max(data, key=lambda row: float(row["api_cpu_pct"]))
    external = [float(row["external_cpu_peak_pct"]) for row in data if row["external_cpu_peak_pct"]]
    representation = []
    for language, label in LANGUAGES.items():
        rows = [row for row in data if row["language"] == language and row["scenario"] == "C1"
                and row["mean_bytes"]]
        if rows:
            load = max(int(row["users"]) for row in rows)
            selected = [row for row in rows if int(row["users"]) == load]
            sizes = ", ".join(f"{PROTOCOLS[row['protocol']]} {fmt(row['mean_bytes'], 0)} B" for row in selected)
            representation.append(f"{label} C1 a {load} VUs · {sizes}.")
    exploratory = []
    if coverage.startswith("Campanha oficial") and set(row["language"] for row in data) == {"java"}:
        for java in data:
            scenario, protocol, users, _ = row_key(java)
            if users == 100:
                python = historical["python", scenario, protocol, users]
                exploratory.append(f"{scenario} {PROTOCOLS[protocol]} · Python histórico p50 "
                                   f"{fmt(python['p50_ms'])} ms, {fmt(python['success_rps'])} sucessos/s. "
                                   f"Java atual p50 {fmt(java['p50_ms'])} ms, {fmt(java['success_rps'])} sucessos/s.")
    chart_paths = {item.stem: item.as_posix() for item in sorted((campaign / "charts/geral").glob("*.png"))}
    loads = sorted({int(row["users"]) for row in data})
    failed_rows = [
        [row["scenario"], row["users"], stack(row), row["total"], row["successes"], row["failures"],
         fmt(row["failure_pct"], 3), ", ".join(f"{kind} ({count})"
                                              for kind, count in independent[row["id"]]["failure_causes"].items())]
        for row in data if int(row["failures"])
    ]
    return {
        "campaign": campaign.as_posix(), "id": environment["campaign_id"], "coverage": coverage,
        "total": audit["requests"], "failures": audit["failures"], "semantic": audit["semantic_failures"],
        "successes": audit2.get("successes", audit["requests"] - audit["failures"]),
        "timeouts": audit2.get("timeouts", 0), "failure_causes": audit2.get("failure_causes", {}),
        "failure_rate": 100 * audit["failures"] / audit["requests"],
        "completed": audit["completed"], "planned": audit["planned"], "pairs": paired,
        "totals": totals, "leaders": leaders, "curves": curves, "soap": soap, "soap_telemetry": soap_telemetry,
        "soap_profile": soap_profile, "pilot_soap": pilot_soap,
        "charts": chart_paths, "loads": loads, "chart_data": chart_data(table, loads),
        "pair_details": paired_details(table), "flow_details": flow_details(table), "extrema": extrema(data),
        "scenario_extrema": {scenario: {load: extrema(data, scenario, load) for load in loads} for scenario in SCENARIOS},
        "scaling": scaling(table), "protocol_findings": protocol_findings(table), "failed_rows": failed_rows,
        "startups": {LANGUAGES[k]: fmt(v, 2) for k, v in startups.items()},
        "memory": {LANGUAGES[k]: fmt(v, 1) for k, v in memory_med.items()},
        "warm_windows": time_windows(data, independent),
        "measured_drift": measured_drift(campaign, data),
        "representations": representation, "exploratory": exploratory, "outcomes": outcomes, "writes": writes,
        "db_peak": f"{stack(db)} · {db['scenario']} / {db['users']} VUs · {fmt(db['db_cpu_pct'])}% de um núcleo",
        "api_peak": f"{stack(api)} · {api['scenario']} / {api['users']} VUs · {fmt(api['api_cpu_pct'])}% de um núcleo",
        "external_peak": fmt(max(external, default=None)),
        "validation": "248 casos F01–F31, quatro testes entre pilhas e duas regressões de snapshot Java.",
    }


def markdown(evidence, root):
    title = "# Análise de desempenho Python × Java"
    count = (f"**{evidence['coverage']} · {evidence['completed']}/{evidence['planned']} rodadas · "
             f"{fmt(evidence['total'], 0)} tentativas · {fmt(evidence['successes'], 0)} sucessos · "
             f"{fmt(evidence['failures'], 0)} falhas ({fmt(evidence['failure_rate'], 3)}%) · "
             f"{fmt(evidence['timeouts'], 0)} timeouts · {fmt(evidence['semantic'], 0)} divergências semânticas.**")
    relative = Path(evidence["campaign"]).as_posix()
    beginning = f"{title}\n\n{count}\n\nAmostras e CSVs da campanha `{evidence['id']}`."
    links = f"[CSV por rodada]({root}/{relative}/processed/rounds.csv) · [CSV pareado]({root}/{relative}/processed/paired.csv) · [Reapuração]({root}/{relative}/independent-audit.json)"
    column = "Cenário | Tecnologia | VUs | P50 ms | P95 ms | RPS de sucesso | MiB"
    heading = f"| {column} |\n" + "|" + " --- |" * 7
    comparison = ["| " + " | ".join(row) + " |" for row in evidence["pairs"]]
    warmup = ["- " + LANGUAGES[language] + " · " + ", ".join(
        f"desde {begin} s: {fmt(value)} ms" for begin, value in bins.items())
        for language, bins in evidence["warm_windows"].items()]
    exploratory = (["## Comparação exploratória com o histórico Python",
                    "A comparação a 100 VUs usa campanhas de datas, versões e ordem de execução diferentes.",
                    "\n".join("- " + row for row in evidence["exploratory"])]
                   if evidence["exploratory"] else [])
    focus = next((row for row in evidence["pairs"] if row[0] == "C1" and row[1] == "SOAP"), None)
    focus = focus or next(iter(evidence["pairs"]), None)
    oral_a = (f"> Em {focus[0]}, com {focus[2]} usuários em {focus[1]}, a mediana foi {focus[3]} ms "
              f"na ordem Python e Java. A vazão de sucesso foi {focus[5]} respostas por segundo."
              if focus else "")
    oral_b = "> " + evidence["leaders"][0] if evidence["leaders"] else ""
    def grid(columns, rows):
        return "\n".join(["| " + " | ".join(columns) + " |", "|" + " --- |" * len(columns),
                          *("| " + " | ".join(values) + " |" for values in rows)])

    pair_tables = [
        f"### {label}\n\n" + evidence["protocol_findings"][label] + "\n\n" + grid(
            ["Cenário", "VUs", "Sucessos/s", "P50 sucesso ms", "P95 sucesso ms", "Falhas %", "Payload B",
             "CPU API %", "Memória API MiB"], rows,
        )
        for label, rows in evidence["pair_details"].items() if rows
    ]
    all_extrema = [
        [scenario, str(load), *(metrics.get(key, "—") for key in (
            "success_rps", "success_p50_ms", "api_cpu_pct", "api_mem_mib", "mean_bytes", "failures",
        ))]
        for scenario, loads in evidence["scenario_extrema"].items() for load, metrics in loads.items() if metrics
    ]
    charts = f"{root}/{relative}/charts"
    return "\n\n".join([
        beginning, links, "[Leitura das curvas e limites de causalidade](auditoria.md#leitura-das-curvas-na-defesa)",
        "## Grupo A. Linguagens dentro de cada tecnologia",
        "Maior carga com observação nas duas linguagens em cada cenário. As colunas pareadas seguem a ordem Python / Java.",
        "\n".join([heading, *comparison]) if comparison else "Pares comparáveis na mesma campanha ainda indisponíveis.",
        "\n".join("- " + line for line in evidence["outcomes"]),
        "A mediana descreve a chamada típica e P95 descreve a cauda. Compare com sucessos/s quando houver timeouts. "
        "Na defesa, leia as duas medidas no mesmo par, depois use bytes e CPU para formular uma hipótese de saturação.",
        oral_a,
        "Os valores abaixo seguem a ordem Python / Java. O traço indica métrica indisponível. CPU indica percentual de um núcleo.",
        *pair_tables,
        *exploratory, "## Grupo B. Tecnologias dentro de cada linguagem",
        "\n".join("- " + entry for entry in evidence["leaders"]),
        "\n".join("- " + entry for entry in evidence["curves"]),
        "\n".join(f"- **{scenario}.** {line}" for scenario, line in evidence["scaling"].items()),
        "\n".join("- " + entry for entry in evidence["writes"]),
        "As sequências seguem a carga crescente. Se a vazão perde ganho de 50 para 100 usuários, "
        "P95 e CPU mostram se a mesma pilha acumulou espera. Uma queda nos sucessos acompanhada de falhas "
        "mostra pressão sobre a capacidade útil. Leia a CPU do banco na mesma linha.",
        grid(["Cenário", "Pilha", "VUs", "Sucessos/s", "P95 tentativas ms", "CPU API %", "CPU banco %", "Falhas %"],
             evidence["flow_details"]),
        "Na defesa, cite a carga e quantos protocolos entraram na comparação. Em C3 a operação inclui validação e escrita. "
        "Em C2 o banco filtra e ordena uma relação, e GraphQL executa a mesma projeção nas duas pilhas.",
        oral_b,
        "## Grupo C. Recursos, payload e visão geral",
        grid(["Cenário", "VUs", "Mais sucessos/s", "Menor P50 de sucesso", "Mais CPU API", "Mais memória API",
              "Menor corpo com sucesso", "Mais falhas (n)"], all_extrema),
        f"Maior CPU média da API observada. {evidence['api_peak']}. Maior CPU média do banco. {evidence['db_peak']}. "
        + (f"Maior CPU externa agregada amostrada. {evidence['external_peak']}% de um núcleo."
         if evidence["external_peak"] != "—" else "CPU de contêiner externo sem amostras na janela."),
        "Memória mediana entre rodadas por linguagem. " + ", ".join(f"{key} {val} MiB" for key, val in evidence["memory"].items()) + ". "
        "O tamanho inclui o corpo HTTP ou a mensagem gRPC serializada. Compare conteúdo, vazão e orçamento de CPU antes de atribuir a diferença ao tamanho.",
        "\n".join("- " + line for line in evidence["representations"]),
        "Prontidão mediana por linguagem. "
        + ", ".join(f"{key} {val} s" for key, val in evidence["startups"].items())
        + ". Inclui a detecção pelo healthcheck. As janelas de aquecimento de cinco segundos e o log Serial GC são evidência temporal. "
        "O desenho inclui rampa, pool, JIT e caches. A medição oficial começa após 15 s de aquecimento.",
        "Medianas das latências médias de cada janela de aquecimento, agrupadas por linguagem. A composição de cargas e cenários influencia a série.",
        "\n".join(warmup),
        ("Variação da mediana de latência das respostas bem-sucedidas entre os primeiros e os últimos 15 s "
         "da janela oficial. Cada valor agrega a variação mediana por cenário e linguagem." if evidence["measured_drift"] else ""),
        "\n".join("- " + line for line in evidence["measured_drift"]),
        "Na defesa, aponte qual camada se aproximou do limite observado. Recursos do banco e da API sustentam hipóteses "
        "sobre onde há espera. Tempo de aquisição, fila Tomcat e tempo SQL por consulta exigiriam instrumentação própria.",
        f"> A maior média de CPU do banco ocorreu em {evidence['db_peak']}. "
        "Cruzei esse valor com CPU da API, volume de resposta e vazão para investigar o gargalo.",
        "### Leitura dos gráficos",
        f"As figuras usam cor por tecnologia, linha contínua para Python e tracejada para Java. "
        f"[Oito pilhas]({charts}/geral) · [Python]({charts}/python) · [Java]({charts}/java) · "
        + " · ".join(f"[{label}]({charts}/protocolo-{key})" for key, label in PROTOCOLS.items()),
        "- **Média, mediana, P95 e P99.** O tempo vai do início da chamada até o retorno do cliente de protocolo, "
        "incluindo decodificação e falhas. A validação semântica posterior determina o sucesso. Nos gráficos condicionados "
        "a sucesso, o ponto de SOAP C1 a 100 VUs fica vazio. A escala logarítmica conserva a cauda e permite ler as curvas "
        "mais rápidas. Na defesa, explique o grupo de amostras antes de comparar percentis.",
        "- **Vazão total, de sucesso e taxa de falhas.** Divida as contagens por 45 s. Uma vazão total positiva com "
        "vazão de sucesso zero indica tentativas frustradas. A mesma espera de 50 ms por VU e o modelo de carga fechado "
        "fazem com que latência maior também reduza quantas solicitações cada usuário consegue iniciar.",
        "- **Payload.** Em HTTP mede-se o corpo recebido pela biblioteca. Em gRPC, a mensagem Protobuf serializada. "
        "C1 e C2 têm listas com 1.000 e 20 registros, respectivamente. Em C3, nomes, e-mails e IDs podem variar. "
        "Na defesa, compare a mesma operação e declare a exclusão de cabeçalhos, framing e respostas malsucedidas.",
        "- **CPU e memória.** As médias e picos vêm de amostras do Docker na janela, em percentuais de um núcleo e MiB. "
        "Quotas por contêiner, coleta amostral e escalonamento explicam por que leituras pontuais podem ultrapassar 100%. "
        "A CPU do PostgreSQL e do Locust ajuda a avaliar a plausibilidade de contenção. A memória do contêiner Java "
        "inclui heap e componentes nativos, e a de Python inclui o interpretador e as bibliotecas.",
        "- **Prontidão e aquecimento.** A prontidão inclui o healthcheck. Os logs e as janelas de aquecimento ajudam a "
        "localizar mudanças temporais. Na defesa, informe que o desenho deixou JIT, abertura de conexões, cache e GC coexistirem.",
        "## SOAP C1 com 100 usuários",
        grid(["Cenário", "VUs", "Pilha", "Tentativas", "Sucessos", "Falhas", "Falhas %", "Tipo"],
             evidence["failed_rows"]) if evidence["failed_rows"] else "Nenhuma falha registrada.",
        "**Fato medido.** A campanha mede timeouts no cliente com limite de leitura de 10 s. Em C1, a listagem "
        "contém os 1.000 usuários da massa principal. Os valores de latência da rodada com zero sucessos são tempos de falha.",
        "\n".join("- " + entry for entry in [*evidence["soap"], *evidence["soap_telemetry"]]),
        grid(["Linguagem", "VUs", "Sucessos/s", "Payload B", "CPU API %", "Memória API MiB",
              "Maior fila Waitress (log)", "Soma de pausas Java (s)"], evidence["soap_profile"]),
        "Pilotos de aceitação com janela de oito segundos e a mesma massa. "
        + " ".join(evidence["pilot_soap"]) if evidence["pilot_soap"] else "",
        "**Inferência.** A atividade próxima à quota da API e a fila observada no Waitress apontam para pressão "
        "no caminho de atendimento. O PostgreSQL e o gerador exibiram CPU bem abaixo das APIs nessas duas rodadas. "
        "As duas pilhas deixaram todas as tentativas vencerem no cliente a 100 VUs. Trocar o servidor e o runtime "
        "manteve a operação ampla, o contrato, a cota, a concorrência, o cliente Zeep e o timeout.",
        "**Hipóteses.** Fila diante dos 16 workers, materialização da lista, serialização XML, retenção de objetos e "
        "pausas de GC podem ampliar a latência no servidor. Desserialização XML pelo Zeep ocupa tempo do cliente nas "
        "respostas que chegam. O erro ReadTimeout indica espera de leitura no transporte, sem evidência de que o parser "
        "tenha processado um corpo completo para essas tentativas. Espera por pool ou SQL também é possível mesmo com baixa CPU do banco.",
        "**Limitações.** O experimento não instrumentou CPU por thread, fila Tomcat, espera de pool, tempo SQL, "
        "serialização, parsing ou JIT isoladamente. A soma de pausas do GC descreve a janela Java. "
        "A quantidade de timeouts depende também de rampa, duração e drenagem. Cada célula teve uma rodada.",
        "> Com 100 usuários, SOAP C1 teve zero respostas validadas nas duas pilhas. A evidência de maior pressão "
        "na API vem da CPU, da fila do Waitress e dos logs de GC da JVM. A causa exata exigiria instrumentação adicional.",
        "[Timeout de leitura no Requests](https://requests.readthedocs.io/en/latest/user/advanced/#timeouts) · "
        "[Métricas do Docker](https://docs.docker.com/reference/cli/docker/container/stats/) · "
        "[Serial GC no JDK 21](https://docs.oracle.com/en/java/javase/21/gctuning/available-collectors.html)",
        "## Alcance",
        "O experimento mede pilhas completas em um host Windows/WSL2, com um processo ativo por rodada. Uma execução por célula "
        "deixa incerteza entre rodadas. O histórico Python foi medido antes da correção de concorrência. A comparação pareada usa os "
        "dados da campanha indicada acima. Os recursos Docker representam cotas, com possíveis efeitos de escalonamento do host.", "",
    ])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("campaign", type=Path)
    parser.add_argument("json_output", type=Path)
    parser.add_argument("analysis", type=Path)
    parser.add_argument("--allow-partial", action="store_true", help="Permite rascunho com campanha parcial.")
    args = parser.parse_args()
    evidence = build(args.campaign, allow_partial=args.allow_partial)
    args.json_output.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    args.analysis.write_text(markdown(evidence, "../..").rstrip() + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
