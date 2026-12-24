# Smoke Test Matrix

## Release gate for 3.6.0

Run from the repository root with Python 3.11+, Gradle on Java 25 and
JAVA_HOME_17_X64, JAVA_HOME_21_X64 and JAVA_HOME_25_X64 defined. Provide an
accepted disposable server EULA for installed and gameplay tests.
The full set covers 74 loader/game pairs with 370 launches, plus three
stock-server gameplay pairs. The Forge 26.x groups also run the
[packaged input check](../docs/functional-compatibility-tests.md#packaged-forge-26x-input).

~~~powershell
python -B scripts/validate.py 26.4-26.4.1
python -B scripts/validate.py forge-1.21.11
python -B scripts/artifacts.py forge-1.21.11 --with-logs
python -B scripts/validate.py neoforge-1.21.11 --jobs 2 --eula modules/smokelaunch/run/eula.txt
python -B scripts/artifacts.py neoforge-1.21.11 --with-logs
~~~

The release worker compiles one anchor and checks the nested Core,
loader-specific classes, exact metadata, mixin classes, bytecode and
three public files. Every game gets Sort, Search, Catalogue, the combined
client and a dedicated Search server. The three groups covering 1.21.1
also run the vanilla gameplay and reconnect test. The report in
build/smoke-logs/<loader>/<group> binds the expected games, loader pins,
installation sets and logs to the staged SHA-256. A build alone or a
filtered diagnostic does not produce a complete report. Run with
--build-only to check packaging. For candidate runtimes follow
[the Forge guide](forge-porting.md) or [the NeoForge guide](neoforge-porting.md). Run Fabric launchers serially in one
checkout. Loom shares a launch configuration even across exact runtime
profiles. For parallel runs use isolated checkouts like the workflow.

For each group containing 1.21.1, the gameplay subdirectory includes the
stock server log, both client logs and sha256.json. The validator and
publisher recheck both joins, both pass results, the server shutdown
and the three tested feature hashes. Missing evidence stops delivery.


## Auditing installed candidate jobs

Run the compatibility validation workflow with installedForgeMatrix or
installedNeoForgeMatrix. Set minecraft_version_profile to all or to
comma-separated native group keys. For a pull request, select its branch.
After the jobs finish, use the same checkout with GitHub CLI access.
See [the two-group Forge dispatch](forge-porting.md#test-and-audit-on-github).
Choose the matching audit command. The NeoForge example assumes a full run.

~~~powershell
$runId = Read-Host 'Forge candidate run ID'
python -B scripts/audit_candidates.py forge $runId 1.21-1.21.5 26.1-26.3
~~~

~~~powershell
$runId = Read-Host 'NeoForge candidate run ID'
python -B scripts/audit_candidates.py neoforge $runId
~~~

Omitting the group names checks the entire loader catalog. For a partial
rerun, name only the completed groups to audit, separated by spaces.
The command requires a successful job for each group and matching
profile data at the source commit. It reopens every candidate jar,
verifies identical nested Core hashes, matches the exact logged launches
and rechecks the gameplay pair where applicable. Save the resulting
build/candidate-audits JSON with the promotion record. Check source
changes since the tested commit and repeat affected groups. Candidate
files cannot be uploaded. A full release rehearsal checks fresh bytes.

## History and eligibility

The earlier [Fabric 26.3](https://github.com/ThatMasonGuy/minecraft-inventory-sort/actions/runs/48719869849)
and [26.4](https://github.com/ThatMasonGuy/minecraft-inventory-sort/actions/runs/48719940491)
client checks and server runs 48721531657 and 48721501635 were for
3.4.1. Subsequent builds test the 26.4 jar on 26.4 and 26.4.1.

`gradle/smoke-tests.json` records smoke-test status for each
loader/release compatibility profile. Schema version 2 keys every record as
`<loader_id>/<profile_id>` and repeats `loader_id` inside the record so
different loaders can never share evidence accidentally.

Status meanings:

- `pass`: this exact profile jar has launched on this exact Minecraft version.
- `pending`: the profile builds, but this Minecraft version still needs a
  client launch smoke test.
- `fail`: this Minecraft version has been tested and currently fails.

Only profiles listed in the selected loader manifest's
`supported_minecraft_version_profiles` are publishable, and only loaders listed
in `supported_minecraft_loaders` may configure a production build.
`verifySmokeTestMatrix` fails if any supported profile/version is missing a
passing smoke record. Profiles listed in `candidate_minecraft_version_profiles`
must be present in the matrix, but may stay `pending` or `fail` while they are
not publishable.

`smokeTestValidationClients` launches exact Minecraft runtimes for
supported and candidate profiles. Native candidates stay in their own
output directories. `smokeTestSupportedClients`
launches the same install combinations for supported/publishable profiles only,
while the store workflow uses scripts/validate.py. Each game has the
following client installs.

- Inventory Sort only
- Inventory Search only
- Inventory Catalogue only
- all public feature jars together

The smoke launcher arms `InventorySortSmokeTest`, waits until the Minecraft
client reaches the tick loop, force-loads key mixin targets, waits for at least
120 ticks and eight seconds of real client execution, logs
`INVENTORYSORT_SMOKE_TEST_PASS`, and closes the client. On GitHub Actions, the
manual Modrinth publish workflow runs these launches under `xvfb` with Mesa
and SDL3 EGL support (avoiding failed GLX visuals) before
upload. Broad supported matrices can take close to an hour on a local machine,
so the manual Modrinth publish workflow is the normal place to run the full
matrix.

`smokeTestInventorySearchServer` launches a dedicated server with only the
selected profile's packaged InvSearch jar installed. The native launcher
copies the accepted EULA into an isolated server directory. The test waits
for the server entrypoint to load and fails unless the server log contains
`INVENTORYSEARCH_SERVER_SMOKE_TEST_PASS`.

`smokeTestInventorySearchSupportedServers` runs that server check for every
supported group. Local publishValidation checks its selected groups.
`smokeTestInventorySearchValidationServers` runs it for every supported and
candidate profile and is part of `ciValidation`.

Smoke-test mode also starts an in-client watchdog after the harness is armed.
If the client stops producing ticks before the pass marker, it logs
`INVENTORYSORT_SMOKE_TEST_TIMEOUT` and exits the JVM instead of leaving the
outer Gradle smoke task running indefinitely. The default watchdog window is
180 seconds and can be overridden with
`-Dinventorysort.smokeTimeoutSeconds=<seconds>` when debugging timing issues.
The Fabric Gradle `Exec` task defaults to 300 seconds, configurable with
`-Pinventorysort_smoke_exec_timeout_seconds=<seconds>`. The native
[installed launcher](../modules/neoforge/smoke.py) has its own
240-second limit per client or server. See the [Forge diagnostics](forge-porting.md#diagnose-a-failure).

Normal push/PR builds use scripts/validate.py with --build-only for
1.21.11 on each loader. This includes the recursive jar inspection.
When a GitHub worker sees a Maven Central GET or HEAD return HTTP 429
during dependency resolution, it pauses for 60 seconds, then 120
seconds before a final build attempt. This is limited to the pre-launch
build. A launch, assertion failure or upload is never repeated by this
handler. The native root smoke tasks delegate to the shared installed
launcher. Fabric uses Loom.
Use local full smoke testing only when you specifically need it; the
manual Modrinth publish workflow is the normal expensive release gate. For
focused hosted smoke checks, the manual GitHub Actions `compatibility
validation` workflow can run `smokeTestSelectedClients` with specific
`smoke_profiles`, `smoke_game_versions` and `smoke_install_sets` inputs
under `xvfb`. For the Forge 1.21.1 example set `minecraft_loader=forge`,
`smoke_profiles=1.21-1.21.5`, `smoke_game_versions=1.21.1` and
`smoke_install_sets=all-public`. The server task instead selects its
group with `minecraft_version_profile`. The [local commands](forge-porting.md#test-locally)
use Gradle property names. Neither focused task creates release proof.

Useful commands:

```powershell
.\gradlew.bat verifySmokeTestMatrix
.\gradlew.bat smokeTestSupportedClients
.\gradlew.bat smokeTestInventorySearchServer
.\gradlew.bat smokeTestInventorySearchSupportedServers
.\gradlew.bat publishValidation
.\gradlew.bat buildValidationVersions
.\gradlew.bat smokeTestValidationClients
.\gradlew.bat ciValidation
```

For local spot checks, use `smokeTestSelectedClients` with one or more filters:

```powershell
.\gradlew.bat smokeTestSelectedClients "-Pinventorysort_smoke_profiles=1.21.9-1.21.10" "-Pinventorysort_smoke_game_versions=1.21.10" "-Pinventorysort_smoke_install_sets=all-public"
```

Accepted install set ids are `inventorysort-only`, `inventorysearch-only`,
`inventorycatalogue-only`, and `all-public`. Nested smoke Gradle launches still
use `--no-daemon` by default; for local timing experiments, pass
`-Pinventorysort_smoke_nested_no_daemon=false`.

Before promotion, record passes on every runtime, including the Search
server. Move the passing range from the loader's candidate list into the
supported list. Rebuild with release metadata and repeat the complete
validation. Never publish candidate jars or a standalone Core.

Run a single [hosted gameplay check](../docs/functional-compatibility-tests.md#focused-hosted-check)
for issues with inventory actions. Use the
[release workflow](modrinth-publishing.md) for proof on the whole suite.

For headless Fabric CI use the following command.

```bash
./gradlew ciValidation -Pinventorysort_smoke_xvfb=true --no-daemon --console=plain
```
