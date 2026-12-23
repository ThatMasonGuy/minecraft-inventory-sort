"""Verify the downloaded artifacts from a complete, listed two-store release rehearsal."""
import argparse
import ast
import hashlib
import json
import subprocess
from pathlib import Path

from artifacts import verified, SETS
from profiles import LOADERS, ROOT, supported_groups
from projects import PROJECTS, check_projects
from publish import release_notes


def check_pair(group, project, data, mr, cf, ids, config):
    digest = hashlib.sha256(data).hexdigest()
    file = f"inventory-{project.name}-{config['mod_version']}"
    for store, entry in (("modrinth", mr), ("curseforge", cf)):
        if (entry["store"] != store or entry["profile"] != group.key or entry["feature"] != project.name
                or entry["sha256"] != digest or entry["sha512"] != hashlib.sha512(data).hexdigest()
                or entry["metadata"]["changelog"] != release_notes(config)):
            raise ValueError(f"Wrong source, notes or bytes in {store} plan for {group.key} {file}")
    m, c = mr["metadata"], cf["metadata"]
    version = f"{config['mod_version']}+{group.loader}-mc{group.label}"
    title = f"{project.title} {config['mod_version']} for {LOADERS[group.loader]} Minecraft {group.label}"
    if (mr["path"] != "/v2/version" or mr["file"] != file + ".jar"
            or m["project_id"] != project.modrinth or m["version_number"] != version
            or m["name"] != title or m["requested_status"] != "listed" or m["version_type"] != "release"
            or m["loaders"] != [group.loader] or m["game_versions"] != list(group.runtimes)
            or m["primary_file"] != "file" or m["file_parts"] != ["file"]):
        raise ValueError(f"Wrong Modrinth project, file or versions for {group.key} {file}")
    labels = [*group.runtimes, LOADERS[group.loader], "Client"]
    if project.name == "search":
        labels.append("Server")
    if (cf["path"] != f"/api/projects/{project.curseforge}/upload-file"
            or cf["file"] != f"{file}-{group.loader}-mc{group.label}.jar"
            or c["displayName"] != title or c["releaseType"] != "release" or c["changelogType"] != "markdown"
            or c["gameVersions"] != [ids[label] for label in labels]):
        raise ValueError(f"Wrong CurseForge project, file, games or sides for {group.key} {file}")
    fabric = group.loader == "fabric"
    modrinth_api = [{"project_id": config["modrinth_fabric_api_project_id"], "dependency_type": "required"}]
    cf_api = {"projects": [{"slug": "fabric-api", "projectID": int(config["curseforge_fabric_api_project_id"]),
                            "type": "requiredDependency"}]}
    if m["dependencies"] != (modrinth_api if fabric else []) or c.get("relations") != (cf_api if fabric else None):
        raise ValueError(f"Wrong Fabric API dependency for {group.key} {file}")
    return digest


def audit(folder, ids):
    config = check_projects()
    groups = supported_groups()
    [report] = folder.glob("release-report-*")
    expected = {f"{store}-{key}-{name}.json" for key in groups for name in PROJECTS
                for store in ("modrinth", "curseforge")}
    if {p.name for p in report.iterdir()} != expected:
        raise ValueError("Missing plans, unexpected files or live upload receipts")
    if {d.name for d in folder.glob("validated-*")} != {"validated-" + k for k in groups}:
        raise ValueError("Unexpected set of validation workers")
    if not all(type(v) is int and v > 0 for v in ids.values()) or len(ids) != len(set(ids.values())):
        raise ValueError("Invalid or duplicate CurseForge IDs")
    results = {}
    for key, group in groups.items():
        root = folder / f"validated-{key}"
        jars = verified(group, root, config["mod_version"])
        digests = {}
        for name, project in PROJECTS.items():
            pair = [json.loads((report / f"{store}-{key}-{name}.json").read_bytes())
                    for store in ("modrinth", "curseforge")]
            digests[name] = check_pair(group, project, jars[name], *pair, ids, config)
        results[key] = {"runtimes": group.runtimes, "launches": len(group.runtimes) * len(SETS),
                        "sha256": digests}
    return {"version": config["mod_version"], "plans": len(expected), "groups": results}


REPO = "ThatMasonGuy/minecraft-inventory-sort"


def read_inputs(job_log):
    expected = {"DRY_RUN": "true", "DESTINATION": "both", "VERSION_TYPE": "release",
                "REQUESTED_STATUS": "listed", "RELEASE_PROFILES": "", "RELEASE_FEATURES": "", "MODRINTH_RUN_ID": ""}
    seen = {}
    catalog = []
    for line in job_log.splitlines():
        # GitHub prepends an ISO timestamp to every line of the step log.
        message = line.partition(" ")[2].strip()
        key, _, value = message.partition(":")
        if key in expected:
            seen[key] = value.strip()
            if expected[key] != seen[key]:
                raise ValueError(f"Expected the default two-store dry run, check {key}")
        if message.startswith("Resolved CurseForge labels "):
            catalog.append(ast.literal_eval(message.removeprefix("Resolved CurseForge labels ")))
    if seen != expected or len(catalog) != 1 or not isinstance(catalog[0], dict):
        raise ValueError("Incomplete preflight log")
    return catalog[0]


def check_run(run):
    if (run["workflowName"] != "modrinth publish" or run["event"] != "workflow_dispatch"
            or run["conclusion"] != "success" or run["status"] != "completed"):
        raise ValueError("Select a successful manual release workflow")
    jobs = {j["name"]: j for j in run["jobs"]}
    if set(jobs) != {"plan", "release", *(f"validate ({key})" for key in supported_groups())}:
        raise ValueError("Expected all supported validation workers")
    if any(j["conclusion"] != "success" for j in jobs.values()):
        raise ValueError("All workers must succeed")
    steps = {s["name"]: s["conclusion"] for s in jobs["release"]["steps"]}
    if (steps.get("Verify all jars and generate store plans") != "success"
            or steps.get("Verify all jars and publish") != "skipped"):
        raise ValueError("Could not confirm a dry run")
    return jobs["plan"]["databaseId"]


def review(run_id):
    fields = "event,workflowName,url,headSha,headBranch,attempt,status,conclusion,jobs"
    run = json.loads(subprocess.check_output(["gh", "run", "view", str(run_id), "-R", REPO, "--json", fields]))
    job_id = check_run(run)
    log = subprocess.check_output(["gh", "api", f"repos/{REPO}/actions/jobs/{job_id}/logs"])
    ids = read_inputs(log.decode("utf-8-sig"))
    root = ROOT / f"build/rehearsals/{run_id}-{run['attempt']}"
    root.mkdir(parents=True, exist_ok=True)
    # gh nests each archive under its name when downloading multiple artifacts.
    subprocess.run(["gh", "run", "download", str(run_id), "-R", REPO, "-D", str(root),
                    "-p", "validated-*", "-p", f"release-report-{run['attempt']}"], check=True)
    result = audit(root, ids)
    report = {"run": run["url"], "source": run["headSha"], "attempt": run["attempt"],
              "dry_run": True, "destination": "both", "curseforge_ids": ids, **result}
    record = root / "audit.json"
    record.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Verified {len(result['groups'])} groups and {result['plans']} plans at {run['headSha']}")
    print(record)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_id", type=int, help="GitHub Actions run ID from the URL")
    review(parser.parse_args().run_id)
