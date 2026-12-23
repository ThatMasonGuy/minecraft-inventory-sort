"""Prepare disposable NeoForge runtimes without using a player's launcher or game directory."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import subprocess
import time
import urllib.request

from installed import PROFILES, WORK, WINDOWS, java_for, wanted


def fetch(path, url, digest, algorithm="sha1"):
    if path.is_file() and hashlib.new(algorithm, path.read_bytes()).hexdigest() == digest:
        return
    if not url.startswith("https://"):
        raise ValueError(url)
    for attempt in range(3):
        try:
            data = urllib.request.urlopen(url, timeout=90).read()
            if hashlib.new(algorithm, data).hexdigest() != digest:
                raise ValueError(f"Checksum mismatch for {url}")
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            return
        except OSError:
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)


def install(mc, nf):
    directory = WORK / "installed" / mc
    directory.mkdir(parents=True, exist_ok=True)
    url = f"https://maven.neoforged.net/releases/net/neoforged/neoforge/{nf}/neoforge-{nf}-installer.jar"
    digest = urllib.request.urlopen(url + ".sha256", timeout=30).read().decode().strip()
    fetch(directory / "installer.jar", url, digest, "sha256")
    # Redirect the installer's launcher profile update to an isolated throwaway profile.
    profiles = directory / "launcher_profiles.json"
    if not profiles.exists():
        profiles.write_text('{"profiles":{}}')
    args = "win_args.txt" if WINDOWS else "unix_args.txt"
    outputs = {
        "Server": directory / f"libraries/net/neoforged/neoforge/{nf}/{args}",
        "Client": directory / f"versions/neoforge-{nf}/neoforge-{nf}.json",
    }
    for side, target in outputs.items():
        log = directory / (side + ".log")
        if target.exists() and log.exists() and "successfully" in log.read_bytes()[-500:].decode(errors="replace").lower():
            continue
        with log.open("wb") as out:
            subprocess.run([java_for(mc), "-XX:ActiveProcessorCount=4", "-Djava.awt.headless=true",
                            "-jar", "installer.jar", "--install" + side, "."], cwd=directory,
                           stdout=out, stderr=subprocess.STDOUT, timeout=600, check=True)
        if not target.exists():
            raise RuntimeError(f"Missing {target}. Check {log}")
    version = directory / "versions" / mc
    game = json.loads((version / f"{mc}.json").read_bytes())
    if game["id"] != mc:
        raise RuntimeError(f"Unexpected game metadata for {mc}")
    client = game["downloads"]["client"]
    fetch(version / f"{mc}.jar", client["url"], client["sha1"])
    print(f"Installed {mc} with NeoForge {nf}", flush=True)
    return game


def prepare(games, jobs):
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        versions = list(pool.map(lambda pair: install(*pair), games.items()))
    # All versions share the content-addressed assets and Maven library paths.
    downloads = {}
    for version in versions:
        index = version["assetIndex"]
        path = WORK / "assets/indexes" / (index["id"] + ".json")
        fetch(path, index["url"], index["sha1"])
        for entry in json.loads(path.read_bytes())["objects"].values():
            digest = entry["hash"]
            key = digest[:2] + "/" + digest
            downloads[WORK / "assets/objects" / key] = ("https://resources.download.minecraft.net/" + key, digest)
        for lib in version["libraries"]:
            if wanted(lib):
                item = lib["downloads"]["artifact"]
                downloads[WORK / "mc-libs" / item["path"]] = (item["url"], item["sha1"])
    with ThreadPoolExecutor(max_workers=8) as pool:
        list(pool.map(lambda p: fetch(p, *downloads[p]), downloads))
    print(f"Verified {len(downloads)} shared client files.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--games", nargs="+", help="Subset of exact Minecraft labels")
    selection.add_argument("--profile", choices=PROFILES, help="Prepare only the selected anchor's runtimes")
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    profiles = [PROFILES[args.profile]] if args.profile else PROFILES.values()
    pins = {mc: nf for profile in profiles for mc, nf in profile["runtimes"].items()}
    if args.games and set(args.games) - pins.keys():
        parser.error("Unknown game. Choose a version from profiles.json")
    prepare({mc: pins[mc] for mc in args.games or pins}, args.jobs)
