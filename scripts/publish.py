"""Plan or deliver validated InvSuite files to Modrinth and CurseForge."""
import argparse
import hashlib
import http.client
import json
import os
from pathlib import Path
import secrets
import subprocess

from artifacts import verified
from profiles import LOADERS, ROOT, select
from projects import PROJECTS, check_projects


def token(store):
    value = os.environ.get(store.upper() + "_TOKEN", "").strip()
    if not value:
        raise ValueError(f"Missing {store.upper()}_TOKEN")
    return value


def request(store, path, content_type=None, body=None, *, public=False):
    headers = {"User-Agent": "ThatMasonGuy/minecraft-inventory-sort (GitHub Actions)"}
    if public and (store != "modrinth" or body is not None):
        raise ValueError("Only Modrinth reads can be public")
    if store == "curseforge":
        host = "minecraft.curseforge.com"
        headers["X-Api-Token"] = token(store)
    else:
        host = "api.modrinth.com"
        if not public:
            headers["Authorization"] = token(store)
    if content_type:
        headers["Content-Type"] = content_type
    conn = http.client.HTTPSConnection(host, timeout=120)
    try:
        # Do not follow redirects with credentials or automatically repeat an upload.
        conn.request("POST" if body is not None else "GET", path, body, headers)
        response = conn.getresponse()
        raw = response.read()
        if not 200 <= response.status < 300:
            raise RuntimeError(f"{store} {path} returned HTTP {response.status}")
        return json.loads(raw)
    finally:
        conn.close()


def curseforge_ids(catalog, versions, loaders=("fabric",)):
    labels = {"Client", "Server", *versions, *(LOADERS[loader] for loader in loaders)}
    found = {}
    for item in catalog:
        name = item["name"]
        # The upload catalog repeats Minecraft labels in two cross-version
        # categories. Mods use the separate type for each Minecraft line.
        if name not in labels or item["gameVersionTypeID"] in {1, 615}:
            continue
        if name in found:
            raise ValueError(f"Ambiguous CurseForge label {name}")
        found[name] = int(item["id"])
    missing = labels - found.keys()
    if missing:
        raise ValueError(f"Missing CurseForge labels {sorted(missing)}")
    return found


def multipart(field, metadata, filename, jar):
    boundary = secrets.token_hex(24)
    body = b"\r\n".join((
        f"--{boundary}".encode(),
        f'Content-Disposition: form-data; name="{field}"'.encode(),
        b"Content-Type: application/json",
        b"", json.dumps(metadata).encode(),
        f"--{boundary}".encode(),
        f'Content-Disposition: form-data; name="file"; filename="{filename}"'.encode(),
        b"Content-Type: application/java-archive",
        b"", jar,
        f"--{boundary}--".encode(), b"",
    ))
    return f"multipart/form-data; boundary={boundary}", body


def features(raw):
    names = [v.strip() for v in raw.split(",")] if raw.strip() else list(PROJECTS)
    if len(names) != len(set(names)) or set(names) - PROJECTS.keys():
        raise ValueError("Select each feature at most once from sort, search, catalogue")
    return names


def release_notes(config):
    path = ROOT / "gradle/release-notes" / (config["mod_version"] + ".md")
    text = path.read_text(encoding="utf-8").strip()
    if not text or not text.startswith("# " + config["mod_version"] + "\n"):
        raise ValueError("Missing or incorrect version-specific player notes")
    return text


def modrinth_metadata(config, group, project, channel, status):
    version = config["mod_version"]
    deps = []
    if group.loader == "fabric":
        deps.append({"project_id": config["modrinth_fabric_api_project_id"], "dependency_type": "required"})
    return {
        "project_id": project.modrinth,
        "name": f"{project.title} {version} for {LOADERS[group.loader]} Minecraft {group.label}",
        "version_number": f"{version}+{group.loader}-mc{group.label}",
        "game_versions": list(group.runtimes),
        "loaders": [group.loader],
        "version_type": channel,
        "requested_status": status,
        "dependencies": deps,
        "featured": False,
        "changelog": release_notes(config),
        "file_parts": ["file"],
        "primary_file": "file",
    }


def curseforge_metadata(config, group, project, data, ids):
    labels = [*group.runtimes, LOADERS[group.loader], "Client"]
    if project.name == "search":
        labels.append("Server")
    game_ids = [ids[label] for label in labels]
    if len(set(game_ids)) != len(game_ids) or not all(type(i) is int and i > 0 for i in game_ids):
        raise ValueError("Invalid or duplicate CurseForge game IDs")
    metadata = {
        "displayName": data["name"],
        "gameVersions": game_ids,
        "releaseType": data["version_type"],
        "changelog": data["changelog"],
        "changelogType": "markdown",
    }
    if group.loader == "fabric":
        metadata["relations"] = {"projects": [{
            "slug": "fabric-api", "projectID": int(config["curseforge_fabric_api_project_id"]),
            "type": "requiredDependency"
        }]}
    return metadata


