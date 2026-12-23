"""Recheck completed native candidate jobs before promoting their exact groups."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile

from artifacts import SETS, inspect_suite, sha256, verify_gameplay, verify_launches
from profiles import ROOT, groups

REPO = "ThatMasonGuy/minecraft-inventory-sort"


def select_jobs(run, catalog, selected):
    if run["event"] != "workflow_dispatch" or run["workflowName"] != "compatibility validation":
        raise ValueError("Select a manual installed loader matrix")
    jobs = {job["name"]: job for job in run["jobs"]}
    if len(selected) != len(set(selected)) or set(selected) - catalog.keys():
        raise ValueError("Choose distinct profile names from the loader manifest")
    result = []
    for name in selected:
        job = jobs.get(f"installed ({name})")
        if not job or job["conclusion"] != "success":
            raise ValueError(f"No successful candidate job for {name}")
        result.append(catalog[name])
    return result


def inspect(group, folder, version):
    project = "forge" if group.loader == "forge" else "modules/neoforge"
    matrix = "forge-matrix" if group.loader == "forge" else "neo-matrix"
    jars = folder / project / "build" / group.name / "candidates"
    hashes = sha256(inspect_suite(group, jars, version))
    [report] = (folder / "build" / matrix).glob("smoke-*/report.json")
    verify_launches(group, report.parent, hashes, installed=True)
    result = {"sha256": hashes, "launches": len(SETS) * len(group.runtimes), "pins": group.runtimes}
    if "1.21.1" in group.runtimes:
        verify_gameplay(folder / "build/candidate-logs" / group.folder / "gameplay", hashes, version)
        result["vanilla_1.21.1"] = ["first join", "reconnect"]
    return result


def review(loader, run_id, names):
    catalog = {g.name: g for pending in (False, True) for g in groups(loader, pending)}
    fields = "event,workflowName,url,headSha,attempt,jobs"
    run = json.loads(subprocess.check_output(["gh", "run", "view", str(run_id), "-R", REPO, "--json", fields]))
    selection = select_jobs(run, catalog, names or list(catalog))
    project = "forge" if loader == "forge" else "modules/neoforge"
    manifest = project + "/profiles.json"
    commit = run["headSha"]

    def source(path):
        return subprocess.check_output(["git", "show", f"{commit}:{path}"], cwd=ROOT)

    tested = json.loads(source(manifest))
    current = json.loads((ROOT / manifest).read_bytes())
    version = next(line.split("=")[1] for line in source("gradle.properties").decode().splitlines()
                   if line.startswith("mod_version=")) + "-candidate"
    parent = ROOT / "build/candidate-audits"
    parent.mkdir(parents=True, exist_ok=True)
    result = {}
    for group in selection:
        if tested.get(group.name) != current[group.name]:
            raise ValueError(f"Profile changed after testing {group.key}")
        artifact = f"Candidate-{group.name}-{run['attempt']}"
        with tempfile.TemporaryDirectory(dir=parent) as dest:
            subprocess.run(["gh", "run", "download", str(run_id), "-R", REPO, "-n", artifact, "-D", dest], check=True)
            checked = inspect(group, Path(dest), version)
        result[group.name] = {"run": run["url"], "commit": commit, "attempt": run["attempt"], **checked}
        print("Verified", group.key, checked["launches"], "launches", flush=True)
    out = parent / f"{loader}-{run_id}-{run['attempt']}.json"
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("loader", choices=["forge", "neoforge"])
    parser.add_argument("run_id", type=int)
    parser.add_argument("profiles", nargs="*", help="Exact groups to check. Defaults to every group for this loader.")
    args = parser.parse_args()
    review(args.loader, args.run_id, args.profiles)
