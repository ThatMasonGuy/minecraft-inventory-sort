#!/usr/bin/env python3
"""Sync only the summaries and descriptions for seven Tempest Studios projects."""
import argparse
import getpass
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import time
from urllib.error import HTTPError
from urllib.request import Request, build_opener, HTTPRedirectHandler

ROOT = Path(__file__).resolve().parent
PROJECTS = {
    "V38RsqtI": ("InvSort", "minecraft-inventory-sort", "InvSort"),
    "wIOLlhbN": ("InvSearch", "minecraft-inventory-sort", "InvSearch"),
    "rV7fRk8Z": ("InvCatalogue", "minecraft-inventory-sort", "InvCatalogue"),
    "AqXkZezn": ("Bigger Boats", "minecraft-bigger-boats", None),
    "4eBkeUAl": ("HC Autopsy", "minecraft-hc-autopsy", None),
    "5Hu4HCfZ": ("Quick Stack Nearby", "minecraft-quick-stack-nearby", "QuickStackNearby"),
    "rJCvFZKh": ("Lifetime Stat Tracker", "minecraft-limetime-stat-tracker", None),
}
API = "https://api.modrinth.com/v2/project/"
SOURCE = "https://raw.githubusercontent.com/ThatMasonGuy/"
GUARDED = ("id", "title", "slug", "license", "icon_url", "gallery", "categories",
           "additional_categories", "disclosure_types", "status", "versions",
           "client_side", "server_side", "source_url", "issues_url")
COPY = ("description", "body")
WRITABLE = ("body",)

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *_args, **_kwargs):
        return None

OPENER = build_opener(NoRedirect())

def request(url, token=None, payload=None):
    headers = {"User-Agent": "TempestStudios/Modrinth-copy-sync", "Cache-Control": "no-cache"}
    data = None
    if token is not None:
        assert url.startswith(API)
        headers["Authorization"] = token
    if payload is not None:
        assert token and url.startswith(API) and set(payload) == set(WRITABLE)
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = Request(url, data, headers, method="PATCH" if data is not None else "GET")
    with OPENER.open(req, timeout=25) as res:
        return res.read()

def select(data, fields):
    return {k: data.get(k) for k in fields}

def canonical(id_, live):
    name, repo, gallery_key = PROJECTS[id_]
    file = ROOT / "source" / repo / "modrinth-project-pages.md"
    raw = file.read_text(encoding="utf-8")
    positions = list(re.finditer(r"(?m)^- Project ID: `([A-Za-z0-9]+)`\s*$", raw))
    ix, = [i for i, p in enumerate(positions) if p.group(1) == id_]
    end = positions[ix + 1].start() if ix + 1 < len(positions) else len(raw)
    part = raw[positions[ix].end():end]
    if id_ == "AqXkZezn":
        m = re.search(r"(?ms)^## Summary\s+(.+?)\n## Description\s+(.+?)\n## Live Update Record\b", part)
        if not m:
            raise ValueError("Bigger Boats canonical sections missing")
        summary, body = (s.strip() for s in m.groups())
    else:
        m = re.search(r"(?ms)^- Summary:\s+(.+?)\n### Description Markdown\s*\n(`{3,})markdown\n(.*?)\n\2\s*$", part)
        if not m:
            raise ValueError(f"{name}: fenced canonical description missing")
        summary, _, body = (s.strip() for s in m.groups())
    if not (1 <= len(summary) <= 256) or "\n" in summary:
        raise ValueError(f"{name}: invalid one-line summary")
    if not body or len(body) > 65536:
        raise ValueError(f"{name}: invalid body length")
    if gallery_key:
        metadata = json.loads((file.parent / "gallery-metadata.json").read_text())
        items = {item["file"]: item["title"] for item in metadata[gallery_key]["images"]}
        def resolve(m):
            key, file = m.groups()
            if key != gallery_key or file not in items:
                raise ValueError(f"{name}: unrecognised description image {m.group()}")
            urls = [g["url"] for g in live.get("gallery", []) if g.get("title") == items[file]]
            if len(urls) != 1 or not urls[0].startswith(f"https://cdn.modrinth.com/data/{id_}/images/"):
                raise ValueError(f"{name}: missing or ambiguous live gallery title: {items[file]}")
            return urls[0]
        body = re.sub(r"modrinth-gallery://([^/]+)/([^\s)]+)", resolve, body)
    if "modrinth-gallery://" in body or "## Live Update Record" in body:
        raise ValueError(f"{name}: unresolved gallery or internal content in payload")
    assert f"https://github.com/ThatMasonGuy/{repo}/issues/new" in body, name
    assert "curseforge.com/" not in body.lower(), name
    assert not re.search(r"modrinth\.com/mod/[^/]+/versions", body, re.I), name
    if live["description"] != summary:
        raise ValueError(f"{name}: live summary differs; this rollout may only update the description body.")
    return {"description": summary, "body": body}, file

