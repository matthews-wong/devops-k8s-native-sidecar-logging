import copy
import pathlib
import sys
import unittest

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from check_sidecar import check_deployment  # noqa: E402

DEPLOYMENT = ROOT / "manifests" / "deployment.yaml"


def load():
    with open(DEPLOYMENT, encoding="utf-8") as handle:
        return yaml.safe_load(handle)


class CheckSidecarTest(unittest.TestCase):
    def test_shipped_deployment_is_clean(self):
        self.assertEqual(check_deployment(load()), [])

    def test_regular_init_container_is_rejected(self):
        doc = load()
        del doc["spec"]["template"]["spec"]["initContainers"][0]["restartPolicy"]
        problems = check_deployment(doc)
        self.assertEqual(len(problems), 1)
        self.assertIn("restartPolicy", problems[0])
        self.assertIn("orders-api/log-shipper", problems[0])

    def test_missing_startup_probe_is_rejected(self):
        doc = load()
        del doc["spec"]["template"]["spec"]["initContainers"][0]["startupProbe"]
        self.assertIn("startupProbe", check_deployment(doc)[0])

    def test_app_container_without_limits_is_rejected(self):
        doc = load()
        del doc["spec"]["template"]["spec"]["containers"][0]["resources"]["limits"]
        self.assertIn("orders-api/app", check_deployment(doc)[0])

    def test_writable_root_fs_is_rejected(self):
        doc = copy.deepcopy(load())
        doc["spec"]["template"]["spec"]["containers"][0]["securityContext"]["readOnlyRootFilesystem"] = False
        self.assertIn("readOnlyRootFilesystem", check_deployment(doc)[0])

    def test_no_sidecar_is_rejected(self):
        doc = load()
        del doc["spec"]["template"]["spec"]["initContainers"]
        self.assertIn("no initContainers", check_deployment(doc)[0])


if __name__ == "__main__":
    unittest.main()
