"""Verify the packaged InvSuite jars, including the private nested Core, on both CI tiers."""
import hashlib
import io
import json
import sys
import tomllib
import zipfile

from profiles import ROOT, LOADERS, properties, version, supported_groups

sys.path.insert(0, str(ROOT / "modules/neoforge"))
from smoke import FEATURES, SETS, check_log

DESCRIPTORS = {"fabric.mod.json", "META-INF/mods.toml", "META-INF/neoforge.mods.toml"}


def forge_range(pins):
    # Forge 49 serves both 1.20.3 and 1.20.4. Repeating that major
    # would produce overlapping Maven intervals. Keep each major's floor.
    floors = {}
    for pin in pins:
        major = int(pin.split(".")[0])
        floors.setdefault(major, pin)
    return ",".join(f"[{pin},{major + 1})" for major, pin in floors.items())


def bytecode(group):
    if group.loader != "forge":
        return group.java
    # Forge 50 still ships Mixin 0.8.5. Later pins use 0.8.7.
    return 17 if int(group.runtimes[group.anchor].split(".")[0]) <= 50 else 21


def neo_range(pins):
    intervals = []
    for pin in pins:
        parts = pin.split(".")[:-1]
        parts[-1] = str(int(parts[-1]) + 1)
        line = ".".join(parts)
        upper = next((p for p in pins if p.startswith(line + ".0-")), line)
        intervals.append(f"[{pin},{upper})")
    return ",".join(intervals)


def check_descriptor(group, name, jar, release, nested):
    mod = "inventorysort_core" if name == "core" else "inventory" + name
    mixins = [] if name == "catalogue" else [mod.replace("_", "-") + ".mixins.json"]
    icon = "assets/inventory-sort/" + ("icon.png" if name == "core" else f"inv{name}.jpg")
    files = set(jar.namelist())
    legacy = group.java == 17
    loader = group.loader
    if loader == "fabric":
        descriptor = "fabric.mod.json"
        data = json.loads(jar.read(descriptor))
        p = version(group.name)
        expected = {"minecraft": p["minecraft_dependency"], "java": f">={group.java}",
                    "fabricloader": ">=" + p["loader_version"], "fabric-api": "*"}
        if nested:
            expected["inventorysort_core"] = ">=" + release
        if (data["id"] != mod or data["version"] != release or data["depends"] != expected
                or data["environment"] != ("*" if name in ("core", "search") else "client")
                or data.get("mixins", []) != mixins or data["icon"] != icon
                or data.get("jars", []) != ([{"file": nested}] if nested else [])):
            raise ValueError(f"Inconsistent Fabric metadata for {mod}")
        for entries in data["entrypoints"].values():
            for entry in entries:
                if entry.replace(".", "/") + ".class" not in files:
                    raise ValueError(f"Missing entrypoint {entry}")
    else:
        descriptor = "META-INF/" + ("neoforge." if loader == "neoforge" and not legacy else "") + "mods.toml"
        data = tomllib.loads(jar.read(descriptor).decode())
        [info] = data["mods"]
        pins = group.runtimes.values()
        expected = {"minecraft": ",".join(f"[{game}]" for game in group.runtimes),
                    loader: neo_range(pins) if loader == "neoforge" else forge_range(pins)}
        if loader == "forge":
            floor = next(iter(pins)).split(".")[0]
            if data["loaderVersion"] != f"[{floor},)":
                raise ValueError(f"Incorrect FML floor for {mod}")
            manifest = jar.read("META-INF/MANIFEST.MF").decode().splitlines()
            if any(f"MixinConfigs: {config}" not in manifest for config in mixins):
                raise ValueError(f"Missing Forge mixin declaration in {mod}")
        if nested:
            expected["inventorysort_core"] = f"[{release},)"
            [entry] = json.loads(jar.read("META-INF/jarjar/metadata.json"))["jars"]
            if (entry["path"] != nested or entry["version"]["artifactVersion"] != release
                    or entry["version"]["range"] != f"[{release},)"
                    or entry["identifier"]["group"] != properties("gradle.properties")["maven_group"]
                    or entry["identifier"]["artifact"] != ("core" if loader == "forge" else "inventory-sort-core")):
                raise ValueError(f"Wrong JarJar reference for {mod}")
        deps = data["dependencies"][mod]
        if (info["modId"] != mod or info["version"] != release or data["modLoader"] != "javafml"
                or info.get("logoFile", icon) != icon or ((legacy or loader == "forge") and "pack.mcmeta" not in files)
                or [m["config"] for m in data.get("mixins", [])] != mixins
                or {d["modId"]: d["versionRange"] for d in deps} != expected
                or any(d["side"] != ("BOTH" if name == "search" else "CLIENT") or
                       not (d.get("mandatory") is True or d.get("type") == "required") for d in deps)):
            raise ValueError(f"Inconsistent {loader} metadata for {mod}")
    if (files & DESCRIPTORS != {descriptor} or icon not in files
            or {f for f in files if f.endswith(".jar")} != ({nested} if nested else set())
            or {f for f in files if f.endswith(".mixins.json")} != set(mixins)):
        raise ValueError(f"Unexpected contents in {mod}")
    for config in mixins:
        m = json.loads(jar.read(config))
        if not m["required"] or m["compatibilityLevel"] != f"JAVA_{bytecode(group)}" or not m["client"]:
            raise ValueError(f"Incorrect mixin level for {config}")
        if loader == "forge" and legacy:
            refmap = config.replace(".mixins.", ".refmap.")
            if m.get("refmap") != refmap or not json.loads(jar.read(refmap))["data"]["searge"]:
                raise ValueError(f"Missing SRG refmap for {config}")
        for cls in m["client"]:
            if m["package"].replace(".", "/") + "/" + cls + ".class" not in files:
                raise ValueError(f"Missing mixin {cls}")


