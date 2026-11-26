"""Orquestra o laboratório Compose a partir do host. Execute na raiz do projeto."""
import argparse
import csv
import hashlib
import json
import math
import os
import platform
import random
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path
from threading import Event, Thread

from benchmark.targets import ENV_KEYS, LANGUAGES, service_name

PROTOCOLS = ("rest", "soap", "graphql", "grpc")
SCENARIOS = ("C1", "C2", "C3")
ORDER_SEED = 602026
LOAD = "music-tb6-load"
ROOT = Path.cwd()
RESULTS = ROOT / "results"
SCIENTIFIC_INPUTS = ("app", "protos", "scripts", "benchmark", "compose.yaml", "Dockerfile",
                     "requirements.txt", "requirements-tools.txt", "requirements-lock.txt", "main.py")


def command(*args, log=None, check=True, timeout=120):
    result = subprocess.run(
        args, capture_output=True, encoding="utf-8", errors="replace", check=False, timeout=timeout,
    )
    if log:
        log.write_text(result.stdout + result.stderr, encoding="utf-8")
    if check and result.returncode:
        raise RuntimeError(f"{' '.join(args)} ({result.returncode})\n{result.stdout}\n{result.stderr}")
    return result.stdout.strip()


def compose(*args, **kwargs):
    return command("docker", "compose", *args, **kwargs)


def inside(*args, **kwargs):
    return command("docker", "exec", LOAD, *args, **kwargs)


def utc():
    return datetime.now(timezone.utc).isoformat()


