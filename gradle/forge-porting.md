# Forge builds and compatibility

Start here to maintain InvSuite. For a different project use
[Port another mod to Forge](../docs/forge-for-other-mods.md) and its
[Codex prompt](../docs/next-mod-forge.md). The [3.6.0 release](verification/3.6.0-release.md)
shipped nine Forge groups per mod across 24 exact stable games. A group
builds three public jars once, then tests those same files on every pin.

## Set up a checkout

Run PowerShell from the repository root. Use Git, Python 3.11+ available
as `python`, the [Gradle wrapper](wrapper/gradle-wrapper.properties) and
64-bit JDKs 17, 21 and 25. Use a GitHub CLI login for hosted runs and
downloads. Local builds need no store credentials. Point each environment
variable below at the corresponding JDK root, one level above `bin`.
If `JAVA_HOME` already points at JDK 21 you can first run
`$env:JAVA_HOME_21_X64 = $env:JAVA_HOME`. These changes last for this shell.

~~~powershell
python -c "import sys, tomllib; assert sys.version_info >= (3, 11); print(sys.executable)"
foreach ($jdk in 17, 21, 25) {
    $jdkHome = [Environment]::GetEnvironmentVariable("JAVA_HOME_${jdk}_X64")
    if (!$jdkHome) { throw "Set the JDK $jdk home first" }
    & (Join-Path $jdkHome 'bin/javac.exe') -version
    if ($LASTEXITCODE) { throw "Check the JDK $jdk installation" }
}
$env:JAVA_HOME = $env:JAVA_HOME_25_X64
.\gradlew.bat --version
.\gradlew.bat printVersionProfile verifyLoaderProfiles "-Pminecraft_loader=forge" "-Pminecraft_version_profile=1.21-1.21.5" --no-daemon --console=plain
~~~

Check the three compiler versions, the wrapper JVM (25 for the full
matrix), then `Forge 1.21-1.21.5 on Java 21, anchor 1.21.1` and five
pins. This checks the manifests and existing history. It launches no game.
On Linux use `./gradlew` and ensure `python` also resolves to Python 3.11+
for the Gradle subprocesses. See [the runner setup](../.github/actions/installed-runtime/action.yml)
for JDKs, Xvfb, Mesa and SDL. Client tests need a display. For server and
gameplay tests use an accepted disposable server EULA file. The default
is `modules/smokelaunch/run/eula.txt`. Keep player instances and saves
outside the test directories. The server stages libraries with hard links.
Use a checkout on a filesystem that supports them.

## Pick the right identifier

| Where | Example | Meaning |
| --- | --- | --- |
| [Forge JSON](../forge/profiles.json), [loader manifest](loader-profiles/forge.properties), root `minecraft_version_profile`, hosted `installedForgeMatrix` | `1.21-1.21.5` | Whole group |
| `validate.py`, `artifacts.py`, publish workflow `release_profiles` | `forge-1.21-1.21.5` | Loader plus group |
| [Smoke history](smoke-tests.json), release and proof subdirectories | `forge/1.21-1.21.5` | Loader and group as path |
| `inventorysort_smoke_game_versions` | `1.21.1` | Exact game within the group |
| Installer | `1.21.1-52.1.22` | Exact game plus pinned Forge build |

The Forge group `26.1-26.3` uses shared sources called `26.x`.
`26.x` is a Fabric build key here. A label never fills gaps in the game list.

## Build and inspect

~~~powershell
python -B -m unittest discover -s scripts
.\gradlew.bat buildAllMods "-Pminecraft_loader=forge" "-Pminecraft_version_profile=1.21.11" --no-daemon --console=plain
python -B scripts/artifacts.py forge-1.21.11
~~~

Expect hashes for `sort`, `search` and `catalogue` under
`build/release/forge/1.21.11`. Each jar carries the same embedded Core.
To build all supported Forge groups, use the following command.

~~~powershell
.\gradlew.bat buildAllVersions "-Pminecraft_loader=forge" --no-daemon --console=plain
~~~

For a new or existing group, isolate experimental builds with `--candidate`.
These examples exercise SRG and official runtime names respectively.
The first run may download tools and game files even with `--build-only`.

~~~powershell
python -B scripts/validate.py forge-1.20-1.20.1 --candidate --build-only
python -B scripts/validate.py forge-1.21-1.21.5 --candidate --build-only
~~~

Check `forge/build/<group>/candidates` for three `-candidate.jar` files.
Build-only checks include recursive package inspection. They establish
no runtime support.

## Test locally

