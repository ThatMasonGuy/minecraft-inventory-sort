# Forge builds and compatibility

Use [profiles.json](../forge/profiles.json) for the Java runtime, anchor,
shared compatibility sources, Forge overrides, exact games and pins.
[forge.properties](loader-profiles/forge.properties) decides which keys
can ship. The game list comes from the keys in `runtimes`. Never expand
a range label to infer intervening patches.

## Updating for a new stable game

1. Confirm a release in [Mojang's catalog](https://piston-meta.mojang.com/mc/game/version_manifest_v2.json)
   and an actual installer in [Forge's catalog](https://files.minecraftforge.net/net/minecraftforge/forge/).
   Check the [Maven versions](https://maven.minecraftforge.net/net/minecraftforge/forge/maven-metadata.xml)
   and store labels. There are no Forge pins for 1.20.5 or 1.21.2.
2. Keep the previous anchor first. In a working branch, add the pin to
   the nearest compatible group and put the proposed key in the
   candidate list. When extending a group, move the replacement out of
   the supported list during testing. Keep historical release evidence.
   Add pending rows in [smoke-tests.json](smoke-tests.json). Check both
   resource and data versions in the game's version.json. Update
   `pack` and the stable target test in [test_profiles.py](../scripts/test_profiles.py).
3. Run the candidate command below or dispatch the hosted matrix.
   Resolve source or metadata errors before splitting a group. Repeat
   all five installations for each exact game in the changed group.
   A focused launch is useful for debugging and cannot qualify a group.
4. Audit the hosted jobs. Check that the source since each tested commit
   has no changes affecting those jars. Record pins, hashes and run links
   in `gradle/verification`. Promote the key and all its smoke rows
   together. Update compatibility, player notes and the handoff.
5. Run the supported build, then [rehearse both stores](modrinth-publishing.md)
   on the branch. The rehearsal builds release jars and repeats validation.
   Keep [project listing sync](modrinth-project-pages.md) separate.

## Local and hosted commands

Use Python 3.11+, the repository wrapper on Java 25 and the three
`JAVA_HOME_<17|21|25>_X64` toolchain variables. The smoke server requires
an accepted, disposable EULA file. Run commands from the repository root.
For a new group substitute its key. The examples for 1.21.1 use the same
five-game group in both candidate and release modes.

~~~powershell
python -B scripts/validate.py forge-1.21-1.21.5 --candidate --build-only
python -B scripts/validate.py forge-1.21-1.21.5 --candidate --jobs 2 --eula modules/smokelaunch/run/eula.txt
gh workflow run compatibility-validation.yml --ref <branch> -f minecraft_loader=forge -f validation_task=installedForgeMatrix -f minecraft_version_profile=all
python -B scripts/audit_candidates.py forge <run-id>
~~~

The candidate workflow also takes a comma-separated subset of group
names. For a partial run, pass the successful group names after the
run ID, separated by spaces. Candidate jars stay in
`forge/build/<group>/candidates`. Only supported groups can write
`build/release/forge/<group>` through the following commands.

~~~powershell
.\gradlew.bat buildAllMods "-Pminecraft_loader=forge" "-Pminecraft_version_profile=1.21.11"
.\gradlew.bat buildAllVersions "-Pminecraft_loader=forge" --no-daemon --console=plain
.\gradlew.bat smokeTestSelectedClients "-Pminecraft_loader=forge" "-Pinventorysort_smoke_profiles=1.21-1.21.5" "-Pinventorysort_smoke_game_versions=1.21.1" "-Pinventorysort_smoke_install_sets=all-public"
.\gradlew.bat smokeTestInventorySearchServer "-Pminecraft_loader=forge" "-Pminecraft_version_profile=1.21-1.21.5" "-Pinventorysort_smoke_game_versions=1.21.1"
python -B scripts/validate.py forge-1.21-1.21.5 --jobs 2 --eula modules/smokelaunch/run/eula.txt
python -B scripts/artifacts.py forge-1.21-1.21.5 --with-logs
~~~

## Why these groups exist

| Games | Anchor | Runtime JDK | Reason for the boundary |
| --- | --- | ---: | --- |
| 1.20, 1.20.1 | 1.20.1 | 17 | Original SimpleChannel package, string protocol and packet distributor |
| 1.20.2, 1.20.3, 1.20.4 | 1.20.4 | 17 | ChannelBuilder and integer protocol, still SRG |
| 1.20.6 | 1.20.6 | 21 | Components, official runtime names and float GUI timing |
| 1.21, 1.21.1, 1.21.3, 1.21.4, 1.21.5 | 1.21.1 | 21 | DeltaTracker and the earlier Forge event bus |
| 1.21.6, 1.21.7, 1.21.8 | 1.21.8 | 21 | EventBus 7, string key categories and GUI matrix changes |
| 1.21.9, 1.21.10 | 1.21.10 | 21 | KeyMapping.Category with ResourceLocation and new input events |
| 1.21.11 | 1.21.11 | 21 | Identifier replaces ResourceLocation |
| 26.1, 26.1.1, 26.1.2, 26.2, 26.3 | 26.1.2 | 25 | Static ModList and GUI extraction. Read input codes at runtime across GLFW and SDL |
| 26.4, 26.4.1 | 26.4 | 25 | New widget, slot and rendering signatures |

## Build and launcher details

- [The root adapter](native.gradle) dispatches to [validate.py](../scripts/validate.py).
  It runs the official installers in `build/forge-matrix`. Shared Mojang
  assets and libraries live under `build/neo-matrix`. The installed
  launcher and EULA handling are shared with NeoForge. Each test gets
  its own directory. Never use a player's Minecraft folder.
- [The isolated project](../forge/build.gradle) uses ForgeGradle and
  JarJar. On Java 17 targets the renamer converts both the feature
  and nested Core to SRG. The Mixin processor needs an explicit mapping
  for the generic screen invoker. The build reads it from the anchor's
  TSRG file. Keep the CPU cap during cold ForgeGradle decompiles.
- From 1.20.6, the validator compiles against the official installation
  with `-Pforge_installed=true`. Calling the isolated project directly
  without that flag retains the ForgeGradle development path. Choose
  `-Pforge_profile=<group>` and use `-Pforge_release=false` for candidates.
  Later source roots override earlier classes by file name. Keep each
  override narrow and keep the existing shared gameplay code.
- Bytecode and Mixin config target Java 17 through Forge 50 and Java 21
  after that. Minecraft itself still needs the JDK in the table. The
  bundled Mixin versions reject newer compatibility names. The modern
  1.21.9 through 1.21.11 pack descriptor uses the data format as in the
  pilot. Those clients reject the legacy supported_formats field from
  format 65 while the server requires it through 81.
- 49.0.2 needs an explicit library directory and its server shim. Forge
  51.0.33 and 59.0.5 can leave a config watcher alive after a headless
  server stops. Only the disposable InvSearch server test closes those
  watchers on ServerStoppedEvent. A timeout or nonzero exit still fails.
- The 1.21.1 [gameplay probe](../docs/functional-compatibility-tests.md)
  runs on the three real jars and a separate test mod against a vanilla
  server. For 26.x the input assertion checks the actual embedded Core
  against each game's constants. The [smoke guide](smoke-tests.md)
  covers the full release gate and the required logs.
