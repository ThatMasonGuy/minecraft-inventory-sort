"""Read InvSuite compatibility groups from the same manifests as the builds."""
from dataclasses import dataclass
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOADERS = {"fabric": "Fabric", "forge": "Forge", "neoforge": "NeoForge"}


def properties(path):
    lines = (ROOT / path).read_text(encoding="utf-8").splitlines()
    return dict(line.strip().split("=", 1) for line in lines
                if "=" in line and not line.lstrip().startswith(("#", "!")))


def version(name):
    return properties(f"gradle/version-profiles/{name}.properties")


@dataclass(frozen=True)
class Group:
    loader: str
    name: str
    label: str
    anchor: str
    java: int
    runtimes: dict[str, str]
    size_limit: int

    @property
    def key(self):
        return self.name if self.loader == "fabric" else f"{self.loader}-{self.name}"

    @property
    def folder(self):
        return Path(self.loader) / self.label


def groups(loader, candidates=False):
    manifest = properties(f"gradle/loader-profiles/{loader}.properties")
    if loader not in LOADERS or manifest["loader_id"] != loader:
        raise ValueError(f"Unknown loader {loader}")
    supported = manifest["supported_minecraft_version_profiles"].split(",")
    pending = manifest["candidate_minecraft_version_profiles"].split(",")
    if set(supported) & set(pending) - {""}:
        raise ValueError("Supported and candidate profile lists overlap")
    size_limit = int(manifest["public_release_max_jar_size_bytes"])
    if loader != "fabric":
        folder = "modules/neoforge" if loader == "neoforge" else "forge"
        profiles = json.loads((ROOT / folder / "profiles.json").read_bytes())
        if set(filter(None, supported + pending)) != profiles.keys():
            raise ValueError(f"{loader} manifest and profiles disagree")
    for name in filter(None, pending if candidates else supported):
        if loader != "fabric":
            p = profiles[name]
            yield Group(loader, name, name, p["anchor"], p["java"], p["runtimes"], size_limit)
        else:
            p = version(name)
            games = p["modrinth_game_versions"].split(",")
            pins = {game: version(game)["loader_version"] for game in games}
            if len(pins) != len(games):
                raise ValueError(f"Repeated game in {name}")
            yield Group(loader, name, p["profile_id"], p["minecraft_version"],
                        int(p["java_version"]), pins, size_limit)


def supported_groups():
    results = {}
    records = json.loads((ROOT / "gradle/smoke-tests.json").read_bytes())["profiles"]
    for loader in properties("gradle.properties")["supported_minecraft_loaders"].split(","):
        covered = set()
        for group in groups(loader):
            if any(not re.fullmatch(r"[0-9]+(?:\.[0-9]+){1,2}", game) for game in group.runtimes):
                raise ValueError(f"Only stable Minecraft versions can ship in {group.key}")
            if group.key in results or covered.intersection(group.runtimes) or group.anchor not in group.runtimes:
                raise ValueError(f"Duplicate coverage or missing anchor in {group.key}")
            record = records[group.folder.as_posix()]
            rows = record["game_versions"]
            if (record["loader_id"] != loader or record["profile_id"] != group.label
                    or rows.keys() != group.runtimes.keys()
                    or not all(row.get("status") == "pass" and row.get("tested_at") and row.get("method")
                               for row in rows.values())):
                raise ValueError(f"Incomplete smoke history for {group.key}")
            results[group.key] = group
            covered.update(group.runtimes)
    return results


def select(value):
    available = supported_groups()
    if not value.strip():
        return available
    keys = [key.strip() for key in value.split(",")]
    if len(keys) != len(set(keys)) or not set(keys) <= available.keys():
        raise ValueError(f"Use distinct supported profiles from {list(available)}")
    return {key: available[key] for key in keys}
