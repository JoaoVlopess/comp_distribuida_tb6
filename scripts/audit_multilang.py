"""Auditoria independente das amostras, dos CSVs e dos artefatos comparativos."""
import argparse
from collections import Counter
from datetime import datetime
import json
from itertools import product
from pathlib import Path

from scripts.audit_campaign import PROTOCOLS, SCENARIOS, check_equal, digest, read_csv, read_json, study_round

ALIASES = {
    "technology": "protocol", "repetition": "rep", "duration": "duration_effective_s",
    "requests": "total", "failure_rate": "failure_pct", "median_ms": "p50_ms",
    "successful_rps": "success_rps", "average_content_size": "locust_average_content_bytes",
    "api_cpu": "api_cpu_pct", "api_memory": "api_mem_mib", "database_cpu": "db_cpu_pct",
    "load_generator_cpu": "load_cpu_pct",
}
TIMEOUT_CODES = {"ReadTimeout", "ConnectTimeout", "Timeout", "TimeoutError", "DEADLINE_EXCEEDED",
                 "GRPC_DEADLINE_EXCEEDED", "StatusCode.DEADLINE_EXCEEDED"}
LATENCY_KEYS = ("mean", "p50", "p95", "p99")
PAIRED_METRICS = {
    "mean_ms", "p50_ms", "p95_ms", "p99_ms", "rps", "success_rps", "failure_pct", "api_cpu_pct",
    "api_mem_mib", "locust_average_content_bytes", "db_cpu_pct", "load_cpu_pct", "db_mem_mib",
    "load_mem_mib", "startup_elapsed_s", "mean_bytes",
    *(f"{outcome}_{metric}_ms" for outcome in ("success", "failure") for metric in LATENCY_KEYS),
}


def check_cell(record, name, value, context):
    entry = record[name]
    if value is None:
        check_equal(entry, "", f"{context}: {name}")
    else:
        number = float(entry) if isinstance(value, float) else int(entry) if isinstance(value, int) else entry
        check_equal(number, value, f"{context}: {name}")


def audit_metadata(campaign, row, summary, result):
    id = row["id"]
    folder = campaign / "raw" / id
    timing = read_json(folder / "timing.json")
    complete = read_json(folder / "complete.json")
    before = read_json(folder / "database_before.json")
    after = read_json(folder / "database_after.json")
    start, end = (datetime.fromisoformat(timing[f"wall_{point}_utc"]) for point in ("start", "end"))
    external = {}
    for sample in read_json(folder / "resources.json"):
        stamp = datetime.fromisoformat(sample["time_utc"])
        if start <= stamp < end and sample["Name"] in complete["external_containers"]:
            external[stamp] = external.get(stamp, 0) + float(sample["CPUPerc"].rstrip("%"))
    measured = {
        **row,
        "operation": timing["operation"], "start_utc": timing["wall_start_utc"],
        "setup_total_s": complete["elapsed_with_setup_s"], "warmup_effective_s": timing["warmup_s"],
        "drain_s": timing["drain_s"], "users_measured": timing["users_with_samples"],
        "peak_inflight": timing["peak_inflight"], "warmup_successes": timing["warmup"].get("successes", 0),
        "warmup_failures": timing["warmup"].get("failures", 0), "seed_sha256": before["sha256"],
        "database_before_bytes": before["database_bytes"], "database_after_bytes": after["database_bytes"],
        "users_before": before["counts"]["usuarios"], "users_after": after["counts"]["usuarios"],
        "startup_elapsed_s": complete["startup_elapsed_s"], "external_cpu_peak_pct": max(external.values(), default=None),
    }
    for outcome in ("success", "failure"):
        for metric in LATENCY_KEYS:
            name = f"{outcome}_{metric}_ms"
            if name in summary:
                measured[name] = result[f"{outcome}_latency"].get(metric)
    for name, value in measured.items():
        check_cell(summary, name, value, id)
    return {**result, **measured, "finished_utc": complete["finished_utc"],
            "wall_duration_s": (end - start).total_seconds(), "external_containers": complete["external_containers"]}


def audit_pairs(campaign, rows, languages):
    indexed = {(r["protocol"], r["scenario"], r["users"], r["rep"], r["language"]): r for r in rows}
    pairs = read_csv(campaign / "processed/paired.csv")
    keys = [(r["protocol"], r["scenario"], int(r["users"]), int(r["rep"])) for r in pairs]
    check_equal(len(keys), len(set(keys)), "pares sem duplicatas")
    check_equal(set(keys), {key[:4] for key in indexed}, "pares no CSV")
    for pair, key in zip(pairs, keys, strict=True):
        for metric in sorted(PAIRED_METRICS):
            values = {}
            for language in languages:
                name = f"{metric}_{language}"
                if name in pair:
                    values[language] = indexed.get((*key, language), {}).get(metric)
                    value = values[language]
                    check_cell(pair, name, None if value is None else float(value), key)
            delta = f"{metric}_java_minus_python"
            if delta in pair:
                java, python = (values.get(language) for language in ("java", "python"))
                expected = None if java is None or python is None else float(java - python)
                check_cell(pair, delta, expected, key)


