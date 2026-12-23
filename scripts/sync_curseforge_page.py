"""Check the CurseForge summary and description. Only the long description can be written."""

import http.client
import json
import os
import re
import secrets
from html.parser import HTMLParser

from store_page import AGENT, COPY, Page, get_json, project_token, run_cli


class RenderedBody(HTMLParser):
    """Recover the listing's Markdown formatting from CurseForge's rendered HTML."""

    START = {"p": "\n\n", "h2": "\n\n## ", "li": "\n- ", "ul": "\n",
             "strong": "**", "em": "*", "code": "`", "br": "\n"}
    END = {"p": "\n\n", "h2": "\n\n", "li": "", "ul": "\n\n", "strong": "**", "em": "*", "code": "`"}

    def __init__(self):
        super().__init__()
        self.parts = []
        self.href = None
        self.stack = []

    def handle_starttag(self, tag, attrs):
        if tag == "img":
            image = dict(attrs)
            if not image.get("src") or not image.get("alt"):
                raise ValueError("Incomplete CurseForge image")
            self.parts.append(f"![{image['alt']}]({image['src']})")
            return
        if tag != "br":
            self.stack.append(tag)
        if tag == "a":
            if self.href or not dict(attrs).get("href"):
                raise ValueError("Incomplete CurseForge link")
            self.href = dict(attrs)["href"]
            self.parts.append("[")
        else:
            self.parts.append(self.START.get(tag, f"<{tag}>"))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in ("br", "img"):
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if not self.stack or self.stack.pop() != tag:
            raise ValueError("Malformed CurseForge description")
        if tag == "a":
            self.parts.append(f"]({self.href})")
            self.href = None
        else:
            self.parts.append(self.END.get(tag, f"</{tag}>"))

    def handle_data(self, data):
        if (not self.stack or self.stack == ["ul"]) and not data.strip():
            return
        # Literal Markdown showing on the site must not count as rendered markup.
        self.parts.append(re.sub(r"(?m)(^## |^- |`|\*\*|\]\()", r"\\\1", data))


def lines(text):
    # Soft wraps are invisible. Preserve paragraph boundaries and separate bullets.
    return [" ".join(block.split()) for block in re.split(r"\n\s*\n|\n(?=- )", text.strip()) if block.strip()]


def public_page(target, *, fresh=False):
    project, slug = target.curseforge, target.cf_slug
    if os.environ.get("CURSEFORGE_CORE_API_KEY"):
        # The official read API and the author API use separate credentials.
        headers = {"x-api-key": project_token("CURSEFORGE_CORE_API_KEY")}
        path = f"/v1/mods/{project}"
        info = get_json("api.curseforge.com", path, headers)["data"]
        if (not isinstance(info, dict) or info["id"] != int(project)
                or info["slug"] != slug or info["gameId"] != 432 or info["name"] != target.cf_title):
            raise ValueError("CurseForge project ID, slug or game mismatch")
        body = get_json("api.curseforge.com", path + "/description", headers)["data"]
    else:
        # CFWidget caches public data. Never send it any credentials.
        info = get_json("api.cfwidget.com", f"/{project}", {}, fresh=fresh)
        url = target.cf_url
        if (info["id"] != int(project) or info["game"] != "minecraft" or info["title"] != target.cf_title
                or not isinstance(info["urls"], dict) or info["urls"]["curseforge"] != url):
            raise ValueError("CurseForge project ID, URL or game mismatch")
        body = info["description"]
    if not all(isinstance(field, str) and field.strip() for field in (info["summary"], body)):
        raise ValueError("Missing CurseForge summary or description")
    rendered = RenderedBody()
    rendered.feed(body)
    rendered.close()
    result = "".join(rendered.parts)
    if rendered.stack or rendered.href or not result.strip() or not re.search(r"<(?:p|h2|ul)\b", body):
        raise ValueError("Incomplete CurseForge description")
    return Page(info["summary"], result)


def update_description(project, body):
    # Community-used author endpoint. Send one metadata field, no jar or summary.
    boundary = secrets.token_hex(24)
    metadata = json.dumps({"description": body, "descriptionType": "markdown"})
    payload = (f'--{boundary}\r\nContent-Disposition: form-data; name="metadata"\r\n\r\n'
               f'{metadata}\r\n--{boundary}--\r\n').encode()
    headers = {"User-Agent": AGENT, "X-Api-Token": project_token("CURSEFORGE_TOKEN"),
               "Content-Type": f"multipart/form-data; boundary={boundary}"}
    conn = http.client.HTTPSConnection("minecraft.curseforge.com", timeout=30)
    try:
        conn.request("POST", f"/api/projects/{project}/update-project", payload, headers)
        response = conn.getresponse()
        if not 200 <= response.status < 300 or "text/html" in response.getheader("Content-Type", "").lower():
            raise RuntimeError(f"Unexpected CurseForge update response (HTTP {response.status})")
    finally:
        conn.close()


def sync(target, desired, apply=False):
    project = target.curseforge
    if not os.environ.get("CURSEFORGE_CORE_API_KEY"):
        print("Using public CFWidget data, which can be cached for an hour.")
    live = public_page(target, fresh=apply)
    body_differs = lines(live.body) != lines(desired.body)
    if body_differs:
        print(f"CurseForge {target.title} ({project}) description differs")
    if live.summary != desired.summary:
        print(f"CurseForge {target.title} summary differs. Check General in the author portal for this field.")
    if body_differs and apply:
        print("Submitting the description once. Recheck without --apply before any retry.")
        update_description(project, desired.body)
        live = public_page(target, fresh=apply)
        if lines(live.body) != lines(desired.body):
            raise RuntimeError("Description still unverified. Allow for caching and moderation, then recheck.")
        if live.summary != desired.summary:
            raise RuntimeError("Description verified. Summary still differs. Check General in the author portal.")
    elif body_differs or live.summary != desired.summary:
        return 1
    print(f"CurseForge {target.title} ({project}) summary and rendered description match {COPY.name}")
    return 0


if __name__ == "__main__":
    run_cli(sync, __doc__)
