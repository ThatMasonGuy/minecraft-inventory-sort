# Fabric, Forge, and NeoForge Roadmap

## Implemented architecture

The release builds use one wrapper and version, shared gameplay and
configuration, and separate launchers. Fabric uses Loom. Forge uses
[the native driver](../gradle/forge-porting.md) in `forge/` and the
shared installed launcher. NeoForge uses `modules/neoforge/` with
ModDevGradle and the legacy 1.20.2 installer classpath. Each public
feature includes its private Core. The release workflow consumes the
same jar bytes on both stores. Follow [the operating playbook](../gradle/compatibility-release-playbook.md)
for new games. Use the [Forge implementation examples](forge-for-other-mods.md)
when adapting another mod. The historical plan below predates the
3.6.0 expansion and records earlier pilots and toolchain choices.

## Stable releases only

As of 3.5.0, exclude Minecraft snapshots and prereleases. The planning
notes below describe the starting point. See [active coverage](../COMPATIBILITY.md).

## Historical integration baseline

The local 1.21.11 pilots at `828d584` and Fabric release 3.4.1 at
`f2de110` diverged from `749133d`. The implementation below records the
original plan. Use the newest TODO checkpoint for the active gate.

- Keep the three standalone public jars and private embedded Core. The
  inventory button API, per-account and per-instance storage, world rules,
  user commands and saved data formats remain shared. Core owns vanilla
  menu, container and recipe book mixins. Sort and Search add independent
  screen mixins. Catalogue listens to Core tracking events.
- Keep Fabric Loom on official names with intermediary release remapping
  through 1.21.11 and plain Java 25 jars on 26.x. The 1.21.11 native
  pilots use ForgeGradle and Architectury Loom. Only Fabric needs Fabric API.
  No custom blocks, items or registries. Only Search has optional server
  code and its clientbound `inventorysearch:auto_world` profile hint.
- The starting Fabric release list has ten ranges including the separate
  snapshot, 25 stable games through 26.4 and four client install sets.
  The old dedicated-server loop exercised anchors only. Expand that to
  every exact runtime and bind reports to hashes before store delivery.
- Validate real player sorting with protected hotbar contents on a vanilla
  server, check search replacement and catalogue deduplication and reload.
  Keep isolated data and test-only fixtures outside the public jars.
- Extend the loader manifests with evidence for NeoForge 1.20.2 through
  26.4.1, beginning with a packaged 1.21.1 overlap. Check 26.4.1 using the
  existing Fabric adapter. Keep the existing Forge pilot.
- Replace the hosted rebuild-with-token step with artifact verification,
  a two-store plan and partial recovery. Keep the approved listing copy
  and gallery selectors independent of jar uploads.

## Historical plan

## Target Outcome

- One repository and one mod-suite version produce loader-specific InvSort,
  InvSearch, and InvCatalogue jars for Fabric, Forge, and NeoForge.
- One guarded GitHub Actions publish workflow orchestrates every supported
  loader/profile build, waits for every required validation job, and then
  publishes the complete reviewed set to Modrinth.
- Each public feature jar still embeds the matching shared Core implementation,
  so users never need to download a separate Core mod.
- Minecraft support is recorded per loader. Fabric, Forge, and NeoForge are not
  assumed to have identical version ranges or compatibility groups.
- A loader/game-version tuple is publishable only after its exact packaged jars
  pass the required client and server smoke tests.

## Non-Negotiable Invariants

1. The existing Fabric pipeline stays releasable throughout the migration.
2. Forge and NeoForge begin as candidate loaders and cannot enter an upload plan
   until their supported records are explicitly promoted.
3. Shared feature behavior is not copied into three loader trees. Loader code is
   limited to bootstrap, lifecycle, events, commands, networking, metadata,
   packaging, and launch integration.
4. Minecraft API drift and loader API drift are separate dimensions. Reuse the
   existing Minecraft compatibility groups where evidence allows, and add a
   loader-plus-Minecraft overlay only when both dimensions genuinely interact.
5. InvSort, InvSearch, and InvCatalogue remain separately installable on every
   loader, and the all-public combination remains a required smoke case.
6. A failed build, package verification, smoke launch, or upload-plan check for
   any supported tuple blocks the entire publish job before the first upload.
7. Release notes, annotated tags, and GitHub Releases stay version-wide. The
   GitHub Release links all loader-specific Modrinth versions and does not attach
   jar assets.

## Current Fabric Coupling

