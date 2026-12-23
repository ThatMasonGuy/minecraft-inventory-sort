"""Build commands for isolated, installed NeoForge clients and servers."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys

MODULE = Path(__file__).resolve().parent
ROOT = MODULE.parents[1]
WORK = ROOT / "build/neo-matrix"
PROFILES = json.loads((MODULE / "profiles.json").read_bytes())
WINDOWS = sys.platform == "win32"
FORGE = ROOT / "forge"
FORGE_WORK = ROOT / "build/forge-matrix"
FORGE_PROFILES = json.loads((FORGE / "profiles.json").read_bytes())


def forge_id(mc, pin):
    # Forge 49.0.2 predates the separator used by later 49.x launch profiles.
    return f"{mc}-forge{'' if mc == '1.20.3' else '-'}{pin}"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def java_for(game):
    version = 25 if game.startswith("26.") else 17 if game in {"1.20", "1.20.1", "1.20.2", "1.20.3", "1.20.4"} else 21
    key = f"JAVA_HOME_{version}_X64"
    home = os.environ.get(key)
    if not home and "JAVA_HOME" in os.environ:
        release = Path(os.environ["JAVA_HOME"]) / "release"
        if release.is_file() and f'JAVA_VERSION="{version}.' in release.read_text():
            home = os.environ["JAVA_HOME"]
    if not home:
        raise RuntimeError(f"Set {key} to a JDK {version} installation for Minecraft {game}")
    return Path(home) / ("bin/java.exe" if WINDOWS else "bin/java")


def wanted(lib):
    system = "windows" if WINDOWS else "linux"
    if lib.get("rules") and {"action": "allow", "os": {"name": system}} not in lib["rules"]:
        return False
    return not lib["name"].endswith(("windows-arm64", "windows-x86"))


def classpath(install, mc, nf, forge=False):
    version = install / "versions" / mc
    game = json.loads((version / f"{mc}.json").read_bytes())
    loader = forge_id(mc, nf) if forge else f"neoforge-{nf}"
    neo = json.loads((install / f"versions/{loader}/{loader}.json").read_bytes())
    if neo["inheritsFrom"] != mc or neo["id"] != loader:
        raise RuntimeError(f"Wrong installed client for {mc} and {loader}")
    libs = install / "libraries"
    paths = [libs / lib["downloads"]["artifact"]["path"] for lib in neo["libraries"]]
    replaced = {tuple(lib["name"].split(":")[:2]) for lib in neo["libraries"]}
    for lib in game["libraries"]:
        if tuple(lib["name"].split(":")[:2]) in replaced or not wanted(lib):
            continue
        paths.append(WORK / "mc-libs" / lib["downloads"]["artifact"]["path"])
    paths.append(version / f"{mc}.jar")
    for path in paths:
        if not path.is_file():
            raise FileNotFoundError(path)
    return game, neo, paths


def client_args(folder, install, mc, nf, forge=False):
    game, neo, paths = classpath(install, mc, nf, forge)
    libs = install / "libraries"
    loader = neo["id"]
    jvm = [arg.replace("${library_directory}", str(libs)).replace("${classpath_separator}", os.pathsep)
           .replace("${version_name}", mc) for arg in neo["arguments"]["jvm"]]
    if forge and mc == "1.20.3":
        # Forge 49.0.2 looks up the patched client directly in this directory.
        jvm.append(f"-DlibraryDirectory={libs}")
    if mc.startswith("26."):
        jvm.extend(["--enable-native-access=ALL-UNNAMED", "--add-exports", "java.base/jdk.internal.misc=ALL-UNNAMED"])
    (folder / "options.txt").write_text("""version:3955
onboardAccessibility:false
pauseOnLostFocus:false
enableVsync:false
soundCategory_master:0.0
maxFps:30
renderDistance:2
mipmapLevels:0
""")
    return [*jvm, "-cp", os.pathsep.join(map(str, paths)), neo["mainClass"], *neo["arguments"]["game"],
            "--version", loader, "--gameDir", str(folder), "--assetsDir", str(WORK / "assets"),
            "--assetIndex", game["assetIndex"]["id"], "--accessToken", "0", "--username", "InvSuiteTest",
            "--uuid", "fd8fa922f4cd4f56b49e6e50baaa297a", "--width", "520", "--height", "320"]


def server_args(folder, install, nf, eula, forge_game=None):
    if "eula=true" not in eula.read_text().splitlines():
        raise RuntimeError("Provide an accepted EULA from the disposable test server")
    shutil.copyfile(eula, folder / "eula.txt")
    shutil.copytree(install / "libraries", folder / "libraries", copy_function=os.link)
    (folder / "server.properties").write_text("""server-ip=127.0.0.1
