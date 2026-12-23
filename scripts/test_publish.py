import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch, Mock

import publish as pub

CONFIG = pub.check_projects()
GAMES = {"1.21.11": 1, "Fabric": 2, "Forge": 3, "NeoForge": 4, "Client": 5, "Server": 6}
ENV = {"GITHUB_REPOSITORY": "ThatMasonGuy/minecraft-inventory-sort", "GITHUB_EVENT_NAME": "workflow_dispatch",
       "GITHUB_REF": "refs/heads/main", "GITHUB_RUN_ATTEMPT": "1", "DRY_RUN": "false", "CURRENT_MAIN": "abc",
       "GITHUB_SHA": "abc", "MODRINTH_TOKEN": "fake-mr", "CURSEFORGE_TOKEN": "fake-cf"}
FILES = {name: name.encode() for name in pub.PROJECTS}


def fake_plan(profiles="1.21.11", names="search", stores=("modrinth", "curseforge"), recovery=False):
    return pub.plan(CONFIG, pub.select(profiles), pub.features(names), stores, GAMES, "release", "listed", recovery)


def version_record(entry):
    data = entry["metadata"]
    return {**data, "status": "listed", "files": [{"primary": True, "filename": entry["file"],
                                                   "hashes": {"sha512": entry["sha512"]}}]}