The existing build is a strong base, but these surfaces are Fabric-specific and
must become explicit platform boundaries:

- `settings.gradle` and the root `build.gradle` select Fabric Loom or the
  non-remapping Fabric Loom lane for every subproject.
- Every feature module uses Loom source sets and Fabric-style nested jars.
- All four mod metadata files are `fabric.mod.json`; release verification is
  hard-coded to that format and to `META-INF/jars/` Core embedding.
- Client and server entrypoints implement Fabric initializer interfaces.
- Tick, shutdown, HUD, keybinding, command, and networking registration use
  Fabric API types directly.
- `InventorySortEvents` uses Fabric's event factory even though it represents an
  internal cross-feature event bus.
- `LegacyDataMigration` asks Fabric Loader for installed-mod metadata.
- The smoke launcher injects jars through `fabric.addMods` and uses Loom's
  Fabric client/server runs.
- Modrinth upload plans always declare `loaders: ['fabric']` and always attach
  Fabric API as a required dependency.
- Release paths and smoke records are keyed by Minecraft profile only, so two
  loaders would currently collide.

These are migration seams, not reasons to duplicate gameplay code.

## Proposed Source Architecture

Keep the existing four logical modules:

- private shared Core
- public InvSort
- public InvSearch
- public InvCatalogue

Within those modules, move toward four source layers:

1. **Common feature code**
   - Pure Java and Minecraft-facing behavior shared by all loaders.
   - Sorting, tracking, persistence, catalogue logic, UI models, and the public
     button-slot API live here.
   - No direct `net.fabricmc`, `net.minecraftforge`, or `net.neoforged` imports.
2. **Loader platform code**
   - `fabric`, `forge`, and `neoforge` implementations for bootstrap, lifecycle,
     commands, networking, HUD/keybindings, environment checks, and loader
     metadata access.
3. **Minecraft compatibility code**
   - The existing `compat_group` model for vanilla class, method, rendering,
     input, and mixin drift.
4. **Loader-plus-Minecraft overlays**
   - Used only where a loader API and a Minecraft API shape cannot be isolated
     independently. These should remain small adapters or mixins.

The migration should be incremental. Existing `src/client/java` code can stay
in place while platform interfaces are introduced one surface at a time; a
large directory move is not a prerequisite for the first loader build.

### First Platform Interfaces

Create narrow interfaces or callbacks around these areas, in this order:

1. internal Core event dispatch, replacing Fabric `Event`/`EventFactory`
2. client lifecycle and end-of-tick callbacks
3. loader environment and installed-mod metadata queries
4. client command registration and command-source abstraction
5. keybinding and HUD registration
6. InvSearch client/server networking
7. loader entrypoints and side-safe initialization
8. smoke-test registration and termination

Mixin-based vanilla screen/container integration can remain shared where the
same mixin configuration and mappings work. Loader-specific mixin metadata or
bootstrap belongs in the platform layer.

## Build-Tool Decision Gate

Do not select a cross-loader build stack from reputation alone. The repo already
has a difficult toolchain matrix: Gradle 9.4, Java 17/21/25, remapped Loom for
1.20/1.21, and non-remapped Loom for 26.x.

Run two disposable build spikes against one pilot Minecraft version:

### Spike A: Unified Loom-family build

Test whether a current cross-loader Loom setup can build Fabric, Forge, and
NeoForge while preserving:

- the current Fabric default-profile build
- the 26.x non-remapped Fabric lane
- official Mojang mappings used by shared source
- loader-native run configurations and production jars
- nested Core packaging for all three public features
- the repo's Java toolchain selection

### Spike B: Isolated platform builds

Test separate platform build roots using each loader's supported tool:

- Fabric Loom for Fabric
- ForgeGradle for Forge
- ModDevGradle or the current supported NeoForge plugin for NeoForge

One top-level script and one GitHub workflow would orchestrate those builds and
normalize their artifact manifests. Platform build isolation is acceptable;
the user-facing requirement is one build/publish pipeline, not one Gradle daemon.

### Selection Criteria

Choose the smallest approach that proves all of the following:

- all eight current Fabric release profiles still build and verify
- the pilot version builds for all three loaders
- shared sources compile against a consistent mapping namespace
- platform-native nested Core jars load correctly
- client and dedicated-server runs work in CI
- build plugins agree on a supported Gradle/Java combination
- local Windows commands remain practical

Default to isolated platform builds if a unified plugin stack requires dropping
or weakening a working Fabric profile. Record the spike result in this file,
`TODO.md`, and `CHANGELOG.md` before beginning the source refactor.

