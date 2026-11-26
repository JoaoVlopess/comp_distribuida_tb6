"""Executa uma campanha Python × Java em um projeto Compose isolado."""
import argparse
import csv
import hashlib
import json
import os
import random
import shutil
from datetime import datetime, timezone
from itertools import product
from pathlib import Path

from benchmark import run_benchmarks as lab
from benchmark.targets import LANGUAGES, destination, service_name
from scripts.verify_multilang import verify

PROJECT = "music-tb6-multilang"
RESULTS = lab.RESULTS / "multilang"
JAVA_IMAGE = "music-tb6-java"
PILOT_DURATION = 8
WARMUP = 15
OFFICIAL_DURATION = 45


def make_plan(mode, languages, versions, repetitions=1):
    randomizer = random.Random(lab.ORDER_SEED)
    pilot = mode == "pilots"
    plan = []
    for repetition in range(1, repetitions + 1):
        groups = list(product(lab.SCENARIOS, [5] if pilot else [10, 50, 100], lab.PROTOCOLS))
        randomizer.shuffle(groups)
        # The anomalous historical SOAP round is the first paired official observation.
        priority = ("C1", 100, "soap")
        if not pilot:
            groups.remove(priority)
            groups.insert(0, priority)
        for scenario, users, protocol in groups:
            order = list(languages)
            randomizer.shuffle(order)
            for language in order:
                plan.append({
                    "id": f"{language}-{protocol}-{scenario.lower()}-{users:03d}-r{repetition}",
                    "language": language, "protocol": protocol, "scenario": scenario,
                    "users": users, "rep": repetition, "spawn_rate": (users + 4) // 5,
                    "warmup_s": WARMUP, "duration_s": PILOT_DURATION if pilot else OFFICIAL_DURATION,
                    "wait_s": 0.05, "seed_profile": "principal", "recovery_s": 2,
                    "target": destination(language, protocol, internal=True),
                    "implementation_version": versions[language],
                })
    return plan


def input_hashes():
    inputs = [lab.ROOT / "java" / name for name in ("pom.xml", "Dockerfile", "mvnw", "mvnw.cmd")]
    inputs.extend((lab.ROOT / "java/src").rglob("*"))
    inputs.extend((lab.ROOT / "java/.mvn").rglob("*"))
    inputs.extend((lab.ROOT / "tests").rglob("*.py"))
    inputs.extend(lab.ROOT / "results/validation" / name for name in ("music.wsdl", "openapi.json"))
    return lab.source_hashes() | lab.file_hashes(inputs)


def environment(args):
    env = lab.environment(args.cpu_model)
    env["files"] = input_hashes()
    env["images"][JAVA_IMAGE] = lab.command("docker", "image", "inspect", JAVA_IMAGE, "--format", "{{.Id}}")
    env["implementation_versions"] = {
        "python": env["images"]["music-tb6-api"], "java": env["images"][JAVA_IMAGE],
    }
    env["java"] = lab.command("docker", "run", "--rm", "--entrypoint", "bash",
                              JAVA_IMAGE, "-c", "java -version 2>&1")
    env["project"] = PROJECT
    env["parallelism"] = {
        "api_cpus": 1, "api_memory_mib": 512, "threads": 16, "pool": 16, "db_cpus": 2,
        "db_memory_mib": 1024, "locust_cpus": 2, "locust_memory_mib": 1024, "request_timeout_s": 10,
        "java_gc": "SerialGC", "java_initial_heap_percent": 10, "java_max_heap_percent": 50,
    }
    return env


def verify_pilot(path, env):
    if not path:
        raise ValueError("Informe --pilot-dir com os 24 pilotos das duas linguagens.")
    pilot = lab.read(path / "environment.json")
    for key in ("machine_id", "images", "files"):
        if pilot[key] != env[key]:
            raise ValueError(f"Pilotos incompatíveis com a campanha ({key})")
    durations = []
    for row in make_plan("pilots", LANGUAGES, env["implementation_versions"]):
        folder = path / "raw" / row["id"]
        if lab.read(folder / "parameters.json") != row:
            raise ValueError(f"Piloto executado com parâmetros diferentes: {row['id']}")
        complete = lab.read(folder / "complete.json")
        if complete["failures"]:
            raise ValueError(f"Piloto com falhas: {row['id']}")
        durations.append(complete["elapsed_with_setup_s"])
    return sum(durations) / len(durations)