def check_nested_classes(jar, classes):
    # Java 17+ emits a NestMembers entry in the outer class for each nested type.
    # Old class files left after moving a record to another adapter must not ship.
    for path in classes:
        if "$" in path:
            outer = path.split("$", 1)[0] + ".class"
            if outer not in classes or path.removesuffix(".class").encode() not in jar.read(outer):
                raise ValueError(f"Unexpected nested class without its declaring host: {path}")


def inspect_jar(group, name, blob, release):
    nested = None
    if name != "core":
        folder = "jars" if group.loader == "fabric" else "jarjar"
        nested = f"META-INF/{folder}/inventory-sort-core-{release}.jar"
    with zipfile.ZipFile(io.BytesIO(blob)) as jar:
        files = jar.namelist()
        if len(set(files)) != len(files) or jar.testzip() is not None:
            raise ValueError("Duplicate or damaged archive entries")
        check_descriptor(group, name, jar, release, nested)
        classes = [f for f in files if f.endswith(".class")]
        check_nested_classes(jar, classes)
        if not any(f"/platform/{group.loader}/" in f for f in classes):
            raise ValueError(f"Missing {group.loader} adapter in {name}")
        allowed = (f"tempeststudios/inventorysort/{name}/", f"tempeststudios/inventorysort/compat/{name}/")
        if name == "core":
            allowed += ("tempeststudios/inventorysort/api/",)
        for path in classes:
            if (int.from_bytes(jar.read(path)[6:8], "big") != bytecode(group) + 44
                    or any(f"/platform/{other}/" in path for other in LOADERS if other != group.loader)
                    or "gameplay" in path.lower() or "smokelaunch" in path.lower()
                    or not path.startswith(allowed)):
                raise ValueError(f"Foreign class or wrong Java level in {name}: {path}")
        if nested:
            core = jar.read(nested)
            inspect_jar(group, "core", core, release)
            return hashlib.sha256(core).hexdigest()


def suite(group, root, release):
    return inspect_suite(group, root / "release" / group.folder, release)


def inspect_suite(group, folder, release):
    files = {name: folder / f"inventory-{name}-{release}.jar" for name in FEATURES}
    if set(folder.glob("*.jar")) != set(files.values()):
        raise ValueError(f"Expected exactly three feature jars under {folder}")
    cores = set()
    blobs = {}
    for name, path in files.items():
        blob = path.read_bytes()
        if len(blob) > group.size_limit:
            raise ValueError(f"Size limit exceeded for {path}")
        cores.add(inspect_jar(group, name, blob, release))
        blobs[name] = blob
    if len(cores) != 1:
        raise ValueError("Different Core jars across the suite")
    return blobs


def sha256(blobs):
    return {name: hashlib.sha256(blob).hexdigest() for name, blob in blobs.items()}


def report_row(game, pin, case, hashes):
    return {"game": game, "pin": pin, "case": case, "sha256": {k: hashes[k] for k in SETS[case]},
            "log": f"{game}-{case}.log"}


def matches_server(text, game):
    return any(line.rstrip().endswith("Starting minecraft server version " + game)
               for line in text.splitlines()) and "Stopping server" in text


def verify_gameplay(folder, hashes, release):
    expected = {f"inventory-{name}-{release}.jar": digest for name, digest in hashes.items()}
    if json.loads((folder / "sha256.json").read_bytes()) != expected:
        raise ValueError(f"Gameplay used different jars in {folder}")
    server = (folder / "server.log").read_text(errors="replace")
    if (server.count("InvSuiteTest joined the game") != 2 or server.count("InvSuiteTest left the game") != 2
            or not matches_server(server, "1.21.1")):
        raise ValueError(f"Missing vanilla joins or shutdown in {folder}")
    for reconnect in ("false", "true"):
        client = (folder / f"client-{reconnect}.log").read_text(errors="replace")
        if f"INVSUITE_GAMEPLAY_PASS reconnect={reconnect} hotbar=1 logs=4 stone=5" not in client:
            raise ValueError(f"Missing gameplay result for reconnect={reconnect} in {folder}")


def verified(group, root, release):
    blobs = suite(group, root, release)
    hashes = sha256(blobs)
    logs = root / "smoke-logs" / group.folder
    if "1.21.1" in group.runtimes:
        verify_gameplay(logs / "gameplay", hashes, release)
    verify_launches(group, logs, hashes)
    return blobs


def verify_launches(group, logs, hashes, installed=False):
    rows = [report_row(game, pin, case, hashes) for game, pin in group.runtimes.items() for case in SETS]
    if json.loads((logs / "report.json").read_bytes()) != rows:
        raise ValueError(f"Incomplete or stale smoke evidence for {group.key}")
    for row in rows:
        case, game, pin = row["case"], row["game"], row["pin"]
        log = logs / game / case / "console.log" if installed else logs / row["log"]
        text = log.read_text(errors="replace")
        if (not check_log(text, case)
                or (group.loader == "fabric" and f"Loading Minecraft {game} with Fabric Loader {pin}" not in text)
                or (group.loader != "fabric" and pin not in text)
                or (case != "server" and f"minecraftProfile={game} releaseProfile={group.label} installSet={case}" not in text)
                or (case == "server" and not matches_server(text, game))):
            raise ValueError(f"Missing exact launch markers for {group.key} {game} {case}")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", choices=supported_groups())
    parser.add_argument("--with-logs", action="store_true")
    args = parser.parse_args()
    inspect = verified if args.with_logs else suite
    print(sha256(inspect(supported_groups()[args.profile], ROOT / "build", properties("gradle.properties")["mod_version"])))
