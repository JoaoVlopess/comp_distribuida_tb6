"""Uma rodada do Locust. Execute como módulo no contêiner de ferramentas."""
# O Locust aplica o monkey patch do gevent antes de importar os clientes HTTP.
from locust import User, constant, task
from locust.env import Environment

import argparse
import csv
import gzip
import json
import logging
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import gevent
from grpc.experimental.gevent import init_gevent

from benchmark.clients import CLIENTS, RemoteError, soap_definition
from benchmark.scenarios import SCENARIOS, Workload

SAMPLE_FIELDS = ("elapsed_s", "latency_ms", "bytes", "ok", "error", "user", "concurrent")


def run(config, initial, folder):
    protocol = config["protocol"]
    if protocol == "grpc":
        init_gevent()
    if protocol == "soap":
        import os
        soap_definition(os.environ["SOAP_URL"].rstrip("/") + "/")

    warm_count = Counter()
    warm_windows = defaultdict(Counter)
    samples = []
    user_numbers = iter(range(1, config["users"] + 1))
    starts = Counter()
    warm_users = set()
    started_at = None
    close_at = None
    inflight = 0
    failures_starting_users = []

    class MusicUser(User):
        wait_time = constant(config["wait_s"])

        def on_start(self):
            try:
                self.client = CLIENTS[protocol]()
                self.number = next(user_numbers)
                self.workload = Workload(config["scenario"], initial, config["id"], self.number)
            except Exception as error:
                failures_starting_users.append(str(error))
                raise

        def on_stop(self):
            self.client.close()

        @task
        def music(self):
            nonlocal inflight
            id, inputs = self.workload.arguments()
            start = time.perf_counter()
            measured = started_at is not None and start < close_at
            if started_at is not None and not measured:
                return
            starts["measured" if measured else "warm"] += 1
            inflight += 1
            simultaneous = inflight
            size = None
            error = None
            semantic = False
            try:
                result, size = self.client.wire(self.workload.operation, id, inputs)
                end = time.perf_counter()
                try:
                    self.workload.validate(protocol, result, inputs)
                except Exception as validation:
                    semantic = True
                    error = validation
            except Exception as failure:
                end = time.perf_counter()
                error = failure
                if isinstance(failure, RemoteError):
                    size = failure.size
            finally:
                inflight -= 1
            label = ""
            if error is not None:
                prefix = "SEMANTIC" if semantic else getattr(error, "code", type(error).__name__)
                label = f"{prefix}: {str(error)[:250]}"
            event = dict(
                request_type=protocol.upper(), name=self.workload.operation.name,
                response_time=(end - start) * 1000, response_length=size or 0,
                exception=RuntimeError(label) if label else None,
            )
            if measured:
                samples.append(((start - started_at), event["response_time"], size,
                                int(not label), label, self.number, simultaneous))
            else:
                warm_users.add(self.number)
                outcome = "failures" if label else "successes"
                warm_count[outcome] += 1
                if "language" in config:
                    window = warm_windows[int((start - ramp_at) // 5) * 5]
                    window[outcome] += 1
                    window["latency_sum_ms"] += event["response_time"]
            self.environment.events.request.fire(**event)

    env = Environment(user_classes=[MusicUser], stop_timeout=12)
    runner = env.create_local_runner()

    # O callback nativo do Locust continua contando chamadas iniciadas no aquecimento.
    # A estatística nativa estável é reconstruída ao fim a partir das mesmas amostras.
    ramp_at = time.perf_counter()
    runner.start(config["users"], spawn_rate=config["spawn_rate"])
    gevent.sleep(config["warmup_s"])
    reached = runner.user_count
    if reached != config["users"] or failures_starting_users or len(warm_users) != reached:
        runner.quit()
        raise RuntimeError(
            f"Aquecimento incompleto: {reached} usuários ativos, "
            f"{len(warm_users)} com resposta, erros: {failures_starting_users}"
        )

    stamp_start = datetime.now(timezone.utc)
    started_at = time.perf_counter()
    close_at = started_at + config["duration_s"]
    gevent.sleep(max(0, close_at - time.perf_counter()))
    stamp_end = datetime.now(timezone.utc)
    timing_overrun = time.perf_counter() - close_at
    users_at_end = runner.user_count
    runner.quit()
    drained = time.perf_counter() - close_at

    if len(samples) != starts["measured"] or sum(warm_count.values()) != starts["warm"]:
        raise RuntimeError("Há requisições iniciadas sem resultado registrado após a drenagem")
    env.stats.reset_all()
    name = SCENARIOS[config["scenario"]].name
    for _, latency, size, ok, error, _, _ in samples:
        env.stats.log_request(protocol.upper(), name, latency, size or 0)
        if not ok:
            env.stats.log_error(protocol.upper(), name, RuntimeError(error))

    with gzip.open(folder / "samples.csv.gz", "wt", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(SAMPLE_FIELDS)
        writer.writerows(samples)
    with (folder / "locust_stats.json").open("w", encoding="utf-8") as file:
        json.dump(env.stats.total.serialize(), file, indent=2)
    summary = {
        "operation": name,
        "wall_start_utc": stamp_start.isoformat(),
        "wall_end_utc": stamp_end.isoformat(),
        "duration_s": close_at - started_at,
        "warmup_s": started_at - ramp_at,
        "drain_s": drained,
        "scheduler_overrun_s": timing_overrun,
        "users_at_start": reached, "users_at_end": users_at_end,
        "users_with_samples": len({sample[5] for sample in samples}),
        "peak_inflight": max((sample[6] for sample in samples), default=0),
        "warmup": dict(warm_count),
    }
    if "language" in config:
        summary["warmup_windows"] = [
            {"start_s": start, "successes": window["successes"], "failures": window["failures"],
             "mean_ms": window["latency_sum_ms"] / (window["successes"] + window["failures"])}
            for start, window in sorted(warm_windows.items())
        ]
    (folder / "timing.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    folder = parser.parse_args().folder
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    run(json.loads((folder / "parameters.json").read_text(encoding="utf-8")),
        json.loads((folder / "database_before.json").read_text(encoding="utf-8")), folder)
