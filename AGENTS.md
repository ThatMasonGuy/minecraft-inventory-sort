# AGENTS.md

## Fresh Agent Start Here

Read these files before making changes:

1. `AGENTS.md` for workflow rules and verification expectations.
2. `TODO.md` for the current checkpoint, confirmed behavior, and active backlog.
3. `README.md` for the user-facing mod shape and basic build commands.
4. `COMPATIBILITY.md` for the currently supported Minecraft ranges.
5. `gradle/version-profiles/README.md` for profile metadata, Java toolchains,
   compat overlays, and candidate-vs-supported rules.
6. `gradle/smoke-tests.md` for local spot checks and the full smoke matrix.
7. `gradle/modrinth-publishing.md` for release notes, secrets, dry runs, and
   guarded publishing.
8. `gradle/modrinth-project-pages.md` for the shared Modrinth and CurseForge
   listing source, read-only checks, guarded updates and verification log.
9. `gallery/README.md` for Modrinth gallery assets, banner selectors, and
   description image selectors.
10. `docs/README.md` for developer-facing docs that do not belong in the
    release/publishing playbooks.
11. `docs/button-slot-api.md` when touching inventory/container button
    placement, companion-mod button interoperability, or right-side slot
    reservations.
12. `gradle/compatibility-release-playbook.md` for the portable compatibility
   and CI plan that can be adapted to other mods.
13. `docs/multiloader-roadmap.md` when touching Forge, NeoForge, loader
    abstraction, loader-aware packaging, or the unified build/publish pipeline.
14. `gradle/neoforge-porting.md` and `gradle/forge-porting.md` for native
    builds, exact loader pins and candidate evidence.
15. `docs/functional-compatibility-tests.md` for gameplay, reconnect and
    manual acceptance checks.
16. `docs/forge-for-other-mods.md` and `docs/next-mod-forge.md` when
    maintaining the reference for porting another mod. Use the target
    repository's directions and keep InvSuite read-only during that port.

After reading the docs, run `git status --short` before editing. Preserve any
unrelated user changes.

## Project Workflow

- Keep the repo in a clean checkpoint-driven state while maintaining the split
  mods and multi-version release pipeline.
- After each major change or implementation step:
  1. Update `TODO.md` with the completed work, current state, and next relevant task.
  2. Update `CHANGELOG.md` with the repo-facing engineering history.
  3. Update `gradle/release-notes/<mod_version>.md` when the change is
     user-facing for the release being prepared. Keep internal CI, shim,
     refactor and docs housekeeping out of store release notes.
  4. Run the appropriate verification command.
  5. Commit the change before starting the next major step.
- Verification command ladder:
  - Docs-only changes: `git diff --check`.
  - Normal local/push sanity check: `.\gradlew.bat buildAllMods --no-daemon --console=plain`.
  - Targeted Minecraft profile build:
    `.\gradlew.bat buildAllMods "-Pminecraft_version_profile=<profile>" --no-daemon --console=plain`.
  - Offline tests and release metadata checks use
    `python -B -m unittest discover -s scripts`.
  - Rebuild all supported Fabric groups with
    `.\gradlew.bat buildAllVersions --no-daemon --console=plain`.
  - Rebuild the other supported groups with
    `.\gradlew.bat buildAllVersions "-Pminecraft_loader=neoforge" --no-daemon --console=plain`
    and `.\gradlew.bat buildAllVersions "-Pminecraft_loader=forge" --no-daemon --console=plain`.
  - Use the same commands as the release workers for one group with
    `python -B scripts/validate.py <key>`. See `gradle/smoke-tests.md` for
    Java variables, EULA path and loader prefixes. Run Fabric launches
    serially in a checkout. Never mix proofs from different jars.
  - Focused launcher spot check:
    `.\gradlew.bat smokeTestSelectedClients "-Pinventorysort_smoke_profiles=<profile_id>" "-Pinventorysort_smoke_game_versions=<version>" "-Pinventorysort_smoke_install_sets=<install_set>" --no-daemon --console=plain`.
  - Full local matrix only when explicitly needed:
    `.\gradlew.bat ciValidation --no-daemon --console=plain`.
- Before either store's publish or dry run for a new `mod_version`, add a
  concise per-release note file at `gradle/release-notes/<mod_version>.md`.
  Both stores use this changelog for that version. Do not rely on the full
  `CHANGELOG.md` or the whole `## Unreleased` section for store uploads.
- Keep the active `gradle/release-notes/<mod_version>.md` file updated as
  user-facing changes accumulate for that Modrinth release. Put internal build,
  shim, CI, docs, and migration details in `CHANGELOG.md` and `TODO.md`
  instead.
- Run `python -B scripts/sync_modrinth_page.py` and
  `python -B scripts/sync_curseforge_page.py` after listing changes.
  Keep the listing tools independent of release uploads. Use public reads
  by default and test writes against mocks. Live store edits, uploads and
  merging require explicit authorization.