For a quick reproduction on a **supported** group, run the appropriate
client or server command. The client uses `inventorysort_smoke_profiles`.
The server uses `minecraft_version_profile`. Both accept exact game filters.

~~~powershell
.\gradlew.bat smokeTestSelectedClients "-Pminecraft_loader=forge" "-Pinventorysort_smoke_profiles=1.21-1.21.5" "-Pinventorysort_smoke_game_versions=1.21.1" "-Pinventorysort_smoke_install_sets=all-public"
.\gradlew.bat smokeTestInventorySearchServer "-Pminecraft_loader=forge" "-Pminecraft_version_profile=1.21-1.21.5" "-Pinventorysort_smoke_game_versions=1.21.1"
~~~

For a **complete group**, choose candidate or supported mode. Prefer
hosted jobs for multiple groups. Avoid simultaneous builds of the same
group in one checkout.

~~~powershell
python -B scripts/validate.py forge-1.21-1.21.5 --candidate --jobs 2 --eula modules/smokelaunch/run/eula.txt
~~~

~~~powershell
python -B scripts/validate.py forge-1.21-1.21.5 --jobs 2 --eula modules/smokelaunch/run/eula.txt
python -B scripts/artifacts.py forge-1.21-1.21.5 --with-logs
~~~

Expect 25 launches, five per game, plus first join and reconnect on
vanilla 1.21.1. The installed launcher prints its `build/forge-matrix/smoke-*`
directory. Look there for `report.json` and `<game>/<case>/console.log`.
Candidate gameplay logs live in `build/candidate-logs/forge/<group>/gameplay`.
Only full supported validation collects the release evidence under
`build/smoke-logs/forge/<group>`. Check `--with-logs` before rebuilding
or replacing any jar. See [what the tests prove](smoke-tests.md).

## Test and audit on GitHub

Use an already pushed branch of this repository. Confirm the remote
and commit before dispatch. This [compatibility workflow](../.github/workflows/compatibility-validation.yml)
has no store step. `installedForgeMatrix` selects Forge and builds isolated
candidates even for supported groups. Choose one key, comma-separated
keys without spaces or `all`. The default selection is only `1.21.11`.

~~~powershell
$branch = git branch --show-current
git status -sb
gh repo view --json nameWithOwner
gh workflow run compatibility-validation.yml --ref "$branch" -f minecraft_loader=forge -f validation_task=installedForgeMatrix -f "minecraft_version_profile=1.21-1.21.5,26.1-26.3"
~~~

Use the numeric ID from the dispatch URL. Check the run SHA and branch.
Fetch the tested commit locally if needed. The audit takes **space-separated**
keys. Omit them only to audit every group on the loader.

~~~powershell
$runId = Read-Host 'Compatibility run ID'
gh run view $runId --json headBranch,headSha,url,status,conclusion
gh run watch $runId --exit-status
python -B scripts/audit_candidates.py forge $runId 1.21-1.21.5 26.1-26.3
~~~