SNAPSHOT = "26.3-snapshot-1"


def resolve_catalog(selection, stores, catalog, explicit):
    games = {game for group in selection.values() for game in group.runtimes}
    available = {item["name"] for item in catalog if item["gameVersionTypeID"] not in {1, 615}}
    if SNAPSHOT in games and SNAPSHOT not in available:
        if stores == ["curseforge"]:
            if explicit:
                raise ValueError(f"CurseForge does not offer {SNAPSHOT}. Use Modrinth for this profile.")
            selection.pop(SNAPSHOT)
        print(f"::notice::No exact CurseForge label for {SNAPSHOT}. This profile is Modrinth only.")
        games.remove(SNAPSHOT)
    return curseforge_ids(catalog, games, {group.loader for group in selection.values()})


def preflight(selection, stores):
    ids = {}
    if "curseforge" in stores:
        catalog = request("curseforge", "/api/game/versions")
        ids = resolve_catalog(selection, stores, catalog, bool(os.environ.get("RELEASE_PROFILES", "").strip()))
        print("Resolved CurseForge labels", ids)
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as outputs:
        print("profiles=" + json.dumps(list(selection)), file=outputs)
        print("curseforge_ids=" + json.dumps(ids), file=outputs)


def check_source(run_id, selection):
    if not run_id.isascii() or not run_id.isdecimal():
        raise ValueError("Expected a numeric source run ID")
    repo = os.environ["GITHUB_REPOSITORY"]
    path = f"repos/{repo}/actions/runs/{run_id}"
    run = json.loads(subprocess.check_output(["gh", "api", path]))
    if (run["path"] != ".github/workflows/modrinth-publish.yml" or run["event"] != "workflow_dispatch"
            or run["head_repository"]["full_name"] != repo or run["head_branch"] != "main"
            or run["head_sha"] != os.environ["GITHUB_SHA"] or run["status"] != "completed"
            or run["conclusion"] not in {"success", "failure"}):
        raise ValueError("Recovery requires a completed main publish workflow at this exact source commit")
    jobs = json.loads(subprocess.check_output(["gh", "api", path + "/jobs?per_page=100"]))
    passed = {j["name"] for j in jobs["jobs"] if j["conclusion"] == "success"}
    if not {f"validate ({name})" for name in selection} <= passed:
        raise ValueError("Missing successful profile validation in the source run")
    print(f"Verified source run {run_id} at {run['head_sha']} for {list(selection)}")


def check_listed(records, data, filename, digest):
    matches = [v for v in records if v["version_number"] == data["version_number"]
               and v["project_id"] == data["project_id"] and v["status"] == "listed"
               and v["version_type"] == data["version_type"] and v["loaders"] == data["loaders"]
               and sorted(v["game_versions"]) == sorted(data["game_versions"])]
    if len(matches) != 1:
        raise ValueError(f"Expected one listed Modrinth version for {data['name']}")
    [primary] = [f for f in matches[0]["files"] if f["primary"]]
    if primary["filename"] != filename or primary["hashes"]["sha512"] != digest:
        raise ValueError(f"Modrinth file mismatch for {data['name']}")


def plan(config, selection, projects, stores, ids, channel, status, recovery=False):
    # Check all three features, even when recovering just one of them.
    releases = {key: verified(group, Path("validated") / f"validated-{key}", config["mod_version"])
                for key, group in selection.items()}
    listed = {}
    plans = []
    for key, group in selection.items():
        for name in projects:
            project = PROJECTS[name]
            blob = releases[key][name]
            fingerprint = hashlib.sha512(blob).hexdigest()
            data = modrinth_metadata(config, group, project, channel, status)
            basename = f"inventory-{name}-{config['mod_version']}"
            if recovery:
                if name not in listed:
                    listed[name] = request("modrinth", f"/v2/project/{project.modrinth}/version", public=True)
                check_listed(listed[name], data, basename + ".jar", fingerprint)
            for store in stores:
                if store == "curseforge" and key == SNAPSHOT and SNAPSHOT not in ids and "modrinth" in stores:
                    continue
                if store == "modrinth":
                    route, field, metadata = "/v2/version", "data", data
                    filename = basename + ".jar"
                else:
                    route, field = f"/api/projects/{project.curseforge}/upload-file", "metadata"
                    metadata = curseforge_metadata(config, group, project, data, ids)
                    filename = f"{basename}-{group.loader}-mc{group.label}.jar"
                entry = {"store": store, "feature": name, "profile": key, "path": route,
                         "file": filename, "sha512": fingerprint, "sha256": hashlib.sha256(blob).hexdigest(),
                         "metadata": metadata}
                plans.append((entry, field, blob))
    return plans


