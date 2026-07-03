# ai-lgtm-observability

A hands-on practice project: a small **AI inference service** fully instrumented with
**OpenTelemetry** (traces + metrics + logs) and observed end-to-end with the
**Grafana LGTM stack**.

```
        ┌──────────────┐   OTLP (gRPC/HTTP)   ┌───────────────────┐
        │  AI service  │ ───────────────────► │  OTel Collector   │
        │  (FastAPI)   │  traces/metrics/logs └─────────┬─────────┘
        └──────────────┘                                │
                                   traces │      metrics │      logs │
                                          ▼              ▼           ▼
                                   ┌──────────┐   ┌──────────┐  ┌──────────┐
                                   │  Tempo   │   │  Mimir   │  │   Loki   │
                                   └────┬─────┘   └────┬─────┘  └────┬─────┘
                                        └──────────────┼────────────┘
                                                       ▼
                                                 ┌──────────┐
                                                 │ Grafana  │  ◄── dashboards + correlation
                                                 └──────────┘
```

## What's in the box

| Component | Role | Port |
|-----------|------|------|
| **L**oki | Log aggregation | 3100 |
| **G**rafana | Dashboards & exploration | 3000 |
| **T**empo | Distributed tracing | 3200 / 4317-4318 |
| **M**imir | Long-term metrics (Prometheus-compatible) | 9009 |
| OTel Collector | Receives OTLP, fans out to L/T/M | 4317 (gRPC) / 4318 (HTTP) |
| Prometheus | Scrapes + remote-writes to Mimir | 9090 |
| AI service | Sample instrumented app | 8000 |

> **Note:** This is a learning sandbox — configs run everything single-node with
> filesystem storage and anonymous Grafana admin. Not production-hardened.

## Quick start

```bash
cp .env.example .env
docker compose up -d --build
```

Then open:

- **Grafana** → http://localhost:3000 (admin / admin)
- **AI service docs** → http://localhost:8000/docs

Generate some telemetry:

```bash
# one request
curl -X POST http://localhost:8000/generate -H 'content-type: application/json' \
  -d '{"prompt": "explain observability in one line"}'

# continuous load (drives dashboards)
make load
```

In Grafana, the **AI Service Overview** dashboard is pre-provisioned. From any
trace in **Explore → Tempo** you can jump straight to the correlated **logs (Loki)**
and **metrics (Mimir)**.

## Layout

```
app/                     FastAPI AI service, OTel-instrumented
config/                  Collector, Loki, Tempo, Mimir, Prometheus configs
grafana/provisioning/    Auto-wired datasources + dashboard provider
grafana/dashboards/      JSON dashboards
docker-compose.yml
Makefile
```

## Practice ideas

- Add a new span attribute (e.g. `gen_ai.usage.output_tokens`) and chart it.
- Break the service (raise an exception) and trace the error through logs.
- Add a Grafana alert rule on p95 latency.
- Add exemplars linking a metric spike to a trace.
- Swap the fake model for a real local model and compare latencies.

## Teardown

```bash
docker compose down -v   # -v also drops stored telemetry
```
