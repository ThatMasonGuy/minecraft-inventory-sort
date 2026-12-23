"""Install three unchanged feature jars, alone and together, on exact NeoForge versions."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import time

from installed import MODULE, PROFILES, ROOT, WORK, client_args, command, isolated_env, server_args, sha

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


def launch(run, game, pin, profile, case, jars, hashes, eula):
    install = WORK / "installed" / game
    folder = run / game / case
    mods = folder / "mods"
    mods.mkdir(parents=True)
    for name in SETS[case]:
        if sha(Path(shutil.copy(jars[name], mods))) != hashes[name]:
            raise ValueError("Changed artifact during staging")
    log = folder / "console.log"
    if case == "server":
        args = server_args(folder, install, pin, eula)
        flags = ["-Dinventorysearch.serverSmokeTest=true"]
    else:
        args = client_args(folder, install, game, pin)
        flags = ["-Dinventorysort.smokeTest=true", "-Dinventorysort.smokeMinecraftProfile=" + game,
                 "-Dinventorysort.smokeReleaseProfile=" + profile, "-Dinventorysort.smokeInstallSet=" + case]
    with log.open("wb") as out:
        with subprocess.Popen(command(game, folder, args, *flags), cwd=folder,
                              env=isolated_env(folder), stdin=subprocess.DEVNULL,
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
    parser.add_argument("profile", choices=PROFILES)
    parser.add_argument("--games", nargs="+")
    parser.add_argument("--cases", choices=SETS, nargs="+")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--release", action="store_true")
    mode.add_argument("--staged", action="store_true", help="Spot check staged jars without creating release evidence")
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--eula", type=Path, default=ROOT / "modules/smokelaunch/run/eula.txt")
    args = parser.parse_args()
    profile = PROFILES[args.profile]
    games = args.games or list(profile["runtimes"])
    if set(games) - profile["runtimes"].keys() or len(set(games)) != len(games):
        parser.error("Use distinct games from the selected profile")
    version = next(s.partition("=")[2] for s in (ROOT / "gradle.properties").read_text().splitlines()
                   if s.startswith("mod_version="))
    if args.release or args.staged:
        manifest = (ROOT / "gradle/loader-profiles/neoforge.properties").read_text().splitlines()
        supported = next(s.split("=")[1] for s in manifest if s.startswith("supported_minecraft_version_profiles="))
        if (args.release and (args.games or args.cases)) or args.profile not in supported.split(","):
            parser.error("Release verification requires an entire supported profile")
        folder = ROOT / "build/release/neoforge" / args.profile
    else:
        folder = MODULE / "build" / args.profile / "candidates"
        version += "-candidate"
    jars = {name: folder / f"inventory-{name}-{version}.jar" for name in FEATURES}
    if set(folder.glob("*.jar")) != set(jars.values()):
        parser.error(f"Expected exactly three fresh feature jars under {folder}")
    hashes = {name: sha(path) for name, path in jars.items()}
    run = Path(tempfile.mkdtemp(dir=WORK, prefix="smoke-"))
    print(run, hashes, flush=True)

    def check(pair):
        game, case = pair
        return launch(run, game, profile["runtimes"][game], args.profile, case, jars, hashes, args.eula)

    with ThreadPoolExecutor(args.jobs) as pool:
        rows = list(pool.map(check, [(game, case) for game in games for case in args.cases or SETS]))
    if hashes != {name: sha(path) for name, path in jars.items()}:
        raise RuntimeError("Artifacts changed during test")
    report = run / "report.json"
    report.write_text(json.dumps(rows, indent=2) + "\n")
    if args.release:
        dest = ROOT / "build/smoke-logs/neoforge" / args.profile
        dest.mkdir(parents=True, exist_ok=True)
        for row in rows:
            shutil.copyfile(run / row["game"] / row["case"] / "console.log", dest / row["log"])
        shutil.copy(report, dest)


if __name__ == "__main__":
    main()