class PublishTests(unittest.TestCase):
    def setUp(self):
        stack = contextlib.ExitStack()
        self.addCleanup(stack.close)
        stack.enter_context(patch.dict(os.environ, ENV, clear=True))
        self.verified = stack.enter_context(patch.object(pub, "verified", return_value=FILES))
        self.request = stack.enter_context(patch.object(pub, "request"))
        stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
        stack.enter_context(contextlib.chdir(stack.enter_context(tempfile.TemporaryDirectory())))

    def test_mixed_selection_and_side_labels(self):
        plans = fake_plan("1.21.11,neoforge-1.21.11,forge-1.21.11", "")
        self.assertEqual(len(plans), 18)
        self.assertEqual(self.verified.call_count, 3)
        for mr, cf in zip(plans[::2], plans[1::2]):
            m, c = mr[0], cf[0]
            project = pub.PROJECTS[m["feature"]]
            self.assertIs(mr[2], cf[2])
            self.assertEqual(m["sha512"], hashlib.sha512(cf[2]).hexdigest())
            self.assertEqual(m["metadata"]["project_id"], project.modrinth)
            self.assertEqual(c["path"], f"/api/projects/{project.curseforge}/upload-file")
            self.assertEqual(m["metadata"]["changelog"], c["metadata"]["changelog"])
            loader = m["metadata"]["loaders"][0]
            self.assertIn(GAMES[pub.LOADERS[loader]], c["metadata"]["gameVersions"])
            self.assertIn(GAMES["Client"], c["metadata"]["gameVersions"])
            self.assertEqual(GAMES["Server"] in c["metadata"]["gameVersions"], project.name == "search")
            self.assertEqual("relations" in c["metadata"], loader == "fabric")
            self.assertEqual(bool(m["metadata"]["dependencies"]), loader == "fabric")
            self.assertIn("+" + loader + "-mc1.21.11", m["metadata"]["version_number"])

    def test_forge_plans_preserve_the_1_21_2_gap(self):
        games = ["1.21", "1.21.1", "1.21.3", "1.21.4", "1.21.5"]
        labels = GAMES | {game: 100 + i for i, game in enumerate([*games, "1.21.2"])}
        with patch.dict(GAMES, labels):
            mr, cf = fake_plan("forge-1.21-1.21.5")
        self.assertEqual(mr[0]["metadata"]["game_versions"], games)
        expected = [labels[key] for key in [*games, "Forge", "Client", "Server"]]
        self.assertEqual(cf[0]["metadata"]["gameVersions"], expected)
        self.assertIs(mr[2], cf[2])

    def test_dry_run_creates_plans_without_any_requests(self):
        with patch.dict(os.environ, {}, clear=True):
            pub.deliver(fake_plan("neoforge-1.21.11"), True)
        self.request.assert_not_called()
        self.assertEqual(len(list(Path("release-report").glob("*.json"))), 2)

    def test_recovery_only_checks_listed_modrinth_then_sends_missing_curseforge(self):
        mr = fake_plan()[0][0]
        record = version_record(mr)
        self.request.side_effect = [[record], {"id": 42}]
        pub.deliver(fake_plan(stores=["curseforge"], recovery=True), False)
        first, second = self.request.call_args_list
        self.assertEqual(first.args[0], "modrinth")
        self.assertEqual(first.kwargs, {"public": True})
        self.assertEqual(second.args[:2], ("curseforge", "/api/projects/1866995/upload-file"))
        self.assertIn(b'name="metadata"', second.args[3])
        self.assertIn(b'name="file"', second.args[3])
        self.assertIn(b"search", second.args[3])
        self.assertIn("ID 42", Path("release-report/uploaded.txt").read_text())

    def test_changed_recovery_file_rejected(self):
        record = version_record(fake_plan()[0][0])
        record["files"][0]["hashes"]["sha512"] = "stale"
        self.request.return_value = [record]
        with self.assertRaises(ValueError):
            fake_plan(stores=["curseforge"], recovery=True)
        self.assertEqual(self.request.call_count, 1)

    def test_missing_or_ambiguous_catalog_labels(self):
        rows = [dict(name=k, id=v, gameVersionTypeID=23) for k, v in GAMES.items()]
        self.assertEqual(pub.curseforge_ids(rows, ["1.21.11"], pub.LOADERS), GAMES)
        for bad in (rows[:-1], rows + [rows[0]]):
            with self.assertRaises(ValueError):
                pub.curseforge_ids(bad, ["1.21.11"])

    def test_validation_and_credentials_fail_before_writes(self):
        self.verified.side_effect = [FILES, ValueError("invalid")]
        with self.assertRaises(ValueError):
            fake_plan("1.21.11,forge-1.21.11")
        self.verified.side_effect = None
        with patch.dict(os.environ, {"CURSEFORGE_TOKEN": ""}), self.assertRaises(ValueError):
            pub.deliver(fake_plan(), False)
        self.request.assert_not_called()

    def test_duplicate_and_uncertain_uploads_are_never_retried(self):
        plans = fake_plan()
        self.request.return_value = [plans[0][0]["metadata"]]
        with self.assertRaises(ValueError):
            pub.deliver(plans, False)
        self.assertEqual(self.request.call_count, 1)
        self.request.reset_mock()
        self.request.side_effect = [[], OSError("interrupted")]
        with self.assertRaises(OSError):
            pub.deliver(plans, False)
        self.assertEqual(self.request.call_count, 2)
        self.assertIn(b'name="data"', self.request.call_args.args[3])

    def test_block_stale_dispatches(self):
        for key in ("GITHUB_RUN_ATTEMPT", "GITHUB_REF", "CURRENT_MAIN", "GITHUB_EVENT_NAME", "DRY_RUN"):
            with patch.dict(os.environ, {key: "bad"}), self.assertRaises(ValueError):
                pub.deliver(fake_plan(), False)
        self.request.assert_not_called()

    def test_recovery_requires_successful_source_at_same_commit(self):
        run = {"head_sha": "abc", "head_branch": "main", "status": "completed", "conclusion": "failure",
               "path": ".github/workflows/modrinth-publish.yml", "event": "workflow_dispatch",
               "head_repository": {"full_name": ENV["GITHUB_REPOSITORY"]}}
        jobs = {"jobs": [{"name": "validate (1.21.11)", "conclusion": "success"}]}
        for sha, key, ok in [("abc", "1.21.11", True), ("abc", "26.x", False), ("other", "1.21.11", False)]:
            with patch.object(pub.subprocess, "check_output",
                              side_effect=[json.dumps(dict(run, head_sha=sha)), json.dumps(jobs)]):
                with contextlib.nullcontext() if ok else self.assertRaises(ValueError):
                    pub.check_source("123", {key: None})

    def test_unreleased_games_stop_preflight_before_store_requests(self):
        with patch.object(pub, "urlopen", return_value=io.BytesIO(
                b'{"versions":[{"id":"1.21.11","type":"snapshot"},{"id":"1.21","type":"release"}]}')):
            with self.assertRaisesRegex(ValueError, "stable Minecraft"):
                pub.preflight(pub.select("1.21.11"), ["modrinth", "curseforge"])
        self.request.assert_not_called()

    @patch.object(pub, "minecraft_releases", return_value={"1.21.11"})
    def test_missing_game_stops_both_stores_in_preflight(self, releases):
        self.request.return_value = [dict(name=k, id=v, gameVersionTypeID=23)
                                     for k, v in GAMES.items() if k != "1.21.11"]
        for stores in (["curseforge"], ["modrinth", "curseforge"]):
            with self.assertRaisesRegex(ValueError, "Missing CurseForge labels"):
                pub.preflight(pub.select("1.21.11"), stores)
        self.verified.assert_not_called()

    def test_guarded_workflow(self):
        text = (pub.ROOT / ".github/workflows/modrinth-publish.yml").read_text()
        self.assertIn("dry_run:", text)
        self.assertIn("default: true", text)
        self.assertIn('test "$GITHUB_SHA" = "$current"', text)
        self.assertNotIn("secrets.", text.split("\n  validate:\n")[1].split("\n  release:\n")[0])
        self.assertIn("!cancelled() && needs.plan.result == 'success'", text)
        self.assertNotIn("pull_request", text)
