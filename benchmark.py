"""Run with python3 benchmark.py [docker-context]. Requires Docker and curl.
Times complete CLI calls, including process startup and exit. Cloud requests
only test rejection latency. No credentials or cloud compute are used.
"""

import csv
import math
import random
import statistics
import subprocess
import sys
import time
from pathlib import Path

docker = ["docker"] + (["--context", sys.argv[1]] if len(sys.argv) > 1 else [])
image = "alpine:3.21"


def run(cmd):
    return subprocess.check_output(cmd, text=True, timeout=30).strip()


def api(url, status="401"):
    return (
        [
            "curl",
            "-q",
            "-sS",
            "--max-time",
            "12",
            "-o",
            "/dev/null",
            "-w",
            "%{http_code}",
            url,
        ],
        status,
    )


cid = run(docker + ["run", "-d", "--rm", "--network", "none", image, "sleep", "600"])
try:
    tests = {
        "Docker exec": (docker + ["exec", cid, "sh", "-c", "echo $((6*7))"], "42"),
        "Docker run": (
            docker
            + ["run", "--rm", "--network", "none", image, "sh", "-c", "echo $((6*7))"],
            "42",
        ),
        "Daytona v0": api("https://app.daytona.io/api/sandbox"),
        "Daytona v2": api("https://api.daytona.com/sandboxes/search"),
        "E2B": api("https://api.e2b.dev/sandboxes"),
        "Vercel": api("https://api.vercel.com/v2/sandboxes", "403"),
        "Blaxel": api("https://api.blaxel.ai/v0/sandboxes"),
        "Fly.io Sprites": api("https://api.sprites.dev/v1/sprites"),
        "microsandbox": api("https://api.microsandbox.dev/v1/sandboxes"),
        "DigitalOcean": api("https://api.digitalocean.com/v2/sandboxes"),
    }
    rng = random.Random(42)
    results = {k: [] for k in tests}
    with Path(__file__).with_name("results.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["round_0_is_warmup", "test", "output", "elapsed_ms"])
        for i in range(21):
            for k in rng.sample(list(tests), len(tests)):
                cmd, expected = tests[k]
                start = time.perf_counter_ns()
                value = run(cmd)
                ms = (time.perf_counter_ns() - start) / 1e6
                writer.writerow([i, k, value, ms])
                f.flush()
                if value != expected:
                    raise RuntimeError((k, value))
                if i:
                    results[k].append(ms)
    for k, v in results.items():
        print(
            k,
            "median",
            statistics.median(v),
            "p95",
            sorted(v)[math.ceil(0.95 * len(v)) - 1],
        )
finally:
    run(docker + ["rm", "-f", cid])
