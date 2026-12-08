K8S_VERSION ?= 1.33.0

.PHONY: validate schema check test

validate: schema check test

schema:
	kubeconform -strict -summary -kubernetes-version $(K8S_VERSION) manifests/*.yaml

check:
	python3 scripts/check_sidecar.py manifests/*.yaml

test:
	python3 -m unittest discover -s tests
