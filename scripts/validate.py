"""Build a selected InvSuite range once and exercise its actual jar files on each runtime."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from artifacts import SETS, check_log, report_row, sha256, suite, verified
from installed import isolated_env
from profiles import ROOT, properties, supported_groups, version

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


def gradle(group, tasks, game=None):
    project = {"fabric": [], "forge": ["-p", "forge"], "neoforge": ["-p", "modules/neoforge"]}[group.loader]
    args = [WRAPPER, *project, *tasks, "--console=plain"]
    if group.loader == "fabric":
        args.append("-Pminecraft_version_profile=" + (game or group.name))
    if group.loader == "neoforge":
        args.extend(["-Pneo_release=true", "-Pneo_profile=" + group.name])
    return args


def build(group, env, smoke):
    if group.loader == "neoforge":
        if smoke or group.anchor == "1.20.2":
            selectors = ["--profile", group.name] if smoke else ["--games", group.anchor]
            execute([*PYTHON, "modules/neoforge/prepare.py", *selectors, "--jobs", "2"], env)
        tasks = ["build"]
        if smoke and "1.21.1" in group.runtimes:
            tasks.append("gameplayJar")
    else:
        tasks = ["buildAllMods"]
        if group.loader == "fabric":
            tasks.append("verifySmokeTestMatrix")
            if version(group.name).get("compat_overlay_group") == "26.4" or group.name == "26.3":
                tasks.append("functionalChecks")
    execute(gradle(group, tasks), env)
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
    # Slime Launcher installs the sound and language files in APPDATA on Windows.
    # Keep the disposable Forge cache outside the user launcher across retries.
    sandbox = BUILD / "forge-validation" if group.loader == "forge" else Path(tempfile.mkdtemp(dir=BUILD, prefix="validate-"))
    env = isolated_env(sandbox)
    if group.loader == "forge":
        env["JAVA_HOME"] = env["JAVA_HOME_21_X64"]
    hashes = build(group, env, not args.build_only)
    print(group.key, hashes, flush=True)
    if args.build_only:
        return
    eula = ["--eula", str(args.eula)]
    if "1.21.1" in group.runtimes:
        probe = ["--neo-profile", group.name, "--release"] if group.loader == "neoforge" else []
        evidence = BUILD / "smoke-logs" / group.folder / "gameplay"
        execute([*PYTHON, "scripts/gameplay.py", *probe, *eula, "--evidence", str(evidence)], env)
    if group.loader == "neoforge":
        execute([*PYTHON, "modules/neoforge/smoke.py", group.name, "--release", "--jobs", str(args.jobs), *eula], env)
    else:
        launch(group, hashes, env)
    if sha256(verified(group, BUILD, RELEASE)) != hashes:
        raise ValueError("Final bytes differ from validated jars")
    print("Verified", group.key, len(group.runtimes) * len(SETS), "launches", flush=True)


if __name__ == "__main__":
    groups = supported_groups()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", choices=groups)
    parser.add_argument("--build-only", action="store_true")
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--eula", type=Path, default=ROOT / "modules/smokelaunch/run/eula.txt")
    options = parser.parse_args()
    validate(groups[options.profile], options)
