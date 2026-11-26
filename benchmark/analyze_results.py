"""Audita amostras Locust, consolida rodadas e produz figuras por métrica."""
import argparse
import hashlib
import json
import math
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

COLORS = {"rest": "#2477D9", "soap": "#C05A19", "graphql": "#9C3DA6", "grpc": "#008979"}
LABELS = {"rest": "REST", "soap": "SOAP", "graphql": "GraphQL", "grpc": "gRPC"}
SCENARIOS = {"C1": "C1 · Usuários", "C2": "C2 · Músicas da playlist", "C3": "C3 · Criação de usuário"}
METRICS = {
    "mean_ms": ("Latência média", "ms"),
    "p50_ms": ("Mediana da latência", "ms"),
    "p95_ms": ("P95 da latência", "ms"),
    "p99_ms": ("P99 da latência", "ms"),
    "rps": ("Vazão total", "requisições/s"),
    "success_rps": ("Vazão de sucesso", "sucessos/s"),
    "failure_pct": ("Taxa de falhas", "%"),
    "api_cpu_pct": ("CPU da API", "% de 1 CPU"),
    "api_mem_mib": ("Memória da API", "MiB"),
    "mean_bytes": ("Corpo da resposta bem-sucedida", "bytes"),
}


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def mib(text):
    matched = re.fullmatch(r"([\d.]+)\s*([KMGTP]?i?B)", text.strip())
    if not matched:
        return math.nan
    amount, unit = matched.groups()
    factor = {"B": 1, "KiB": 1024, "MiB": 1024**2, "GiB": 1024**3,
              "kB": 1000, "KB": 1000, "MB": 1000**2, "GB": 1000**3}
    return float(amount) * factor.get(unit, math.nan) / 1024**2


def resource_metrics(folder, timing, protocol, names=None):
    frame = pd.DataFrame(load(folder / "resources.json"))
    roles = names or {"api": f"music-tb6-{protocol}-1", "db": "music-tb6-db-1", "load": "music-tb6-load"}
    output = {}
    if not frame.empty:
        times = pd.to_datetime(frame.time_utc, utc=True, format="mixed")
        frame = frame[(times >= pd.Timestamp(timing["wall_start_utc"])) &
                      (times < pd.Timestamp(timing["wall_end_utc"]))]
    for role, name in roles.items():
        rows = frame[frame.Name == name] if not frame.empty else frame
        output[f"{role}_samples"] = len(rows)
        if rows.empty:
            continue
        cpu = pd.to_numeric(rows.CPUPerc.str.rstrip("%"), errors="coerce")
        memory = rows.MemUsage.str.split("/").str[0].map(mib)
        output[f"{role}_cpu_pct"] = cpu.mean()
        output[f"{role}_cpu_peak_pct"] = cpu.max()
        output[f"{role}_mem_mib"] = memory.mean()
        output[f"{role}_mem_peak_mib"] = memory.max()
    return output