Expect two verified groups of 25 launches. The audit also checks the
1.21.1 gameplay pair. The complete 26.x launcher checks the packaged
[input constants](../docs/functional-compatibility-tests.md#packaged-forge-26x-input)
before launch. Review `build/candidate-audits/forge-<id>-<attempt>.json`
and preserve the evidence before artifacts expire. The audit compares
profile data with the run commit. Review later source, build and test
changes separately and repeat affected groups.

The [worked run](https://github.com/ThatMasonGuy/minecraft-inventory-sort/actions/runs/51484926365)
and its [audit output](verification/forge-example-audit.json) show the
exact result for those two keys at `97ead2c`. These six candidate hashes
belong to this exercise. Use the [release index](verification/3.6.0-release.json)
to identify shipped files.

## Updating for a new stable game

1. Confirm `type=release` in [Mojang's catalog](https://piston-meta.mojang.com/mc/game/version_manifest_v2.json).
   Check the [Forge downloads](https://files.minecraftforge.net/net/minecraftforge/forge/),
   [Maven metadata](https://maven.minecraftforge.net/net/minecraftforge/forge/maven-metadata.xml),
   the exact installer and both store labels. See [3.6.0 exclusions](../COMPATIBILITY.md#forge-groups).
2. On a working branch, try the nearest group's **existing anchor**.
   Keep `runtimes` in game order. Update the key if coverage changes its
   endpoints. Follow the [worked example](../docs/forge-for-other-mods.md#one-group-from-source-to-jar)
   for `java`, `compat`, `sources`, dependency ranges and `pack`. Read
   both resource and data formats from each game's `version.json`.
3. Move the proposed group to `candidate_minecraft_version_profiles` in
   [forge.properties](loader-profiles/forge.properties). Remove its superseded
   entry on the branch. Keep historical evidence in [verification](verification/).
   Register pending rows in [smoke-tests.json](smoke-tests.json) for the
   whole proposed group. Update [the exact release test](../scripts/test_profiles.py)
   if the expected stable set changes. It counts supported and candidate
   games together, compares against Fabric minus known gaps and reads Java
   from each exact Fabric file. Check any fixed group keys in CI and tests,
   including the 1.21.1 probe and default 1.21.11 build.
4. Build, run and audit every pin as above. Fix packaging and adapters first.
   Split only when one jar cannot cross a demonstrated boundary. Record
   pins, run links, commit, hashes and split reasons as in [the candidate record](verification/forge-candidates.json).
5. Promote the key and all rows together. Each passing row needs `status`,
   `tested_at` and `method`. Record the pin and evidence in `notes`.
   [profiles.py](../scripts/profiles.py) checks coverage, anchors and
   supported history. Only supported keys enter store plans.
6. Rebuild all affected loaders, update compatibility, player notes and the
   handoff, then [rehearse both stores](modrinth-publishing.md#rehearse)
   on the branch. Validate the fresh release bytes and review the plans.
   Keep [listing synchronization](modrinth-project-pages.md) separate.
   Live writes and merging need explicit authorization.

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

- [Root settings](../settings.gradle) route Forge to [native.gradle](native.gradle)
  before Loom configuration. The focused compatibility job also passes
  `loom.platform`, which the native driver ignores. Use `minecraft_loader`
  to select Forge. [validate.py](../scripts/validate.py) drives
  [the isolated build](../forge/build.gradle). The validator supplies
  `-p forge`, `-Pforge_profile=<group>`, `-Pforge_release=false` for candidates
  and `-Pforge_installed=true`. Direct Gradle calls default to release
  mode and the ForgeGradle development path. Use the validator to reproduce CI.
- [prepare.py](../modules/neoforge/prepare.py) uses `--forge` for official
  installations under `build/forge-matrix/installed/<game>`. Mojang
  assets and libraries are shared in `build/neo-matrix`. [installed.py](../modules/neoforge/installed.py)
  builds the classpath and server arguments. [smoke.py](../modules/neoforge/smoke.py)
  copies the selected jars into a fresh instance per case. It checks hashes,
  pass markers and exit status with a 240-second limit per installed process.
- For Java 17 runtimes use ForgeGradle, the Mixin processor and the renamer.
  Both the feature and nested Core must reach SRG. The generic screen invoker
  needs a mapping from the anchor's TSRG. Keep the validator's CPU and
  worker caps for cold decompiles. From 1.20.6 the validator compiles
  against the installed anchor using official names. See [implementation examples](../docs/forge-for-other-mods.md#choose-the-build-path).
- Forge 50 runs Minecraft on Java 21 with Java 17 bytecode and Mixin level.
  Later pins here use Java 21 bytecode even on Java 25. Match the bundled
  Mixin. Check both [Gradle](../forge/build.gradle) and [artifact inspection](../scripts/artifacts.py)
  when changing these boundaries. For 1.21.9 through 1.21.11 the pack
  descriptor uses the data format. Those clients reject the legacy
  `supported_formats` field from format 65 while the server requires it
  through 81.

## Diagnose a failure

| Symptom | First thing to check |
| --- | --- |
| Unknown group, missing pin or unexpected Fabric tasks | Check the identifier table and loader switch, plus both manifest lists. Use the JSON key for native builds. |
| Missing installed anchor | From the root run `python -B modules/neoforge/prepare.py --forge --games 1.21.1` for that example. Check installer logs under the game directory and the JDK selected for it. |
| 1.20.3 reaches the installer but fails to launch | Forge 49.0.2 has a special version ID, explicit client library directory and server shim. Compare `forge_id`, `client_args` and `server_args` in the installed launcher. |
| Mixin or missing method on an older game | Inspect the final jar and embedded jar, refmap, class target and selected overlay. A successful development run can hide runtime mapping errors. |
| Server logs a pass but never exits | Check the full console log. On 51.0.33 and 59.0.5 the disposable Search server test closes a lingering config watcher on server stop. A timeout or nonzero exit still fails. |
| Evidence rejected | Compare the run attempt, key, report rows, pins, log markers and jar hashes. Retest the whole affected group if the jar changed. Never combine logs from separate builds. |
