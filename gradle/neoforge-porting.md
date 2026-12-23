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
.\gradlew.bat -p modules/neoforge build gameplayJar "-Pneo_profile=1.21-1.21.5" --no-daemon --console=plain
python -B modules/neoforge/smoke.py 1.21-1.21.5 --games 1.21.1 --jobs 2
python -B scripts/gameplay.py --neo-profile 1.21-1.21.5 --eula modules/smokelaunch/run/eula.txt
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

## Why these groups exist

Use [profiles.json](../modules/neoforge/profiles.json) for anchors, exact
runtime pins, Java levels and ordered source overrides. The same named
adapter later in the list takes precedence. Keep shared gameplay in its
existing module. The feature dependency orders Core first, but legacy FML
can still construct a feature first, so registration also waits for Core.

| Games | Boundary |
| --- | --- |
| 1.20.2 to 1.20.3 | Java 17, SimpleChannel, old TickEvent and mods.toml |
| 1.20.4 | RegisterPayloadHandlerEvent and the first optional play payload API |
| 1.20.5 to 1.20.6 | Java 21, components, typed codecs, explicit side guard on 20.5 |
| 1.21 to 1.21.5 | ResourceLocation factory and changed server and item APIs |
| 1.21.6 to 1.21.8 | GUI matrix and render changes |
| 1.21.9 to 1.21.10 | Input events and registered key categories |
| 1.21.11 | Identifier and screen rendering changes |
| 26.1 to 26.2 | Java 25 and GUI extraction |
| 26.3 | SDL keyboard and mouse codes |
| 26.4 to 26.4.1 | HUD layer registration, widgets and rendering signatures |

Prepare before building. ModDevGradle handles 1.20.4 onward. The official
1.20.2 installer provides the patched client, mapped Minecraft classes and
loader libraries for the oldest group which lacks Gradle module metadata.
Game dependency ranges enumerate exact versions. Loader ranges admit
updates on each tested line starting at its pin. Smoke servers use Java
network transport to avoid native kqueue initialization on Windows.

## Root task shortcuts

The usual loader selector works without any Loom flags. For a focused
check, choose a group, an exact game and one or more install sets.

~~~powershell
.\gradlew.bat smokeTestSelectedClients "-Pminecraft_loader=neoforge" "-Pinventorysort_smoke_profiles=1.21-1.21.5" "-Pinventorysort_smoke_game_versions=1.21.1" "-Pinventorysort_smoke_install_sets=all-public"
.\gradlew.bat smokeTestInventorySearchServer "-Pminecraft_loader=neoforge" "-Pminecraft_version_profile=1.21-1.21.5" "-Pinventorysort_smoke_game_versions=1.21.1"
~~~

The game filter is checked against the chosen ranges and never narrows
publishValidation. For a release report use scripts/validate.py with a
neoforge-prefixed key. Supported builds go under build/release/neoforge.
The validation tasks also exercise pending groups with candidate suffixes.
Keep pending groups out of modrinth_release_profiles.

## Hosted candidate checks

Dispatch the manual compatibility workflow on the branch under test.

~~~powershell
gh workflow run compatibility-validation.yml --ref <branch> -f minecraft_loader=neoforge -f validation_task=installedNeoForgeMatrix -f minecraft_version_profile=all
~~~

A comma-separated list of group IDs also works. Each worker prepares its
pinned runtimes and builds once, then runs the five installs on every game.
The group containing 1.21.1 also exercises the stock server. Inspect the
report and console logs in Candidate artifacts before recording results.
No store tokens are supplied to this workflow.

## Switching profiles in an existing checkout

A single compileJava task can alternate between several output trees.
A removed inner class from one adapter survived a normal Gradle rebuild
during the migration. The compiler now refreshes the active group's
generated classes when it executes. The jar verifier also rejects
nested types that are absent from their outer class. Never stage a
jar from a previous group's output. If a verified hash changes,
rerun its launcher and gameplay checks.

## Promotion evidence

The [initial matrix](https://github.com/ThatMasonGuy/minecraft-inventory-sort/actions/runs/51204711523)
at 078fc3b passed nine groups and the vanilla reconnect test. The 1.20.5
Search-only client could not load liblwjgl.so with another client running.
Per-launch temporary and native extraction directories were introduced.
The [two-game rerun](https://github.com/ThatMasonGuy/minecraft-inventory-sort/actions/runs/51205831910)
at 8a9f15c passed all ten cases for that group. Both the initial failure
and the later success are intentional parts of the record. All 120 successful
launch logs, pins and reports were checked before enabling the ten groups.
The [candidate hashes](verification/neoforge-candidates.json) document this
experiment. Release jars receive a fresh complete validation.
