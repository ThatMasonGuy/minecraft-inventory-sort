import contextlib
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import store_page as pages
import sync_modrinth_page as mr
from projects import PROJECTS


class ListingTests(unittest.TestCase):
    def setUp(self):
        stack = contextlib.ExitStack()
        self.addCleanup(stack.close)
        self.output = stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
        stack.enter_context(contextlib.redirect_stderr(self.output))
        stack.enter_context(patch.dict(os.environ, {"MODRINTH_TOKEN": "example-mr"}, clear=True))
        self.source = pages.COPY.read_text(encoding="utf-8")
        self.project = PROJECTS["search"]
        self.page = pages.read_pages()["search"]
        self.live = dict(id=self.project.modrinth, slug="itemsearch", title="InvSearch",
                         project_type="mod", description=self.page.summary, body=self.page.body)
        self.read = stack.enter_context(patch.object(mr, "get_json", return_value=self.live))
        connection = stack.enter_context(patch("http.client.HTTPSConnection"))
        self.connection = connection
        self.client = connection.return_value
        self.client.getresponse.return_value.status = 204

    def test_operating_guide_and_record_are_private(self):
        source = self.source
        sections = source[source.index("## Inventory Sort\n"):].split("## Live Update Record")[0]
        clean = sections + "## Live Update Record\n"
        self.assertEqual(pages.page_fields(source), pages.page_fields(clean))
        self.assertEqual(pages.page_fields(clean), pages.page_fields(clean + sections))
        self.assertEqual(set(pages.read_pages()), {"sort", "search", "catalogue"})
        for page in pages.read_pages().values():
            self.assertNotIn("modrinth-gallery://", page.body)
            self.assertEqual(page.body.count("https://cdn.modrinth.com/data/"), 2)

    def test_source_requires_distinct_complete_sections(self):
        for before, after in (("## Inventory Sort", "## Inventory Search"), ("wIOLlhbN", "other"),
                              ("## Live Update Record", "## Private"),
                              ("- Summary:", "- Summary:\n- Summary:"),
                              (self.page.summary, " "), ("### Description Markdown", ""),
                              (chr(96) * 3 + "markdown", "invalid")):
            with self.subTest(before=before), self.assertRaises(ValueError):
                pages.page_fields(self.source.replace(before, after, 1))

    def test_reject_changed_project_config_or_gallery_mapping(self):
        with patch("projects.properties", return_value={}), self.assertRaises(ValueError):
            pages.read_pages()
        metadata = json.loads((pages.ROOT / "gallery/metadata.json").read_bytes())
        image = next(i for i in metadata["InvSearch"]["images"] if "description_url" in i)
        image["description_url"] = "https://example.org/foreign.png"
        with self.assertRaises(ValueError):
            pages.resolve_gallery(self.project, pages.page_fields(self.source)["search"].body, metadata)
        self.read.assert_not_called()

    def test_public_get_only_when_matching_or_checking(self):
        with patch.object(mr, "project_token", side_effect=AssertionError):
            for apply in (False, True):
                self.assertEqual(mr.sync(self.project, self.page, apply), 0)
            self.read.return_value = dict(self.live, body=self.page.body + " ")
            self.assertEqual(mr.sync(self.project, self.page), 1)
        self.read.assert_called_with("api.modrinth.com", "/v2/project/wIOLlhbN", {}, fresh=False)
        self.connection.assert_not_called()

    def test_wrong_or_incomplete_project_never_writes(self):
        for key in ("id", "title", "slug", "project_type", "body", "description"):
            self.read.return_value = dict(self.live, **{key: "wrong" if key not in ("description", "body") else " "})
            with self.subTest(key=key), self.assertRaises(ValueError):
                mr.sync(self.project, self.page, True)
        self.connection.assert_not_called()

    def test_single_patch_only_changed_fields_then_readback(self):
        for fields in (["description"], ["body"], ["description", "body"]):
            self.connection.reset_mock()
            self.read.reset_mock()
            self.read.side_effect = [dict(self.live, **dict.fromkeys(fields, "old")), self.live]
            self.assertEqual(mr.sync(self.project, self.page, True), 0)
            self.assertEqual(self.read.call_count, 2)
            self.assertTrue(all(c.kwargs == {"fresh": True} for c in self.read.call_args_list))
            self.connection.assert_called_once_with("api.modrinth.com", timeout=30)
            self.client.request.assert_called_once()
            method, path, payload, headers = self.client.request.call_args.args
            self.assertEqual((method, path), ("PATCH", "/v2/project/wIOLlhbN"))
            self.assertEqual(headers["Authorization"], "example-mr")
            self.assertEqual(json.loads(payload), {name: self.live[name] for name in fields})

    def test_rejection_redirect_timeout_and_stale_readback_never_retry(self):
        self.read.return_value = dict(self.live, description="other")
        for status in (301, 307, 403, 500, 204, None):
            self.client.reset_mock()
            self.client.getresponse.return_value.status = status
            self.client.getresponse.side_effect = TimeoutError if status is None else None
            with self.subTest(status=status), self.assertRaises((RuntimeError, TimeoutError)):
                mr.sync(self.project, self.page, True)
            self.client.request.assert_called_once()
            self.client.close.assert_called_once()

    def test_cli_checks_all_by_default_and_rejects_abbreviations(self):
        sync = Mock(side_effect=[1, 0, 0])
        with patch("sys.argv", ["tool"]), self.assertRaises(SystemExit) as failure:
            pages.run_cli(sync, "Check")
        self.assertEqual(failure.exception.code, 1)
        self.assertEqual([call.args[0] for call in sync.call_args_list], list(PROJECTS.values()))
        self.assertTrue(all(not call.args[2] for call in sync.call_args_list))
        with patch("sys.argv", ["tool", "--app"]), self.assertRaises(SystemExit) as failure:
            pages.run_cli(sync, "Check")
        self.assertEqual(failure.exception.code, 2)

    def test_only_selected_project_is_updated(self):
        for name in pages.PROJECTS:
            sync = Mock(return_value=0)
            with patch("sys.argv", ["tool", "--project", name, "--apply"]), self.assertRaises(SystemExit) as result:
                pages.run_cli(sync, "Check")
            self.assertEqual(result.exception.code, 0)
            sync.assert_called_once_with(pages.PROJECTS[name], pages.read_pages()[name], True)
        with patch("sys.argv", ["tool", "--project", "wrong"]), self.assertRaises(SystemExit) as invalid:
            pages.run_cli(sync, "Check")
        self.assertEqual(invalid.exception.code, 2)
        self.assertEqual(sync.call_count, 1)

    def test_fresh_compares_have_distinct_get_urls(self):
        response = self.client.getresponse.return_value
        response.status = 200
        response.read.return_value = b"{}"
        with patch("store_page.secrets.token_hex", side_effect=["first", "second"]):
            for fresh in (False, True, True):
                pages.get_json("api.cfwidget.com", "/1866995", {}, fresh=fresh)
        self.assertEqual([c.args for c in self.client.request.call_args_list], [
            ("GET", "/1866995"), ("GET", "/1866995?invsuite_check=first"),
            ("GET", "/1866995?invsuite_check=second")])

    def test_read_redirect_and_incomplete_json_rejected(self):
        for status, content in ((302, b"{}"), (200, b"[]"), (200, b"{")):
            self.client.reset_mock()
            response = self.client.getresponse.return_value
            response.status = status
            response.read.return_value = content
            with self.subTest(status=status), self.assertRaises((ValueError, RuntimeError)):
                pages.get_json("example.org", "/project", {})
            self.client.request.assert_called_once()
            self.client.close.assert_called_once()

    def test_gallery_is_serialized_and_dry_run_is_token_free(self):
        workflow = (pages.ROOT / ".github/workflows/modrinth-project-pages.yml").read_text()
        self.assertIn("group: invsuite-store-pages", workflow)
        self.assertIn('test "$GITHUB_RUN_ATTEMPT" = 1', workflow)
        before, writes = workflow.split("- name: Sync gallery")
        self.assertIn("project-pages.ps1 -DryRun", before)
        self.assertNotIn("secrets.", before)
        self.assertIn("!inputs.dry_run", writes)
        self.assertIn("secrets.MODRINTH_TOKEN", writes)

    def test_no_raw_http_errors_or_tokens(self):
        with patch("sys.argv", ["tool"]), self.assertRaises(SystemExit) as failure:
            pages.run_cli(Mock(side_effect=OSError("example-mr")), "Check")
        self.assertNotIn("example-mr", str(failure.exception) + self.output.getvalue())

    def test_credentials_only_from_selected_key(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(pages, "ROOT", Path(tmp)):
            (Path(tmp) / ".env").write_text("MODRINTH_TOKEN=file\nCURSEFORGE_TOKEN='second'\n")
            self.assertEqual(pages.project_token("MODRINTH_TOKEN"), "example-mr")
            self.assertEqual(pages.project_token("CURSEFORGE_TOKEN"), "second")
            with self.assertRaises(ValueError):
                pages.project_token("MISSING")
            os.environ["MODRINTH_TOKEN"] = "bad\nheader"
            with self.assertRaises(ValueError):
                pages.project_token("MODRINTH_TOKEN")

    def test_dispatch_guards_and_secret_scope(self):
        workflow = (pages.ROOT / ".github/workflows/sync-store-pages.yml").read_text()
        self.assertIn("on:\n  workflow_dispatch:", workflow)
        for key in ("pull_request:", "push:", "schedule:", "contents: write", "publish.py"):
            self.assertNotIn(key, workflow)
        for line in ("contents: read", "options: [both, modrinth, curseforge]", "type: boolean\n        default: false",
                     'test "$GITHUB_REF" = refs/heads/main', 'test "$GITHUB_RUN_ATTEMPT" = 1',
                     'test "$GITHUB_SHA" = "$(gh api', "git/ref/heads/main", "persist-credentials: false"):
            self.assertIn(line, workflow)
        self.assertIn("default: all\n        options: [all, sort, search, catalogue]", workflow)
        self.assertIn("PROJECT: ${{ inputs.project }}", workflow)
        self.assertEqual(workflow.count('--project "$PROJECT"'), 2)
        before, writes = workflow.split("- name: Modrinth summary")
        self.assertIn("test_sync_*_page.py", before)
        self.assertNotIn("secrets.", before)
        modrinth, curseforge = writes.split("- name: CurseForge summary")
        for step, token, other in ((modrinth, "MODRINTH", "CURSEFORGE"), (curseforge, "CURSEFORGE", "MODRINTH")):
            self.assertIn(f"inputs.apply && secrets.{token}_TOKEN || ''", step)
            self.assertNotIn(f"secrets.{other}_TOKEN", step)
        self.assertIn("group: invsuite-store-pages", workflow)
        self.assertIn("steps.tests.outcome == 'success'", curseforge)
        self.assertIn("(!inputs.apply || success())", curseforge)
