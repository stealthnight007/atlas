# Foundational platform closeout

Project Atlas has moved from cluster reconstruction into application use. This
record intentionally describes roles and technologies without publishing the
live network, access paths, credentials, operational configuration, or
recovery mechanics.

```mermaid
flowchart LR
    Operator[Ground Control] --> Edge[Private authenticated application edge]
    Edge --> Apps[Learning applications]
    Apps --> Data[Replicated application storage]
    Platform[Kubernetes platform] --> Apps
    Platform --> Observe[Metrics, logs, and traces]
    Supply[Private verified software supply chain] --> Platform
    Recover[Bounded lifecycle recovery] --> Platform
```

## Current technology inventory

| Capability | Established technology |
|---|---|
| Orchestration and networking | Kubernetes and Calico across one AMD64 control plane and four ARM64 workers |
| Persistent application storage | Longhorn with explicit replica and lifecycle safety gates |
| Private application access | Envoy Gateway, private DNS, TLS, and application-specific authentication |
| Observability | Prometheus, Grafana, OpenTelemetry, and Tempo |
| Software supply chain | zot, immutable image references, signing, admission checks, and sanitized review fixtures |
| AI and data learning | OpenClaw, Guardian, Qdrant-backed retrieval, Playground, and Infrastructure Explorer |
| Foundational services | Independent DNS and Pi-hole experiments with bootstrap dependencies kept explicit |

## Closeout status

The foundational platform is considered complete when normal startup and
shutdown use the established lifecycle gates, accepted applications recover
without routine credential entry, and private browser routes remain isolated.
Operational evidence and recovery material stay in the authorized local
engineering workspace and encrypted backups.

The next phase is hands-on application learning. Infrastructure changes are
limited to reliability corrections, security maintenance, and evidence-backed
upgrades; new platform technologies require a new decision rather than being
folded into foundational closeout.

## Remaining accepted limitations

- Replication and local snapshots are availability controls, not independent
  application-data backups.
- A second-client network-isolation acceptance remains an operator-observed
  check rather than public evidence.
- Public documentation is deliberately less detailed than the private
  operational record.