def fetch(id_, token=None):
    live = json.loads(request(API + id_, token))
    if live.get("id") != id_ or live.get("title") != PROJECTS[id_][0]:
        raise ValueError(f"{id_}: unexpected project identity")
    return live

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="Publish prepared copy; default is read-only.")
    parser.add_argument("--project", choices=PROJECTS, action="append", help="Restrict the run to selected project IDs.")
    parser.add_argument("--snapshots", type=Path, default=ROOT / "build" / "modrinth")
    args = parser.parse_args()
    ids = args.project or list(PROJECTS)
    if len(ids) != len(set(ids)):
        parser.error("duplicate project IDs")
    before, prepared = {}, {}
    for id_ in ids:
        live = fetch(id_)
        payload, file = canonical(id_, live)
        if args.apply:
            repo = PROJECTS[id_][1]
            published = request(SOURCE + repo + "/main/gradle/modrinth-project-pages.md")
            if published.decode("utf-8").replace("\r\n", "\n") != file.read_text(encoding="utf-8"):
                raise SystemExit(f"{repo}: main and the local source snapshot differ. Refresh before applying.")
        before[id_] = live
        prepared[id_] = payload
        print(f'{live["title"]}: {payload["description"]} ({len(payload["body"])} body chars)', flush=True)
    args.snapshots.mkdir(parents=True, exist_ok=True)
    for id_ in ids:
        for step, data in (("before", before[id_]), ("copy-plan", prepared[id_])):
            (args.snapshots / f"{id_}.{step}.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    if not args.apply:
        print(f"Dry run: validated {len(ids)} projects; no writes to Modrinth.")
        return
    token = os.environ.get("MODRINTH_TOKEN", "").strip()
    if not token and sys.stdin.isatty():
        token = getpass.getpass("Modrinth project-write token (not displayed): ").strip()
    if not token:
        raise SystemExit("No Modrinth credential available. Use a scoped project-write token in MODRINTH_TOKEN.")
    # Check every target before the first write; check each one again immediately before PATCH.
    for id_ in ids:
        active = fetch(id_, token)
        if select(active, GUARDED + COPY) != select(before[id_], GUARDED + COPY):
            raise SystemExit(f"{PROJECTS[id_][0]} changed during preflight; nothing written. Rebuild the plan.")
    for id_ in ids:
        active = fetch(id_, token)
        if select(active, GUARDED + COPY) != select(before[id_], GUARDED + COPY):
            raise SystemExit(f"{PROJECTS[id_][0]} changed; stopped. Check logs for earlier successful projects.")
        after = active
        if select(active, COPY) != prepared[id_]:
            request(API + id_, token, select(prepared[id_], WRITABLE))
            for wait in (0, 2, 4, 8):
                time.sleep(wait)
                after = fetch(id_, token)
                if select(after, COPY) == prepared[id_]:
                    break
        (args.snapshots / f"{id_}.after.json").write_text(json.dumps(after, ensure_ascii=False, indent=2), encoding="utf-8")
        if select(after, COPY) != prepared[id_] or select(after, GUARDED) != select(before[id_], GUARDED):
            raise SystemExit(f"{PROJECTS[id_][0]} verification mismatch; stopped. Inspect snapshots.")
        print(f'{after["title"]}: copy verified; icon, gallery, categories and version IDs unchanged.', flush=True)

if __name__ == "__main__":
    try:
        main()
    except HTTPError as err:
        raise SystemExit(f"Request failed with HTTP {err.code}; no credential printed. Check prior project results.") from None
