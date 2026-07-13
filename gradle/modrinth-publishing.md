# Modrinth Publishing

Modrinth publishing is driven by supported loader/Minecraft tuples only.
Loaders in `candidate_minecraft_loaders` and profiles in a loader manifest's
`candidate_minecraft_version_profiles` are ignored until both the loader and
tuple are explicitly promoted. A supported Fabric profile cannot implicitly
make the matching Forge or NeoForge tuple publishable.

## Tasks

```powershell
.\gradlew.bat publishValidation
.\gradlew.bat prepareModrinthUploads
.\gradlew.bat publishModrinthDryRun
.\gradlew.bat publishModrinth -Pmodrinth_confirm_publish=true
```

- `publishValidation` builds and smoke-tests supported profiles only.
- `prepareModrinthUploads` runs `publishValidation`, validates loader-aware
  upload metadata, and writes `build/modrinth/upload-plan.json`.
- `publishModrinthDryRun` performs the full local validation path without
  calling the Modrinth API.
- `publishModrinth` performs the real upload and requires
  `-Pmodrinth_confirm_publish=true`.

## Secrets

Real uploads require a Modrinth personal access token with `VERSION_CREATE`
scope. Provide it through one of these non-repo locations:

```powershell
$env:MODRINTH_TOKEN="..."
.\gradlew.bat publishModrinth -Pmodrinth_confirm_publish=true
```

or a user-level Gradle property such as `%USERPROFILE%\.gradle\gradle.properties`:

```properties
modrinth_token=...
```

Do not store tokens in this repository.

## Release Notes

Modrinth changelogs come from a concise per-version release note file:

```text
gradle/release-notes/<mod_version>.md
```

For example, `mod_version=3.0.0` requires:

```text
gradle/release-notes/3.0.0.md
```

The publish tasks fail if the release note file is missing or blank. This keeps
Modrinth uploads focused on what changed in that release instead of reposting
the entire project changelog.

Update the active release note file as user-facing changes accumulate for the
release being prepared. Examples include new features, user-visible fixes,
newly supported Minecraft versions, command changes, config changes, and install
or compatibility notes. Do not include internal-only build rewiring, CI
plumbing, docs cleanup, or implementation details unless they change what users
should know before installing the release.

Use `CHANGELOG.md` for the broad repo history, and use
`gradle/release-notes/<version>.md` for the exact Modrinth-facing notes. To test
or publish with a different notes file, pass:

```powershell
.\gradlew.bat publishModrinthDryRun "-Pmodrinth_changelog_file=gradle/release-notes/3.0.0.md"
```

## Project Page Copy

Modrinth project summaries and long descriptions are tracked in:

```text
gradle/modrinth-project-pages.md
```

Modrinth gallery assets are tracked in:

```text
gallery/
```

Update this file before changing live Modrinth project metadata. The publishing
tasks upload version files and per-version changelogs only; they do not update
the project summary, project body, gallery, categories, or other page-level
metadata.

The `gallery/<mod>/banner` and `gallery/<mod>/description_images` folders are
selectors made of copies of root gallery images. Do not upload those selector
copies separately. The leading number in each root gallery file name controls
the Modrinth gallery ordering, and `gallery/metadata.json` supplies the image
title and description.

Project-page and gallery updates are synced separately from version uploads:

```powershell
.\scripts\sync-modrinth-project-pages.ps1 -DryRun
.\scripts\sync-modrinth-project-pages.ps1 -ReplaceGallery
```

The script reads `MODRINTH_TOKEN` from the process environment or `.env`. It
updates project summaries, long descriptions, gallery image metadata, and
gallery images. Description Markdown may reference selected gallery images with
`modrinth-gallery://<mod>/<file>`, and the sync script resolves those
placeholders to the uploaded Modrinth CDN URLs before patching the live page.

GitHub Actions also has a manual `modrinth project pages` workflow for this
page-level sync. Its dry-run mode validates the source metadata without writing
to Modrinth; the live mode uses the repository `MODRINTH_TOKEN` secret.