def summarize(folder, plan):
    data = pd.read_csv(folder / "samples.csv.gz", keep_default_na=False, na_values={"bytes": [""]})
    before = load(folder / "database_before.json")
    after = load(folder / "database_after.json")
    timing = load(folder / "timing.json")
    locust = load(folder / "locust_stats.json")
    complete = load(folder / "complete.json")
    duration = timing["duration_s"]
    failures = int((data.ok == 0).sum())
    count = len(data)
    errors = []
    if count != complete["total"] or count != locust["num_requests"]:
        errors.append("Total divergente entre CSV, Locust e marcador de conclusão")
    if failures != locust["num_failures"] or failures != complete["failures"]:
        errors.append("Falhas divergentes entre as fontes")
    if not math.isclose(data.latency_ms.sum(), locust["total_response_time"], rel_tol=1e-8):
        errors.append("Soma de latências divergente")
    if data.bytes.sum() != locust["total_content_length"]:
        errors.append("Contagem de bytes divergente")
    if not data.elapsed_s.between(0, duration, inclusive="left").all():
        errors.append("Amostra fora da janela estável")
    wall = (pd.Timestamp(timing["wall_end_utc"]) - pd.Timestamp(timing["wall_start_utc"])).total_seconds()
    if not math.isclose(duration, plan["duration_s"], abs_tol=0.05) or abs(wall - duration) > 1.05:
        errors.append("Duração da janela incompatível com o plano")
    if timing["users_with_samples"] != plan["users"] or data.user.nunique() != plan["users"]:
        errors.append("Cobertura de usuários virtuais incompatível com o plano")
    if not data.ok.isin([0, 1]).all() or not ((data.error == "") == (data.ok == 1)).all():
        errors.append("Status das amostras inconsistente")
    if before["profile"] != plan["seed_profile"] or load(folder / "parameters.json") != plan:
        errors.append("Parâmetros executados divergem do plano")
    if plan["scenario"] != "C3" and before["counts"] != after["counts"]:
        errors.append("Uma rodada de leitura alterou as cardinalidades")
    if plan["scenario"] == "C3":
        delta = after["counts"]["usuarios"] - before["counts"]["usuarios"]
        successes = count - failures + timing["warmup"].get("successes", 0)
        saved = load(folder / "writes.json")
        if saved != {"delta_usuarios": delta, "sucessos_cliente": successes,
                     "diferenca": delta - successes}:
            errors.append("Reconciliação de escritas divergente")
    valid = data[data.ok == 1]
    output = {
        **plan, "operation": timing["operation"], "start_utc": timing["wall_start_utc"],
        "duration_effective_s": duration, "setup_total_s": complete["elapsed_with_setup_s"],
        "warmup_effective_s": timing["warmup_s"], "drain_s": timing["drain_s"],
        "users_measured": timing["users_with_samples"], "peak_inflight": timing["peak_inflight"],
        "total": count, "successes": len(valid), "failures": failures,
        "semantic_failures": int(data.error.str.startswith("SEMANTIC:").sum()),
        "failure_pct": 100 * failures / count,
        "rps": count / duration, "success_rps": len(valid) / duration,
        "mean_ms": data.latency_ms.mean(), "min_ms": data.latency_ms.min(),
        "max_ms": data.latency_ms.max(), "mean_bytes": valid.bytes.mean(),
        "size_samples": int(valid.bytes.count()),
        "locust_average_content_bytes": locust["total_content_length"] / count,
        "warmup_successes": timing["warmup"].get("successes", 0),
        "warmup_failures": timing["warmup"].get("failures", 0),
        "seed_sha256": before["sha256"], "database_before_bytes": before["database_bytes"],
        "database_after_bytes": after["database_bytes"],
        "users_before": before["counts"]["usuarios"], "users_after": after["counts"]["usuarios"],
        **resource_metrics(folder, timing, plan["protocol"], complete.get("container_names")),
    }
    for q in (50, 90, 95, 99):
        output[f"p{q}_ms"] = data.latency_ms.quantile(q / 100)
    failures_by_cause = data.loc[data.ok == 0, "error"].value_counts().to_dict()
    return output, errors, failures_by_cause


