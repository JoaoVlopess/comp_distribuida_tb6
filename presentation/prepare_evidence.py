"""Gera narrativas acadêmicas diretamente da campanha oficial auditada."""
import argparse
import json
import math
from pathlib import Path

import pandas as pd

LABELS = {"rest": "REST", "soap": "SOAP", "graphql": "GraphQL", "grpc": "gRPC"}
SCENARIOS = ("C1", "C2", "C3")
ZONE = "America/Fortaleza"


def fmt(number, digits=1):
    if number is None or not math.isfinite(number):
        return "indisponível"
    return f"{number:,.{digits}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def comparison(rows, scenario, load, metric, digits=1):
    return ", ".join(
        f"{name} {fmt(rows.loc[(scenario, key, load), metric], digits)}"
        for key, name in LABELS.items()
    )


def make_evidence(campaign):
    audit = json.loads((campaign / "audit.json").read_text(encoding="utf-8"))
    if audit["completed"] != audit["planned"] or audit["problems"] or audit["manifest_errors"]:
        raise ValueError("Apresentação exige uma matriz oficial concluída e auditada.")
    frame = pd.read_csv(campaign / "processed" / "rounds.csv")
    env = json.loads((campaign / "environment.json").read_text(encoding="utf-8"))
    rows = frame.groupby(["scenario", "protocol", "users"]).median(numeric_only=True)
    high, low = int(frame.users.max()), int(frame.users.min())
    measure = lambda scenario, load, metric, digits=1: comparison(rows, scenario, load, metric, digits)

    c1 = rows.xs(("C1", high), level=("scenario", "users"))
    c2 = rows.xs(("C2", high), level=("scenario", "users"))
    c3 = rows.xs(("C3", high), level=("scenario", "users"))
    c1_low = rows.xs(("C1", low), level=("scenario", "users"))
    p50_min = c1.p50_ms.idxmin()
    p50_max = c1.p50_ms.idxmax()
    c1_best_low = c1_low.success_rps.idxmax()
    c1_best_high = c1.success_rps.idxmax()
    c1_rank = (
        f"No C1, maior vazão a {low} usuários em {LABELS[c1_best_low]} "
        f"({fmt(c1_low.loc[c1_best_low, 'success_rps'])} sucessos/s) e a {high} "
        f"em {LABELS[c1_best_high]} ({fmt(c1.loc[c1_best_high, 'success_rps'])} sucessos/s)."
    )
    wins = {tag: subset.success_rps.idxmax() for tag, subset in zip(SCENARIOS, (c1, c2, c3), strict=True)}
    winner_names = ", ".join(f"{tag} {LABELS[protocol]}" for tag, protocol in wins.items())
    smallest = c1_low.mean_bytes.idxmin()
    largest = c1_low.mean_bytes.idxmax()
    payload_ratio = c1_low.loc[largest, "mean_bytes"] / c1_low.loc[smallest, "mean_bytes"]
    rest_grpc = (
        f"Em C1 a {low}, REST teve {fmt(c1_low.loc['rest','mean_bytes'], 0)} bytes e "
        f"mediana de {fmt(c1_low.loc['rest','p50_ms'])} ms. gRPC teve "
        f"{fmt(c1_low.loc['grpc','mean_bytes'], 0)} bytes e mediana de "
        f"{fmt(c1_low.loc['grpc','p50_ms'])} ms."
    )
    sample_tail = (c1.p99_ms - c1.p50_ms).idxmax()
    resource_api = frame.loc[frame.api_cpu_pct.idxmax()]
    resource_load = frame.loc[frame.load_cpu_pct.idxmax()]
    resource_db = frame.loc[frame.db_cpu_pct.idxmax()]
    max_failures = frame.loc[frame.failure_pct.idxmax()]
    writes = (c3.users_after - c3.users_before)
    seed = json.loads(next((campaign / "raw").glob("*/database_before.json")).read_text())
    deltas = []
    for path in sorted((campaign / "raw").glob("*/writes.json")):
        check = json.loads(path.read_text(encoding="utf-8"))
        if check["diferenca"]:
            deltas.append(
                f"{path.parent.name} registrou {fmt(check['delta_usuarios'],0)} inserções "
                f"e {fmt(check['sucessos_cliente'],0)} sucessos informados pelo cliente "
                f"no aquecimento e na medição, diferença de {check['diferenca']}."
            )
    write_divergence = " ".join(deltas)
    failures = audit["failures"]
    reqs = audit["requests"]
    error_counts = audit.get("failures_by_round", {}).get(max_failures["id"], {})
    top_error = max(error_counts, key=error_counts.get) if error_counts else ""
    fail_summary = (f"{fmt(failures, 0)} em {fmt(reqs, 0)} chamadas medidas "
                    f"({fmt(100 * failures / reqs, 3)}%)")
    failure_peak = ""
    if failures:
        failure_peak = (
            f"Maior taxa em {max_failures['id']}: {fmt(max_failures.failure_pct, 3)}% "
            f"({int(max_failures.failures)} de {int(max_failures.total)}). "
            f"Causa mais frequente: {top_error.split(':', 1)[0]}. "
            f"CPU média da API {fmt(max_failures.api_cpu_pct)}%, gerador "
            f"{fmt(max_failures.load_cpu_pct)}% e banco {fmt(max_failures.db_cpu_pct)}%."
        )
    inv = []
    decline = []
    for (scenario, protocol), group in rows.reset_index().groupby(["scenario", "protocol"]):
        ordered = group.sort_values("users")
        for previous, current in zip(ordered.itertuples(), list(ordered.itertuples())[1:]):
            if current.mean_ms < 0.9 * previous.mean_ms:
                inv.append((1-current.mean_ms/previous.mean_ms, scenario, protocol, previous, current))
            if current.success_rps < 0.9 * previous.success_rps:
                decline.append((1-current.success_rps/previous.success_rps, scenario, protocol, previous, current))
    inverse = "Nenhuma queda acima de 10% na média de latência entre cargas adjacentes."
    if inv:
        delta, scenario, name, previous, current = max(inv, key=lambda item: item[0])
        inverse = (f"Em {scenario}, {LABELS[name]} reduziu a média de {fmt(previous.mean_ms)} para "
                   f"{fmt(current.mean_ms)} ms de {previous.users} para {current.users} usuários "
                   f"(−{fmt(100*delta)}%).")
    rps_decline = "Nenhuma queda acima de 10% na vazão de sucesso entre cargas adjacentes."
    if decline:
        delta, scenario, name, previous, current = max(decline, key=lambda item: item[0])
        rps_decline = (f"Em {scenario}, {LABELS[name]} caiu de {fmt(previous.success_rps)} para "
                       f"{fmt(current.success_rps)} sucessos/s de {previous.users} para {current.users} "
                       f"usuários (−{fmt(100*delta)}%).")
    plateau = ""
    levels = sorted(frame.users.unique())
    if len(levels) >= 2:
        previous, latest = levels[-2:]
        delta = []
        for protocol, name in LABELS.items():
            before = rows.loc[("C1", protocol, previous), "success_rps"]
            after = rows.loc[("C1", protocol, latest), "success_rps"]
            delta.append(f"{name} {fmt(100 * (after/before - 1))}%" if before else f"{name} N/D")
        plateau = f"Variação de vazão de sucesso em C1 de {previous} para {latest}: " + ", ".join(delta) + "."

    def item(title, headline, speech, observed, explanation, conclusion, metrics):
        return dict(title=title, headline=headline, speech=speech, observed=observed,
                    explanation=explanation, conclusion=conclusion, metrics=metrics)

    findings = {
        "latency": item(
            "Latência média e mediana",
            f"C1 a {high} usuários: mediana de {fmt(c1.loc[p50_min, 'p50_ms'])} a {fmt(c1.loc[p50_max, 'p50_ms'])} ms.",
            f"Medimos a chamada completa até a desserialização. Em C1, a {high} usuários, "
            f"{LABELS[p50_min]} ficou em {fmt(c1.loc[p50_min,'p50_ms'])} ms na mediana e {LABELS[p50_max]} "
            f"em {fmt(c1.loc[p50_max,'p50_ms'])} ms. Essa consulta retorna mil usuários. O custo "
            "do formato, do framework e da execução em uma CPU influencia a diferença. A curva "
            "de cada cenário ajuda a observar o custo de manter mais chamadas simultâneas.",
            f"Medianas em ms a {high} usuários. " + " · ".join(
                f"{tag} {measure(tag, high, 'p50_ms')}" for tag in SCENARIOS
            ) + f". Médias em C1, a {high}: {measure('C1', high, 'mean_ms')}.",
            "C1 coloca serialização e parsing de 1.000 usuários no caminho crítico. GraphQL executa "
            "a seleção e monta o envelope JSON. REST serializa a representação inteira com FastAPI. "
            "SOAP valida e monta XML tipado. gRPC monta a resposta Protobuf. A fila de cada servidor "
            "e o tempo de SQL também entram no resultado.",
            "A média é sensível à cauda. Compare mediana e média na mesma carga, dentro do mesmo cenário.",
            ["mean_ms", "p50_ms"],
        ),
        "tail": item(
            "Percentis de cauda",
            f"C1 a {high}: P95 de {fmt(c1.p95_ms.min())} a {fmt(c1.p95_ms.max())} ms.",
            f"P95 é a latência abaixo da qual ocorreram cerca de 95% das amostras. Em C1 a {high}, "
            f"{LABELS[sample_tail]} teve mediana de {fmt(c1.loc[sample_tail,'p50_ms'])} ms "
            f"e P99 de {fmt(c1.loc[sample_tail,'p99_ms'])} ms. "
            "A variação da cauda reflete a experiência das chamadas lentas. "
            "Fila, escalonamento, contenção ou timeout são hipóteses para investigar com os logs.",
            f"P95 a {high} usuários, em ms. " + " · ".join(
                f"{tag} {measure(tag, high, 'p95_ms')}" for tag in SCENARIOS
            ) + f". P99 de C1: {measure('C1', high, 'p99_ms')}.",
            "Quando poucas chamadas ficam muito lentas, o P95/P99 pode crescer de forma desproporcional. "
            "As amostras incluem chamadas com falha e seus tempos de espera. As threads, o pool e "
            "o SO são candidatos para explicar espera. A coleta não decompõe a latência por etapa.",
            "A cauda identifica risco para objetivos de latência. Perfis por camada seriam necessários para atribuir a causa.",
            ["p95_ms", "p99_ms"],
        ),
        "throughput": item(
            "Vazão total e de sucesso",
            f"Maior vazão a {high} usuários em cada cenário: {winner_names}.",
            f"Vazão de sucesso divide as chamadas bem-sucedidas pelos 45 segundos de medição. "
            f"A {high} usuários, as maiores vazões foram {winner_names}. "
            "Quando a taxa se estabiliza e a latência aumenta, mais simultaneidade pode estar "
            "ocupando fila. Em C3, cada sucesso grava um usuário e as bases finais refletem "
            "ritmos diferentes de inserção.",
            "Sucessos/s a " + str(high) + ". " + " · ".join(
                f"{tag} {measure(tag, high, 'success_rps')}" for tag in SCENARIOS
            ) + ". " + c1_rank + " Crescimento em C3 do início ao fim, com aquecimento: "
            + ", ".join(f"{LABELS[key]} +{fmt(writes[key],0)}" for key in LABELS) + ".",
            "O modelo é fechado. Cada usuário espera 50 ms depois de uma tentativa. Quando as respostas "
            "demoram, o próprio cliente reduz o ritmo. Em C3 o PostgreSQL mantém índice único de e-mail "
            "e confirma cada escrita, além de retornar os campos com o timestamp. " + rps_decline,
            "O maior RPS é uma observação da operação e do ambiente testados. A vazão útil usa sucessos.",
            ["rps", "success_rps"],
        ),
        "failures": item(
            "Taxa de falhas",
            f"Falhas: {fail_summary}.",
            f"Registramos {fail_summary}. A taxa divide falhas pelo total da janela estável. "
            + failure_peak + " A mesma regra classifica erros HTTP, SOAP Fault, errors de GraphQL, "
            "status gRPC e divergência semântica. Confira a cauda, o consumo de CPU e a vazão de sucesso.",
            f"Total de falhas: {fail_summary}. Semânticas: {audit['semantic_failures']}. " +
            (failure_peak if failures else "Todas as combinações concluídas registraram zero falhas."),
            "Falhas na janela íntegra são parte do experimento. Um timeout pode ocorrer antes de "
            "chegar a resposta, inclusive após o commit de uma escrita. A reconciliação de C3 compara "
            "sucessos do cliente e estado final registrado. " + write_divergence
            + " Timeouts próximos de 10 s limitam "
            "a cauda observável pelo cliente. A auditoria mantém as causas por rodada.",
            "Leia a taxa junto com latência de cauda e vazão. Uma chamada lenta pode continuar sendo sucesso.",
            ["failure_pct"],
        ),
        "resources": item(
            "CPU e memória",
            f"Maior CPU média da API: {fmt(resource_api.api_cpu_pct)}% em {resource_api['id']}.",
            f"Cada API recebeu a mesma cota de uma CPU e 512 MiB. A maior média de CPU de API "
            f"foi {fmt(resource_api.api_cpu_pct)}%. No gerador, a maior média foi "
            f"{fmt(resource_load.load_cpu_pct)}%. Quando a CPU da API se aproxima da cota, "
            "mais usuários podem elevar a fila. A telemetria indica a pressão observada, "
            "sem revelar quanto tempo cada função consumiu.",
            f"Maiores médias por rodada. API {fmt(resource_api.api_cpu_pct)}% ({resource_api['id']}), "
            f"gerador {fmt(resource_load.load_cpu_pct)}% ({resource_load['id']}), "
            f"banco {fmt(resource_db.db_cpu_pct)}% ({resource_db['id']}). "
            f"Memória média máxima da API {fmt(frame.api_mem_mib.max())} MiB. "
            f"CPU de API no C1 a {high}: {measure('C1', high, 'api_cpu_pct')}.",
            "ASGI, WSGI e gRPC têm caminhos de execução distintos, mesmo com 16 threads e pool 16. "
            "A amostra de CPU do Docker é normalizada por CPU lógica. Sob cota, tempo de espera "
            "também pode aumentar com fila. O processo Python do gerador usa gevent e grpcio também "
            "possui componentes nativos.",
            "Consumo de CPU e memória ajuda a localizar hipóteses. A coleta não inclui perfil de CPU por função, IO do PostgreSQL ou cache miss.",
            ["api_cpu_pct", "api_mem_mib"],
        ),
        "payload": item(
            "Tamanho do corpo da resposta",
            f"Em C1, {LABELS[largest]} enviou {fmt(payload_ratio)} vezes o corpo médio de {LABELS[smallest]}.",
            f"Em C1 a {low} usuários, {LABELS[smallest]} transmitiu {fmt(c1_low.loc[smallest,'mean_bytes'],0)} "
            f"bytes por resposta bem-sucedida e {LABELS[largest]} {fmt(c1_low.loc[largest,'mean_bytes'],0)} bytes. "
            "São bytes do corpo, excluindo cabeçalhos e frames. Mensagens menores podem reduzir trabalho "
            "de transmissão e cópia, mas a latência também depende do cliente, do framework e do banco.",
            f"Corpos bem-sucedidos em bytes a {low} usuários. " + " · ".join(
                f"{tag} {measure(tag, low, 'mean_bytes', 0)}" for tag in SCENARIOS
            ) + ".",
            "JSON repete nomes dos campos. SOAP inclui as tags e envelope XML. GraphQL inclui o "
            "envelope data, usa IDs como strings e devolve todos os campos. Protobuf usa números de campo e "
            "representação binária. HTTP/2 e HTTP/1.1 têm overhead próprio fora da comparação de corpo.",
            rest_grpc,
            ["mean_bytes"],
        ),
        "anomalies": item(
            "Comportamentos entre cargas",
            c1_rank,
            inverse + " " + rps_decline +
            " Compare contagem, falhas, CPU e cauda na mesma janela antes de atribuir uma causa. "
            "As diferenças entre C1 e C3 também refletem a quantidade de dados e o trabalho de persistência.",
            " ".join(text for text in (inverse, rps_decline, plateau) if text),
            "Mais usuários podem elevar fila e contenção. RPS estável com CPU alta e latência crescente "
            "é compatível com capacidade de serviço limitada. Quedas inesperadas também podem refletir "
            "escalonamento, mistura de IDs, caches, pressão no gerador ou variabilidade da única rodada.",
            "As anomalias são pontos para medir de novo em repetições pareadas e testes com perfis por camada.",
            [],
        ),
        "limits": item(
            "Limitações",
            "Resultados circunscritos ao Music Service e à máquina auditada.",
            "Banco, API e Locust compartilharam um host Docker Desktop com WSL2. "
            "O serviço, o driver, o formato de saída e o servidor foram medidos em conjunto. "
            "Cada célula usa a cobertura indicada no CSV, e o experimento representa três operações "
            "com espera fixa em malha fechada.",
            f"Máquina {env['machine_id']}, {env['cpu_model']}. {audit['completed']} rodadas oficiais.",
            "Diferenças envolvem componentes concretos e o estado do host durante a coleta. Não se "
            "identificou causalidade isolada de formato, transporte, GIL, banco ou escalonador.",
            "Use os resultados para comparar as implementações documentadas na mesma carga.",
            [],
        ),
        "conclusion": item(
            "Conclusão",
            f"Vazão a {high} usuários variou por cenário. {winner_names}.",
            f"Concluímos a equivalência com 124 casos de integração. A campanha oficial teve "
            f"{fmt(reqs,0)} chamadas. Tamanho do corpo, cauda de latência e vazão de sucesso são "
            "dimensões complementares. O protocolo, o servidor e o tipo de operação influenciam "
            "a estratégia de integração escolhida para o projeto.",
            f"Cobertura de {audit['completed']}/{audit['planned']} rodadas e {fail_summary}.",
            "Os mecanismos compartilham um banco e um domínio, oferecendo contratos e experiências "
            "de implementação distintos. Os ganhos observados são condicionados às cargas e ao ambiente.",
            "A escolha tecnológica depende dos consumidores, do contrato e dos requisitos de desempenho do cenário.",
            [],
        ),
    }
    first = pd.Timestamp(frame.start_utc.min()).tz_convert(ZONE)
    last = pd.Timestamp(frame.start_utc.max()).tz_convert(ZONE)
    return {
        "audit": audit, "environment": env, "seed": seed, "findings": findings,
        "local_dates": f"{first:%d/%m/%Y %H:%M} a {last:%d/%m/%Y %H:%M} BRT (início das janelas)",
        "rounds": json.loads(rows.reset_index().to_json(orient="records")),
        "repetitions": int(frame.rep.max()), "campaign": campaign.as_posix(),
    }


