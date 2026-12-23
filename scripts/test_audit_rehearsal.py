import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import audit_rehearsal as review
from profiles import select
import publish

IDS = {"1.21.11": 14406, "Fabric": 7499, "Client": 9638, "Server": 9639}
FILES = {name: name.encode() for name in publish.PROJECTS}


class AuditTests(unittest.TestCase):
    def test_only_complete_dry_runs(self):
        run = {"workflowName": "modrinth publish", "status": "completed", "conclusion": "success",
               "event": "workflow_dispatch", "jobs": [
                   {"name": "plan", "databaseId": 1, "conclusion": "success"},
                   {"name": "validate (1.21.11)", "conclusion": "success"},
                   {"name": "release", "conclusion": "success", "steps": [
                       {"name": "Verify all jars and generate store plans", "conclusion": "success"},
                       {"name": "Verify all jars and publish", "conclusion": "skipped"}]}]}
        with self.assertRaises(ValueError):
            review.check_run(run)
        with patch.object(review, "supported_groups", return_value=select("1.21.11")):
            self.assertEqual(review.check_run(run), 1)
            run["jobs"][-1]["steps"][-1]["conclusion"] = "success"
            with self.assertRaises(ValueError):
                review.check_run(run)

    def test_expected_preflight(self):
        log = "\n".join("timestamp  " + line for line in (
            "DRY_RUN: true", "DESTINATION: both", "VERSION_TYPE: release", "REQUESTED_STATUS: listed",
            "RELEASE_FEATURES:", "RELEASE_PROFILES:", "MODRINTH_RUN_ID:", f"Resolved CurseForge labels {IDS}"))
        self.assertEqual(review.read_inputs(log), IDS)
        for bad in (log.replace("true", "false"), log.replace("both", "curseforge"),
                    log.replace("RELEASE_PROFILES:", "RELEASE_PROFILES: 1.21.11"), log.splitlines()[0]):
            with self.assertRaises(ValueError):
                review.read_inputs(bad)

    def test_independent_comparison_of_downloaded_plans(self):
        groups = select("1.21.11")
        with patch.object(publish, "verified", return_value=FILES):
            plans = publish.plan(publish.check_projects(), groups, list(publish.PROJECTS),
                                 ["modrinth", "curseforge"], IDS, "release", "listed")
        with tempfile.TemporaryDirectory() as tmp, patch.object(review, "verified", return_value=FILES), \
                patch.object(review, "supported_groups", return_value=groups):
            root = Path(tmp)
            (root / "validated-1.21.11").mkdir()
            folder = root / "release-report-1"
            folder.mkdir()
            for entry, _, _ in plans:
                file = folder / f"{entry['store']}-1.21.11-{entry['feature']}.json"
                file.write_text(json.dumps(entry))
            self.assertEqual(review.audit(root, IDS)["plans"], 6)
            for field, value in (("gameVersions", [14406]), ("displayName", "Other"),
                                 ("relations", {}), ("changelog", "wrong")):
                wrong = copy.deepcopy(entry)
                wrong["metadata"][field] = value
                file.write_text(json.dumps(wrong))
                with self.subTest(field=field), self.assertRaises(ValueError):
                    review.audit(root, IDS)
            file.write_text(json.dumps(dict(entry, sha512="bad")))
            with self.assertRaises(ValueError):
                review.audit(root, IDS)
            file.unlink()
            with self.assertRaises(ValueError):
                review.audit(root, IDS)
