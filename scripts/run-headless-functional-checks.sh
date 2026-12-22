#!/usr/bin/env bash
# Uses an explicitly supplied complete Minecraft/Fabric classpath made from
# official version-manifest libraries. This does not produce release JARs.
set -euo pipefail
if [[ $# != 2 ]]; then
  echo "Usage: JAVA_HOME=/path/to/jdk25 bash $0 26.3|26.4 /path/to/classpath.txt" >&2
  exit 2
fi
version=$1
case "$version" in 26.3|26.4) ;; *) echo "Only stable 26.3 and 26.4 are covered." >&2; exit 2;; esac
if [[ -z "${JAVA_HOME:-}" || ! -x "$JAVA_HOME/bin/javac" ]]; then
  echo "Provide a Java 25 JDK in JAVA_HOME" >&2; exit 2
fi
JAVA_HOME=$(realpath "$JAVA_HOME")
classpath_file=$(realpath "$2")
repo=$(cd "$(dirname "$0")/.." && pwd)
cd "$repo"
# Test data and process CWD are unique, so neither game data nor actual
# user data can be modified by the test.
mkdir -p "$repo/build"
test_dir=$(mktemp -d "$repo/build/functional-$version.XXXXXXXX")
mkdir "$test_dir/classes" "$test_dir/data" "$test_dir/work"
python3 - "$version" "$test_dir/sources.txt" <<'PY'
from pathlib import Path
import sys
version, output = sys.argv[1:]
profile = dict(line.split("=", 1) for line in Path(f"gradle/version-profiles/{version}.properties").read_text().splitlines() if "=" in line and not line.startswith("#"))
excluded = set(profile.get("excluded_shared_client_sources", "").split(","))
base = Path("src/client/java")
sources = [p for p in base.rglob("*.java") if str(p.relative_to(base)) not in excluded]
compat = Path("src/compat") / profile["compat_group"]
compat_client = compat / "client/java"
overlay = profile.get("compat_overlay_group")
overlay_client = Path("src/compat") / overlay / "client/java" if overlay else None
overrides = {p.relative_to(overlay_client) for p in overlay_client.rglob("*.java")} if overlay_client else set()
sources += [p for p in compat_client.rglob("*.java") if p.relative_to(compat_client) not in overrides]
if overlay_client:
    sources += list(overlay_client.rglob("*.java"))
sources += list((compat / "inventorysearch/main/java").rglob("*.java"))
for module in Path("modules").glob("inventory*"):
    for side in ("main", "client"):
        sources += list((module / "src" / side / "java").rglob("*.java"))
sources = [p for p in sources if not {"forge", "neoforge"}.intersection(p.parts)]
sources += list(Path("tests/functional").rglob("*.java"))
# Quote spaces so javac's @argfile parser can handle Windows-style folders
# when invoked from a compatible shell.
Path(output).write_text("\n".join('"' + str(p.resolve()).replace("\\", "\\\\").replace('"', '\\"') + '"' for p in sources) + "\n")
PY
cp=$(cat "$classpath_file")
"$JAVA_HOME/bin/javac" -proc:none -encoding UTF-8 --release 25 -cp "$cp" -d "$test_dir/classes" "@$test_dir/sources.txt"
(
  cd "$test_dir/work"
  XDG_DATA_HOME="$test_dir/data" "$JAVA_HOME/bin/java" -Xmx1G -Dinventorysort.isolatedFunctionalTest=true \
    -cp "$test_dir/classes:$cp" tempeststudios.inventorysort.InventoryFunctionalChecks
)
echo "Functional test data: $test_dir"
