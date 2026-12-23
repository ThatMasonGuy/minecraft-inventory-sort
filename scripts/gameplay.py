"""Run the packaged 1.21.1 suite twice against a disposable vanilla server."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import socket
import sys
import subprocess
import tempfile
import time
import urllib.request
import uuid

ROOT = Path(__file__).resolve().parents[1]
GAME = "1.21.1"
JAVA = Path(os.environ.get("JAVA_HOME_21_X64", os.environ.get("JAVA_HOME", ""))) / "bin/java"
WRAPPER = ROOT / ("gradlew.bat" if os.name == "nt" else "gradlew")


def fetch(spec, target):
    if not spec["url"].startswith("https://"):
        raise ValueError("Expected official HTTPS download")
    if not target.exists():
        target.write_bytes(urllib.request.urlopen(spec["url"], timeout=120).read())
    if hashlib.sha1(target.read_bytes()).hexdigest() != spec["sha1"]:
        raise ValueError(f"Invalid game download {target}")


def vanilla_server():
    cache = ROOT / "build/vanilla"
    cache.mkdir(exist_ok=True)
    manifest = json.load(urllib.request.urlopen(
        "https://piston-meta.mojang.com/mc/game/version_manifest_v2.json", timeout=30))
    entry = next(v for v in manifest["versions"] if v["id"] == GAME)
    meta = cache / (entry["sha1"] + ".json")
    fetch(entry, meta)
    spec = json.loads(meta.read_bytes())["downloads"]["server"]
    jar = cache / (spec["sha1"] + ".jar")
    fetch(spec, jar)
    return jar


def wait_for(process, log, marker, start=0, seconds=180):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        if marker in log.read_bytes()[start:].decode(errors="replace"):
            return
        if process.poll() is not None:
            break
        time.sleep(0.5)
    raise RuntimeError(f"Missing {marker} in {log}")


def run(eula, jars, profile=None, forge=False):
    if "eula=true" not in eula.read_text().splitlines():
        raise ValueError("Provide an accepted test EULA")
    run_dir = Path(tempfile.mkdtemp(dir=ROOT / "build", prefix="gameplay-"))
    print(run_dir, flush=True)
    (run_dir / "eula.txt").write_bytes(eula.read_bytes())
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    address = f"127.0.0.1:{port}"
    (run_dir / "server.properties").write_text(
        f"server-ip=127.0.0.1\nserver-port={port}\nonline-mode=false\nenforce-secure-profile=false\n"
        "level-type=minecraft:flat\ngenerate-structures=false\ndifficulty=peaceful\n"
        "view-distance=3\nsimulation-distance=3\nwhite-list=true\n")
    offline = uuid.UUID(bytes=hashlib.md5(b"OfflinePlayer:InvSuiteTest").digest(), version=3)
    (run_dir / "whitelist.json").write_text(json.dumps([{"name": "InvSuiteTest", "uuid": str(offline)}]))
    log = run_dir / "server.log"
    with log.open("wb") as output:
        server = subprocess.Popen([JAVA, "-Xmx1500m", "-XX:ActiveProcessorCount=3", "-jar",
                                   vanilla_server(), "nogui"], cwd=run_dir, stdin=subprocess.PIPE,
                                  stdout=output, stderr=subprocess.STDOUT)

    def command(text):
        server.stdin.write((text + "\n").encode())
        server.stdin.flush()

    try:
        wait_for(server, log, "Done (")
        mods = run_dir / "mods.txt"
        mods.write_text("\n".join(map(str, jars)) + "\n")
        for reconnect in ("false", "true"):
            offset = log.stat().st_size
            client_log = run_dir / f"client-{reconnect}.log"
            env = dict(os.environ, APPDATA=str(run_dir / "data"), XDG_DATA_HOME=str(run_dir / "data"))
            env.update(INVSUITE_TEST_TARGET=address, INVSUITE_TEST_RECONNECT=reconnect)
            args = [WRAPPER, ":smokelaunch:runClient", "-Pminecraft_version_profile=" + GAME,
                    f"-Pinvsuite_loopback={address}",
                    f"-Pinventorysort_smoke_mods=@{mods}", "--console=plain"]
            cwd = ROOT
            if profile:
                sys.path.insert(0, str(ROOT / "modules/neoforge"))
                import installed
                cwd = run_dir / (("forge-" if forge else "neo-") + reconnect)
                (cwd / "mods").mkdir(parents=True)
                for jar in jars:
                    if installed.sha(Path(shutil.copy(jar, cwd / "mods"))) != installed.sha(jar):
                        raise RuntimeError(f"Staging failed for {jar}")
                profiles = installed.FORGE_PROFILES if forge else installed.PROFILES
                work = installed.FORGE_WORK if forge else installed.WORK
                pin = profiles[profile]["runtimes"][GAME]
                launch = installed.client_args(cwd, work / "installed" / GAME, GAME, pin, forge)
                launch.extend(["--quickPlayMultiplayer", address])
                args = installed.command(GAME, cwd, launch)
            with client_log.open("wb") as out:
                client = subprocess.Popen(args, cwd=cwd, env=env, stdout=out, stderr=subprocess.STDOUT)
            try:
                wait_for(client, log, "InvSuiteTest joined the game", offset, 300)
                if reconnect == "false":
                    for slot, item, count in [("inventory.0", "stone", 2), ("inventory.5", "oak_log", 4),
                                              ("inventory.9", "stone", 3), ("hotbar.0", "diamond", 1)]:
                        command(f"item replace entity InvSuiteTest {slot} with minecraft:{item} {count}")
                wait_for(client, client_log, "INVSUITE_GAMEPLAY_PASS reconnect=" + reconnect)
                if client.wait(60):
                    raise RuntimeError(f"Client failed, check {client_log}")
                wait_for(server, log, "InvSuiteTest left the game", offset)
            finally:
                if client.poll() is None:
                    client.terminate()
    finally:
        if server.poll() is None:
            command("stop")
            try:
                server.wait(60)
            except subprocess.TimeoutExpired:
                server.kill()
    if server.returncode:
        raise RuntimeError(f"Server failed, check {log}")
    return run_dir


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--eula", type=Path, default=ROOT / "modules/smokelaunch/run/eula.txt")
    parser.add_argument("--evidence", type=Path, help="Save completed probe logs and tested feature hashes")
    loaders = parser.add_mutually_exclusive_group()
    loaders.add_argument("--forge-profile", help="Use an installed Forge profile containing 1.21.1")
    loaders.add_argument("--neo-profile", help="Use an installed NeoForge profile containing 1.21.1")
    parser.add_argument("--release", action="store_true", help="Use the staged release jars")
    args = parser.parse_args()
    version = next(line.split("=")[1] for line in (ROOT / "gradle.properties").read_text().splitlines()
                   if line.startswith("mod_version="))
    jars = sorted((ROOT / "build/release/fabric/1.21-1.21.5").glob(f"*-{version}.jar"))
    profile = args.forge_profile or args.neo_profile
    if not profile and len(jars) != 3:
        parser.error("Build the 1.21-1.21.5 profile first")
    if profile:
        loader = "forge" if args.forge_profile else "neoforge"
        root = ROOT / ("forge/build" if args.forge_profile else "modules/neoforge/build") / profile
        if args.release:
            jars = sorted((ROOT / "build/release" / loader / profile).glob(f"*-{version}.jar"))
        else:
            jars = sorted((root / "candidates").glob(f"*-{version}-candidate.jar"))
        if len(jars) != 3:
            parser.error("Build the selected suite first")
        jars.append(root / "probes/invsuite-test.jar")
    digests = [hashlib.sha256(j.read_bytes()).hexdigest() for j in jars]
    run_dir = run(args.eula, jars, profile, bool(args.forge_profile))
    if digests != [hashlib.sha256(j.read_bytes()).hexdigest() for j in jars]:
        raise RuntimeError("Tested jars changed")
    if args.evidence:
        args.evidence.mkdir(parents=True, exist_ok=True)
        for file in ("client-false.log", "client-true.log", "server.log"):
            shutil.copyfile(run_dir / file, args.evidence / file)
        files = {jar.name: digest for jar, digest in zip(jars, digests) if jar.name.startswith("inventory-")}
        (args.evidence / "sha256.json").write_text(json.dumps(files, indent=2) + "\n")
    print("INVSUITE_LOOPBACK_PASS", *digests)
