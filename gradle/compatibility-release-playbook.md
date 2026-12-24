# Compatibility Release Playbook

## Next stable Minecraft update

Keep each mod independently installable. Reuse the existing build group
for each loader until the same packaged bytes fail a concrete check.
For a different mod start with [the Forge porting guide](../docs/forge-for-other-mods.md)
and [Codex prompt](../docs/next-mod-forge.md).

1. Check [Mojang's version manifest](https://piston-meta.mojang.com/mc/game/version_manifest_v2.json)
   for `type=release`, then verify the loader, API and JDK required by
   the game. Omit snapshots and release candidates. A loader beta pin
   is independent of the Minecraft release channel.
2. Start from the nearest compatible group. Keep the anchor and add an
   exact runtime to the test set. If the advertised range changes, update
   the release ID, game metadata and smoke history key together. Try the
   existing adapter before adding source files. Keep the released
   commit intact. On the working branch put an expanded Forge group
   in the candidate list and remove its superseded entry. See
   [promotion steps](forge-porting.md#updating-for-a-new-stable-game).
3. Run the [focused checks](smoke-tests.md) for each new game. Test all
   four client installs and the dedicated Search server. Repeat for
   every existing game in the proposed group using the same packaged
   files. Keep the logs and hashes. Separate a game only if API, runtime
   dependency or metadata differences require a separate file.
4. Update `gradle/smoke-tests.json` and the loader manifest together.
   Keep exact Fabric launcher files and ensure the supported groups
   have no overlapping games. Recheck [compatibility](../COMPATIBILITY.md),
   the README, current release notes and the top checkpoint.
5. Rebuild the affected loaders and run `python -B -m unittest discover -s scripts`.
   After source review, rehearse both stores through the manual workflow.
   Check the plans with `python -B scripts/audit_rehearsal.py <run-id>`.
   See [publishing and recovery](modrinth-publishing.md). Keep
   [project listings](modrinth-project-pages.md) independent.

| Change | Owning source |
| --- | --- |
| Release version and project IDs | `gradle.properties` and the ID allowlist in `scripts/projects.py` |
| Supported and candidate groups | `gradle/loader-profiles/<loader>.properties` |
| Fabric anchor and exact loader/API pins | `gradle/version-profiles/*.properties` |
| NeoForge anchor, pins, Java and adapters | `modules/neoforge/profiles.json` and [porting guide](neoforge-porting.md) |
| Forge anchor, pins, Java, pack formats and adapters | `forge/profiles.json` and [porting guide](forge-porting.md) |
| Local and hosted validation | `scripts/validate.py` and `scripts/artifacts.py` |
| Upload planning and recovery | `scripts/publish.py` and `.github/workflows/modrinth-publish.yml` |

## Core Idea

Build one jar per public feature and **compatibility group**. A
compatibility group compiles against one anchor Minecraft version, then only
claims the exact Minecraft versions that same jar has passed launcher smoke
testing on.

This keeps publishing honest while avoiding needless duplicate builds for patch
versions that share the same API shape.

Use the fewest supported build profiles that can honestly pass validation. Add
or keep a separate supported profile only when the same compiled jar cannot
cover the target runtimes because of source, dependency, metadata, or smoke-test
drift.

## Loader And Profile Model

A loader manifest records `loader_id`, loader status, and separate supported
and candidate Minecraft-profile lists.

Forge and NeoForge use JSON group keys, `anchor`, `java`, `compat`,
`sources` and an exact `runtimes` map of game to loader pin. Forge
also records `pack` formats. Inspect [the rendered Forge example](../docs/forge-for-other-mods.md#one-group-from-source-to-jar)
for the relationship between pins and allowed dependency ranges.

Fabric uses the following properties.

- `minecraft_version`: the compile anchor used by Loom and mappings.
- `profile_id`: the release folder and Modrinth suffix, such as
  `1.21.9-1.21.10`.
- `minecraft_dependency`: the loader dependency range written into mod metadata.
- `modrinth_game_versions`: exact game versions to list after smoke testing.
- `compat_group`: optional source overlay folder for version-specific APIs.
- `java_version`: the Java toolchain required by that Minecraft version.
- Loader/build-tool versions, such as Fabric Loader, Fabric API, and Loom.

Keep two profile lists:

- `candidate_minecraft_version_profiles`: builds or experiments that are not
  publishable yet.
- `supported_minecraft_version_profiles`: profiles that have compiled, passed
  launcher smoke testing for every listed game version, and can be published.

Release and smoke identity is `<loader_id>/<profile_id>`. Native loaders
use the JSON group name as `profile_id`. Fabric's profile lists use
file names and `profile_id` can be a broader release range.
Fabric uses `26.x.properties` to build from
26.2 for stable versions 26.1, 26.1.1, 26.1.2 and 26.2. Its output
folder is `fabric/26.1-26.2`. The four exact files support runtime checks.

## Source Layout

Keep shared behavior in the normal source tree. Add compatibility overlays only
for API drift that cannot compile across the whole range.

Suggested layout:

```text
src/client/java/
src/compat/<compat_group>/client/java/
src/compat/<compat_group>/client/resources/
```

Prefer small adapters, wrappers, or replacement mixins over copying whole
feature classes into compat groups.

## Verification Ladder

Use a fast local loop and move expensive proof to CI:

1. Local default-profile build for normal development.
2. Targeted profile build when touching a specific Minecraft version.
3. Build all supported profiles when changing metadata, overlays, packaging, or
   shared code with cross-version risk.
4. Focused launcher smoke test for suspected runtime issues.
5. Full smoke matrix in GitHub Actions before publishing.

For single-mod repos, the smoke matrix can be simpler than Inventory Sort's
four client installs and one dedicated server. Launch the packaged jar
on each claimed side for every game in Fabric's `modrinth_game_versions`
or the native group's `runtimes`. Add a gameplay check for the feature.

## Publishing Gate

Publishing should only target supported profiles.

Before publishing:

1. Bump `mod_version`.
2. Create or update `gradle/release-notes/<mod_version>.md` with user-facing
   changes for that release.
3. Build every supported profile.
4. Verify nested jars, sides, dependency declarations and store metadata.
5. Run launcher smoke tests for every listed game version.
6. Rehearse both stores and verify their hashes against the tested jars.
7. Publish through a guarded manual workflow after review.

Do not list a Minecraft version on Modrinth because it "probably works". List it
only after the exact packaged jar has launched on that version.

## Local vs GitHub

Local development should stay fast. The normal push/PR workflow should run a
default-profile build and metadata checks. The manual publish workflow should
install all required Java toolchains, run the expensive smoke matrix under a
virtual display, and publish only after that gate passes.

This keeps the developer machine free for quick iteration while still making the
public release path strict.

## Release Notes

Keep two changelog tracks:

- `CHANGELOG.md`: broad repo history, including internal build, CI, migration,
  and implementation details.
- `gradle/release-notes/<mod_version>.md`: concise store notes for
  users installing that specific version.

Update release notes as user-facing changes happen. Skip internal-only docs,
CI, or refactor details unless they affect install, compatibility, commands, or
visible behavior.
