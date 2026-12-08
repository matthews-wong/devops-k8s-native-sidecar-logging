#!/usr/bin/env python3
"""Check that every sidecar in a Deployment is a native sidecar and hardened."""
import sys

import yaml

REQUIRED_SECURITY = {
    "allowPrivilegeEscalation": False,
    "readOnlyRootFilesystem": True,
}


def check_deployment(doc):
    """Return a list of problems found in one Deployment document."""
    name = doc["metadata"]["name"]
    spec = doc["spec"]["template"]["spec"]
    problems = []
    sidecars = spec.get("initContainers", [])
    if not sidecars:
        problems.append(f"{name}: no initContainers, expected a native sidecar")
    for container in sidecars:
        cname = container["name"]
        if container.get("restartPolicy") != "Always":
            problems.append(f"{name}/{cname}: initContainer lacks restartPolicy: Always")
        if "startupProbe" not in container:
            problems.append(f"{name}/{cname}: sidecar has no startupProbe, so the app cannot wait for it")
    for container in sidecars + spec.get("containers", []):
        cname = container["name"]
        resources = container.get("resources", {})
        if not resources.get("limits") or not resources.get("requests"):
            problems.append(f"{name}/{cname}: missing resource requests or limits")
        context = container.get("securityContext", {})
        for key, want in REQUIRED_SECURITY.items():
            if context.get(key) is not want:
                problems.append(f"{name}/{cname}: securityContext.{key} must be {want}")
        if context.get("capabilities", {}).get("drop") != ["ALL"]:
            problems.append(f"{name}/{cname}: capabilities must drop ALL")
    return problems


def main(paths):
    problems = []
    for path in paths:
        with open(path, encoding="utf-8") as handle:
            for doc in yaml.safe_load_all(handle):
                if doc and doc.get("kind") == "Deployment":
                    problems.extend(check_deployment(doc))
    for problem in problems:
        print(problem, file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
