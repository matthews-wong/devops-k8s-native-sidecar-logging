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

`make validate` runs three things:

1. `kubeconform -strict` against Kubernetes 1.33 (override with `K8S_VERSION`).
2. `scripts/check_sidecar.py`, which fails if an init container is missing
   `restartPolicy: Always` or a `startupProbe`, or if any container lacks
   resource limits, a read-only root filesystem or dropped capabilities.
3. The unit tests, using only `python3 -m unittest` and PyYAML.

Requires `kubeconform` on the PATH. There is no cluster in the loop, so
runtime behaviour (start order, shutdown order) is not exercised here.

## Notes

- Native sidecars need Kubernetes 1.29+ with the `SidecarContainers` gate, on
  by default since 1.29 and GA in 1.33. Older clusters reject the field.
- The images are pinned by tag (`busybox:1.36.1`), not digest. Pin a digest
  before using a real shipper image.
- The namespace enforces the `restricted` Pod Security level, which is why both
  containers run non-root with a `RuntimeDefault` seccomp profile.
