"""Install three unchanged feature jars, alone and together, on exact Forge or NeoForge versions."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time
import zipfile

from installed import (FORGE, FORGE_PROFILES, FORGE_WORK, MODULE, PROFILES, ROOT, WORK,
                       classpath, client_args, command, isolated_env, server_args, sha, wanted)

FEATURES = ("sort", "search", "catalogue")
SETS = {"inventory" + name + "-only": [name] for name in FEATURES}
SETS.update({"all-public": FEATURES, "server": ["search"]})


def check_log(text, case):
    markers = ["INVENTORYSEARCH_SERVER_SMOKE_TEST_PASS", "Initializing Inventory Search server hooks"] if case == "server" else [
        "INVENTORYSORT_SMOKE_TEST_PASS", "Initializing Inventory Sort Core",
        *["Initializing Inventory " + name.title() + " Mod" for name in SETS[case]]]
    if any(marker not in text for marker in markers):
        return False
    if case != "server" and any("Initializing Inventory " + name.title() + " Mod" in text
                                for name in FEATURES if name not in SETS[case]):
        return False
    return not any(failure in text for failure in (
        "Couldn't load mod:inventory", "Missing metadata in pack mod:inventory", "Mixin apply failed", "InjectionError", "InvalidMixinException", "Failed to load mod",
        "INVENTORYSORT_SMOKE_TEST_TIMEOUT", "NoSuchMethodError", "NoClassDefFoundError", "ModLoadingException"))


def check_forge_input(run, games, jar):
    # Compile the assertion against each stock client so javac embeds its
    # constants. Test the same nested Core across the GLFW -> SDL boundary.
    with zipfile.ZipFile(jar) as feature:
        [core] = [name for name in feature.namelist() if name.endswith(".jar")]
        library = run / "core.jar"
        library.write_bytes(feature.read(core))
    for game, pin in games.items():
        folder = run / game / "input"
        folder.mkdir(parents=True)
        install = FORGE_WORK / "installed" / game
        metadata, _, _ = classpath(install, game, pin, True)
        paths = [library, install / "versions" / game / f"{game}.jar"]
        paths.extend(WORK / "mc-libs" / lib["downloads"]["artifact"]["path"]
                     for lib in metadata["libraries"] if wanted(lib))
        args = ["-cp", os.pathsep.join(map(str, paths)), str(ROOT / "tests/forge/CheckInput.java")]
        print("Checking packaged Forge input on", game, flush=True)
        subprocess.run(command(game, folder, args), cwd=folder, env=isolated_env(folder),
                       check=True, timeout=90)


def launch(run, game, pin, profile, case, jars, hashes, eula, forge=False):
    install = (FORGE_WORK if forge else WORK) / "installed" / game
    folder = run / game / case
    mods = folder / "mods"
    mods.mkdir(parents=True)
    for name in SETS[case]:
        if sha(Path(shutil.copy(jars[name], mods))) != hashes[name]:
            raise ValueError("Changed artifact during staging")
    log = folder / "console.log"
    if case == "server":
        args = server_args(folder, install, pin, eula, game if forge else None)
        flags = ["-Dinventorysearch.serverSmokeTest=true"]
    else:
        args = client_args(folder, install, game, pin, forge)
        flags = ["-Dinventorysort.smokeTest=true", "-Dinventorysort.smokeMinecraftProfile=" + game,
                 "-Dinventorysort.smokeReleaseProfile=" + profile, "-Dinventorysort.smokeInstallSet=" + case]
    with log.open("wb") as out:
        with subprocess.Popen(command(game, folder, args, *flags), cwd=folder,
                              env=isolated_env(folder), stdin=subprocess.PIPE if forge and case == 'server' else subprocess.DEVNULL,
                              stdout=out, stderr=subprocess.STDOUT) as result:
            deadline = time.monotonic() + 240
            try:
                while result.poll() is None:
                    text = log.read_text(errors="replace")
                    if time.monotonic() > deadline or any(failure in text for failure in (
                            "broken mod state", "Failed to create mod instance", "Mod loading has failed")):
                        raise RuntimeError(f"Launch failed or timed out. See {log}")
                    time.sleep(1)
            finally:
                if result.poll() is None:
                    result.kill()
    if (result.returncode or not check_log(log.read_text(errors="replace"), case)
            or any(sha(mods / jars[name].name) != hashes[name] for name in SETS[case])):
        raise RuntimeError(f"Failed {game} {case}, see {log}")
    print("PASS", game, pin, case, flush=True)
    return {"game": game, "pin": pin, "case": case, "sha256": {k: hashes[k] for k in SETS[case]},
            "log": f"{game}-{case}.log"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile")
    parser.add_argument("--forge", action="store_true")
    parser.add_argument("--games", nargs="+")
    parser.add_argument("--cases", choices=SETS, nargs="+")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--release", action="store_true")
    mode.add_argument("--staged", action="store_true", help="Spot check staged jars without creating release evidence")
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--eula", type=Path, default=ROOT / "modules/smokelaunch/run/eula.txt")
    args = parser.parse_args()
    loader = "forge" if args.forge else "neoforge"
    catalog = FORGE_PROFILES if args.forge else PROFILES
    if args.profile not in catalog:
        parser.error("Unknown loader profile")
    profile = catalog[args.profile]
    games = args.games or list(profile["runtimes"])
    if set(games) - profile["runtimes"].keys() or len(set(games)) != len(games):
        parser.error("Use distinct games from the selected profile")
    version = next(s.partition("=")[2] for s in (ROOT / "gradle.properties").read_text().splitlines()
                   if s.startswith("mod_version="))
    if args.release or args.staged:
        manifest = (ROOT / f"gradle/loader-profiles/{loader}.properties").read_text().splitlines()
        supported = next(s.split("=")[1] for s in manifest if s.startswith("supported_minecraft_version_profiles="))
        if (args.release and (args.games or args.cases)) or args.profile not in supported.split(","):
            parser.error("Release verification requires an entire supported profile")
        folder = ROOT / "build/release" / loader / args.profile
    else:
        folder = (FORGE if args.forge else MODULE) / "build" / args.profile / "candidates"
        version += "-candidate"
    jars = {name: folder / f"inventory-{name}-{version}.jar" for name in FEATURES}
    if set(folder.glob("*.jar")) != set(jars.values()):
        parser.error(f"Expected exactly three fresh feature jars under {folder}")
    hashes = {name: sha(path) for name, path in jars.items()}
    run = Path(tempfile.mkdtemp(dir=FORGE_WORK if args.forge else WORK, prefix="smoke-"))
    print(run, hashes, flush=True)

    if args.forge and profile["compat"] == "26.x" and not args.cases:
        check_forge_input(run, {game: profile["runtimes"][game] for game in games}, jars["sort"])

    def check(pair):
        game, case = pair
        return launch(run, game, profile["runtimes"][game], args.profile, case, jars, hashes, args.eula, args.forge)

    with ThreadPoolExecutor(args.jobs) as pool:
        rows = list(pool.map(check, [(game, case) for game in games for case in args.cases or SETS]))
    if hashes != {name: sha(path) for name, path in jars.items()}:
        raise RuntimeError("Artifacts changed during test")
    report = run / "report.json"
    report.write_text(json.dumps(rows, indent=2) + "\n")
    if args.release:
        dest = ROOT / "build/smoke-logs" / loader / args.profile
        dest.mkdir(parents=True, exist_ok=True)
        for row in rows:
            shutil.copyfile(run / row["game"] / row["case"] / "console.log", dest / row["log"])
        shutil.copy(report, dest)


if __name__ == "__main__":
    main()
