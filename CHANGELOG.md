# Changelog

## Forge reference for other mods (2026-12-24)

- Added a [single-mod Forge guide](docs/forge-for-other-mods.md) and
  [reusable Codex prompt](docs/next-mod-forge.md). Documented native
  setup, mappings, event and network adapters, exact game selection,
  installed testing, verification and guarded two-store rehearsals.
- Corrected profile, timeout and workflow examples. Verified the reference
  against the 3.6.0 files, rebuilt all Forge groups and recorded a
  [two-group audit](gradle/verification/forge-example-audit.json) and
  [vanilla gameplay result](docs/functional-compatibility-tests.md#packaged-fabric-forge-and-neoforge-gameplay-on-a-vanilla-server).

## 3.6.0 release verification complete (2026-12-24)

- Confirmed 84 Modrinth and 84 CurseForge public file records with
  matching downloads. Both read-only workflows passed after the listing
  updates. Closed the [3.6.0 verification record](gradle/verification/3.6.0-release.md)
  after the final InvCatalogue metadata appeared in CFWidget.

## Live 3.6.0 download guidance verified (2026-12-24)

- Published and verified the new download guidance on all six listings.
  Documented the stale immediate CFWidget results and the direct
  public readback. The three submissions were accepted once each.

## 3.6.0 compatibility text for all three projects (2026-12-24)

- Updated the source for InvSort, InvSearch and InvCatalogue to show
  3.6.0 and Forge 1.20 through 26.4.1 except 1.20.5 and 1.21.2.
  Kept every summary, image, feature section and gallery entry intact.

## 3.6.0 published to both stores (2026-12-24)

- Published 3.6.0 for Fabric, Forge and NeoForge. All 28 compatibility
  groups passed the full run. Matched 168 receipts and public downloads
  to 84 validated jars. Recorded the exact file IDs and hashes and
  verified [v3.6.0](https://github.com/ThatMasonGuy/minecraft-inventory-sort/releases/tag/v3.6.0)
  on the released source 8944d8d.

## 3.6.0 dependency resolution before release (2026-12-24)

- Routed NeoForge's own artifacts past the rate-limited Central
  lookup and used the existing NeoForge mirror for exactly Guava
  28.0-jre and its parent in the Loom classpath. Kept the plugin and
  library pins, gameplay, loader metadata and publishing guards intact.
  Rebuilt both affected loaders and replayed the rehearsal.

## 3.6.0 merge and release checks (2026-12-24)

- Merged the nine-group Forge expansion in #10. Verified all three
  builds, both read-only listing checks and the complete rehearsal
  against bbfe12d. Recorded the step results in the listing guide.

## 3.6.0 Forge expansion verified for review (2026-12-24)

- Recorded the [two-store rehearsal](gradle/verification/3.6.0-rehearsal.md)
  and machine-readable hashes. All 28 groups passed, including the
  Forge 1.21.1 vanilla-server gameplay checks and the seven 26.x input
  checks. Audited all 168 plans against 84 downloaded files and their
  370 launch logs. Publishing was disabled.
- Verified the local three-loader builds, all 57 offline tests, workflow
  lint, 21 gallery entries and six matching live listings. Documented
  post-merge checks and how to update the published Forge range.

## Forge promotion for the proposed 3.6.0 release (2026-12-23)

- Enabled 24 stable Forge runtimes in nine groups per mod. Recorded the
  exact tested pins, candidate hashes and per-game results. Added a
  regression test for omitting 1.21.2 in both stores' upload plans.
- Staged 3.6.0 with its own player notes and compatibility tables.
  Existing Fabric and NeoForge support remains intact. The full suite
  has 28 groups and 84 feature jars, each with its own copy of Core.

## Packaged 26.x input proof (2026-12-23)

- Added an exact-game input check against the actual nested Forge Core.
  Compile the assertion against stock client libraries, then launch the
  installed mods with Forge as before. Checked the shared right-click
  mapping in Fabric's functional probe and documented the update path.

## Reusable candidate evidence audit (2026-12-23)

- Reused release log checks for native candidate artifacts. Added a
  GitHub CLI audit for selected jobs, tested manifest identity, jar
  contents, exact launch logs and hashes, and 1.21.1 gameplay evidence.

## Headless server watcher cleanup (2026-12-23)

- Fixed the headless smoke server shutdown on Forge 51.0.33 and 59.0.5
  without changing player sessions. Isolated both callbacks by source
  group, smoke property and exact pin. Kept timeout and exit checks intact.

## Forge Mixin and pack format compatibility (2026-12-23)

- Matched Forge 50 bytecode and Mixin levels to the bundled library.
  Filled out pack ranges for earlier data formats and restored the
  working modern metadata convention on 1.21.9 through 1.21.11.
  Added regression coverage for runtime JDK versus bytecode levels.

## Root commands for the native loaders (2026-12-23)

- Replaced the remaining Forge Loom dispatch with the same root
  task surface as NeoForge. Routed builds, spot checks, candidate
  validation and local publishing through loader-specific manifests.
  Removed unreachable Loom branches and allowed a matching JAVA_HOME
  when a version-specific JDK variable is absent.

## Installed Forge CI and gameplay (2026-12-23)

- Shared the native candidate and release runners across Forge and NeoForge.
  Added the isolated Forge 1.21.1 gameplay probe, installedForgeMatrix
  dispatch and failure diagnostics. Locally verified the new candidate
  build path and supported 1.21.11 path separately.

## One Forge group across GLFW and SDL (2026-12-23)

- Reduced the proposed Forge matrix to nine build groups using runtime
  keyboard and mouse constants. Added archive checks for bounded Forge
  dependency unions, FML floors, manifest mixins, SRG refmaps and bytecode.

## Forge candidate packaging (2026-12-23)

- Generalized the ForgeGradle/JarJar driver, including exact TOML ranges,
  pack metadata, staged candidate isolation and remapping of both feature
  and embedded Core on SRG games. Used pinned installation classpaths on
  official-name versions as a fast path for CI.
- Isolated events, input, HUD, mod lookup and optional Search networking.
  Kept native client initialization ordered even when FML constructs the
  feature first. Accommodated Forge 49.0.2's installer and server shim.

## Installed Forge launcher baseline (2026-12-23)

- Added Forge installer and shim support to the existing isolated
  launcher, sharing verified game assets and keeping the two loaders'
  installations and test evidence separate.

## Forge expansion baseline (2026-12-23)

- Recorded Forge candidates and exact loader pins separately from Fabric.
  Added an offline check for gaps, duplicate games and Java levels.

## Loader support in the InvSearch and InvCatalogue summaries (2026-12-23)

- Named Fabric, NeoForge and Forge in the InvSearch and InvCatalogue
  short summaries. No changes to the 3.5.0 release or gallery assets.
- Updated Modrinth by project and saved both CurseForge summaries
  in General. Verified the public pages and all six listings after
  the cache refreshed. Both read-only workflows passed.

## InvSort short summary live on both stores (2026-12-23)

- Added NeoForge and Forge alongside Fabric in the InvSort summary.
  Kept the feature text and long descriptions unchanged.
- Verified the Modrinth update and CurseForge General edit on the
  public listings. Both read-only workflows passed after CFWidget
  refreshed. See the [listing log](gradle/modrinth-project-pages.md#live-update-record).

## 3.5.0 release verification complete (2026-12-23)

- Confirmed the last eight InvSort entries after the public feed
  refreshed. All 120 live file records and downloads now match the
  verified release. Both listing checks passed again.

## All six store descriptions verified (2026-12-23)

- Verified the loader-aware descriptions on both stores after the
  public cache refreshed. Recorded the exact read-only run results
  and the first 52 verified CurseForge file listings.

## InvSuite 3.5.0 published on both stores (2026-12-23)

- Released 3.5.0 from 12c0cb9. All 255 launches, both stock server
  gameplay tests and 120 store downloads verified. Recorded release
  metadata, hashes, the [GitHub release](https://github.com/ThatMasonGuy/minecraft-inventory-sort/releases/tag/v3.5.0)
  and the annotated v3.5.0 tag. No GitHub jar assets.

## Release dependency reads after a throttled build (2026-12-23)

- Prefer the existing NeoForge repository for the plugin dependencies
  affected by persistent HTTP 429 responses during release and rehearsal
  builds. Kept the loader versions, validation and release gates unchanged.

## Isolate store page recovery and read back fresh public data (2026-12-23)

- Avoid using cached pre-update responses to verify public listing
  changes. Expose the existing single-project selector in the manual
  workflow for isolated recovery. Keep fail-fast writes and check-only
  defaults.

## 3.5.0 descriptions for all three projects (2026-12-23)

- Documented loader-specific downloads, bundled Core and optional
  InvSearch server support in all three store descriptions.

## PR 9 merged and both listing checks passed (2026-12-23)

- Merged the InvSuite loader and store migration in PR #9. Verified
  the both-store and CurseForge-only checks on the merge commit,
  including the actual public reads and skipped Modrinth step.

## 3.5.0 stable release rehearsal verified (2026-12-23)

- Audited all 60 packaged jars and 255 launches across the stable Fabric,
  NeoForge and Forge matrix. Recorded the two vanilla reconnect tests,
  exact pins and hashes, and the matched 120 Modrinth and CurseForge
  plans from read-only rehearsal 51217139146.

## Bounded Maven read recovery and fast package checks (2026-12-23)

- Run recursive package checks on every fast loader build. Limit
  automated backoff to rate-limited Maven Central dependency reads
  during the pre-launch Gradle build.

## Reproducible native adapter outputs (2026-12-23)

- Eliminate obsolete nested adapter classes when alternating between
  NeoForge groups. Refresh only the active generated classes and reject
  stale inner types before planning any release.

## Operating guides and independent gameplay checks (2026-12-23)

- Documented the stable version update procedure, release and listing
  boundaries, native builds, exact tests, and evidence checks.

## Focused hosted vanilla gameplay (2026-12-23)

- Added a manual, secret-free stock-server gameplay check for the packaged 1.21.1 Fabric and NeoForge suites.

## Repeatable full rehearsal audit (2026-12-23)

- Added a read-only CLI audit for the full release rehearsal. Check the
  workflow, metadata, sides, exact loader pins, paired files and both
  digests against the downloaded jars and validation logs.

## Bind stock-server gameplay to the release bytes (2026-12-23)

- Check the actual loopback socket during the isolated inventory actions.
  Validate both gameplay phases and saved inventory evidence against the
  packaged hashes in the worker and before release planning.

## Keep the local Gradle commands across loaders (2026-12-23)

- Shared the local Gradle Modrinth commands across the isolated builds,
  keeping per-loader validation and selection. Corrected exact NeoForge
  launch filters, restored validation task names and kept candidate
  artifacts out of the release tree.

## Independent listing tools and gallery safeguards (2026-12-23)

- Added Python 3.11 read-only listing checks and guarded change-only
  updates for the three projects. Kept all public fields unchanged and
  verified the six gallery references. Added test coverage for rendered
  differences, identities, credential isolation, payloads and readback.
- Serialized the independent text and gallery workflows, limited live
  operations to fresh main dispatches, and removed gallery credentials
  from dry runs and public reads. Retained the legacy gallery selectors.

## Stable Minecraft releases only (2026-12-23)

- Retired snapshot builds for 3.5.0 onward. Validate stable Minecraft
  releases against Mojang before store planning and require exact labels
  for both destinations. Nine Fabric groups, ten NeoForge groups and one
  Forge group now produce 60 feature files per store.

## Snapshot server identity (2026-12-23)

- Check Minecraft's exact server display name independently from Fabric's runtime ID for 26.3 Snapshot 1. Prevent partial version matches on every server.

## Forge dedicated pack handling (2026-12-23)

- Aligned the Forge marker with 1.21.11's native pack metadata and
  disabled native transport on the disposable Forge server. Reject
  missing and invalid suite pack metadata in the log checker.

## Exact CurseForge catalogue handling (2026-12-23)

- Special-cased the observed absence of 26.3-snapshot-1 in the CurseForge
  author catalogue without changing Modrinth coverage.

## Guarded two-store publisher (2026-12-23)

- Integrated guarded, dry-by-default Modrinth and CurseForge planning
  for all three projects with side labels, matching jar digests, exact
  supported versions, isolated secrets and explicit missing-file recovery.

## Forge 1.21.11 fresh installation (2026-12-23)

- Added pack metadata to all Forge modules after reproducing a startup
  warning on the fresh smoke client. Require it in archive verification.
  Reuse isolated Forge assets after interrupted public downloads.

## Ten installed NeoForge groups promoted (2026-12-23)

- Promoted 24 NeoForge game versions across ten independently validated
  groups. Documented the first failed group, successful rerun and hashes.
  Preserved Forge 1.21.11 and the full Fabric release set.

## Native release validation (2026-12-22)

- Installed the root NeoForge build and smoke bridge. Shared release
  validation launches all four client sets and a dedicated Search server
  on every game, checks final bytes and includes 1.21.1 gameplay. Isolated
  Fabric run directories and expanded the Gradle server matrix to exact pins.

## Fabric 26.4 through 26.4.1 (2026-12-22)

- Isolated intermediary paths after a concurrent local build exposed shared
  generated descriptors. A wrong game predicate failed verification.
- Extended the existing 26.4 Fabric build to 26.4.1 without another public
  artifact. Kept exact runtime profiles for the two installation checks.

## Packaged suite and launch evidence checks (2026-12-22)

- Added recursive Core, feature, adapter, mixin, bytecode, dependency,
  runtime log and SHA-256 verification. Separated each installed runtime's
  extraction folder to prevent concurrent LWJGL startup collisions.

## Fabric 26.4.1 candidate and release profile checks (2026-12-22)

- Started the 3.5.0 release line and staged the 26.4.1 exact Fabric runtime
  and two-game candidate. Added offline profile validation against both
  loader manifests and smoke evidence. Separated the test-only client output.

## Candidate validation workflow (2026-12-22)

- Routed push CI to the native builds for 1.21.11. Added a standalone
  manual installed NeoForge candidate matrix with a vanilla gameplay gate
  and a common Java and virtual display setup for hosted tests.

## Installed NeoForge candidates (2026-12-22)

- Expanded NeoForge adapters for legacy channels, optional typed Search
  payloads, HUD, input and lifecycle events. Isolated differences in FML
  discovery and initialization order. Kept the original gameplay and Core.
- Added the installed 20.2 compile path, exact Minecraft metadata with
  bounded loader lines, deterministic per-range outputs, legacy pack metadata
  and early detection of failed client construction.

## Prove the installed NeoForge overlap (2026-12-22)

Added an independent NeoForge candidate build using the shared suite
version and sources, native JarJar packaging, installed client and
server checks and the same vanilla-server gameplay probe as Fabric.

## Packaged vanilla gameplay baseline (2026-12-22)

Added a separate client test mod and two-JVM vanilla-server fixture. It
exercises inventory click dispatch, protected slots, search, catalogue
replacement and persistence. Restricted test servers to loopback.

## Integrate the unpublished loader pilots and Fabric 3.4.1 (2026-12-22)

Integrated the split Core and feature packages with upstream SDL input,
26.4 slot and HUD overlays, Java 25 build, icons and stable smoke records.
Adapted the existing headless tests to Gradle, pinned Forge to the shared
suite version and serialized its cold package build.

All notable project changes will be documented here.

## Unreleased

- Replace redundant version and download footers in Modrinth descriptions with a GitHub issue link for missing versions and feature requests.

- Updated canonical Modrinth summaries and descriptions to explain chest and
  inventory sorting, finding items in opened chests, and counting storage in
  plain language. Recorded the existing 26.3 and 26.4 download links without
  changing the release notes or gallery.

- Record the shipped plain-type icon assets as the source for Modrinth project icons. Existing mod files and galleries are unchanged.

- Replace project and embedded icons with deterministic plain typography.

- Stable Minecraft 26.3 and 26.4 passed exact packaged client and dedicated-server validation on 2026-12-11. Promoted 26.3,26.4 to supported release profiles for 3.4.1; scoped publish validation and upload remain pending. Evidence: 26.3: https://github.com/ThatMasonGuy/minecraft-inventory-sort/actions/runs/48719869849; 26.4: https://github.com/ThatMasonGuy/minecraft-inventory-sort/actions/runs/48719940491; InvSearch server runs 48721531657 and 48721501635.

### Candidate compatibility work

- Stabilize hosted graphics validation with SDL3 EGL and a longer actual
  client tick window; retain normal shutdown and failure detection.

- Prepared separate stable Minecraft 26.3 and 26.4 candidate profiles.
- Adapted 26.x keyboard and mouse handling to SDL, and introduced a 26.4
  GUI compatibility overlay with updated screen extraction, widget visibility
  and inventory slot-widget click routing.
- Added isolated headless feature checks for real Minecraft item stack
  behavior. Both candidate classpaths passed; release packaging and runtime
  smoke verification remain pending.


### Added

- Added one three-loader GitHub build matrix and one guarded three-loader
  Modrinth pipeline. Fabric, Forge, and NeoForge validate independently; every
  loader dry-run must pass before serialized live upload jobs can start.
- Added native Forge 1.21.11 InvSearch networking and lifecycle adapters using
  an optional clientbound play channel, login-time world-profile delivery, and
  the server-start hook. Packaged client, dedicated-server, and all-public
  Forge smokes now cover the complete runtime suite.
- Added native Forge 1.21.11 InvSort and InvCatalogue projects, entrypoints,
  and descriptors. Their public jars embed the production Core with Forge
  JarJar and pass packaged-artifact client smokes through FML discovery.
- Added an isolated ForgeGradle 7 build driver for Forge 61.1.9 that consumes
  the shared Core and Forge adapter sources without changing the Fabric or
  NeoForge build plugin. Its native client launch passes the Core smoke marker,
  replacing the failed Architectury Loom Forge runtime path.
- Added a compile-ready Forge 1.21.11 Core candidate with native metadata and
  adapters for Forge's per-event client tick, command, key-mapping, HUD, and
  mod-list APIs. Its runtime smoke remains explicitly failed on the current
  Architectury Loom/Forge combination and is not publishable.
- Added native NeoForge 1.21.11 InvSearch and InvCatalogue entrypoints and
  descriptors. InvSearch uses NeoForge payload, player-login, and server-start
  events and is covered by packaged client and dedicated-server smokes.
- Added a native NeoForge 1.21.11 InvSort entrypoint and descriptor, with the
  shared Core embedded through NeoForge JarJar and covered by a packaged-jar
  client smoke.
- Added the first native NeoForge 1.21.11 candidate: Core now has a NeoForge
  entrypoint and adapters for client ticks, client commands, key mappings, HUD
  layers, and loaded-mod version lookup, plus native NeoForge metadata.
- Added InvSearch client/server platform contracts and Fabric adapters for
  networking initialization, dedicated-server lifecycle, and side-safe
  entrypoint dispatch.
- Added loader-neutral client command tree and invocation contracts, with a
  Fabric adapter that translates shared command definitions to Fabric's
  version-specific Brigadier registration API.
- Added a client platform contract plus Fabric entrypoint adapters so shared
  initializers and end-of-tick callbacks no longer implement or call Fabric
  lifecycle APIs directly.
- Added loader manifests and loader-qualified release, smoke-test, and Modrinth
  plan identities. Fabric remains the only supported loader, while Forge and
  NeoForge are explicitly candidate-only with no publishable tuples.
- Added a durable Fabric + Forge + NeoForge roadmap covering loader/platform
  source boundaries, build-tool decision spikes, loader-aware profiles and
  artifacts, native metadata and Core embedding verification, exact-runtime
  smoke matrices, and one guarded multi-loader build/publish workflow. Current
  supported releases remain Fabric-only until candidate loader tuples pass.
- Added a first-pass InvSort rules screen, opened by right-clicking the Sort
  button, for configuring player-inventory rules and container rules in game.
- Added InvSort custom category ordering, custom item-id ordering, protected
  slots, item-specific slots, and local JSON persistence with world-scoped
  container defaults plus per-container/per-screen overrides.
- Added `/inventorycatalogue reports`, an in-game InvCatalogue report browser
  that groups saved reports by world/profile, opens a visual item-count grid
  with icons and search filtering, and writes structured JSON report snapshots
  alongside the existing plain-text reports.
- Added per-version hitbox-only button shims and 26.x
  `GuiGraphicsExtractor` overlays so the new Catalogue report browser follows
  the existing GUI lifecycle boundaries across supported profile groups.
- Added a shared `InvUi` theme helper (operating on the existing
  `InventorySortDrawContext` abstraction) that centralizes the modern dark
  window, panel, slot, row, field, tab, chip, and scrollbar drawing for all
  three feature screens across the 1.x and 26.x rendering lanes.
- Added `:category` search syntax to InvSearch and the InvCatalogue saved-report
  item filter, so queries such as `:wood`, `:stone`, `:tools`, `:gear`, and
  `:storage` match the corresponding practical item categories.
- Added source-controlled Modrinth gallery assets for InvSort, InvSearch, and
  InvCatalogue, including image metadata, banner selectors, description-image
  selectors, and a repeatable project-page/gallery sync script plus manual
  GitHub workflow.
- Added Tempest Studios app-data roots for persistent InvSort, InvSearch,
  InvCatalogue, and shared Core data, plus a migration registry that records
  each legacy instance-file import with the installed mod versions and import
  timestamp.
- Added the shared Core `InventoryScreenButtonSlots` API for reserving,
  positioning, and inspecting ordered right-side button slots on inventory and
  container screens.
- Added `InventoryScreenButtonSlots` capacity helpers for available slots,
  remaining slots, next-slot fit checks, and placement fit reporting, plus a
  dedicated button-slot API guide that documents first-party owner ids, slot
  ids, priorities, and screen conditions.
- Added a shared Core item-stack identity helper for component/NBT-aware item
  keys and searchable variant terms across InvSearch and InvCatalogue.
- Added InvSearch `<variant` search syntax for known enchanted, potion, and
  component-backed stacks.
- Added an optional InvSearch server entrypoint and server-to-client auto
  world/profile packet so Fabric servers can provide the active tracking
  profile without requiring client-side manual setup.
- Added selected, supported-profile, and validation-profile InvSearch server
  smoke tasks, then wired the aggregate tasks into `ciValidation` and
  `publishValidation` to prove the optional InvSearch server hook starts.

### Changed

- Promoted the smoke-passed Forge 61.1.9 and NeoForge 21.11.42 Minecraft
  1.21.11 tuples to supported release profiles. Forge root tasks delegate to
  the native ForgeGradle build/runtime driver while retaining the shared
  loader-qualified artifact and publishing contract.
- Made Modrinth version identities loader/profile-qualified whenever multiple
  loaders are supported, and limited the Fabric API dependency to Fabric
  uploads.
- Excluded Forge descriptors from Fabric resource processing so adding native
  Forge metadata cannot contaminate existing Fabric release jars.
- Isolated Fabric, NeoForge, and Forge adapter packages and metadata during
  source processing so selecting one loader cannot leak another loader's API
  or descriptor into its jar.
- Made release-jar verification loader-aware: NeoForge feature jars must carry
  native descriptors, icons, JarJar metadata, the exact Minecraft dependency,
  and the nested production Core, while Fabric retains its existing metadata,
  Java, asset, and nested-Core checks.
- Forwarded the selected loader platform into nested version builds and client
  and server smoke launches so Architectury Loom configures native NeoForge
  dependency configurations throughout the pipeline.
- Assigned Core, Sort, Search, and Catalogue exclusive Java package roots so
  independently installable jars can coexist in NeoForge's Java module layer
  without split-package resolution failures.
- Extended the smoke launcher to install packaged non-Fabric jars through the
  loader's native `mods` directory and provide a disposable valid development
  mod descriptor.
- Made Loom plugin selection and client source layout loader-aware: Fabric
  keeps its existing Loom plugin and split client source set, while NeoForge
  uses Architectury Loom and a single native mod jar with Fabric adapters and
  metadata excluded.
- Completed the common/platform extraction so direct Fabric dependencies are
  confined to Fabric adapters and compatibility overlays; all supported Fabric
  profiles still build, with focused client and server smoke passes.
- Reset the disposable InvSearch smoke-test world before dedicated-server
  launches so stale generated level data cannot mask platform initialization.
- Routed world-profile HUD and keybinding registration through the client
  platform contract, leaving Fabric rendering/keybinding helpers in the Fabric
  adapter.
- Made release-jar size ceilings loader-specific and set Fabric's measured
  platform-abstraction allowance to 300 KB while retaining package verification.
- Routed installed-mod version lookups for legacy migration records through the
  client platform contract instead of querying Fabric Loader from common code.
- Replaced the suite-internal Fabric event factory with a loader-neutral event
  dispatcher while preserving the existing namespace and inventory snapshot
  listener contracts.
- Moved generated release jars to
  `build/release/<loader_id>/<profile_id>/`, upgraded smoke records to
  loader-aware schema version 2, and changed dry-run Modrinth version numbers to
  `<mod_version>+<loader_id>-mc<profile_id>` so future loader artifacts cannot
  collide or inherit Fabric validation evidence.
- Selected Architectury Loom for the first loader-aware build pilot after
  disposable Minecraft 1.21.11 builds succeeded for Fabric, Forge, and
  NeoForge on the existing Gradle 9.4 / Java 21 toolchain. Kept ForgeGradle on
  record as an isolated Gradle 8 fallback and left the supported Fabric build
  path unchanged pending loader-aware parity work.
- Bumped the active development lane to `3.4.0` after the official `3.3.0`
  launch.
- Updated Minecraft 26.x support for final `26.2`: the supported release
  profile now builds from final `26.2`, publishes as `26.1-26.2`, and uses
  Fabric API `0.153.0+26.2`.
- Added a supported `26.3-snapshot-1` release profile using Fabric API
  `0.153.1+26.3` and the existing shared `26.x` compatibility overlay; no new
  source shim was needed after compile and client smoke validation.
- Published `3.4.0` through guarded GitHub Actions workflow `28093351797`,
  uploaded all 24 Modrinth compatibility-group versions, and created the
  annotated `v3.4.0` GitHub Release on source commit
  `8690f802b57af274309c221ba452b4449876e744` without attaching GitHub jar
  assets.
- Removed the obsolete `26.2-pre-3` runtime profile from active build metadata
  and refreshed local generated build outputs from scratch so `build/release/`
  only contains current `3.4.0` supported-profile jars.
- Changed the InvSort player rules grid to render the main inventory rows above
  the hotbar, with a small gap before the hotbar row, so the rules UI matches
  the normal player-inventory shape.
- Bumped the queued minor lane to `3.3.0` for the Inv+ bug-fix and
  feature-hardening train.
- Published `3.3.0` through guarded GitHub Actions workflow `27900601853`,
  uploaded all 21 Modrinth compatibility-group versions, and created the
  annotated `v3.3.0` GitHub Release on source commit
  `f98e100c12d04ff4e4745f8d260c4f05372ac071` without attaching GitHub jar
  assets.
- Standardized the main InvSort, InvSearch, and InvCatalogue suite screens on a
  shared `480x290` modal size across the shared 1.x screens and 26.x overlays.
- Changed InvSort player rules to use a 36-slot hotbar-aware layout. Existing
  saved player-main slot rules migrate from old indexes `0-26` to new indexes
  `9-35`, preserving old main-inventory rules while opening hotbar slots for
  explicit lock, unlock, and assignment controls.
- Changed player hotbar sorting so hotbar slots are locked by default. Users can
  unlock individual hotbar slots or assign exact items to those slots from the
  InvSort rules screen.
- Moved player-inventory snapshot collection into shared Core so Catalogue,
  Search, and the tracking event mixin use the same full player inventory
  sampling path instead of duplicating menu-slot guesses.
- Changed InvSearch tracking and InvCatalogue report/catalogue totals to key new
  stacks by exact item data when NBT or data components are present, while
  keeping old plain `minecraft:item_id` tracking and report data readable.
- Changed the tracked-world selector so `Default` can cycle into the server
  supplied `Auto` profile when one is available, while manual profile selection
  remains a player override.
- Raised the public release jar size sentinel from 245,000 to 255,000 bytes for
  the intentional shared Core item-identity footprint while keeping junk-file
  and embedded-Core verification checks in place.
- Bumped the queued patch lane to `3.2.3` for coordinated right-side inventory
  button placement.
- Bumped the patch lane to `3.2.1` for the recipe-book button offset regression
  fix and launcher/instance-hardened app-data storage migration.
- Bumped the queued patch lane to `3.2.2` for world-scoped InvSort rule
  persistence.
- Scoped InvSort player-inventory rules, container defaults, screen overrides,
  and exact-container overrides to the active tracking world/profile instead of
  keeping new rules global; old-shape rule files are migrated into the
  namespace-keyed `worldRules` schema on first use.
- Published `3.2.2` through guarded GitHub Actions workflow `27502873676`,
  uploaded all 24 Modrinth compatibility-group versions, and created the
  annotated `v3.2.2` GitHub Release on source commit
  `1729c0135d6f15d7f10b6da9ed7b9990bc368ce4` without attaching GitHub jar
  assets.
- Consolidated duplicate 1.x `InventorySortDrawContexts`,
  `ClientCommandCompat`, and `HudCompat` compat wrappers into shared client
  source while the then-current 26.x lane stayed on its overlay path, then
  cleared and rebuilt the generated `build/release` artifacts with
  `buildAllVersions`.
- Moved active persistent data out of `.minecraft/inventorysort` and into
  per-feature app-data folders (`InvSort`, `InvSearch`, `InvCatalogue`, and
  `InvCore`), with first-launch legacy copy/import from the old instance-local
  folder.
- Scoped single-player tracking namespaces by launcher-instance id so same-name
  worlds in different instances do not collide in the shared app-data store,
  while multiplayer server/profile namespaces remain shared across instances
  only for the same Minecraft account.
- Raised the public release jar size sentinel to allow the intentional shared
  Core storage/migration footprint while keeping the release-jar junk-file and
  embedded-Core verification checks in place.
- Unified the InvSort rules, InvSearch results/world, and InvCatalogue report
  screens under one modern dark theme with a per-mod accent (gold for InvSort,
  blue for InvSearch, green for InvCatalogue) so the three menus read as one
  suite instead of the previous mismatched grey and ad-hoc dark panels.
- Restyled the shared text and modal icon button renderers to the new flat
  theme, so every menu in the suite picks up consistent buttons.
- Reworked the InvSort rules screen into `Slots` and `Order` tabs with an
  explicit scope selector, a live slot selection/legend panel, and
  tooltip-labelled `Protect` / `Assign Item` / `Clear` actions.
- Restyled InvSearch results as card rows with colour-coded counts (held in
  your inventory versus tracked elsewhere) and an accent-barred locations
  panel, and matched the tracked-world selector to the same theme. The search
  list redraws its frame over scrolled rows so partial rows stay contained, and
  the world selector sizes its list to the available height (no more overlapping
  controls), marks the active world, and shows each world's last-used time. The
  last-used time is recorded from active play (the shared Core stamps the
  tracked world about once a minute while tracking is confirmed) and on
  selection, so it fills in for each world as you play or switch to it.
- Restyled the InvCatalogue browser report cards and world section bands plus
  the detail item grid and selected-item sidebar, adding a share bar for an
  item's portion of the report total.
- Synchronized the Minecraft 26.x screen overlays with the shared `InvUi`
  redesign so InvSort, InvSearch, the tracked-world picker, and InvCatalogue
  use the same refreshed UI across the 1.x and 26.x rendering lanes.
- Shared the InvSort category vocabulary through Core so standalone InvSearch
  and InvCatalogue jars can use category matching without depending on the
  public InvSort feature jar.
- Moved InvSort and InvSearch screen buttons onto shared priority-ordered
  right-side slot reservations, including the Minecraft 26.x render-state
  overlays, so standalone InvSearch can occupy the top inventory button slot
  when InvSort is not installed.
- Collapsed the duplicated Minecraft 26.x publish lane into one `26.x` build
  profile and one shared `src/compat/26.x` overlay, with exact 26.x runtime
  profiles retained only for smoke testing.
- Hardened automated smoke launches with a smoke-only in-client watchdog so a
  hosted client stall fails with `INVENTORYSORT_SMOKE_TEST_TIMEOUT` instead of
  leaving the guarded publish workflow running indefinitely.
- Added a Gradle-side smoke task timeout plus targeted hosted smoke controls in
  the compatibility validation workflow, and install Flite in Linux smoke
  workflows so Minecraft narrator native-library setup does not wedge headless
  smoke launches.
- Published `3.2.3` through guarded GitHub Actions workflow `27811047206`,
  passed all 92 supported smoke launches, uploaded all 21 Modrinth
  compatibility-group versions after the 26.x profile consolidation, and
  created the annotated `v3.2.3` GitHub Release on source commit
  `05f69286f1915fdbc603a4144237fee922c7015c` without attaching GitHub jar
  assets.
- Raised the public release jar size sentinel to allow the intentional embedded
  Core footprint from the shared button-slot API while keeping the existing
  junk-file and embedded-Core verification checks active.
- Added a `docs/README.md` developer-doc index, linked the button-slot API guide
  from `AGENTS.md` and `README.md`, and renamed the TODO heading to the current
  Inventory Mods suite name.
- Bumped the queued minor release to `3.2.0` for validation and publishing.
- Refreshed the source-of-truth Modrinth project descriptions to explain the
  new InvSort rules screen, InvSearch category search, and InvCatalogue report
  browser, with selected gallery images embedded as separate page sections.
- Synced the live Modrinth project pages and galleries from the repo copy,
  uploading 9 InvSort images, 5 InvSearch images, and 7 InvCatalogue images.
- Published `3.2.0` through guarded GitHub Actions workflow `27131728812`,
  uploaded all 24 Modrinth compatibility-group versions, and created the
  annotated `v3.2.0` GitHub Release on the exact source commit used for the
  jars.
- Corrected the live InvSort `Rules: Inventory Order` Modrinth gallery and
  description screenshot after replacing the source image in `gallery/`.
- Published `3.2.1` through guarded GitHub Actions workflow `27409085355`,
  uploaded all 24 Modrinth compatibility-group versions, and created the
  annotated `v3.2.1` GitHub Release on source commit
  `878286ebde96d45d890366c0b2e350f5d080a377` without attaching GitHub jar
  assets.

### Fixed

- Fixed InvSort sort actions so they show an in-game message instead of
  silently stopping when the carried stack cannot be placed because the
  inventory is full.
- Renamed the InvSort rules screen `Assign Item` action to `Assign` and added a
  matching `Unlock` action for default-locked hotbar slots.
- Fixed InvSearch modal scroll buttons so the up/down controls sit inside the
  menu container instead of outside the frame.
- Fixed an InvSearch client launch crash caused by the optional server
  entrypoint registering the `inventorysearch:auto_world` payload on the
  physical client before the client networking receiver registered it.
- Fixed the 1.20.5-1.20.6 InvSearch server networking overlay so the optional
  auto-world packet uses the `ResourceLocation` factory available in that
  compatibility lane.
- Fixed the 26.x InvSearch networking overlay and InvCatalogue report-browser
  overlay so the optional server profile and direct report-opening changes
  compile across the 26.x publish lane.
- Fixed InvSort full-inventory sorting by using the existing hotbar-swap click
  path as a reversible buffer for layout swaps instead of depending on an empty
  cursor landing slot.
- Fixed InvSort reserved-slot sorting so empty reserved item slots can be used
  as temporary sort buffers, while the final pass clears those temporary slots
  again so reserved-empty slots stay empty after sorting.
- Fixed InvCatalogue `includeInventory` sessions so the player's inventory is
  captured when the session starts, refreshed for status/report/stop, and
  sampled from the actual player inventory including armor/offhand slots and
  any carried cursor stack.
- Changed `/inventorycatalogue stop` to open the newly saved report directly in
  the in-game report browser instead of ending at chat text that only points at
  the plain-text file.
- Fixed the recipe-book button offset regression on player inventory and
  crafting screens so the InvSort and InvSearch buttons recalculate against the
  shifted vanilla GUI position when the recipe book opens, including the
  Minecraft 26.x `GuiGraphicsExtractor` render-state path.
- Hardened `verifyReleaseJars` so public feature jars and their embedded Core
  jars fail verification if project docs, source files, build scripts, or
  source-art formats are accidentally packaged.
- Fixed shared category classification for the new `:category` searches so
  redstone items and redstone dust are matched by `:redstone` instead of being
  swallowed by the broad stone-name terrain rule, while dusts such as
  glowstone dust no longer appear under `:stone`.
- Fixed the tracked-world picker mouse-wheel handler so it only scrolls the
  saved-world list when the cursor is over that list, including the Minecraft
  26.x screen overlays.
- Delegated the legacy `InventorySorter.categoryKey` entry point to the shared
  `InventorySortCategories` helper so custom sorting, InvSearch, and
  InvCatalogue category filters cannot drift onto separate classification
  rules.
- Fixed the regenerated 26.x InvSearch screen overlay to use
  `MinecraftApiCompat.setScreen`, preserving the `26.2-pre-3`
  `client.gui.setScreen(...)` path after Minecraft removed `Minecraft#setScreen`.
- Fixed InvCatalogue report-browser layout overflow by clipping and scrolling
  the selected-item detail pane, reserving more top summary space, and keeping
  scrolled item-grid tiles inside the grid frame.
- Fixed a Minecraft `1.21.11` launch crash in the shared Core world-profile
  keybinding shim by removing named Minecraft class-string reflection from the
  `KeyMapping.Category` path and discovering the live runtime constructor
  signatures instead.
- Fixed the InvCatalogue report browser command so opening it from chat is
  queued after the chat screen closes, and `/inventorycatalogue report` with no
  active session now opens saved reports instead of dead-ending on an error.
- Hardened InvSearch and InvCatalogue persistence by writing tracker/catalogue
  JSON through temp-file swaps, keeping `.bak` copies, and recovering from
  malformed primary files without crashing client startup.
- Reduced InvSearch inventory-tracker disk churn by debouncing player-inventory
  snapshot writes, periodically flushing sustained changes, and flushing pending
  inventory history during the Search shutdown hook.
- Replaced shared world-profile raw Enter/Backspace polling with registered
  remappable keybindings, using a Core compat bridge for the older Fabric
  `KeyBindingHelper` API and the 26.x `KeyMappingHelper` API.
- Removed the latent InvSort `"Crafting"` screen-name match so crafting-like
  screens are not treated as sortable containers if buttons are exposed there.
- Fixed InvSort sorting when bundles are present by moving bundle stacks to the
  front of the selected sortable region with a hotbar-buffer swap before sorting
  the non-bundle items behind them.
- Reduced public release jar sizes by packaging only each module's declared icon
  asset, shrinking the per-mod icons to metadata-sized JPGs, and adding a
  release-jar size guard so public jars must stay below `199000` bytes.
- Fixed the Minecraft `26.x` Core entity-interaction mixin for
  `MultiPlayerGameMode`: `26.x` exposes a single `interact(Player, Entity,
  EntityHitResult, InteractionHand)` method instead of the older separate
  `interact`/`interactAt` methods, which could crash on launch when another mod
  eagerly loaded that client class.
- Fixed generated Mixin configs to use each compatibility profile's Java
  target instead of always declaring `JAVA_21`, allowing Java 17 Minecraft
  `1.20.x` smoke launches to initialize correctly.
- Hardened automated smoke testing by force-loading
  `net.minecraft.client.multiplayer.MultiPlayerGameMode` during smoke startup,
  so lazy mixin target failures are caught by the launcher gate.

### Changed

- Revised the InvSort rules screen to fit scaled Minecraft viewports, show one
  category/item-order list at a time, use clearer `Protect`/`Item Slot` slot
  actions, and support Ctrl-click plus Shift-click slot multi-selection.
- Extended the versioned icon-button shims with an optional secondary-click
  action so the InvSort rules menu can respect the mouse-input API changes from
  older `double,double,int` clicks to newer `MouseButtonEvent` clicks and the
  26.x render/input lane.
- Changed InvCatalogue report-browser item-grid count badges to use rounded
  `K`/`M`/`B` abbreviations from `1K` upward while keeping exact selected-item
  totals in the sidebar.
- Restyled the InvCatalogue report browser with darker modern-Minecraft-style
  chrome, slot-style item tiles, and local Catalogue back/close controls so it
  no longer visually follows the older InvSearch modal theme.
- Added Sort compatibility shims for hotbar swap clicks and moved bundle
  detection behind per-profile `ItemStackCompat` overlays, including the 26.x
  `ContainerInput.SWAP` path.
- Pruned the split-mod bug intake based on user decisions, added the InvSort
  bundle sorting bug, and captured the requested InvSort custom sorting/slot
  rules plus InvCatalogue GUI/snapshot-comparison feature tracks.
- Added a split-mod bug report intake checkpoint to `TODO.md`, covering
  InvSort, InvSearch, and InvCatalogue ownership, Core/shim boundaries, and
  first-pass code-audit leads for the next user-reported fixes.
- Created the GitHub `v3.1.3` tag and release for the icon refresh, pointing
  downloads to the published Modrinth versions.
- Published the `3.1.3` icon refresh release through the guarded GitHub
  Actions Modrinth workflow, uploading all 24 listed compatibility-group
  versions after the full smoke matrix passed.
- Bumped the icon refresh release to `3.1.3`, replaced the packaged public mod
  icons, and updated the live Modrinth project icons for all three public mods.
- Updated the GitHub repository About metadata with the current split-mod
  summary, InvSort Modrinth homepage, and repository topics.
- Created the GitHub `v3.1.2` tag and release that points downloads to the
  published Modrinth versions, and documented GitHub release maintenance for
  future Modrinth publishes.
- Published the `3.1.2` packaging cleanup release through the guarded GitHub
  Actions Modrinth workflow, uploading all 24 listed compatibility-group
  versions after the full smoke matrix passed.
- Bumped the queued packaging cleanup release to `3.1.2` so the smaller jars
  and refreshed metadata summaries can be published across all supported
  Minecraft compatibility groups.
- Added source-of-truth Modrinth project page copy for all three public mods
  and refreshed their metadata summaries used by loaders and mod lists.
- Updated project onboarding and release-process documentation so a fresh agent
  can find the right workflow, verification commands, release-note rules, and
  reusable compatibility-release plan without reconstructing the chat history.
- Promoted all smoke-passed Minecraft `1.20.x`, `1.21.x`, and `26.x`
  compatibility groups into one unified `3.1.1` supported publish lane,
  rebuilt the local release artifacts for all eight groups, and verified the
  Modrinth dry-run plan contains 24 uploads across InvSort, InvSearch, and
  InvCatalogue.
- Published the unified `3.1.1` release through the guarded GitHub Actions
  Modrinth workflow, uploading all 24 listed versions after the full smoke
  matrix passed.
- Added Java 17 toolchain discovery and GitHub Actions setup alongside Java 21
  and Java 25 so the full `3.1.1` publish matrix can build locally and in the
  guarded Modrinth workflow.
- Bumped the Minecraft `26.x` hotfix lane to `3.1.1` and added focused
  Modrinth-facing release notes for the launch-crash fix.
- Updated README, compatibility, and version-profile documentation to point at
  the active `3.1.1` 26.x publish lane after the hotfix.
- Researched and configured the Minecraft `26.x` candidate range plan before
  smoke testing: `26.1.2` now builds one grouped `26.1-26.1.2` candidate jar
  with exact `26.1`, `26.1.1`, and `26.1.2` smoke runtime profiles, while
  `26.2-pre-3` remains an exact provisional candidate until later 26.2 metadata
  supports a wider range.
- Completed the Minecraft `26.x` automated smoke-test step for candidate
  profiles: the grouped `26.1-26.1.2` jar now smoke-launches on exact runtimes
  `26.1`, `26.1.1`, and `26.1.2`, and the exact `26.2-pre-3` jar
  smoke-launches after matching Fabric API's prerelease `minecraft` dependency
  range.
- Promoted the smoke-passed Minecraft `26.x` profiles into the `3.1.0`
  supported publish lane: `26.1.2` now publishes the grouped
  `26.1-26.1.2` jar, `26.2-pre-3` publishes the exact pre-release jar,
  candidate profiles are cleared, and the public release notes now describe the
  validated 26.x versions.
- Published all six `3.1.0` Minecraft `26.x` versions through the guarded
  GitHub Actions Modrinth workflow with `requested_status=listed`.
- Added Java toolchain handling and manual CI support for Minecraft `26.x`
  migration work: compile/client-run tasks now request the active profile's
  `java_version`, GitHub Actions has a focused Java 25 compatibility-validation
  workflow, and the Modrinth publish workflow can select Java 21 or Java 25.
- Added Minecraft `26.x` Core helper compatibility overlays for Minecraft API
  helper calls and the Fabric command builder rename, and routed shared command
  builders/player feedback through version-selected adapters. The focused
  Core compile probe now gets past those helper breaks.
- Added the Minecraft `26.x` Core GUI/rendering abstraction: shared renderers now
  draw through `InventorySortDrawContext`, version overlays wrap `GuiGraphics`
  or `GuiGraphicsExtractor`, HUD registration is versioned, and 26.x profile
  screens/buttons use the extraction lifecycle. Focused `26.1.2` and
  `26.2-pre-3` Core compile probes now stop only at the planned
  `ClickType`/`ContainerInput` invoker work.
- Verified the Minecraft `26.x` Fabric API event/command update step:
  command-builder calls are behind `ClientCommandCompat`, HUD registration is
  behind `HudCompat`, and shared command-registration/tick-event callbacks still
  exist in the checked `26.x` Fabric API jars.
- Added Minecraft `26.x` container/mixin input adapters: shared Sort logic now
  calls a version-selected `ContainerClickCompat`, existing `1.20.x`/`1.21.x`
  builds keep `ClickType`, and `26.1.2`/`26.2-pre-3` overlays use
  `ContainerInput`. The 26.x Sort button mixin now hooks `extractRenderState`,
  and feature modules compile against Core's client jar in the non-remap lane.
  Focused `26.1.2` and `26.2-pre-3` Core plus Sort compile probes now pass.
- Added Minecraft `26.x` Search overlays for the modal screen and screen-button
  mixin. Search rendering now compiles against the `GuiGraphicsExtractor`
  `extractRenderState` lifecycle on `26.1.2` and `26.2-pre-3`, while the shared
  `GuiGraphics` implementation remains in place for `1.20.x`/`1.21.x`.
- Completed the Minecraft `26.x` feature compile pass across Core, Sort, Search,
  and Catalogue. Candidate `26.1.2` and `26.2-pre-3` profiles now pass
  `buildAllMods`, including public jar collection and metadata verification; the
  source-jar task now applies the same profile-driven shared-source exclusions as
  client compilation.
- Added profile-selected remap vs non-remap build plumbing for Minecraft
  `26.x`: `unobfuscated_minecraft=true` profiles now use
  `net.fabricmc.fabric-loom`, normal `implementation` dependencies, plain `jar`
  release artifacts, and normal Core project dependencies while the existing
  `1.20.x`/`1.21.x` profiles keep the remapped Loom path.
- Added `gradle/release-notes/3.1.0.md` as the running user-facing Modrinth
  changelog for the planned Minecraft `26.x` support release, and clarified in
  `AGENTS.md` that `CHANGELOG.md` remains the repo-facing engineering history.
- Recorded the Minecraft `26.x` forward-compatibility roadmap in `TODO.md`,
  keeping shared source anchored to the proven `1.20.x`/`1.21.x` baseline while
  adding `26.x` as forward candidate profiles with Java 25, non-remap Loom,
  Core API, GUI/rendering, command/HUD, container/mixin, smoke-test, and
  promotion tasks.
- Changed the repo and Fabric metadata license to LGPL-3.0-only to match the Modrinth projects.
- Added `AGENTS.md` with the project workflow for updating `TODO.md`, updating this changelog, verifying, and committing after each major change.
- Recorded the split and multi-version migration roadmap in `TODO.md` so it survives future context compaction.
- Added the initial Core foundation with shared mod id/logger ownership and event contracts for namespace changes, container snapshots, and inventory snapshots.
- Routed container/inventory snapshot handling and namespace-change handling through Core events, with Search and Catalogue now subscribed via feature bridge classes.
- Split catalogue and world-profile command implementation into separate command classes.
- Moved split-mod commands to feature-specific roots: `/inventorycatalogue ...`, `/inventorycatalogue world ...`, and `/inventorysearch world ...`.
- Split sort/search screen-button ownership and added separate Core/Search/Catalogue client entrypoints as preparation for public modules.
- Added Gradle subprojects for Core, Sort, Search, and Catalogue. The three public feature jars now build separately and each nests the shared Core jar.
- Added `collectReleaseJars` and updated `buildAllMods` so publish-ready Sort, Search, and Catalogue jars are collected under `build/release/<profile_id>/`.
- Added Minecraft version profiles and upgraded the Gradle wrapper to 9.4.0 so 26.x migration profiles can be configured separately from the current release target.
- Extended Minecraft version profiles into compatibility-group build profiles with
  `profile_id`, `minecraft_dependency`, `modrinth_game_versions`, and
  `compat_group` metadata.
- Release jars now collect under `build/release/<profile_id>/`, and
  `verifyReleaseJars` checks generated Fabric metadata against the active profile.
- Added `src/compat/<compat_group>/` overlay wiring for version-specific API
  adapter sources.
- Added separate public mod icon assets for Inventory Sort, Inventory Search,
  and Inventory Catalogue, and wired each module's Fabric metadata to its own
  icon.
- Added CI validation tasks for supported and candidate Minecraft profiles,
  including a smoke-test matrix gate for publishable profiles.
- Added automated client smoke launches through a dedicated `smokelaunch`
  project. CI now launches packaged release jars as Sort-only, Search-only,
  Catalogue-only, and all-three installs across the validation runtimes.
- Added a `1.21.9-1.21.10` candidate compatibility profile that compiles and
  builds release jars with range metadata, and now passes automated client
  smoke launches on both `1.21.9` and `1.21.10`.
- Added broad candidate compatibility groups for `1.21.6-1.21.8`,
  `1.21-1.21.5`, `1.20.5-1.20.6`, and `1.20-1.20.4`, with exact runtime smoke
  profiles for every covered `1.20.x` and `1.21.x` version.
- Added compatibility shims for older Minecraft API shapes, including chest
  neighbor lookup, window handle access, HUD pose/matrix calls, single-player
  server directory paths, item stack components vs tags, recipe book screen
  presence, mouse wheel method signatures, and older button render overrides.
- Recorded passing automated smoke results for the full `1.20.x` and `1.21.x`
  candidate matrix, then promoted those smoke-passed profiles to supported for
  the `3.0.0` release.
- Added `publishValidation` and `smokeTestSupportedClients` as a fast
  supported-only pre-publish gate, plus `smokeTestSelectedClients` filters for
  local smoke-test spot checks.
- Added guarded Modrinth publishing automation for the three public projects,
  including dry-run upload planning, supported-profile-only publishing, token
  handling through `MODRINTH_TOKEN`, and a manual GitHub Actions workflow.
- Bumped the focused Modrinth validation release to `2.6.4` and corrected the
  InvSearch project id used by publishing automation.
- Validated the guarded GitHub Actions Modrinth publish workflow by uploading
  unlisted `2.6.4` versions for InvSort, InvSearch, and InvCatalogue on
  Minecraft `1.21.11`.
- Changed Modrinth publishing to use concise per-version release notes from
  `gradle/release-notes/<mod_version>.md` instead of reposting the whole
  project changelog.
- Bumped the public release target to `3.0.0`, added
  `gradle/release-notes/3.0.0.md`, and promoted the supported Modrinth publish
  matrix to cover Minecraft `1.20.x` and `1.21.x` compatibility groups.
- Verified the full `3.0.0` supported matrix with `ciValidation`, including all
  six compatibility groups and automated standalone/all-public smoke launches.
- Published all 18 `3.0.0` compatibility-group versions through the guarded
  GitHub Actions Modrinth workflow with `requested_status=listed`.
- Changed the automatic GitHub push/PR build to run the fast default-profile
  `buildAllMods` task, leaving the expensive smoke matrix in the manual
  Modrinth publish workflow before upload.
- Moved target-specific custom button render hooks into `1.21.9-1.21.10` and
  `1.21.11` compat overlays while keeping the shared drawing logic in Core.
- Added `COMPATIBILITY.md` with the Minecraft version probe matrix and Modrinth listing recommendation.
- Confirmed the current split release jars should be published for Minecraft `1.21.11` only until version-specific builds pass compile and launch testing.
- Documented the compatibility-group profile strategy: one build profile may produce
  one jar for a tested range of Minecraft versions, with CI smoke testing required
  before Modrinth publishing.
- Expanded the roadmap so CI validation becomes step 8 and Modrinth publishing
  automation moves to step 9.
- Confirmed the rebuilt split release jars launch in normal launcher installs individually and together.

### Fixed

- Fixed split release jars embedding the development-namespaced Core jar, which could crash client entrypoints in normal launcher installs. Public jars now embed the remapped Core jar and `clean build` verifies this.
- Corrected the Fabric metadata icon path to use the checked-in `assets/inventory-sort/icon.png` asset.
- `verifyReleaseJars` now checks that each public jar's declared icon path is
  present in the packaged jar.
- GitHub Actions publish validation still gates Modrinth uploads with supported
  profile builds and smoke launches while normal push/PR builds stay fast.
- Fixed the first `1.21.9-1.21.10` compile blockers by adapting dimension id
  access and avoiding version-specific minecart entity class imports in shared
  identity code.
- Fixed broad `1.20.x` and earlier `1.21.x` compile/runtime launch blockers by
  moving API-sensitive calls behind version-selected compat overlays.

### Removed

- Removed unused Fabric template scaffolding: the unused `InventorySort` initializer, unused `ExampleMixin`, and unused client mixin config referencing the missing `ExampleClientMixin`.
