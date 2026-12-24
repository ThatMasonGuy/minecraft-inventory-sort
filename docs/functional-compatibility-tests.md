# Functional compatibility tests

For the complete native checks see [Forge](../gradle/forge-porting.md#test-locally)
and [NeoForge](../gradle/neoforge-porting.md). The first two sections
exercise shared behavior through the Fabric classpath.

## Stable 26.3 and 26.4 compatibility acceptance

Use the repository wrapper on JDK 25 for the headless assertions. Gradle supplies
the selected Minecraft classpath and creates a fresh data directory for each run.

```powershell
.\gradlew.bat functionalChecks "-Pminecraft_version_profile=26.3" --no-daemon --console=plain
.\gradlew.bat functionalChecks "-Pminecraft_version_profile=26.4" --no-daemon --console=plain
```

## Headless feature checks

Use Java 25 and a complete local classpath for the selected Minecraft release
(official client and version-manifest library JARs with SHA-1 checked, plus the
profile's matching Fabric Loader, Fabric API modules and dependencies). Supply
the absolute, colon-separated classpath in a text file. The script compiles the
suite's actual source and relevant compatibility overlays and runs a separate
test without opening a window.

```bash
JAVA_HOME=/path/to/jdk25 bash scripts/run-headless-functional-checks.sh 26.3 /path/to/classpath-26.3.txt
JAVA_HOME=/path/to/jdk25 bash scripts/run-headless-functional-checks.sh 26.4 /path/to/classpath-26.4.txt
```

The checks bootstrap Minecraft's registries and their data components, assert
SDL keyboard/button mappings, run real InvSort layout planning, assert pickup,
quick-move and hotbar dispatch through a recording invoker, replace actual
InvSearch snapshots with component variants, and verify InvCatalogue counts
when a chest is re-recorded. They write to a temporary Linux XDG data directory
inside `build/`; they do not modify a player's saves or data. Annotation
processing is disabled in this standalone check, so this does not demonstrate
Mixin application, packaged mod metadata, standalone install, render/input,
network synchronization or live sorting success.

## Gradle release packaging and existing smoke launch gate

Use the checked-in wrapper with JDK 25. See [smoke tests](../gradle/smoke-tests.md)
for the four client installs and optional InvSearch server. A successful
headless test alone never promotes a new profile.

## Packaged Forge 26.x input

The complete Forge launcher matrix also checks Enter, Backspace,
right-click and keyboard mode on each 26.x runtime before starting the
installed game. The runner extracts the actual embedded Core and runs
[CheckInput.java](../tests/forge/CheckInput.java) in Java source-file mode against that
version's stock client and libraries. Compiling the assertion each time
makes the expected constants come from the exact game. The mod must
read the correct values with one unchanged jar on both GLFW and SDL.
The subsequent launches use the Forge installation and all feature jars.

## Packaged Fabric, Forge and NeoForge gameplay on a vanilla server

Use Java 25 to run Gradle and set `JAVA_HOME_21_X64` to JDK 21.
From the repository root, supply an already accepted disposable EULA file.
For Fabric, run the following pair.

```powershell
.\gradlew.bat buildAllMods "-Pminecraft_version_profile=1.21-1.21.5" --no-daemon --console=plain
python -B scripts/gameplay.py --eula modules/smokelaunch/run/eula.txt
```

The [Forge](../gradle/forge-porting.md) and [NeoForge](../gradle/neoforge-porting.md)
drivers use the same actions with their own client tick events.
This is the supported Forge equivalent of the hosted gameplay diagnostic.

~~~powershell
python -B scripts/validate.py forge-1.21-1.21.5 --build-only
.\gradlew.bat -p forge gameplayJar "-Pforge_profile=1.21-1.21.5" "-Pforge_installed=true" --console=plain
python -B scripts/gameplay.py --forge-profile 1.21-1.21.5 --release --eula modules/smokelaunch/run/eula.txt --evidence build/vanilla-proof
~~~

The [Forge example run](https://github.com/ThatMasonGuy/minecraft-inventory-sort/actions/runs/51486179637)
passed first join and reconnect at `97ead2c`. All three recorded SHA-256
values matched `forge-1.21-1.21.5` in the [3.6.0 file index](../gradle/verification/3.6.0-release.json).
For complete [release evidence](../gradle/smoke-tests.md) use the
validator without `--build-only`.
All three 1.21.1 workers exercise gameplay first, then run the four client
installs and one dedicated Search server for each game in the group.
The Python runner passes the ephemeral address and test phase in the
test process environment. The client verifies its actual connected
socket against 127.0.0.1 and that exact port before changing inventory.

The test downloads the official 1.21.1 server with Mojang manifest hashes,
binds to loopback and allowlists only the offline test account. It stages
the three packaged jars and a separate client probe. The server seeds a
diamond in the hotbar and two stone stacks separated by gaps and four logs.
The client opens a real survival inventory, calls the same sort operation
as the button, checks the protected diamond, compacted order, merged stone,
empty cursor, Search count and deduplicated Catalogue. A second client JVM
must see the server's saved inventory and read the same catalogue back.
Logs and the disposable world stay under `build/gameplay-*`. The probe
is outside the public source sets. This test supplies the action directly.
Manual mouse input and layout review remain separate.

## Focused hosted check

For a quick Linux reproduction dispatch the same 1.21.1 test alone.
The task uses the selected loader's 1.21.1 group and ignores the profile
and smoke filters. It supports all three loaders. The job uses the
three release jars, two client processes, one stock server and no store
credentials. Download gameplay-<loader>-<attempt> for the evidence.
A passing diagnostic cannot substitute for a complete release worker.

On the pushed branch under test, use `forge` as shown or substitute
`fabric` or `neoforge` to exercise that loader.

~~~powershell
$branch = git branch --show-current
gh workflow run compatibility-validation.yml --ref "$branch" -f validation_task=vanillaGameplay -f minecraft_loader=forge
~~~

## Additional in-game acceptance

Create a disposable, seeded creative/survival test world and use the exact
packaged candidate JARs. Test each feature alone, then all three together:

- InvSort: place mixed stackable/unstackable items and empty gaps into a chest,
  with some protected and assigned slots; click Sort; verify the actual chest
  and player inventory slot lists, totals, no item loss/duplication, protected
  hotbar and reserved item placement. Verify shift-click transfer directions,
  right-click opens rules screen, drag/scroll, Ctrl/Shift selections and
  hotbar swap. In 26.4 verify the new slot widgets and keyboard navigation
  coexist, with recipe-book open/closed.
- InvSearch: open chest A, chest B, double chest and player inventory; query
  regular names, `:wood`, and a named component variant. Change contents,
  reopen the chest, verify exact location totals and removed items. Restart the
  client and verify saved data and server/world scope. Verify optional server
  profile payload on a local Fabric server.
- InvCatalogue: start a session including inventory, open two chests, reopen
  one with changed counts, stop and verify saved JSON/TXT reports and correct
  deduplicated totals, then select the report from the report browser.
- Both versions: resize UI, open/close recipes, check mouse and keyboard focus
  and route click input through actual vanilla screens, not only mock
  invokers. Compare server-authoritative inventory against client display
  following every operation.

For automation, use a test-only client harness with a deterministic fixture
world, perform actions from the client tick loop and assert both menu contents
and authoritative integrated/local server inventories after packet
synchronization. Keep it out of public mod JARs. Do not log a pass merely when
the client arrives at the title screen or when a private method returns an
expected layout.

## Verified in restricted cloud (2026-12-11)

Both stable targets compiled all selected Java source using official Minecraft
and Fabric classpaths, and logged `INVENTORYSORT_FUNCTIONAL_TEST_PASS`.
The official Gradle/Loom task did not run: its current-platform initialization
attempts to create an AF_UNIX socket, which the execution environment denies.
Native graphical runtime tests were also unavailable. No release artifacts
were produced, published, or marked smoke-passed.