def audit(campaign, allow_partial):
    plan = read_json(campaign / "plan.json")
    env = read_json(campaign / "environment.json")
    manifest = read_json(campaign / "manifest.json")
    derived = read_json(campaign / "processed/manifest.json")
    csv_rows = read_csv(campaign / "processed/rounds.csv")
    summaries = {row["id"]: row for row in csv_rows}
    check_equal(len(summaries), len(csv_rows), "CSV sem duplicatas")
    check_equal(env["files"], manifest["source"], "inventário de fontes corresponde ao manifesto")
    primary = set()
    for name, sha in manifest["results"].items():
        path = Path(name)
        rel = path.resolve().relative_to(campaign).as_posix()
        check_equal(digest(path), sha, rel)
        primary.add(rel)
    for name, sha in derived["files"].items():
        check_equal(digest(campaign / name), sha, name)
    check_equal(read_csv(campaign / "plan.csv"), [{key: str(value) for key, value in row.items()}
                                                for row in plan], "plano CSV")
    pilot = campaign.parent.parent.name == "pilots"
    languages = sorted({row["language"] for row in plan})
    expected = set(product(languages, PROTOCOLS, SCENARIOS, (5,) if pilot else (10, 50, 100), (1,)))
    actual = {(row["language"], row["protocol"], row["scenario"], row["users"], row["rep"]) for row in plan}
    check_equal(actual, expected, "matriz do plano")
    check_equal(len(plan), len(expected), "uma rodada por célula")
    if pilot:
        check_equal(languages, ["java", "python"], "pilotos das duas linguagens")
    else:
        limits = env["parallelism"]
        for key, expected_value in {"api_cpus": 1, "api_memory_mib": 512, "threads": 16, "pool": 16,
                                    "request_timeout_s": 10, "db_cpus": 2, "db_memory_mib": 1024,
                                    "locust_cpus": 2, "locust_memory_mib": 1024}.items():
            check_equal(limits[key], expected_value, f"configuração experimental: {key}")
        for name, sha in env["validation"].items():
            check_equal(digest(campaign / "validation" / name), sha, "evidência funcional")
    complete = {marker.parent.name for marker in (campaign / "raw").glob("*/complete.json")}
    check_equal(complete, set(summaries), "rodadas registradas")
    check_equal(complete <= {row["id"] for row in plan}, True, "rodadas pertencem ao plano")
    if not allow_partial:
        check_equal(len(complete), len(plan), "rodadas concluídas")
    rows = []
    for row in plan:
        id = row["id"]
        if id not in complete:
            continue
        folder = campaign / "raw" / id
        for file in folder.iterdir():
            check_equal(file.relative_to(campaign).as_posix() in primary, True, f"hash primário {file.name}")
        check_equal(row["warmup_s"], 15, "aquecimento comum")
        check_equal(row["duration_s"], 8 if pilot else 45, "janela")
        check_equal(row["wait_s"], 0.05, "espera por usuário")
        check_equal(row["spawn_rate"], (row["users"] + 4) // 5, "rampa")
        check_equal(row["seed_profile"], "principal", "perfil da massa")
        check_equal(row["recovery_s"], 2, "recuperação entre rodadas")
        check_equal(row["implementation_version"], env["implementation_versions"][row["language"]], "imagem")
        check_equal(summaries[id]["implementation_version"], row["implementation_version"], "imagem no CSV")
        for alias, original in ALIASES.items():
            check_equal(summaries[id][alias], summaries[id][original], f"coluna {alias}")
        result = study_round(campaign, row, summaries[id])
        check_equal(result["semantic_failures"], 0, "falhas semânticas")
        rows.append(audit_metadata(campaign, row, summaries[id], result))
    check_equal(len({row["seed_sha256"] for row in rows}), 1, "massa inicial comum")
    check_equal(all(row["initial_indexes"] == rows[0]["initial_indexes"] for row in rows), True, "índices comuns")
    audit_pairs(campaign, rows, languages)
    causes = sum((Counter(row["failure_causes"]) for row in rows), Counter())
    return {"planned": len(plan), "completed": len(rows), "raw_hashes": len(primary),
            "derived_hashes": len(derived["files"]),
            "failure_causes": dict(causes), "timeouts": sum(causes[code] for code in TIMEOUT_CODES),
            **{name: sum(row[name] for row in rows) for name in ("total", "successes", "failures", "semantic_failures")},
            "rounds": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("campaign", type=Path)
    parser.add_argument("--allow-partial", action="store_true")
    args = parser.parse_args()
    campaign = args.campaign.resolve()
    result = audit(campaign, args.allow_partial)
    (campaign / "independent-audit.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n",
                                                     encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "rounds"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
