"""Consolida amostras de uma campanha em CSVs, auditoria e gráficos comparativos."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import pandas as pd

from benchmark.analyze_results import COLORS, LABELS, METRICS, SCENARIOS, summarize

LANGUAGE_STYLE = {"python": ("Python", "-", "o"), "java": ("Java", "--", "D")}
ALIASES = {
    "technology": "protocol", "repetition": "rep", "duration": "duration_effective_s",
    "requests": "total", "failure_rate": "failure_pct", "median_ms": "p50_ms",
    "successful_rps": "success_rps", "average_content_size": "locust_average_content_bytes",
    "api_cpu": "api_cpu_pct", "api_memory": "api_mem_mib", "database_cpu": "db_cpu_pct",
    "load_generator_cpu": "load_cpu_pct",
}
LATENCIES = {"mean": "média", "p50": "mediana", "p95": "P95", "p99": "P99"}
OUTCOMES = {"success": (1, "sucessos"), "failure": (0, "falhas")}
METADATA = {**METRICS, "locust_average_content_bytes": ("Tamanho médio de resposta (Locust)", "bytes"),
            "db_cpu_pct": ("CPU do PostgreSQL", "% de 1 CPU"),
            "load_cpu_pct": ("CPU do gerador", "% de 1 CPU"),
            "db_mem_mib": ("Memória do PostgreSQL", "MiB"), "load_mem_mib": ("Memória do gerador", "MiB"),
            "startup_elapsed_s": ("Tempo de inicialização até prontidão", "s"),
            **{f"{outcome}_{metric}_ms": (f"Latência {label} · {group}", "ms")
               for outcome, (_, group) in OUTCOMES.items() for metric, label in LATENCIES.items()}}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def latencies_by_outcome(folder):
    data = pd.read_csv(folder / "samples.csv.gz", usecols=["ok", "latency_ms"])
    result = {}
    for outcome, (status, _) in OUTCOMES.items():
        durations = data.loc[data.ok == status, "latency_ms"]
        result[f"{outcome}_mean_ms"] = durations.mean()
        for quantile in (50, 95, 99):
            result[f"{outcome}_p{quantile}_ms"] = durations.quantile(quantile / 100)
    return result


def plot(frame, metric, output, subtitle, log=False):
    if not frame[metric].notna().any():
        return
    title, unit = METADATA[metric]
    figure, axes = plt.subplots(ncols=3, figsize=(13.1, 4.2))
    figure.patch.set_facecolor("#f4f7fc")
    figure.suptitle(f"{title} · {subtitle}" + (" · escala log" if log else ""),
                    x=0.065, y=0.98, ha="left", fontsize=15, color="#152746", weight="bold")
    series = {}
    for axis, (scenario, label) in zip(axes, SCENARIOS.items(), strict=True):
        scenario_rows = frame[frame.scenario == scenario]
        axis.set_title(label, fontsize=11, color="#152746")
        axis.spines[["top", "right"]].set_visible(False)
        axis.grid(axis="y", color="#dbe2ef")
        axis.set_axisbelow(True)
        loads = sorted(frame.users.unique())
        axis.set_xticks(loads)
        axis.set_xlabel("Usuários virtuais")
        axis.set_ylabel(unit)
        if log:
            axis.set_yscale("log")
        if metric == "failure_pct":
            axis.yaxis.set_major_formatter(PercentFormatter(100))
        for (technology, language), rows in scenario_rows.groupby(["protocol", "language"], sort=False):
            if not rows[metric].notna().any():
                continue
            lang, linestyle, marker = LANGUAGE_STYLE[language]
            aggregates = rows.groupby("users")[metric].median().reindex(loads)
            line, = axis.plot(aggregates.index, aggregates, linestyle=linestyle, marker=marker,
                              color=COLORS[technology], linewidth=2, label=f"{LABELS[technology]} · {lang}")
            series[technology, language] = line
        if not log:
            axis.set_ylim(bottom=0, top=100 if metric == "failure_pct" else None)
        if not scenario_rows[metric].notna().any():
            axis.text(0.5, 0.48, "Sem observações da métrica", ha="center",
                      transform=axis.transAxes, color="#53627d")
    if series:
        figure.legend(list(series.values()), [item.get_label() for item in series.values()],
                      loc="lower center", ncols=min(4, len(series)), frameon=False, fontsize=9)
    figure.tight_layout(rect=(0, 0.13, 1, 0.9))
    figure.savefig(output, dpi=155, bbox_inches="tight")
    plt.close(figure)


def render(frame, charts):
    groups = [("geral", frame, "Todas as implementações")]
    groups += [(f"protocolo-{key}", frame[frame.protocol == key], label)
               for key, label in LABELS.items()]
    groups += [(language, frame[frame.language == language], label)
               for language, (label, _, _) in LANGUAGE_STYLE.items()]
    outputs = []
    for name, selection, label in groups:
        if selection.empty:
            continue
        folder = charts / name
        folder.mkdir(exist_ok=True)
        for metric in METADATA:
            if metric not in selection:
                continue
            values = selection[metric].dropna()
            if values.empty:
                continue
            path = folder / f"{metric}.png"
            plot(selection, metric, path, label)
            outputs.append(path)
            if (metric.endswith("_ms") or metric == "mean_bytes") and (
                    values.min() > 0 and values.max() / values.min() >= 10
            ):
                path = folder / f"{metric}_log.png"
                plot(selection, metric, path, label, log=True)
                outputs.append(path)
    return outputs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("campaign", type=Path)
    parser.add_argument("--allow-partial", action="store_true")
    parser.add_argument("--no-charts", action="store_true")
    args = parser.parse_args()
    campaign = args.campaign
    plan = read(campaign / "plan.json")
    primary = read(campaign / "manifest.json")
    invalid = [path for path, sha in primary["results"].items()
               if not (Path(path).is_file() and digest(Path(path)) == sha)]
    if invalid:
        raise ValueError(f"Hashes dos dados primários divergentes: {invalid}")
    results, missing, problems, causes = [], [], {}, {}
    for row in plan:
        folder = campaign / "raw" / row["id"]
        if not (folder / "complete.json").exists():
            missing.append(row["id"])
            continue
        summary, messages, errors = summarize(folder, row)
        summary.update(latencies_by_outcome(folder))
        complete = read(folder / "complete.json")
        summary["startup_elapsed_s"] = complete["startup_elapsed_s"]
        resources = read(folder / "resources.json")
        names = set(complete["external_containers"])
        end = read(folder / "timing.json")["wall_end_utc"]
        measurements = defaultdict(float)
        for resource in resources:
            stamp = resource["time_utc"]
            if resource["Name"] in names and summary["start_utc"] <= stamp < end:
                measurements[stamp] += float(resource["CPUPerc"].rstrip("%"))
        summary["external_cpu_peak_pct"] = max(measurements.values(), default=None)
        if any(summary[f"{role}_samples"] == 0 for role in ("api", "db", "load")):
            messages.append("Telemetria insuficiente dentro da janela")
        if summary["semantic_failures"]:
            messages.append("Falha semântica na resposta")
        results.append(summary)
        if messages:
            problems[row["id"]] = messages
        if errors:
            causes[row["id"]] = errors
    if len({row["seed_sha256"] for row in results}) > 1:
        problems["seed"] = ["Massa experimental divergente"]
    extra = {file.parent.name for file in (campaign / "raw").glob("*/complete.json")} - {row["id"] for row in plan}
    audit = {"planned": len(plan), "completed": len(results), "missing": missing, "extra": sorted(extra),
             "problems": problems, "causes": causes, "requests": sum(row["total"] for row in results),
             "failures": sum(row["failures"] for row in results),
             "semantic_failures": sum(row["semantic_failures"] for row in results)}
    audit_path = campaign / "audit.json"
    audit_path.write_text(json.dumps(audit, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if not results or problems or extra or (missing and not args.allow_partial):
        raise SystemExit(f"Campanha inválida ou incompleta; consulte {audit_path}")
    print(f"{len(results)}/{len(plan)} rodadas | {audit['requests']} requisições | {audit['failures']} falhas")
    frame = pd.DataFrame(results)
    for column, original in ALIASES.items():
        frame[column] = frame[original]
    processed, charts = campaign / "processed", campaign / "charts"
    processed.mkdir(exist_ok=True)
    charts.mkdir(exist_ok=True)
    rounds = processed / "rounds.csv"
    frame.to_csv(rounds, index=False)
    paired = processed / "paired.csv"
    metrics = [metric for metric in METADATA if metric in frame]
    pairs = frame.pivot(index=["protocol", "scenario", "users", "rep"], columns="language", values=metrics)
    pairs.columns = [f"{metric}_{language}" for metric, language in pairs.columns]
    if set(frame.language) == set(LANGUAGE_STYLE):
        for metric in metrics:
            pairs[f"{metric}_java_minus_python"] = pairs[f"{metric}_java"] - pairs[f"{metric}_python"]
    pairs.to_csv(paired)
    figures = [] if args.no_charts else render(frame, charts)
    derived = {path.relative_to(campaign).as_posix(): digest(path) for path in (audit_path, rounds, paired, *figures)}
    (processed / "manifest.json").write_text(json.dumps({
        "analyzer_sha256": digest(Path(__file__)), "functions_sha256": digest(Path("benchmark/analyze_results.py")),
        "files": derived,
    }, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