server-port=0
use-native-transport=false
online-mode=false
enforce-secure-profile=false
difficulty=peaceful
spawn-protection=0
view-distance=3
simulation-distance=3
sync-chunk-writes=false
level-type=minecraft:flat
generate-structures=false
generator-settings={"layers":[{"block":"minecraft:bedrock","height":1},{"block":"minecraft:grass_block","height":1}],"biome":"minecraft:plains"}
""")
    args = "win_args.txt" if WINDOWS else "unix_args.txt"
    if forge_game:
        coord = f"{forge_game}-{nf}"
        shim = f"forge-{coord}-shim.jar"
        if (install / shim).is_file():
            shutil.copyfile(install / shim, folder / shim)
            if forge_game == "1.20.3":
                return ["-jar", shim, "nogui"]
        return [f"@libraries/net/minecraftforge/forge/{coord}/{args}", "nogui"]
    return [f"@libraries/net/neoforged/neoforge/{nf}/{args}", "nogui"]


def command(game, folder, args, *flags):
    # An argument file keeps the complete installed classpath under the Windows limit.
    if args[0].startswith("@") or args[0] == "-jar":
        launch = args
    else:
        (folder / "client.args").write_text("\n".join(json.dumps(arg) for arg in args))
        launch = ["@client.args"]
    # Concurrent clients must not extract to the same LWJGL native or temporary file.
    temp = folder / "tmp"
    (temp / "lwjgl").mkdir(parents=True, exist_ok=True)
    return [java_for(game), "-Xmx2G", "-XX:ActiveProcessorCount=4", f"-Djava.io.tmpdir={temp}",
            f"-Dorg.lwjgl.system.SharedLibraryExtractPath={temp / 'lwjgl'}", *flags, *launch]


def isolated_env(folder):
    env = {k: v for k, v in os.environ.items() if k not in
           ("JAVA_TOOL_OPTIONS", "_JAVA_OPTIONS", "JDK_JAVA_OPTIONS", "CLASSPATH",
            "MODRINTH_TOKEN", "CURSEFORGE_TOKEN", "CURSEFORGE_CORE_API_KEY")}
    env["APPDATA"] = env["XDG_DATA_HOME"] = str(folder / "data")
    return env


def legacy_compile_paths(profile):
    game = profile["anchor"]
    pin = profile["runtimes"][game]
    install = WORK / "installed" / game
    if not (install / "versions").exists():
        raise RuntimeError(f"Run python -B modules/neoforge/prepare.py --games {game} from the repository first")
    _, _, paths = classpath(install, game, pin)
    libs = install / "libraries"
    loader = libs / "net/neoforged/neoforge" / pin
    patched = loader / f"neoforge-{pin}-client.jar"
    mapped, = (libs / "net/minecraft/client").glob("*/*-srg.jar")
    universal = loader / f"neoforge-{pin}-universal.jar"
    return dict.fromkeys([patched, mapped, universal, *paths])


def forge_compile_paths(profile):
    # Forge has shipped official runtime names since 1.20.6. Older client
    # installs use SRG and require ForgeGradle's mappings and renamer.
    game = profile["anchor"]
    if profile["java"] == 17:
        raise ValueError(f"Use ForgeGradle for {game}")
    install = FORGE_WORK / "installed" / game
    if not (install / "versions").exists():
        raise RuntimeError(f"Run python -B modules/neoforge/prepare.py --forge --games {game} first")
    return dict.fromkeys(classpath(install, game, profile["runtimes"][game], True)[2])


if __name__ == "__main__":
    paths = (forge_compile_paths(FORGE_PROFILES[sys.argv[2]]) if sys.argv[1] == "--forge"
             else legacy_compile_paths(PROFILES[sys.argv[1]]))
    for path in paths:
        print(path.resolve(strict=True))
