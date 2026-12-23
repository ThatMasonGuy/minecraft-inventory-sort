"""Build a selected InvSuite range once and exercise its actual jar files on each runtime."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

from artifacts import SETS, check_log, inspect_suite, report_row, sha256, suite, verified
from installed import isolated_env
from profiles import ROOT, groups, properties, supported_groups, version

BUILD = ROOT / "build"
WRAPPER = str(ROOT / ("gradlew.bat" if os.name == "nt" else "gradlew"))
PYTHON = [sys.executable, "-B"]
RELEASE = properties("gradle.properties")["mod_version"]


def execute(args, env, log=None):
    if log is None:
        subprocess.run(args, cwd=ROOT, env=env, check=True)
        return
    with log.open("wb") as out:
        status = subprocess.run(args, cwd=ROOT, env=env, stdout=out, stderr=subprocess.STDOUT, timeout=1800 if "forge" in args else 600)
    if status.returncode:
        print(log.read_text(errors="replace")[-5000:], flush=True)
        status.check_returncode()


def compile_group(args, env):
    # Only the pre-launch build can be retried, and only after a throttled
    # Maven Central read. Test failures and all store calls stay outside this path.
    if env.get("GITHUB_ACTIONS") != "true":
        return execute(args, env)
    for delay in (0, 60, 120):
        if delay:
            print(f"::warning::Maven Central throttled a dependency read. Waiting {delay}s.", flush=True)
            time.sleep(delay)
        result = subprocess.run(args, cwd=ROOT, env=env, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, text=True, errors="replace")
        print(result.stdout, flush=True)
        if not result.returncode:
            return
        lines = result.stdout.splitlines()
        if not any(("Could not GET 'https://repo.maven.apache.org/" in line
                    or "Could not HEAD 'https://repo.maven.apache.org/" in line)
                   and "Received status code 429" in lines[i + 1]
                   for i, line in enumerate(lines[:-1])):
            break
    result.check_returncode()


def gradle(group, tasks, game=None, candidate=False):
    project = {"fabric": [], "forge": ["-p", "forge"], "neoforge": ["-p", "modules/neoforge"]}[group.loader]
    args = [WRAPPER, *project, *tasks, "--console=plain"]
    if group.loader == "fabric":
        args.append("-Pminecraft_version_profile=" + (game or group.name))
    if group.loader != "fabric":
        prefix = "forge" if group.loader == "forge" else "neo"
        args.extend([f"-P{prefix}_release={str(not candidate).lower()}", f"-P{prefix}_profile={group.name}"])
        if group.loader == "forge":
            args.extend(["-Pforge_installed=true", "--max-workers=3"])
    return args


def installed_args(group):
    return ["--forge"] if group.loader == "forge" else []


def build(group, env, smoke, candidate=False):
    forge = group.loader == "forge"
    tasks = ["build" if group.loader == "neoforge" else "buildAllMods"]
    if group.loader != "fabric":
        if smoke or group.anchor == "1.20.2" or (forge and group.java >= 21):
            selectors = ["--profile", group.name] if smoke else ["--games", group.anchor]
            execute([*PYTHON, "modules/neoforge/prepare.py", *installed_args(group), *selectors, "--jobs", "2"], env)
        if smoke and "1.21.1" in group.runtimes:
            tasks.append("gameplayJar")
    else:
        tasks.append("verifySmokeTestMatrix")
        if version(group.name).get("compat_overlay_group") == "26.4" or group.name == "26.3":
            tasks.append("functionalChecks")
    compile_env = dict(env, JAVA_TOOL_OPTIONS="-XX:ActiveProcessorCount=4") if forge else env
    compile_group(gradle(group, tasks, candidate=candidate), compile_env)
    if candidate:
        project = "forge" if forge else "modules/neoforge"
        folder = ROOT / project / "build" / group.name / "candidates"
        return sha256(inspect_suite(group, folder, RELEASE + "-candidate"))
    return sha256(suite(group, BUILD, RELEASE))


def launch(group, hashes, env):
    logs = BUILD / "smoke-logs" / group.folder
    logs.mkdir(parents=True, exist_ok=True)
    report = logs / "report.json"
    report.unlink(missing_ok=True)
    rows = []
    for game, pin in group.runtimes.items():
        for case, names in SETS.items():
            row = report_row(game, pin, case, hashes)
            log = logs / row["log"]
            files = [BUILD / "release" / group.folder / f"inventory-{name}-{RELEASE}.jar" for name in names]
            mods = logs / f"{game}-{case}.txt"
            mods.write_text("".join(str(path) + "\n" for path in files), encoding="utf-8")
            tasks = ([":smokelaunch:runServer", "-Pinventorysearch_server_smoke_test=true"] if case == "server" else
                     [":smokelaunch:runClient", "-Pinventorysort_smoke_test=true",
                      "-Pinventorysort_smoke_install_set=" + case, "-Pinventorysort_smoke_release_profile=" + group.label])
            args = gradle(group, tasks, game)
            args.append("-Pinventorysort_smoke_mods=@" + str(mods))
            print("Launching", group.loader, game, pin, case, flush=True)
            execute(args, env, log)
            if not check_log(log.read_text(errors="replace"), case):
                raise ValueError(f"Launch markers failed in {log}")
            if hashes != sha256(suite(group, BUILD, RELEASE)):
                raise ValueError(f"Jar changed during {game} {case}")
            rows.append(row)
            print("PASS", game, pin, case, flush=True)
    report.write_text(json.dumps(rows, indent=2) + "\n")


def validate(group, args):
    BUILD.mkdir(exist_ok=True)
    env = isolated_env(Path(tempfile.mkdtemp(dir=BUILD, prefix="validate-")))
    if "JAVA_HOME" in env:
        env.setdefault("JAVA_HOME_21_X64", env["JAVA_HOME"])
    hashes = build(group, env, not args.build_only, args.candidate)
    print(group.key, hashes, flush=True)
    if args.build_only:
        return
    eula = ["--eula", str(args.eula)]
    mode = [] if args.candidate else ["--release"]
    if "1.21.1" in group.runtimes:
        probe = []
        if group.loader != "fabric":
            probe = ["--forge-profile" if group.loader == "forge" else "--neo-profile", group.name, *mode]
        evidence = BUILD / ("candidate-logs" if args.candidate else "smoke-logs") / group.folder / "gameplay"
        execute([*PYTHON, "scripts/gameplay.py", *probe, *eula, "--evidence", str(evidence)], env)
    if group.loader != "fabric":
        execute([*PYTHON, "modules/neoforge/smoke.py", group.name, *installed_args(group),
                 *mode, "--jobs", str(args.jobs), *eula], env)
    else:
        launch(group, hashes, env)
    if args.candidate:
        return
    if sha256(verified(group, BUILD, RELEASE)) != hashes:
        raise ValueError("Final bytes differ from validated jars")
    print("Verified", group.key, len(group.runtimes) * len(SETS), "launches", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile")
    parser.add_argument("--candidate", action="store_true", help="Use isolated native jars, even for a supported group")
    parser.add_argument("--build-only", action="store_true")
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--eula", type=Path, default=ROOT / "modules/smokelaunch/run/eula.txt")
    options = parser.parse_args()
    catalog = supported_groups()
    if options.candidate:
        catalog = {g.key: g for loader in ("forge", "neoforge") for pending in (False, True)
                   for g in groups(loader, candidates=pending)}
    if options.profile not in catalog:
        parser.error(f"Choose one of {list(catalog)}")
    validate(catalog[options.profile], options)