## Project IDs

The public Modrinth project IDs are stored in `gradle.properties`:

- Inventory Sort: `modrinth_inventorysort_project_id`
- Inventory Search: `modrinth_inventorysearch_project_id`
- Inventory Catalogue: `modrinth_inventorycatalogue_project_id`

Fabric API is added as a required project dependency through
`modrinth_fabric_api_project_id` for Fabric uploads only. Forge and NeoForge
artifacts embed Core and do not declare Fabric API.

## Version Numbers

When only one loader and one supported profile exist, Modrinth
`version_number` can be the plain mod version, such as `2.6.3`.

When multiple supported loaders or profiles exist, the default `auto` behavior
appends the loader and profile id to keep Modrinth version entries unique per project, such
as:

```text
3.0.0+fabric-mc1.21.11
3.0.0+fabric-mc1.21.9-1.21.10
3.0.0+fabric-mc1.20-1.20.4
3.0.0+forge-mc1.21.11
3.0.0+neoforge-mc1.21.11
```

Override with `-Pmodrinth_profile_version_suffix=always` or
`-Pmodrinth_profile_version_suffix=never` if needed.

Upload jars are read from `build/release/<loader_id>/<profile_id>/`, and every
plan entry records `loader_id`, a matching Modrinth `loaders` value, and the
loader-qualified version number. Fabric entries retain the required Fabric API
dependency; Forge and NeoForge entries have no external Core or Fabric API
dependency because Core is embedded.

## Useful Options

```powershell
.\gradlew.bat publishModrinthDryRun "-Pmodrinth_requested_status=unlisted"
.\gradlew.bat publishModrinthDryRun "-Pmodrinth_version_type=beta"
.\gradlew.bat publishModrinthDryRun "-Pmodrinth_featured=true"
```

GitHub Actions has one manual `modrinth publish` workflow for Fabric, Forge,
and NeoForge. Its validation matrix must complete a dry run for all three
loaders before any live upload job starts; live loader uploads are serialized.
Dry-run mode does not require `MODRINTH_TOKEN`; real publishing requires the
repository secret `MODRINTH_TOKEN`. The workflow installs Java 17, Java 21,
and Java 25 toolchains before running the full supported-profile publish gate.
ForgeGradle runs on Java 21; other profile toolchains still follow each
Minecraft profile's `java_version`.

For normal development, run local fast builds such as `buildAllMods`, commit,
push, and then use the manual `modrinth publish` workflow when ready to release.
The regular push/PR workflow is intentionally quick; the Modrinth workflow runs
the expensive supported-profile build and smoke gate before upload.

## GitHub Tags And Releases

Every real Modrinth publish should also get a GitHub tag and GitHub release.
Do this after the Modrinth workflow succeeds and the upload/version IDs are
known.

- Create an annotated Git tag named `v<mod_version>` on the released source
  commit. For publish-record commits, tag the commit that represents the actual
  shipped source state, not a later documentation-only follow-up.
- Create a GitHub release titled for the published version, such as
  `Inventory Mods 3.1.2`.
- Do not attach GitHub jar assets. Modrinth is the canonical download surface,
  and GitHub should provide only source archives plus links.
- The release body should link to each public Modrinth project, list the
  published Modrinth version URLs for each compatibility group, and include the
  release source commit plus the successful `modrinth publish` workflow URL.
- After creating the release, record the GitHub release URL in `TODO.md` and
  add a short repo-facing note to `CHANGELOG.md`.

Useful commands:

```powershell
git tag -a "v<mod_version>" <released_commit> -m "Inventory Mods <mod_version>"
git push origin "v<mod_version>"
gh release create "v<mod_version>" --title "Inventory Mods <mod_version>" --notes-file <notes-file> --latest
```

## API References

- Modrinth API overview: `https://docs.modrinth.com/api/`
- Create version endpoint: `https://docs.modrinth.com/api/operations/createversion/`
