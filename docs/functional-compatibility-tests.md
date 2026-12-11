# Stable 26.3 / 26.4 compatibility acceptance

These are **candidate** profiles. Passing the headless tests does not promote
them or permit publishing.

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

Use Java 25 and an installed Gradle 9.8.0 for the candidate lanes. The repo's
historical wrapper remains 9.4.0 for older already-published profiles; the
optional executable property is used for nested candidate builds/launches
without changing old wrappers.

```bash
G=/path/to/gradle-9.8.0/bin/gradle
"$G" -Pminecraft_version_profile=26.3 buildAllMods --no-daemon --console=plain
"$G" -Pminecraft_version_profile=26.4 buildAllMods --no-daemon --console=plain
# Requires a permitted GUI or Xvfb environment, not the restricted Dot sandbox.
"$G" -Pminecraft_version_profile=26.4 -Pinventorysort_gradle_executable="$G" smokeTestSelectedClients \
  -Pinventorysort_smoke_profiles=26.3,26.4 -Pinventorysort_smoke_xvfb=true --no-daemon --console=plain
```

Run targeted InvSearch server checks for each exact candidate after packaged
builds:

```bash
"$G" -Pminecraft_version_profile=26.3 -Pinventorysort_gradle_executable="$G" smokeTestInventorySearchServer --no-daemon --console=plain
"$G" -Pminecraft_version_profile=26.4 -Pinventorysort_gradle_executable="$G" smokeTestInventorySearchServer --no-daemon --console=plain
```

Regress the existing 26.2 and snapshot profile adapters and older
publish lane before promoting any candidates, selecting compatible Gradle
versions. The ordinary full local matrix is not a substitute for targeted
functional gameplay tests and should not be run in artifact-heavy GitHub
Actions simply to work around a cloud environment restriction.

## In-game functional acceptance (not yet automated)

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