### Phase 1 Decision (2026-07-13)

Use Architectury Loom as the loader-aware pilot build stack, behind new
loader-aware tasks and without replacing the current Fabric build until Phase 2
proves byte-for-byte contract parity at the release-model level.

Evidence:

- Official loader Maven metadata makes Minecraft `1.21.11` the newest stable
  current Fabric target with production Forge and NeoForge artifacts:
  Fabric Loader `0.18.4`, Forge `61.1.9`, and NeoForge `21.11.42`.
- A disposable Architectury Loom `1.17.491` multi-project build configured and
  built Fabric, Forge, and NeoForge `1.21.11` artifacts on the repository's
  existing Gradle `9.4.0` and Java 21 toolchain. Forge setup needed the same
  practical 4 GiB heap class already used by this repository; after that the
  warm build completed successfully.
- A disposable ModDevGradle `2.0.141` NeoForge build also passed on Gradle
  `9.4.0`.
- ForgeGradle `6.0.54` rejected Gradle 9.x by design, then passed when isolated
  on Gradle `8.14.3`. That route is viable but introduces a second wrapper and
  build-lifecycle lane without improving the pilot's artifact contract.
- The untouched current pipeline passed `buildAllMods` and rebuilt all eight
  supported Fabric profiles with `buildAllVersions` after the spikes.

The isolated official-plugin route remains the fallback if a real feature jar,
native run, nested Core package, or supported Minecraft lane exposes a Loom
gap. Phase 2 must keep Fabric as the only supported loader and must add loader
identity around the existing build rather than silently changing its output.

Availability research also established that loader support cannot be modeled
as a Cartesian product. For example, NeoForge starts at Minecraft `1.20.2`,
several intermediate versions exist only as beta artifacts, final `26.2` has
Forge `65.0.3` and NeoForge `26.2.0.12-beta`, and neither non-Fabric loader has
an artifact for `26.3-snapshot-1`. Phase 7 will promote exact tuples only after
their native toolchain and smoke evidence exist.

## Loader-Aware Profile Model

The existing compatibility-group fields remain useful, but every release tuple
also needs loader identity and loader-specific versions.

Required conceptual fields:

```text
loader_id=fabric|forge|neoforge
profile_id=<release compatibility group>
minecraft_version=<compile anchor>
minecraft_dependency=<loader metadata range>
modrinth_game_versions=<exact smoke-tested labels>
compat_group=<Minecraft API overlay>
loader_version=<Fabric Loader, Forge, or NeoForge version>
loader_api_version=<Fabric API or blank when no external API is required>
java_version=<toolchain>
status=candidate|supported
```

Keep separate candidate and supported sets per loader. Never create a blind
three-loader Cartesian product from the current Fabric list. During the first
research checkpoint, inventory official loader artifacts for every currently
supported Minecraft version and select the newest stable version available on
all three loaders as the pilot. Prefer `1.21.11` if the official Forge and
NeoForge toolchains support it; otherwise use the newest stable intersection
and document why.

The long-term target is maximum sensible overlap with the current Minecraft
range, but no Forge or NeoForge support claim is made where that loader has no
official artifact or the packaged jar has not passed exact-runtime smoke tests.

## Artifact Contract

Loader identity must be present in every path and upload identity:

```text
build/release/<loader>/<profile_id>/inventory-sort-<version>.jar
build/release/<loader>/<profile_id>/inventory-search-<version>.jar
build/release/<loader>/<profile_id>/inventory-catalogue-<version>.jar
```

The final filename may also include the loader/profile suffix, but the output
directory and artifact manifest must always be unambiguous.

For each public jar, verification must check:

- exactly one loader's metadata is present
- mod id, version, Minecraft range, Java range, and loader dependency are correct
- the loader-matched Core jar is embedded through that loader's supported
  jar-in-jar mechanism
- the embedded Core is a production artifact, not development classes
- only the feature's expected icon/assets are packaged
- mixin configuration is present and refers only to packaged classes
- no docs, sources, build scripts, or unrelated assets are included
- the jar stays below a loader-specific, evidence-based size ceiling

Use `fabric.mod.json` for Fabric, `META-INF/mods.toml` for Forge, and
`META-INF/neoforge.mods.toml` for NeoForge. Generate them from shared metadata
where possible, but validate each native format independently.

Modrinth version numbers must be unique across loader and profile, for example:

