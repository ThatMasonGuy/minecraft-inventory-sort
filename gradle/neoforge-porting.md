# NeoForge builds and gameplay verification

Use the repository wrapper and JDK 25 for Gradle. Define
`JAVA_HOME_17_X64`, `JAVA_HOME_21_X64` and `JAVA_HOME_25_X64`. Use
Python 3.11 or newer. The isolated [project](../modules/neoforge/build.gradle)
selects Mojang-mapped vanilla APIs from an anchor and compiles the same
Core and features as Fabric. Loader adapters own the client events, command
bridge, keys, HUD and optional Search channel. The private Core is embedded
via JarJar. The client probe is a separate test-only mod.

## First overlap

The pilot used Minecraft 1.21.1, NeoForge 21.1.268 and Java 21. Use an
accepted test EULA file. The default path below is the disposable server
file from a previous InvSearch server smoke.

```powershell
python -B modules/neoforge/prepare.py --games 1.21.1
.\gradlew.bat -p modules/neoforge build gameplayJar "-Pneo_profile=1.21.1" --no-daemon --console=plain
python -B modules/neoforge/smoke.py 1.21.1 --jobs 2
python -B scripts/gameplay.py --neo-profile 1.21.1 --eula modules/smokelaunch/run/eula.txt
```

See [gameplay checks](../docs/functional-compatibility-tests.md) for the
fixture. On both Fabric and NeoForge the server is the stock Mojang jar.
The first client requests vanilla inventory clicks. A second client verifies
the server state and loads the previous client's saved catalogue. Neither
a matching loader nor InvSearch on the server is required for this test.

## Installed matrix

`prepare.py` installs the pinned runtimes under `build/neo-matrix` and
checks installer SHA-256, client SHA-1, library and asset hashes. It never
targets a player's launcher. The supported OS layouts are x64 Windows and
Linux. The server uses hard links to its own installed libraries on the
same volume. Each test uses a fresh game directory, isolated app data, and
a loopback-only disposable server where applicable.

A candidate build uses `-candidate` in metadata and filenames. Test these
with `smoke.py <profile>`. Use `--games` or `--cases` only for candidate
diagnostics. A full run launches Sort, Search and Catalogue separately,
all three together, and a Search-only dedicated server for each game.
The archived logs must show the correct initializers and fresh pass marker
with a zero exit code. Every staged file and original jar must retain its
SHA-256. Loader discovery, mixin and registration errors block promotion.
The optional recipe-book mixin uses `@Pseudo` on games before the
`AbstractRecipeBookScreen` class exists.

The known NeoForge `vanilla_filter` configuration issue is a separate
login diagnostic. Retain failed logs and use an empty installation control
on the same pin. Do not turn a failed login into a successful gameplay check.
