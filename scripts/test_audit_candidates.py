import unittest

from audit_candidates import select_jobs


class CandidateTests(unittest.TestCase):
    def test_only_completed_groups_from_the_installed_workflow(self):
        catalog = {"a": "first", "b": "second"}
        run = {"event": "workflow_dispatch", "workflowName": "compatibility validation",
               "jobs": [{"name": "installed (a)", "conclusion": "success"},
                        {"name": "installed (b)", "conclusion": "failure"}]}
        self.assertEqual(select_jobs(run, catalog, ["a"]), ["first"])
        for names in (["b"], ["a", "b"], ["a", "a"], ["missing"]):
            with self.subTest(names=names), self.assertRaises(ValueError):
                select_jobs(run, catalog, names)
        for other in (dict(run, workflowName="build"), dict(run, event="push"), dict(run, jobs=[])):
            with self.assertRaises(ValueError):
                select_jobs(other, catalog, ["a"])