- Keep both stores' project copy and gallery assets source-controlled. Long
  descriptions live in `gradle/modrinth-project-pages.md`; uploadable gallery
  images and metadata live under `gallery/`. Root images in each mod folder are
  uploaded to that mod's gallery, while `banner/` and `description_images/`
  contain selector copies only and must not be uploaded as extra images.
- Use `.\scripts\sync-modrinth-project-pages.ps1 -DryRun` before live
  Modrinth project-page or gallery updates. Use `-ReplaceGallery` only when the
  local `gallery/` folders should become the complete live gallery set.
- If multiple major changes happen in one session, stop between each major boundary to update `TODO.md`, update `CHANGELOG.md`, verify, and commit.
- Keep commits focused. Do not bundle unrelated split, cleanup, publishing, or version-migration work into one commit.
- Before editing or committing, check `git status --short` and preserve any user changes that are unrelated to the current task.

## Local vs GitHub Validation

- Use local `buildAllMods` for rapid development.
- Use `buildAllVersions` when changing profile metadata, compat overlays,
  release packaging, or anything that should compile across every supported
  publish profile.
- Use `smokeTestSelectedClients` for focused launcher checks around a suspected
  runtime issue.
- Prefer the manual GitHub Actions `modrinth publish` workflow for the full
  supported smoke matrix. It installs Java 17, Java 21, and Java 25, runs under
  `xvfb`, and avoids locking the local machine for close to an hour.
- The manual workflow covers both stores. Rehearse with `dry_run=true`,
  verify a skipped live step, and audit a full run with
  `python -B scripts/audit_rehearsal.py <run-id>`. Never repeat a live
  dispatch to recover one failed upload. Follow the recovery guide.
- Real store uploads should go through the guarded GitHub workflow unless
  the user explicitly asks for a local `publishModrinth`.
- After every successful real Modrinth publish, create an annotated Git tag
  named `v<mod_version>` on the released source commit and create a GitHub
  release for that tag. The GitHub release should not attach jar assets;
  Modrinth is the canonical download surface. Link the public Modrinth projects,
  the uploaded Modrinth version URLs, the release source commit, and the
  successful publish workflow run.

## Major Change Boundaries

Examples of major boundaries for this project:

- Baseline cleanup or metadata correction.
- Core extraction.
- Event bus or namespace-change refactor.
- Splitting Sort, Search, or Catalogue into separate modules.
- Gradle build/publish task changes.
- Modrinth publishing configuration.
- GitHub release/tag publishing configuration.
- Minecraft/Fabric/Loom version migration.

## Current Direction

- Keep user installation simple: each public feature mod should be installable on its own.
- Shared Core code should be packaged so users do not need to download a separate Core mod manually.
- Keep Sort, Search, and Catalogue as separate public mods while packaging the
  shared Core internally so users can install any one feature mod by itself.
- Treat Minecraft version profiles as release compatibility groups, not necessarily
  one profile per exact patch version. A profile should compile one jar from one
  anchor Minecraft version, list every Minecraft version that exact jar has passed
  smoke testing on, and publish only those tested game versions to either store.
- Prefer as few supported build/release profiles as possible. Broaden an
  existing compatibility-group profile when one compiled jar can cover multiple
  exact smoke-tested runtimes; add a new supported profile only when source,
  dependency, metadata, or runtime validation proves the jar must split.
- Each `gradle/loader-profiles/<loader>.properties` manifest owns its
  `supported_minecraft_version_profiles` and
  `candidate_minecraft_version_profiles` lists. Release folders use
  `<loader_id>/<profile_id>`, and Modrinth suffixes use both identities;
  `profile_id` can be broader than the profile file name.
- On Forge use the group names in `forge/profiles.json`. Its `runtimes`
  keys are the only exact games in each group. `26.1-26.3` shares the
  `26.x` source overlay. See `gradle/forge-porting.md` for native setup.
- For Fabric's final Minecraft 26.2 lane, keep `26.x.properties` as the single
  supported release profile unless real API/dependency drift proves a split is
  necessary. It compiles from final `26.2`, publishes with profile id
  `26.1-26.2`, and uses the shared `src/compat/26.x` overlay.
  `26.1.properties`, `26.1.1.properties`, `26.1.2.properties`, and
  `26.2.properties` are exact runtime-only smoke profiles. Stable 26.3 and
  26.4-26.4.1 have their own release profiles. Support stable Minecraft
  releases only. Exclude snapshots,
  pre-releases and release candidates from the build and publish matrix.
  Verify game IDs against Mojang's release manifest. Pinned loader and
  toolchain versions may have different release channels.
- Require successful metadata and launch checks on every claimed
  Minecraft version before either store can receive a file. Each exact
  game needs all four client installations and a Search-only dedicated
  server. All 1.21.1 groups also require the stock-server gameplay
  test and reconnect. Keep store tokens out of builds and launches.
- `forge/profiles.json` and `modules/neoforge/profiles.json` define native groups, pins and
  adapter order. Keep the isolated ModDevGradle and ForgeGradle projects,
  the shared wrapper, and one `mod_version` in `gradle.properties`.
- Keep `CHANGELOG.md` as the broad repo history. Keep store release
  notes focused, version-specific, and user-facing in `gradle/release-notes/`.