def plot_metric(frame, metric, charts, log=False):
    title, unit = METRICS[metric]
    fig, axes = plt.subplots(1, 3, figsize=(13.2, 3.85))
    fig.patch.set_facecolor("#F3F7FF")
    fig.suptitle(title + (" · escala logarítmica" if log else ""), x=0.06, y=0.98,
                 ha="left", color="#102040", weight="bold")
    is_payload = metric == "mean_bytes"
    payload_users = int(frame.users.min())
    handles = {}
    for ax, (scenario, subtitle) in zip(axes, SCENARIOS.items(), strict=True):
        ax.set_title(subtitle, fontsize=10, color="#253758")
        ax.grid(axis="y", alpha=0.23)
        ax.set_axisbelow(True)
        if log:
            ax.set_yscale("log")
        selected = frame[frame.scenario == scenario]
        for i, (protocol, color) in enumerate(COLORS.items()):
            group = selected[selected.protocol == protocol].dropna(subset=[metric])
            if is_payload:
                group = group[group.users == payload_users]
                if not group.empty:
                    ax.bar(i, group[metric].median(), color=color, width=0.62)
                continue
            if group.empty:
                continue
            values = group.groupby("users")[metric].agg(["median", "min", "max", "count"])
            curve, = ax.plot(values.index, values["median"], marker=["o", "s", "D", "^"][i],
                             color=color, lw=2,
                             label=LABELS[protocol])
            handles[protocol] = curve
            repeated = values[values["count"] > 1]
            if not repeated.empty:
                ax.errorbar(repeated.index, repeated["median"], yerr=[
                    repeated["median"] - repeated["min"], repeated["max"] - repeated["median"],
                ], fmt="none", color=color, capsize=3, alpha=0.65)
        if is_payload:
            ax.set_xticks(range(len(COLORS)), LABELS.values(), fontsize=9)
            ax.set_xlabel(f"Carga exibida: {payload_users} usuários")
        else:
            ax.set_xticks(sorted(frame.users.unique()))
            ax.set_xlabel("Usuários virtuais")
        if not selected.get(metric, pd.Series(dtype=float)).notna().any():
            ax.text(0.5, 0.5, "Sem observações", transform=ax.transAxes, ha="center")
        if not log:
            ax.set_ylim(bottom=0, top=100 if metric == "failure_pct" else None)
        ax.spines[["top", "right"]].set_visible(False)
        ax.set_ylabel(unit)
    if handles:
        fig.legend(list(handles.values()), [LABELS[k] for k in handles],
                   ncols=4, loc="lower center", bbox_to_anchor=(0.5, -0.005), frameon=False)
    fig.tight_layout(rect=(0, 0.09 if handles else 0.02, 1, 0.9))
    suffix = "_log" if log else ""
    fig.savefig(charts / f"{metric}{suffix}.png", dpi=165, bbox_inches="tight")
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("campaign", type=Path)
    args = parser.parse_args()
    campaign = args.campaign
    plan = load(campaign / "plan.json")
    planned = {row["id"] for row in plan}
    processed, charts = [campaign / name for name in ("processed", "charts")]
    for folder in (processed, charts):
        folder.mkdir(exist_ok=True)

    results, missing, problems, causes = [], [], {}, {}
    for row in plan:
        folder = campaign / "raw" / row["id"]
        if not (folder / "complete.json").exists():
            missing.append(row["id"])
            continue
        data, errors, by_cause = summarize(folder, row)
        results.append(data)
        if errors:
            problems[row["id"]] = errors
        if by_cause:
            causes[row["id"]] = by_cause

    extra = sorted(p.parent.name for p in (campaign / "raw").glob("*/complete.json")
                   if p.parent.name not in planned)
    manifest_path = campaign / "manifest.json"
    hashes_invalid = []
    if manifest_path.exists():
        for relative, expected in load(manifest_path)["results"].items():
            file = Path(relative)
            within = file.resolve().relative_to(campaign.resolve())
            # Uma retomada pode encontrar saídas da análise anterior ao ampliar o plano.
            # Artefatos derivados têm manifesto próprio e serão produzidos novamente.
            if within.parts[0] in {"processed", "charts", "audit.json"}:
                continue
            if not file.is_file() or hashlib.sha256(file.read_bytes()).hexdigest() != expected:
                hashes_invalid.append(relative)

    seeds = sorted({row["seed_sha256"] for row in results})
    if len(seeds) > 1:
        problems["seed"] = ["Rodadas partiram de massas experimentais diferentes"]
    audit = {
        "planned": len(plan), "completed": len(results), "missing": missing, "extra": extra,
        "problems": problems, "manifest_checked": manifest_path.exists(),
        "manifest_errors": hashes_invalid, "failures_by_round": causes,
        "requests": sum(row["total"] for row in results),
        "failures": sum(row["failures"] for row in results),
        "semantic_failures": sum(row["semantic_failures"] for row in results),
        "seed_hashes": seeds,
    }
    (campaign / "audit.json").write_text(json.dumps(audit, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(audit, ensure_ascii=False, indent=2))
    if not results or problems or extra or hashes_invalid:
        raise SystemExit(1)
    frame = pd.DataFrame(results)
    frame.to_csv(processed / "rounds.csv", index=False)
    grouping = ["protocol", "scenario", "users"]
    aggregated = []
    for identity, runs in frame.groupby(grouping):
        row = dict(zip(grouping, identity, strict=True), repetitions=len(runs))
        row.update({f"{metric}_median_of_runs": runs[metric].median()
                    for metric in METRICS if metric in runs})
        row["weighted_mean_ms"] = (runs.mean_ms * runs.total).sum() / runs.total.sum()
        row["success_rps_combined"] = runs.successes.sum() / runs.duration_effective_s.sum()
        row["failure_pct_combined"] = 100 * runs.failures.sum() / runs.total.sum()
        wanted = ["latency_ms"]
        latencies = pd.concat([
            pd.read_csv(campaign / "raw" / id / "samples.csv.gz", usecols=wanted)
            for id in runs.id
        ]).latency_ms
        row.update({f"global_p{q}_ms": latencies.quantile(q / 100) for q in (50, 90, 95, 99)})
        aggregated.append(row)
    pd.DataFrame(aggregated).to_csv(processed / "comparison.csv", index=False)
    for metric in METRICS:
        if metric in frame:
            plot_metric(frame, metric, charts)
            values = frame[metric].dropna()
            if metric in {"p50_ms", "p95_ms", "mean_bytes"} and (
                not values.empty and values.min() > 0 and values.max() / values.min() >= 10
            ):
                plot_metric(frame, metric, charts, log=True)
    derived_files = [campaign / "audit.json", *processed.glob("*.csv"), *charts.glob("*.png")]
    derived = {file.relative_to(campaign).as_posix(): hashlib.sha256(file.read_bytes()).hexdigest()
               for file in derived_files}
    bundle = {"analyzer_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "files": derived}
    (processed / "manifest.json").write_text(json.dumps(bundle, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
