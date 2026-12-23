import contextlib
import io
import json
import os
import unittest
from unittest.mock import call, patch

import sync_curseforge_page as cf
from projects import PROJECTS
from store_page import Page


TICK = chr(96)
BODY = (f"## Features\n\nFirst **bold** {TICK}code{TICK} and [link](https://example.org/a).\n\n"
        "Next paragraph.\n\n- One\n- Two\n\n![image](https://example.org/img)")
HTML = ('<h2>Features</h2>\n<p>First <strong>bold</strong> <code>code</code> and '
        '<a href="https://example.org/a">link</a>.</p><p>Next paragraph.</p>\n'
        '<ul>\n<li>One</li>\n<li>Two</li>\n</ul><p><img alt="image" src="https://example.org/img"/></p>')


class CurseForgeTests(unittest.TestCase):
    def setUp(self):
        stack = contextlib.ExitStack()
        self.addCleanup(stack.close)
        self.log = stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
        stack.enter_context(patch.dict(os.environ, {"CURSEFORGE_TOKEN": "author-example"}, clear=True))
        self.project = PROJECTS["search"]
        self.desired = Page("Current", BODY)
        self.widget = dict(id=1866995, title="InvSearch (Tempest Studios)", game="minecraft",
                           urls={"curseforge": self.project.cf_url}, summary="Current", description=HTML)
        self.direct = dict(id=1866995, name=self.project.cf_title, gameId=432, slug=self.project.cf_slug,
                           summary="Current")
        self.read = stack.enter_context(patch.object(cf, "get_json", return_value=self.widget))
        self.connection = stack.enter_context(patch("http.client.HTTPSConnection"))
        self.client = self.connection.return_value
        self.response = self.client.getresponse.return_value
        self.response.status = 200
        self.response.getheader.return_value = "application/json"

    def test_no_credentials_on_public_reads_and_no_post_for_match(self):
        with patch.object(cf, "project_token", side_effect=AssertionError):
            for apply in (True, False):
                self.assertEqual(cf.sync(self.project, self.desired, apply), 0)
        self.read.assert_called_with("api.cfwidget.com", "/1866995", {}, fresh=apply)
        self.connection.assert_not_called()

    def test_formatting_links_images_and_structure(self):
        for before, after in (("Features", "Other"), ("<h2>Features</h2>", "<p>Features</p>"),
                              ("<strong>bold</strong>", "bold"), ("<strong>bold</strong>", "**bold**"),
                              ("<code>code</code>", "code"), ("/a\"", "/b\""), ("/img", "/new"),
                              ('alt="image"', 'alt="other"'), ("</p><p>Next", " Next"),
                              ("<li>One</li>", "<p>One</p>"), ("Two", "Three")):
            self.read.return_value = dict(self.widget, description=HTML.replace(before, after))
            with self.subTest(before=before, after=after):
                self.assertEqual(cf.sync(self.project, self.desired), 1)
        self.connection.assert_not_called()

    def test_summary_alone_is_check_only(self):
        self.read.return_value = dict(self.widget, summary="Changed")
        self.assertEqual(cf.sync(self.project, self.desired, True), 1)
        self.assertIn("summary differs", self.log.getvalue())
        self.connection.assert_not_called()

    def test_wrong_project_and_incomplete_reads_never_post(self):
        for key, value in (("id", 1), ("game", "other"), ("title", "InvSearch"), ("urls", {}),
                           ("urls", {"curseforge": "wrong"}), ("summary", " "), ("description", None),
                           ("description", ""), ("description", "<p>broken"), ("description", "<p>text</li>"),
                           ("description", "<p><a>link</a></p>"), ("description", "<p><img/></p>"),
                           ("description", "<p></p>"), ("description", "unformatted")):
            self.read.return_value = dict(self.widget, **{key: value})
            with self.subTest(key=key, value=value), self.assertRaises((KeyError, ValueError)):
                cf.sync(self.project, self.desired, True)
        self.connection.assert_not_called()

    def check_post(self):
        self.connection.assert_called_once_with("minecraft.curseforge.com", timeout=30)
        self.client.request.assert_called_once()
        method, path, payload, headers = self.client.request.call_args.args
        self.assertEqual((method, path), ("POST", "/api/projects/1866995/update-project"))
        self.assertEqual(headers["X-Api-Token"], "author-example")
        self.assertNotIn("x-api-key", headers)
        mime, boundary = headers["Content-Type"].split("; boundary=")
        self.assertEqual(mime, "multipart/form-data")
        start, part, end = payload.decode().split("--" + boundary)
        self.assertEqual((start, end), ("", "--\r\n"))
        disposition, metadata = part.split("\r\n\r\n")
        self.assertEqual(disposition, '\r\nContent-Disposition: form-data; name="metadata"')
        self.assertEqual(json.loads(metadata), {"description": BODY, "descriptionType": "markdown"})
        self.assertNotIn("author-example", self.log.getvalue())

    def test_post_once_then_verify_public_render(self):
        self.read.side_effect = [dict(self.widget, description="<p>Old</p>"), self.widget]
        self.assertEqual(cf.sync(self.project, self.desired, True), 0)
        self.assertEqual(self.read.call_args_list, [call("api.cfwidget.com", "/1866995", {}, fresh=True)] * 2)
        self.check_post()

    def test_stale_rejected_or_redirected_update_never_repeated(self):
        self.read.return_value = dict(self.widget, description="<p>Old</p>")
        for status, content in ((302, ""), (307, ""), (403, ""), (500, ""), (200, "text/html"), (200, "")):
            self.connection.reset_mock()
            self.response.status = status
            self.response.getheader.return_value = content
            with self.subTest(status=status, content=content), self.assertRaises(RuntimeError):
                cf.sync(self.project, self.desired, True)
            self.check_post()
            self.client.close.assert_called_once()

    def test_summary_still_differs_after_body_update(self):
        self.read.side_effect = [dict(self.widget, description="<p>Old</p>"), dict(self.widget, summary="Other")]
        with self.assertRaisesRegex(RuntimeError, "Summary still differs"):
            cf.sync(self.project, self.desired, True)
        self.check_post()

    def test_direct_reads_require_exact_identity(self):
        os.environ["CURSEFORGE_CORE_API_KEY"] = "core-example"
        for key in ("id", "name", "gameId", "slug"):
            self.read.return_value = {"data": dict(self.direct, **{key: "wrong"})}
            with self.subTest(key=key), self.assertRaises(ValueError):
                cf.sync(self.project, self.desired, True)
        self.connection.assert_not_called()

    def test_direct_read_key_and_author_token_are_separate(self):
        os.environ["CURSEFORGE_CORE_API_KEY"] = "core-example"
        self.read.side_effect = [{"data": self.direct}, {"data": "<p>Old</p>"}, {"data": self.direct}, {"data": HTML}]
        self.assertEqual(cf.sync(self.project, self.desired, True), 0)
        headers = {"x-api-key": "core-example"}
        self.assertEqual(self.read.call_args_list, [
            call("api.curseforge.com", "/v1/mods/1866995", headers),
            call("api.curseforge.com", "/v1/mods/1866995/description", headers)] * 2)
        self.check_post()