def guard():
    if (os.environ.get("DRY_RUN") != "false" or os.environ.get("GITHUB_RUN_ATTEMPT") != "1"
            or os.environ.get("GITHUB_EVENT_NAME") != "workflow_dispatch"
            or os.environ.get("GITHUB_REPOSITORY") != "ThatMasonGuy/minecraft-inventory-sort"
            or os.environ.get("GITHUB_REF") != "refs/heads/main"
            or not os.environ.get("GITHUB_SHA")
            or os.environ.get("GITHUB_SHA") != os.environ.get("CURRENT_MAIN")):
        raise ValueError("Uploads require a new, explicitly confirmed dispatch at current main")


def deliver(plans, dry_run):
    if not plans:
        raise ValueError("No upload plans")
    output = Path("release-report")
    output.mkdir(exist_ok=True)
    for entry, _, blob in plans:
        if hashlib.sha512(blob).hexdigest() != entry["sha512"]:
            raise ValueError("Changed release bytes")
        key = f"{entry['store']}-{entry['profile']}-{entry['feature']}"
        (output / f"{key}.json").write_text(json.dumps(entry, indent=2) + "\n", encoding="utf-8")
        print(f"Planned {key} {entry['file']} SHA512 {entry['sha512']}", flush=True)
    if dry_run:
        return
    guard()
    for store in {entry["store"] for entry, _, _ in plans}:
        token(store)
    existing = {}
    for entry, _, _ in plans:
        if entry["store"] == "modrinth":
            pid = entry["metadata"]["project_id"]
            if pid not in existing:
                existing[pid] = {v["version_number"] for v in request("modrinth", f"/v2/project/{pid}/version")}
            if entry["metadata"]["version_number"] in existing[pid]:
                raise ValueError(f"Already on Modrinth: {entry['metadata']['name']}. Select missing uploads only.")
    # Finish Modrinth first so a CurseForge interruption can recover from listed file hashes.
    for entry, field, blob in sorted(plans, key=lambda item: item[0]["store"] != "modrinth"):
        store = entry["store"]
        body = multipart(field, entry["metadata"], entry["file"], blob)
        result = request(store, entry["path"], *body)
        if not result.get("id"):
            raise ValueError(f"Missing file ID from {store}. Check the project before retrying.")
        receipt = f"Published {store} {entry['profile']} {entry['feature']} ID {result['id']} SHA512 {entry['sha512']}"
        print(receipt, flush=True)
        with (output / "uploaded.txt").open("a", encoding="utf-8") as receipts:
            print(receipt, file=receipts)
        if os.environ.get("GITHUB_STEP_SUMMARY"):
            with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as summary:
                print("- " + receipt, file=summary)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["check-source", "preflight", "dry-run", "publish"])
    args = parser.parse_args()
    config = check_projects()
    release_notes(config)
    selected = select(os.environ.get("RELEASE_PROFILES", ""))
    projects = features(os.environ.get("RELEASE_FEATURES", ""))
    destination = os.environ["DESTINATION"]
    if destination not in {"both", "modrinth", "curseforge"}:
        raise ValueError("Invalid destination")
    stores = ["modrinth", "curseforge"] if destination == "both" else [destination]
    source = os.environ.get("MODRINTH_RUN_ID", "")
    if source and destination != "curseforge":
        raise ValueError("Recovery requires destination=curseforge")
    status, channel = os.environ["REQUESTED_STATUS"], os.environ["VERSION_TYPE"]
    if status not in {"listed", "draft", "unlisted"} or channel not in {"release", "beta", "alpha"}:
        raise ValueError("Invalid channel or visibility")
    if "curseforge" in stores and status != "listed":
        raise ValueError("Use Modrinth alone for draft and unlisted files")
    if args.command == "check-source":
        check_source(source, selected)
    elif args.command == "preflight":
        preflight(selected, stores)
    else:
        dry_run = args.command == "dry-run"
        if not dry_run:
            guard()
        ids = json.loads(os.environ["CURSEFORGE_IDS"])
        if stores == ["curseforge"] and SNAPSHOT not in ids and not os.environ.get("RELEASE_PROFILES", "").strip():
            selected.pop(SNAPSHOT, None)
        plans = plan(config, selected, projects, stores, ids,
                     channel, status, bool(source))
        deliver(plans, dry_run)


if __name__ == "__main__":
    main()
