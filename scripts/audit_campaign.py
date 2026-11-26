"""Recalcula a campanha com a biblioteca padrão. Grava apenas em results/audit."""
import argparse
import csv
import gzip
import json
import math
import re
import subprocess
from collections import Counter, defaultdict
from datetime import datetime
from hashlib import sha256
from itertools import product
from pathlib import Path
from statistics import fmean

PROTOCOLS = ("rest", "soap", "graphql", "grpc")
SCENARIOS = ("C1", "C2", "C3")
OPERATIONS = dict(zip(SCENARIOS, ("listar_usuarios", "listar_musicas_playlist", "criar_usuario")))
COUNTS = {"usuarios": 1000, "musicas": 10000, "playlists": 2000, "playlist_musicas": 40000}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_csv(path):
    opener = gzip.open if path.suffix == ".gz" else Path.open
    with opener(path, "rt", encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def check_equal(actual, expected, label):
    if isinstance(expected, float):
        if math.isclose(float(actual), expected, rel_tol=1e-9, abs_tol=1e-8):
            return
    elif actual == expected:
        return
    raise ValueError(f"{label}: {actual!r} != {expected!r}")


def quantile(values, q):
    ordered = sorted(values)
    index = (len(ordered) - 1) * q
    lower, upper = math.floor(index), math.ceil(index)
    return ordered[lower] + (ordered[upper] - ordered[lower]) * (index - lower)


def latencies(records):
    values = [float(item["latency_ms"]) for item in records]
    output = {"n": len(values)}
    if values:
        output.update(mean=fmean(values), minimum=min(values), maximum=max(values),
                      sum_ms=math.fsum(values))
        output.update({f"p{p}": quantile(values, p / 100) for p in (50, 90, 95, 99)})
    return output


def memory_mib(value):
    number, unit = re.fullmatch(r"([\d.]+)\s*([KMG]?i?B)", value.strip()).groups()
    scales = dict(B=1, KiB=2**10, MiB=2**20, GiB=2**30, KB=10**3, MB=10**6, GB=10**9, kB=10**3)
    return float(number) * scales[unit] / 2**20


def telemetry(folder, begin, end, protocol, container_names=None):
    names = ({name: role for role, name in container_names.items()} if container_names else
             {f"music-tb6-{protocol}-1": "api", "music-tb6-load": "load", "music-tb6-db-1": "db"})
    records = defaultdict(list)
    for frame in read_json(folder / "resources.json"):
        stamp = datetime.fromisoformat(frame["time_utc"])
        if begin <= stamp < end and frame["Name"] in names:
            records[names[frame["Name"]]].append(frame)
    output = {}
    for role in names.values():
        selected = records[role]
        cpu = [float(row["CPUPerc"].rstrip("%")) for row in selected]
        mem = [memory_mib(row["MemUsage"].split("/")[0]) for row in selected]
        if not selected:
            raise ValueError(f"Telemetria ausente: {folder.name} {role}")
        output.update({
            f"{role}_samples": len(selected),
            f"{role}_cpu_pct": fmean(cpu),
            f"{role}_cpu_peak_pct": max(cpu),
            f"{role}_mem_mib": fmean(mem),
            f"{role}_mem_peak_mib": max(mem),
        })
    return output


def validate_files(workspace, campaign):
    primary = read_json(campaign / "manifest.json")
    secondary = read_json(campaign / "processed/manifest.json")
    observed = set()
    for name, expected in primary["results"].items():
        target = workspace / name
        relative = target.resolve().relative_to(campaign)
        check_equal(digest(target), expected, str(relative))
        observed.add(relative.as_posix())
    expected = {p.relative_to(campaign).as_posix() for p in (campaign / "raw").rglob("*") if p.is_file()}
    expected |= {"environment.json", "plan.json", "plan.csv"}
    check_equal(expected <= observed, True, f"{campaign.name}: cobertura do manifesto primário")
    for name, expected_sha in secondary["files"].items():
        check_equal(digest(campaign / name), expected_sha, name)
    expected_analyzer = secondary["analyzer_sha256"]
    check_equal(historical_digest(workspace, "benchmark/analyze_results.py", expected_analyzer),
                expected_analyzer, "origem dos CSVs e figuras")
    return len(primary["results"]), len(secondary["files"])


def study_round(campaign, plan, row):
    folder = campaign / "raw" / plan["id"]
    check_equal(read_json(folder / "parameters.json"), plan, "parâmetros por rodada")
    start, final = (read_json(folder / f"database_{point}.json") for point in ("before", "after"))
    check_equal(start["counts"], COUNTS, "cardinalidades iniciais")
    check_equal(start["indexes"], final["indexes"], "índices antes/depois")
    check_equal(start["seed"], 602026, "semente")
    check_equal(start["links_per_playlist"], 20, "músicas por playlist")
    timing = read_json(folder / "timing.json")
    check_equal(timing["operation"], OPERATIONS[plan["scenario"]], "operação do Locust")
    for name in ("users_at_start", "users_at_end", "users_with_samples"):
        check_equal(timing[name], plan["users"], name)
    duration = timing["duration_s"]
    check_equal(duration, float(plan["duration_s"]), "janela monotônica")
    if abs(timing["warmup_s"] - plan["warmup_s"]) > 0.25:
        raise ValueError(f"Rampa fora da tolerância em {folder.name}")
    begin, end = (datetime.fromisoformat(timing[f"wall_{point}_utc"]) for point in ("start", "end"))
    if abs((end - begin).total_seconds() - duration) > 0.25:
        raise ValueError(f"Deriva de relógio em {folder.name}")

    samples = read_csv(folder / "samples.csv.gz")
    by_user = defaultdict(list)
    past_end = 0
    for s in samples:
        elapsed, latency = float(s["elapsed_s"]), float(s["latency_ms"]) / 1000
        if not (0 <= elapsed < duration and latency > 0 and s["ok"] in ("0", "1")
                and 1 <= int(s["concurrent"]) <= plan["users"]
                and (not s["error"]) == (s["ok"] == "1")):
            raise ValueError(f"Amostra inválida em {folder.name}: {s}")
        past_end += elapsed + latency > duration
        by_user[int(s["user"])].append((elapsed, elapsed + latency))
    check_equal(set(by_user), set(range(1, plan["users"] + 1)), "usuários na janela")
    for sequence in by_user.values():
        seq = sorted(sequence)
        if any(previous[1] > following[0] + 1e-8 for previous, following in zip(seq, seq[1:])):
            raise ValueError(f"Amostra sobreposta ou duplicada no mesmo VU em {folder.name}")

    ok = [s for s in samples if s["ok"] == "1"]
    errors = [s for s in samples if s["ok"] == "0"]
    size = [int(s["bytes"]) for s in ok if s["bytes"]]
    check_equal(len(ok), len(size), "corpos de respostas bem-sucedidas")
    codes = Counter(s["error"].split(":", 1)[0] for s in errors)
    observed = latencies(samples)
    locust = read_json(folder / "locust_stats.json")
    checks = {
        "num_requests": len(samples), "num_failures": len(errors),
        "total_response_time": observed["sum_ms"],
        "total_content_length": sum(int(s["bytes"]) for s in samples if s["bytes"]),
    }
    for name, value in checks.items():
        check_equal(locust[name], value, f"{folder.name}: Locust {name}")
    check_equal(sum(locust["response_times"].values()), len(samples), "histograma nativo")
    complete = read_json(folder / "complete.json")
    check_equal(complete["total"], len(samples), "contagem do marcador")
    check_equal(complete["failures"], len(errors), "erros do marcador")

    metrics = {
        "total": len(samples), "successes": len(ok), "failures": len(errors),
        "semantic_failures": codes["SEMANTIC"], "duration_effective_s": duration,
        "mean_ms": observed["mean"], "min_ms": observed["minimum"], "max_ms": observed["maximum"],
        **{f"p{q}_ms": observed[f"p{q}"] for q in (50, 90, 95, 99)},
        "rps": len(samples) / duration, "success_rps": len(ok) / duration,
        "failure_pct": 100 * len(errors) / len(samples),
        "mean_bytes": fmean(size) if size else None,
        "size_samples": len(size), "locust_average_content_bytes": checks["total_content_length"] / len(samples),
        **telemetry(folder, begin, end, plan["protocol"], complete.get("container_names")),
    }
    for metric, value in metrics.items():
        column = row[metric]
        if value is None:
            check_equal(column, "", f"{folder.name}: {metric}")
        else:
            number = float(column) if isinstance(value, float) else int(column)
            check_equal(number, value, f"{folder.name}: {metric}")
    peak = max(int(s["concurrent"]) for s in samples)
    check_equal(peak, timing["peak_inflight"], "concorrência observada")

    writes = None
    if plan["scenario"] == "C3":
        warm = timing["warmup"]
        committed = final["counts"]["usuarios"] - start["counts"]["usuarios"]
        ack = len(ok) + warm.get("successes", 0)
        writes = {
            "delta_usuarios": committed, "sucessos_cliente": ack, "diferenca": committed - ack,
        }
        check_equal(read_json(folder / "writes.json"), writes, "reconciliação C3")
    expected_final = dict(COUNTS)
    if writes:
        expected_final["usuarios"] += writes["delta_usuarios"]
    check_equal(final["counts"], expected_final, "cardinalidades finais")
    depth = [int(n) for n in re.findall(r"Task queue depth is (\d+)", (folder / "api.log").read_text(encoding="utf-8"))]
    return {
        **plan, **metrics, "failure_causes": dict(codes),
        "depth_log_entries": len(depth), "depth_max": max(depth, default=None),
        "completed_after_window": past_end, "max_inflight": peak,
        "success_latency": latencies(ok), "failure_latency": latencies(errors),
        "warmup": timing["warmup"], "writes": writes,
        "seed_sha256": start["sha256"], "initial_indexes": start["indexes"],
    }


def study(workspace, campaign, pilot):
    primary, derived = validate_files(workspace, campaign)
    plan = read_json(campaign / "plan.json")
    expected = set(product(PROTOCOLS, SCENARIOS, (5,) if pilot else (10, 50, 100)))
    check_equal({(r["protocol"], r["scenario"], r["users"]) for r in plan}, expected, "matriz")
    check_equal(len(plan), len(expected), "uma rodada por célula")
    check_equal(len(list((campaign / "raw").glob("*/complete.json"))), len(expected), "rodadas em disco")
    flat = read_csv(campaign / "plan.csv")
    check_equal(flat, [{k: str(v) for k, v in item.items()} for item in plan], "plano CSV e JSON")
    summary = {r["id"]: r for r in read_csv(campaign / "processed/rounds.csv")}
    check_equal(set(summary), {r["id"] for r in plan}, "rodadas no CSV consolidado")
    rows = [study_round(campaign, step, summary[step["id"]]) for step in plan]
    for row in rows:
        check_equal(row["rep"], 1, "repetição")
        check_equal(row["wait_s"], 0.05, "espera por usuário")
        check_equal(row["spawn_rate"], math.ceil(row["users"] / 5), "rampa")
        check_equal(row["seed_profile"], "principal", "perfil")
        check_equal(row["warmup_s"], 8 if pilot else 15, "tempo de aquecimento planejado")
        check_equal(row["duration_s"], 8 if pilot else 45, "janela planejada")
        check_equal(row["initial_indexes"], rows[0]["initial_indexes"], "índices comuns")
        check_equal(row["seed_sha256"], rows[0]["seed_sha256"], "hash comum de massa")
    comparison = read_csv(campaign / "processed/comparison.csv")
    check_equal(len(comparison), len(rows), "linhas da comparação")
    keyed = {(r["protocol"], r["scenario"], r["users"]): r for r in rows}
    for record in comparison:
        row = keyed[(record["protocol"], record["scenario"], int(record["users"]))]
        check_equal(int(record["repetitions"]), 1, "repetição na comparação")
        for name, col in {"weighted_mean_ms": "mean_ms", "success_rps_combined": "success_rps",
                          "failure_pct_combined": "failure_pct",
                          **{f"global_p{q}_ms": f"p{q}_ms" for q in (50, 90, 95, 99)}}.items():
            check_equal(float(record[name]), row[col], name)
        for metric in ("mean_ms", "p50_ms", "p95_ms", "p99_ms", "rps", "success_rps",
                       "failure_pct", "api_cpu_pct", "api_mem_mib", "mean_bytes"):
            check_equal(float(record[f"{metric}_median_of_runs"]), row[metric], metric)
    return {
        "rounds": len(rows), "primary_hashes": primary, "derived_hashes": derived,
        **{name: sum(r[name] for r in rows) for name in ("total", "failures", "semantic_failures")},
        "data": rows,
    }


def historical_source(workspace, official, pilot):
    measured = read_json(official / "environment.json")["files"]
    check_equal(measured, read_json(pilot / "environment.json")["files"], "fonte medida em ambos")
    archived = workspace / "results/audit/measured-source"
    revisions = []
    for name, expected in measured.items():
        current = workspace / name
        if digest(current) == expected:
            continue
        evidence = archived / name
        preserved = digest(evidence) if evidence.is_file() else historical_digest(workspace, name, expected)
        check_equal(preserved, expected, f"fonte histórica: {name}")
        revisions.append(name)
    return {"hashes": len(measured), "archived_during_audit": revisions}


def historical_digest(workspace, name, expected):
    current = digest(workspace / name)
    if current == expected:
        return current
    original = subprocess.check_output(
        ["git", "show", f"a5e9f396841cf5d8a07138d0b26a75da7994fa49:{name}"], cwd=workspace,
    )
    return sha256(original).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("official", type=Path)
    parser.add_argument("pilot", type=Path)
    args = parser.parse_args()
    workspace = Path.cwd()
    output = workspace / "results/audit"
    output.mkdir(parents=True, exist_ok=True)
    official_path, pilot_path = args.official.resolve(), args.pilot.resolve()
    official = study(workspace, official_path, pilot=False)
    pilot = study(workspace, pilot_path, pilot=True)
    check_equal(official["data"][0]["seed_sha256"], pilot["data"][0]["seed_sha256"], "massa piloto/oficial")
    check_equal((official["total"], official["failures"], official["semantic_failures"]),
                (224276, 403, 0), "totais oficiais")
    check_equal((pilot["total"], pilot["failures"]), (6078, 0), "totais piloto")
    report = {"official": official, "pilot": pilot,
              "source": historical_source(workspace, official_path, pilot_path)}
    (output / "independent-recalculation.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8",
    )
    print(json.dumps({name: {k: v for k, v in section.items() if k != "data"}
                      for name, section in report.items()}))


if __name__ == "__main__":
    main()