```text
<mod_version>+fabric-mc<profile_id>
<mod_version>+forge-mc<profile_id>
<mod_version>+neoforge-mc<profile_id>
```

Fabric uploads keep the required Fabric API project dependency. Forge and
NeoForge uploads declare only the dependencies their actual artifacts require.

## Smoke-Test Matrix

Change smoke-test identity from:

```text
<profile_id>/<game_version>/<install_set>
```

to:

```text
<loader>/<profile_id>/<game_version>/<install_set>
```

For every supported tuple, launch the packaged jars as:

- InvSort only
- InvSearch only
- InvCatalogue only
- all public feature jars together

Also launch the packaged InvSearch jar on a dedicated server for its optional
world/profile networking hook.

The smoke harness must be platform-neutral at its core, with loader-specific
launch/injection adapters. In addition to reaching the client tick loop, it
should force-load the important mixin targets and emit registration markers for
the loader adapter, feature entrypoint, and InvSearch networking path. Existing
timeouts and outer process guards remain mandatory.

Candidate results can be `pending`, `pass`, or `fail`. Supported tuples require
`pass` plus test date and method for every exact game version.

## One Build and Publish Pipeline

The final manual workflow should have four stages.

### 1. Plan

- validate the release version and focused release-notes file
- read the repository-controlled supported loader/profile manifest
- produce the complete build matrix
- reject duplicate Modrinth version numbers or missing project metadata

### 2. Build and Verify Matrix

- run one isolated job per supported loader/profile tuple
- install only the Java/build tooling required by that tuple
- build Core plus all three public feature jars
- verify native metadata and Core embedding
- run required client and InvSearch server smoke cases
- upload jars, checksums, test evidence, and one upload-plan fragment as a CI
  artifact

No matrix job receives `MODRINTH_TOKEN` and no matrix job uploads a version.

### 3. Aggregate

- download every expected matrix artifact
- verify tuple count, checksums, version consistency, and upload-plan uniqueness
- assemble one immutable release manifest and full dry-run plan
- fail if any expected loader/profile tuple is absent

### 4. Publish

- start only after every build/verify job and aggregate validation passes
- preflight existing Modrinth project/version numbers to prevent duplicates
- upload the reviewed manifest sequentially with the correct loader field and
  loader-specific dependencies
- write each successful Modrinth version id to a resumable publish ledger
- on a partial API failure, preserve the ledger and retry only missing entries
- capture the final upload plan, release manifest, checksums, jars, smoke
  evidence, and publish ledger as workflow artifacts

Publishing is not atomic at the Modrinth API level, so the preflight and ledger
are required to make retries safe.

The normal push/PR workflow stays fast. During migration it continues to run
the current Fabric default build; after the pilot loaders are stable it adds one
default candidate build for Forge and NeoForge. The expensive full matrix stays
manual and guarded.

## Phased Implementation Checkpoints

Each phase below is a major repo checkpoint: update `TODO.md` and
`CHANGELOG.md`, run the listed gate, and commit before starting the next phase.

### Phase 0: Durable plan

- Add this roadmap and index it in repo docs.
- Record that current release support remains Fabric-only.
- Verification: `git diff --check`.

### Phase 1: Loader availability and build-tool spikes

- Inventory official Forge and NeoForge artifacts across the current Minecraft
  targets.
- Choose the pilot stable Minecraft version shared by all three loaders.
- Run unified-build and isolated-build spikes.
- Select and document the build architecture.
- Verification: current Fabric `buildAllMods`, Fabric `buildAllVersions`, and
  disposable pilot configuration/build probes.

### Phase 2: Loader-aware build/profile foundation with Fabric parity

- Add loader identity to profiles, release paths, jar verification, smoke keys,
  and upload-plan models.
- Keep only Fabric supported; Forge and NeoForge remain candidate/empty.
- Reproduce the current eight-profile Fabric release tree through the new model.
- Verification: `buildAllVersions`, `verifySmokeTestMatrix`, and a Fabric
  Modrinth dry run with the same 24 logical uploads as today.

Completed 2026-07-13. Loader manifests now independently gate loader status and
Minecraft-profile status. Release jars, smoke run/mod-list paths, smoke-record
keys, native metadata verification, and Modrinth plan entries include
`loader_id`. The release tree was rebuilt from clean output with exactly eight
Fabric profile directories and 24 public jars. Forge and NeoForge manifests are
candidate-only with empty tuple sets, and an attempted Forge configuration is
rejected before project evaluation. The unskipped `publishModrinthDryRun` gate
passed in 1h 12m 32s and produced 24 Fabric entries across eight unique
loader-qualified version numbers without calling the Modrinth API.

