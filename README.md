# Sandbox latency study

**Time to first number (TTFN)** measures the elapsed time until a command exits with a numeric result. The scoring rule accepts a correct answer and an HTTP error equally.

![Median latency and p95 for seven unauthenticated API calls and two local Docker commands](figures/benchmark.png)

## Findings

At the median, a fresh Docker container finished in **385 ms**, ahead of four of the seven API rejections. At p95 the same command took **1,360 ms**, longer than every API rejection at p95.

E2B returned the fastest median rejection (53 ms). Vercel was the only provider to return 403. The other six returned 401.

| Service or command | Result | Median | p95 |
|:---|:---|---:|---:|
| E2B | HTTP 401 | 53 ms | 110 ms |
| Docker exec | 42 | 92 ms | 709 ms |
| Vercel | HTTP 403 | 305 ms | 439 ms |
| DigitalOcean | HTTP 401 | 327 ms | 408 ms |
| Docker run | 42 | 385 ms | 1,360 ms |
| Blaxel | HTTP 401 | 500 ms | 541 ms |
| microsandbox | HTTP 401 | 798 ms | 933 ms |
| Daytona | HTTP 401 | 834 ms | 1,096 ms |
| Fly.io Sprites | HTTP 401 | 882 ms | 1,040 ms |

[Raw observations](data/2026-12-29.csv) · [Measurement script](benchmark.py) · [Figure generation](report.py)

## Methodology

We asked whether a laptop could start a container, calculate 6 × 7 and remove the container before a remote API could reject a request without credentials.

- **Remote requests.** Each trial starts a fresh curl process and sends one HTTPS GET without a token. curl discards the body and prints the HTTP status code. The clock includes name resolution, connection setup, response transfer and process exit. System DNS caches may persist between trials.
- **Local execution.** Both Docker configurations use Alpine 3.21 with networking disabled. `docker exec` runs the calculation in an existing container. `docker run --rm` creates a fresh container from a cached image and removes it on exit. The Docker VM is already running.
- **Sampling.** One warm-up round precedes 20 measured rounds. Each round runs all nine commands sequentially in shuffled order with seed 42. The CSV retains round zero for inspection. A mismatched result or failed command stops the run.
- **Timing.** Python's monotonic performance counter brackets each subprocess call. The median averages the two central observations. The nearest-rank p95 is the second-largest of 20 observations. The figure uses a linear scale starting at zero and rounds labels to whole milliseconds.

### Test environment

29 December 2026 · Apple M1 Pro · macOS 15.2 · Colima (2 vCPUs, 2 GiB RAM) · Docker Engine 28.4.0 · Python 3.13.7 · curl 8.7.1

### Interpretation

**No cloud sandbox started.** The cloud measurements describe how quickly this client received an authentication error. The two Docker measurements include actual code execution. The comparison says nothing about remote provisioning speed, isolation quality or throughput.

One client, one network and 20 samples per command make the ranking sensitive to routing, local load and transient delays. The p95 is especially sensitive to individual slow runs.

## Reproduction

Use Python 3, curl and a running Docker daemon. No API keys are required. From the repository root, run the benchmark with the default Docker context or pass a context name as the first argument.

```sh
python3 benchmark.py
```

This overwrites `results.csv` in the repository root. The published dataset stays in `data/`.

To regenerate the figure and Markdown rows, use Python 3.11+ with Arial and Georgia on macOS or Liberation Sans and Liberation Serif on Linux.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python report.py data/2026-12-29.csv
```

The report writes `benchmark.png` in the current directory. Pass `results.csv` to plot a new run.

## License

[MIT](LICENSE)
