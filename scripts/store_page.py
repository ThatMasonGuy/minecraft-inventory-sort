"""Shared copy, credentials and CLI for the two store listings."""

import argparse
import hashlib
import http.client
import json
import os
import re
import secrets
import sys
from typing import NamedTuple

from profiles import ROOT
from projects import PROJECTS, check_projects

COPY = ROOT / "gradle/modrinth-project-pages.md"
AGENT = "ThatMasonGuy/minecraft-inventory-sort (project page)"


class Page(NamedTuple):
    summary: str
    body: str


def project_token(name):
    value = os.environ.get(name, "").strip()
    if not value and (ROOT / ".env").is_file():
        for line in (ROOT / ".env").read_text(encoding="utf-8-sig").splitlines():
            key, _, raw = line.partition("=")
            if key.strip() == name:
                value = raw.strip().strip("\"'")
                break
    if not value:
        raise ValueError(f"Set {name} in the environment or the ignored .env file")
    if not value.isascii() or not value.isprintable() or " " in value:
        raise ValueError(f"Invalid {name} format")
    return value


def page_fields(markdown):
    """Only the three existing project sections before the update record are public."""
    fence = chr(96) * 3
    markdown = markdown.replace("\r\n", "\n")
    parts = re.split(r"^## Live Update Record[ \t]*$", markdown, flags=re.M)
    if len(parts) != 2:
        raise ValueError("Expected one Live Update Record after the projects")
    blocks = re.split(r"^## Inventory (\w+)[ \t]*$", parts[0], flags=re.M)
    if blocks[1::2] != [p.name.title() for p in PROJECTS.values()]:
        raise ValueError("Expected one section each for Inventory Sort, Search and Catalogue, in order")
    results = {}
    for project, block in zip(PROJECTS.values(), blocks[2::2]):
        if block.count(fence) != 2:
            raise ValueError(f"Expected one Markdown fence for {project.title}")
        before, markdown_body, after = block.split(fence)
        tick = chr(96)
        prefix = (f"- Modrinth project name: {tick}{project.title}{tick}\n"
                  f"- Project ID: {tick}{project.modrinth}{tick}\n"
                  f"- Icon: {tick}src/main/resources/assets/inventory-sort/{project.title.lower()}.jpg{tick}\n"
                  "- Summary:\n\n")
        match = re.fullmatch(re.escape(prefix) + r"([^\n]{1,256})\n\n### Description Markdown", before.strip())
        if not match or not markdown_body.startswith("markdown\n") or not markdown_body.endswith("\n") or after.strip():
            raise ValueError(f"Invalid project ID, summary or description format for {project.title}")
        body = markdown_body[len("markdown\n"):].strip()
        summary = match[1].strip()
        if not summary or not body or re.search(r"^(?:- Summary:|### Description Markdown)", body, re.M):
            raise ValueError(f"Missing or duplicated fields for {project.title}")
        results[project.name] = Page(summary, body)
    return results


def resolve_gallery(project, body, metadata):
    # Use the recorded CDN URL only after checking the selected image and its root gallery copy.
    gallery = ROOT / "gallery" / project.title
    selected = {f.name for f in (gallery / "description_images").glob("*.png")}
    images = metadata[project.title]["images"]
    mappings = {item["file"]: item["description_url"] for item in images if "description_url" in item}
    if len(images) != len({item['file'] for item in images}) or not selected or selected != mappings.keys():
        raise ValueError(f"Gallery selector and URL mismatch for {project.title}")
    for filename, url in mappings.items():
        source = (gallery / filename).read_bytes()
        sha = hashlib.sha1(source).hexdigest()
        placeholder = f"modrinth-gallery://{project.title}/{filename}"
        if (source != (gallery / "description_images" / filename).read_bytes()
                or url != f"https://cdn.modrinth.com/data/{project.modrinth}/images/{sha}_350.webp"
                or body.count(f"({placeholder})") != 1):
            raise ValueError(f"Unverified description image for {project.title}: {filename}")
        body = body.replace(placeholder, url)
    if "modrinth-gallery://" in body:
        raise ValueError("Unknown gallery reference")
    return body


def read_pages():
    check_projects()
    fields = page_fields(COPY.read_text(encoding="utf-8"))
    metadata = json.loads((ROOT / "gallery/metadata.json").read_bytes())
    return {key: Page(page.summary, resolve_gallery(PROJECTS[key], page.body, metadata))
            for key, page in fields.items()}


def get_json(host, path, headers, *, fresh=False):
    # A public GET immediately before a write may populate the CDN for an
    # hour. Keep the two comparisons independent without repeating a write.
    if fresh:
        path += "?invsuite_check=" + secrets.token_hex(12)
    conn = http.client.HTTPSConnection(host, timeout=30)
    try:
        conn.request("GET", path, headers={"User-Agent": AGENT, "Accept": "application/json", **headers})
        response = conn.getresponse()
        if response.status != 200:
            raise RuntimeError(f"{host} returned HTTP {response.status}")
        result = json.load(response)
        if not isinstance(result, dict):
            raise ValueError(f"Unexpected project response from {host}")
        return result
    finally:
        conn.close()


def run_cli(sync, description):
    cli = argparse.ArgumentParser(description=description, allow_abbrev=False)
    cli.add_argument("--project", choices=["all", *PROJECTS], default="all", help="Check one feature instead of all three")
    cli.add_argument("--apply", action="store_true", help="Write changed supported fields and check the result")
    args = cli.parse_args()
    try:
        pages = read_pages()
        result = 0
        for name in PROJECTS if args.project == "all" else [args.project]:
            result |= sync(PROJECTS[name], pages[name], args.apply)
            if result and args.apply:
                break
        sys.exit(result)
    except (OSError, http.client.HTTPException, json.JSONDecodeError, UnicodeError, KeyError, TypeError) as error:
        sys.exit(f"Project page sync failed ({type(error).__name__}). Check the listing before retrying.")
    except (ValueError, RuntimeError) as error:
        sys.exit(f"Project page sync failed. {error}")