### Phase 3: Common/platform boundary extraction

- Replace direct Fabric internal-event, lifecycle, loader-query, command, HUD,
  keybinding, and networking dependencies with narrow platform contracts.
- Implement Fabric adapters first after every extracted surface.
- Do not combine this with Forge/NeoForge feature implementation.
- Verification after each boundary: default Fabric `buildAllMods`; at the end,
  Fabric `buildAllVersions` plus focused client/server smoke tests.

Completed 2026-07-13. The suite-internal event bus is loader-neutral. Common
Core, Sort, Search, and Catalogue initializers no longer implement Fabric
entrypoint types. Client tick, commands, installed-mod version queries, HUD,
keybindings, InvSearch client networking, InvSearch server networking, and
server-start callbacks all pass through narrow platform contracts. Fabric
imports are confined to `platform/fabric` implementations and Fabric-specific
Minecraft compatibility overlays. Every boundary passed `buildAllMods`; the
final Fabric 1.21.11 all-public client and InvSearch server smokes passed, and
all eight supported Fabric profiles rebuilt successfully.

### Phase 4: First non-Fabric pilot

- Implement the pilot loader's native metadata, entrypoints, events, commands,
  networking, mixin registration, Core embedding, and smoke launcher.
- Port Core, then InvSort, then InvSearch, then InvCatalogue as separate commits.
- Keep the tuple candidate until every standalone/all-public client case and the
  InvSearch server case pass.

### Phase 5: Second non-Fabric pilot

- Repeat the same Core -> Sort -> Search -> Catalogue checkpoints for the other
  loader.
- Reuse common contracts and reject feature-logic copies during review.
- Promote neither loader until both pilot package verifiers and smoke matrices
  are trustworthy.

### Phase 6: Unified CI and dry-run publishing

- Add the plan, matrix, aggregate, and publish workflow stages.
- Keep publish disabled or dry-run-only.
- Prove a single workflow invocation builds all three loader pilots, aggregates
  one release manifest, and produces unique loader-aware Modrinth entries.
- Re-run all existing Fabric gates to prove no regression.

### Phase 7: Version-range expansion

- Add one loader/profile tuple at a time based on official loader availability.
- Prefer compatibility groups only after the exact same packaged jar passes all
  claimed runtimes.
- Split groups immediately when metadata, API, or runtime evidence diverges.
- Treat new stable releases as independent candidates until their loader tools
  and exact-runtime launches pass.

### Phase 8: First guarded multiloader release

- Bump `mod_version` and add focused user-facing release notes.
- Run the complete dry-run workflow and review the immutable manifest.
- Publish only after explicit user approval.
- Create the annotated tag and GitHub Release on the shipped source commit, with
  links to every loader-specific Modrinth version and the successful workflow.

## Completion Criteria

The multiloader migration is complete only when:

- all existing supported Fabric tuples still pass their current build and smoke
  gates
- at least one explicitly supported Minecraft profile is published for Fabric,
  Forge, and NeoForge
- each loader has native metadata, entrypoints, package verification, client
  smoke tests, and InvSearch server smoke tests
- one guarded workflow builds and validates the entire supported matrix before
  any upload, then publishes the loader-correct Modrinth entries
- every public feature remains independently installable and embeds the correct
  Core artifact
- `README.md`, `COMPATIBILITY.md`, Modrinth project copy, release notes, and
  gallery/install wording accurately describe loader-specific support
- release provenance includes the workflow, aggregate manifest, checksums,
  upload ledger, source commit, annotated tag, and GitHub Release

## Official References for the Toolchain Spike

- ForgeGradle 6 plugin and Gradle guidance:
  <https://docs.minecraftforge.net/en/fg-6.x/>
- Forge native `META-INF/mods.toml` metadata:
  <https://docs.minecraftforge.net/en/latest/gettingstarted/modfiles/>
- NeoForge ModDevGradle and its vanilla/common-project mode:
  <https://github.com/neoforged/ModDevGradle>
- NeoForge native `META-INF/neoforge.mods.toml` metadata:
  <https://docs.neoforged.net/docs/gettingstarted/modfiles/>
- Architectury Loom loader support, to be evaluated rather than assumed:
  <https://github.com/architectury/architectury-loom>
- Modrinth create-version fields for loader-specific uploads:
  <https://docs.modrinth.com/api/operations/createversion/>