def write_analysis(data, path):
    env, audit = data["environment"], data["audit"]
    campaign = Path(data["campaign"])
    relative = Path("../") / campaign
    output = [
        "# Análise da campanha oficial do Music Service", "",
        f"Máquina `{env['machine_id']}` · {env['cpu_model']} · {data['local_dates']}.",
        f"{audit['completed']} de {audit['planned']} rodadas. {fmt(audit['requests'],0)} chamadas, "
        f"{fmt(audit['failures'],0)} falhas, {audit['semantic_failures']} falhas semânticas. "
        f"Repetições por combinação {data['repetitions']}.", "",
        f"[Auditoria]({(relative / 'audit.json').as_posix()}) · "
        f"[CSV por rodada]({(relative / 'processed/rounds.csv').as_posix()}) · "
        f"[Comparação e percentis consolidados]({(relative / 'processed/comparison.csv').as_posix()})", "",
        "Nos gráficos, o eixo horizontal mostra usuários virtuais. O eixo vertical usa a unidade "
        "da métrica. O gráfico de corpo compara tecnologias a uma carga comum. Os valores nos "
        "gráficos usam mediana das rodadas quando há mais de uma repetição.", "",
    ]
    for finding in data["findings"].values():
        output += [f"## {finding['title']}", "", f"**Medição.** {finding['observed']}", "",
                   f"**Interpretação.** {finding['explanation']}", "",
                   f"**Conclusão.** {finding['conclusion']}", "",
                   f"**Fala para a defesa.** {finding['speech']}", ""]
        for metric in finding["metrics"]:
            figure = (relative / 'charts' / (metric + '.png')).as_posix()
            output += [f"![{metric}]({figure})", ""]
    path.write_text("\n".join(output), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("campaign", type=Path)
    parser.add_argument("json_output", type=Path)
    parser.add_argument("--independent-audit", type=Path)
    args = parser.parse_args()
    data = make_evidence(args.campaign)
    if args.independent_audit:
        review = json.loads(args.independent_audit.read_text(encoding="utf-8"))["official"]
        if (review["total"], review["failures"]) != (data["audit"]["requests"], data["audit"]["failures"]):
            raise ValueError("Recálculo independente pertence a outra campanha")
        data["review"] = {
            "soap": next(r for r in review["data"] if r["id"] == "soap-c1-100-r1"),
            "drained": sum(r["completed_after_window"] for r in review["data"]),
        }
    args.json_output.parent.mkdir(exist_ok=True, parents=True)
    args.json_output.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    write_analysis(data, Path("docs/analise-desempenho.md"))