def select_campaign(args, env, plan):
    root = RESULTS / args.mode
    if args.campaign_dir:
        campaign = args.campaign_dir.resolve()
        if root not in campaign.parents:
            raise ValueError(f"Retomada exige diretório dentro de {root}")
        previous = lab.read(campaign / "environment.json")
        for key in ("machine_id", "images", "files", "validation"):
            if env.get(key) != previous.get(key):
                raise ValueError(f"Retomada incompatível ({key})")
        if lab.read(campaign / "plan.json") != plan:
            raise ValueError("Retomada exige o mesmo plano.")
        return campaign
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    campaign = root / env["machine_id"] / stamp
    campaign.mkdir(parents=True)
    env["campaign_id"] = stamp
    lab.dump(campaign / "environment.json", env)
    lab.dump(campaign / "plan.json", plan)
    with (campaign / "plan.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=plan[0])
        writer.writeheader()
        writer.writerows(plan)
    return campaign


def external_containers():
    running = lab.command("docker", "ps", "--format", "{{json .}}").splitlines()
    project_label = f"com.docker.compose.project={PROJECT}"
    return tuple(container["Names"] for container in map(json.loads, running)
                 if project_label not in container["Labels"].split(","))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("pilots", "official"))
    parser.add_argument("--languages", choices=("python,java", "java", "python"), default="python,java")
    parser.add_argument("--pilot-dir", type=Path)
    parser.add_argument("--campaign-dir", type=Path)
    parser.add_argument("--pytest-xml", type=Path)
    parser.add_argument("--java-xml", type=Path)
    parser.add_argument("--cpu-model", default=lab.platform.processor() or "indisponível")
    args = parser.parse_args()
    if args.mode == "pilots" and args.languages != "python,java":
        parser.error("Execute pilotos nas oito implementações.")
    if args.mode == "official":
        if not args.pytest_xml or not args.java_xml or not args.pilot_dir:
            parser.error("A campanha oficial exige --pytest-xml, --java-xml e --pilot-dir.")
        verify(args.pytest_xml, args.java_xml)
    os.environ["COMPOSE_PROJECT_NAME"] = PROJECT
    os.environ["COMPOSE_PROFILES"] = "java,tools"
    lab.LOAD = f"{PROJECT}-load"
    lab.compose("config", "--quiet")
    lab.compose("up", "-d", "--wait", "--no-build", "db")
    lab.compose("run", "--rm", "-d", "--no-deps", "--name", lab.LOAD, "tools", "sleep", "infinity")
    campaign = None
    try:
        env = environment(args)
        plan = make_plan(args.mode, args.languages.split(","), env["implementation_versions"])
        if args.mode == "official":
            pilot_mean = verify_pilot(args.pilot_dir, env)
            estimate = round(len(plan) * (pilot_mean - PILOT_DURATION + OFFICIAL_DURATION + 2))
            env["pilot"] = args.pilot_dir.resolve().relative_to(lab.ROOT).as_posix()
            env["estimated_wall_s"] = estimate
            env["validation"] = {path.name: hashlib.sha256(path.read_bytes()).hexdigest()
                                 for path in (args.pytest_xml, args.java_xml)}
            print(f"Estimativa dos pilotos: {estimate / 60:.1f} min para {len(plan)} rodadas", flush=True)
        campaign = select_campaign(args, env, plan)
        if args.mode == "official":
            evidence = campaign / "validation"
            evidence.mkdir(exist_ok=True)
            for path in (args.pytest_xml, args.java_xml):
                shutil.copyfile(path, evidence / path.name)
        print(f"Campanha: {campaign.relative_to(lab.ROOT)}", flush=True)
        for row in plan:
            lab.run_round(row, campaign, external=external_containers())
            # Keep a current digest checkpoint even if the shell is interrupted hard.
            checkpoint(campaign, env["files"])
    finally:
        lab.command("docker", "stop", "-t", "2", lab.LOAD, check=False)
        lab.compose("stop", "-t", "5", *(service_name(lang, protocol) for lang in LANGUAGES
                                         for protocol in lab.PROTOCOLS), check=False)
        if campaign:
            checkpoint(campaign, env["files"])


def checkpoint(campaign, sources):
    input_paths = [campaign / "environment.json", campaign / "plan.csv", campaign / "plan.json"]
    input_paths.extend((campaign / "raw").rglob("*"))
    input_paths.extend((campaign / "validation").rglob("*"))
    temporary = campaign / "manifest.tmp"
    lab.dump(temporary, {"source": sources, "results": lab.file_hashes(input_paths)})
    temporary.replace(campaign / "manifest.json")


if __name__ == "__main__":
    main()
