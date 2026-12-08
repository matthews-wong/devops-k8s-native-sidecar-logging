# devops-k8s-native-sidecar-logging

A small Deployment that runs a log shipper as a **native sidecar**: an init
container with `restartPolicy: Always` (Kubernetes 1.29+, stable in 1.33).

Compared with a regular second container, a native sidecar

- starts before the app and is ready before the app starts, so the first lines
  are never written into a void;
- keeps running for the whole Pod lifetime and is stopped only after the app
  container exits, so the last lines get flushed on shutdown;
- does not keep a Job's Pod alive after the main container finishes.

The app writes to a file on a shared `emptyDir`; the sidecar tails it and
forwards it to stdout (a stand-in for a real shipper).

## Layout

| Path | Purpose |
| --- | --- |
| `manifests/` | Namespace, ServiceAccount, ConfigMap, Deployment |
| `scripts/check_sidecar.py` | Checks the Deployment's sidecar contract |
| `tests/` | Unit tests for the checker |

## Validate

```sh
make validate
```