def dump(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def file_hashes(paths):
    return {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(set(paths)) if p.is_file()}


def source_hashes():
    paths = []
    for name in SCIENTIFIC_INPUTS:
        path = ROOT / name
        paths.extend(path.rglob("*.py") if path.is_dir() else [path])
    paths += list((ROOT / "protos").glob("*.proto"))
    return file_hashes(p for p in paths if p.name not in {
        "analyze_results.py", "audit_campaign.py", "capture_examples.py",
        "multilang_analysis.py", "audit_multilang.py",
    })


def host_facts():
    try:
        import psutil
        memory = psutil.virtual_memory()
        swap = psutil.swap_memory()
        return {
            "physical_cores": psutil.cpu_count(logical=False),
            "logical_cores": psutil.cpu_count(logical=True),
            "memory_bytes": memory.total, "available_bytes": memory.available,
            "swap_bytes": swap.total, "disk_free_bytes": psutil.disk_usage(str(ROOT)).free,
        }
    except ImportError:
        return {"logical_cores": os.cpu_count(), "details": "psutil indisponível no host"}


def docker_facts():
    def field(name):
        return "{{." + name + "}}"
    keys = ("ServerVersion", "OperatingSystem", "KernelVersion", "NCPU", "MemTotal")
    fmt = "|".join(field(k) for k in keys)
    return dict(zip(keys, command("docker", "info", "--format", fmt).split("|"), strict=True))


def environment(cpu_model):
    docker = docker_facts()
    machine = hashlib.sha256(
        f"{platform.node()}|{cpu_model}|{os.cpu_count()}".encode()
    ).hexdigest()[:12]
    versions = inside("python", "-m", "pip", "freeze").splitlines()
    return {
        "machine_id": machine, "created_utc": utc(), "host_os": platform.platform(),
        "cpu_model": cpu_model, "host": host_facts(), "docker": docker,
        "compose": compose("version", "--short"),
        "commit": command("git", "rev-parse", "HEAD"),
        "git_dirty": bool(command("git", "status", "--porcelain", "--untracked-files=normal")),
        "python": inside("python", "--version"), "versions": versions,
        "images": {name: command("docker", "image", "inspect", name, "--format", "{{.Id}}")
                   for name in ("music-tb6-api", "music-tb6-tools", "postgres:17.11-bookworm")},
        "files": source_hashes(), "order_seed": ORDER_SEED,
    }


def make_plan(mode, repetitions, profile):
    pilot = mode == "pilots"
    randomized = random.Random(ORDER_SEED)
    plan = []
    for rep in range(1, repetitions + 1):
        for scenario in SCENARIOS:
            for users in ([5] if pilot else [10, 50, 100]):
                protocols = list(PROTOCOLS)
                randomized.shuffle(protocols)
                for protocol in protocols:
                    plan.append({
                        "id": f"{protocol}-{scenario.lower()}-{users:03d}-r{rep}",
                        "protocol": protocol, "scenario": scenario, "users": users, "rep": rep,
                        "spawn_rate": max(1, math.ceil(users / 5)),
                        "warmup_s": 8 if pilot else 15, "duration_s": 8 if pilot else 45,
                        "wait_s": 0.05, "seed_profile": profile, "recovery_s": 2,
                    })
    return plan


def verify_pilot(path, profile, env):
    if not path or not (path / "environment.json").exists():
        raise ValueError("Informe uma campanha-piloto concluída em --pilot-dir.")
    pilot = read(path / "environment.json")
    for key in ("machine_id", "images", "files"):
        if env[key] != pilot[key]:
            raise ValueError(f"Piloto incompatível com esta campanha ({key}).")
    for row in make_plan("pilots", 1, profile):
        round_dir = path / "raw" / row["id"]
        if not (round_dir / "complete.json").exists():
            raise ValueError(f"Piloto faltante: {row['id']}.")
        if read(round_dir / "parameters.json") != row:
            raise ValueError(f"Piloto com parâmetros incompatíveis: {row['id']}.")
        if read(round_dir / "complete.json")["failures"]:
            raise ValueError(f"Piloto apresentou falhas: {row['id']}.")


def inspect_state(id):
    return json.loads(command("docker", "inspect", id, "--format",
                              '{"state": {{json .State}}, "restart": {{.RestartCount}}}'))


def sample_stats(stop, alarm, logs, ids, external=()):
    failures = 0
    while not stop.is_set():
        try:
            begin = time.time()
            raw = command("docker", "stats", "--no-stream", "--format", "{{json .}}", *ids, *external, timeout=15)
            midpoint = datetime.fromtimestamp((begin + time.time()) / 2, timezone.utc).isoformat()
            for line in raw.splitlines():
                stat = json.loads(line)
                stat["time_utc"] = midpoint
                logs.append(stat)
                if stat["Name"] not in external and float(stat["MemPerc"].rstrip("%")) >= 95:
                    alarm.append(f"Memória crítica em {stat['Name']}")
                    return
            failures = 0
        except (RuntimeError, subprocess.TimeoutExpired, ValueError, KeyError) as error:
            failures += 1
            if failures >= 3:
                alarm.append(f"Monitor de recursos indisponível: {error}")
                return
        stop.wait(1)


def run_round(row, campaign, *, external=()):
    folder = campaign / "raw" / row["id"]
    if (folder / "complete.json").exists():
        print(f"Preservada {row['id']}", flush=True)
        return
    if folder.exists():
        archive = campaign / "incomplete" / f"{row['id']}-{datetime.now():%Y%m%dT%H%M%S}"
        archive.parent.mkdir(exist_ok=True)
        folder.rename(archive)
    folder.mkdir(parents=True)
    dump(folder / "parameters.json", row)
    protocol = row["protocol"]
    comparison = "language" in row
    service = service_name(row.get("language", "python"), protocol)
    started = time.perf_counter()
    compose("stop", *(service_name(lang, kind) for lang in (LANGUAGES if comparison else ("python",))
                      for kind in PROTOCOLS))
    initial = inside("python", "-m", "scripts.seed", row["seed_profile"], "--reset-experimental")
    dump(folder / "database_before.json", json.loads(initial))
    startup = time.perf_counter()
    compose("up", "-d", "--wait", "--no-deps", "--no-build", service, log=folder / "startup.log")
    startup_elapsed = time.perf_counter() - startup
    api = compose("ps", "-q", service)
    db = compose("ps", "-q", "db")
    before = {id: inspect_state(id) for id in (api, db, LOAD)}
    stop, alarm, telemetry = Event(), [], []
    watcher = Thread(target=sample_stats, args=(stop, alarm, telemetry, (api, db, LOAD), external), daemon=True)
    watcher.start()
    relative = folder.relative_to(ROOT).as_posix()
    with (folder / "locust.log").open("wb") as log:
        target = ["-e", f"{ENV_KEYS[protocol]}={row['target']}"] if comparison else []
        process = subprocess.Popen(
            ["docker", "exec", *target, LOAD, "python", "-m", "benchmark.common", relative],
            stdout=log, stderr=subprocess.STDOUT,
        )
        try:
            while process.poll() is None:
                if alarm or time.perf_counter() - started > 180:
                    command("docker", "stop", "-t", "2", LOAD, check=False)
                    process.wait(timeout=15)
                    raise RuntimeError("; ".join(alarm) or "Tempo limite da rodada")
                time.sleep(0.25)
        finally:
            stop.set()
            watcher.join(timeout=18)
            dump(folder / "resources.json", telemetry)
    compose("logs", "--no-color", "--since", before[api]["state"]["StartedAt"],
            service, log=folder / "api.log", check=False)
    if process.returncode:
        raise RuntimeError(f"{row['id']}: Locust falhou, consulte {folder / 'locust.log'}")
    if alarm:
        raise RuntimeError("; ".join(alarm))

    after = {id: inspect_state(id) for id in (api, db, LOAD)}
    for id, detail in after.items():
        state = detail["state"]
        if state["OOMKilled"] or not state["Running"] or detail["restart"] != before[id]["restart"]:
            raise RuntimeError(f"Contêiner indisponível ou reiniciado durante a rodada: {id}")
    dump(folder / "database_after.json", json.loads(inside("python", "-m", "scripts.seed", "estado")))
    timing = read(folder / "timing.json")
    locust = read(folder / "locust_stats.json")
    if (timing["users_at_end"] != row["users"] or timing["users_with_samples"] != row["users"]
            or timing["peak_inflight"] < 2 or not telemetry or not locust["num_requests"]
            or timing["scheduler_overrun_s"] > 1):
        raise RuntimeError(f"Janela inconsistente ou concorrência insuficiente: {row['id']}")
    if row["duration_s"] > 10 and len({s["time_utc"] for s in telemetry}) < 4:
        raise RuntimeError(f"Telemetria insuficiente: {row['id']}")
    if row["duration_s"] <= 10 and (locust["num_failures"] or timing["warmup"].get("failures")):
        raise RuntimeError(f"Falha em piloto: {row['id']}. Consulte dados brutos.")
    if row["scenario"] == "C3":
        delta = (read(folder / "database_after.json")["counts"]["usuarios"]
                 - read(folder / "database_before.json")["counts"]["usuarios"])
        successes = (locust["num_requests"] - locust["num_failures"]
                     + timing["warmup"].get("successes", 0))
        dump(folder / "writes.json", {"delta_usuarios": delta, "sucessos_cliente": successes,
                                     "diferenca": delta - successes})
        if delta != successes and locust["num_failures"] == timing["warmup"].get("failures", 0) == 0:
            raise RuntimeError(f"Escritas sem correspondência na base: {row['id']}")
    complete = {"finished_utc": utc(), "total": locust["num_requests"],
                "failures": locust["num_failures"], "elapsed_with_setup_s": time.perf_counter() - started,
                "containers": {"api": api, "db": db, "load": LOAD}}
    if comparison:
        complete["startup_elapsed_s"] = startup_elapsed
        complete["container_names"] = {
            role: command("docker", "inspect", id, "--format", "{{.Name}}").lstrip("/")
            for role, id in complete["containers"].items()
        }
        complete["external_containers"] = list(external)
    dump(folder / "complete.json", complete)
    print(f"{row['id']} | {locust['num_requests']} chamadas | {locust['num_failures']} falhas", flush=True)
    time.sleep(row["recovery_s"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["pilots", "official"])
    parser.add_argument("--profile", choices=["principal", "reduzida"], default="principal")
    parser.add_argument("--repetitions", type=int, choices=[1, 2, 3], default=1)
    parser.add_argument("--pilot-dir", type=Path)
    parser.add_argument("--campaign-dir", type=Path)
    parser.add_argument("--cpu-model", default=platform.processor() or "indisponível")
    args = parser.parse_args()
    if args.mode == "pilots" and args.repetitions != 1:
        parser.error("Pilotos usam uma repetição.")
    plan = make_plan(args.mode, args.repetitions, args.profile)
    compose("config", "--quiet")
    compose("up", "-d", "--wait", "--no-build", "db")
    RESULTS.mkdir(exist_ok=True)
    compose("run", "--rm", "-d", "--no-deps", "--name", LOAD, "tools", "sleep", "infinity")
    campaign = None
    try:
        env = environment(args.cpu_model)
        if args.mode == "official":
            verify_pilot(args.pilot_dir, args.profile, env)
            times = [read(args.pilot_dir / "raw" / row["id"] / "complete.json")["elapsed_with_setup_s"]
                     for row in make_plan("pilots", 1, args.profile)]
            setup_mean = sum(times) / len(times) - 16
            estimate = round(len(plan) * (60 + setup_mean + 2))
            env["pilot"] = str(args.pilot_dir.resolve().relative_to(ROOT))
            env["estimated_wall_s"] = estimate
            print(f"Estimativa com base nos pilotos: {estimate / 60:.1f} min para {len(plan)} rodadas.", flush=True)
        mode_root = RESULTS / args.mode
        if args.campaign_dir:
            campaign = args.campaign_dir.resolve()
            if mode_root not in campaign.parents:
                raise ValueError("Retomada exige campanha dentro do diretório da fase.")
            previous = read(campaign / "environment.json")
            for key in ("machine_id", "images", "files"):
                if previous[key] != env[key]:
                    raise ValueError(f"Ambiente diverge da campanha ({key}).")
            previous_plan = read(campaign / "plan.json")
            if plan[:len(previous_plan)] != previous_plan:
                raise ValueError("Os parâmetros atuais não correspondem aos da campanha.")
        else:
            stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
            campaign = mode_root / env["machine_id"] / stamp
            campaign.mkdir(parents=True)
            dump(campaign / "environment.json", env)
        dump(campaign / "plan.json", plan)
        with (campaign / "plan.csv").open("w", encoding="utf-8", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=plan[0])
            writer.writeheader()
            writer.writerows(plan)
        print(f"Campanha: {campaign.relative_to(ROOT)}", flush=True)
        for row in plan:
            run_round(row, campaign)
    finally:
        command("docker", "stop", "-t", "2", LOAD, check=False)
        if campaign:
            files = file_hashes(path for path in campaign.rglob("*") if path.name != "manifest.json")
            dump(campaign / "manifest.json", {"source": source_hashes(), "results": files})


if __name__ == "__main__":
    main()
