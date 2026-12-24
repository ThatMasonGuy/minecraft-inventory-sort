# InvSuite release publishing

Use the manual **modrinth publish** workflow for either store. It defaults
to a read-only rehearsal of all supported groups. Project descriptions
use [a separate workflow](modrinth-project-pages.md).

## 3.6.0 scope

The full selection has 9 Fabric, 9 Forge and 10 NeoForge groups. Expect
84 files per store and 168 upload plans. The Forge game list excludes
1.20.5 and 1.21.2 even where the display name spans a gap. Check both
stores against the exact keys in [the manifest](../forge/profiles.json).
See the [published file index](verification/3.6.0-release.json).

## Rehearse

On the pushed branch, run the tests and choose a single dispatch.
The first workflow command covers all supported files on both stores.

~~~powershell
python -B -m unittest discover -s scripts
$branch = git branch --show-current
gh workflow run modrinth-publish.yml --ref "$branch" -f dry_run=true -f destination=both
~~~

For a smaller rehearsal choose one of these alternatives. The Forge-only
example produces three files per store. Check its five exact games
against [the packaged example](../docs/forge-for-other-mods.md#one-group-from-source-to-jar).

~~~powershell
$branch = git branch --show-current
gh workflow run modrinth-publish.yml --ref "$branch" -f dry_run=true -f destination=both -f release_profiles=forge-1.21-1.21.5
~~~

For a mixed-loader Modrinth rehearsal, use the following command.

~~~powershell
$branch = git branch --show-current
gh workflow run modrinth-publish.yml --ref "$branch" -f dry_run=true -f destination=modrinth -f "release_profiles=26.x,neoforge-26.1-26.2,forge-1.21.11"
~~~

Use the Fabric properties filename without its extension, or prefix a
native range with forge- or neoforge-. Leave release_profiles blank for
all groups. The optional release_features list takes sort, search and
catalogue. Use one profile and one feature to recover a single file.
Even a single-feature selection validates the full suite. Candidates
are rejected. Release folders are build/release/<loader>/<profile_id>.
The group ID can differ from the filename, as with Fabric 26.x.

Set mod_version in gradle.properties and write the player-facing
gradle/release-notes/<mod_version>.md before every rehearsal. Keep the
engineering record in CHANGELOG.md. Filename suffixes for CurseForge
and Modrinth version numbers include the loader and compatibility group.
The store files contain identical bytes. Core stays private.

| Feature | Modrinth | CurseForge | Sides |
| --- | --- | ---: | --- |
| InvSort | V38RsqtI | 1866991 | Client |
| InvSearch | wIOLlhbN | 1866995 | Client and optional server |
| InvCatalogue | rV7fRk8Z | 1866996 | Client |

The Fabric API dependency is required only for Fabric, using P7dR8mSH
and 306612. The isolated preflight resolves actual numeric CurseForge
labels using CURSEFORGE_TOKEN. Preflight first requires every
selected game to be a release in Mojang's version manifest. A missing or ambiguous label always blocks the
plan. The independent validation workers have no author tokens. They
build once, check the nested Core and run every exact installation.
The release job downloads those same files and logs, repeats package
and hash checks across **all** selected groups, then records plans in
release-report. Check every filename, project ID, exact game list,
loader, side, dependency, notes and digest. Inspect the job conclusions
and confirm the live step was skipped during a rehearsal.

## Audit a complete rehearsal

See the [3.6.0 rehearsal](verification/3.6.0-rehearsal.md) for the
28-group run and [3.5.0](verification/3.5.0-rehearsal.md) for the
previous matrix. Both describe the store plans and link to audit results.
For published files use the [release record](verification/3.6.0-release.md)
and compare against the actual upload receipts.

From a checkout of the rehearsed source, use Python 3.11+ and a GitHub
CLI login with read access. Supply the run ID from the URL and use the
default listed release inputs for both stores with all profiles and
features. This command has no upload or listing operations.

~~~powershell
$runId = Read-Host 'Complete rehearsal run ID'
python -B scripts/audit_rehearsal.py $runId
~~~

The audit checks workflow conclusions and the skipped publish step.
It reads the preflight log, downloads the selected attempt's plans and
validated archives and checks every nested jar, installation report,
gameplay result, SHA-256 and SHA-512. It checks both store payloads,
including numeric CurseForge IDs, against this checkout. Review
build/rehearsals/<run-id>-<attempt>/audit.json for the tested source,
runtime pins, launch counts and per-feature hashes. Verify selected or
non-default plans directly in release-report instead.

If an external download fails during a confirmed dry run, inspect the
worker first. When the problem is transient and the run has finished,
use `gh run rerun $runId --failed`. Keep all successful validation
archives for the final gate. Never rerun live uploads this way.

## Authorized release only

Obtain separate approval. Dispatch from current main with dry_run=false
and the same validated selections. Only a new dispatch can write. The
default release type is release. Alpha and beta are also supported.
Use listed visibility for both stores. Draft and unlisted are restricted
to Modrinth. Only the release step gets MODRINTH_TOKEN and/or
CURSEFORGE_TOKEN for writes. Never put credentials in a command, repo,
artifact or PR. The legacy Gradle Modrinth tasks remain
available for explicitly requested local use on all three loaders. Use
the guarded workflow for the unified suite.

## Local Modrinth compatibility checks

The loader-specific publishValidation task runs before local plan
generation. Select unprefixed manifest group names with the Gradle
property below. Local plans go to build/modrinth/upload-plan.json.
Use the workflow for CurseForge or a mixed-loader selection.

~~~powershell
.\gradlew.bat publishModrinthDryRun "-Pminecraft_loader=neoforge" "-Pmodrinth_release_profiles=1.21.11" --no-daemon --console=plain
~~~

The legacy publishModrinth task still requires explicit local authorization,
the confirmation property and an external token. Never provide that
token for a dry run.

## Recovery after an interruption

Stop and compare uploaded.txt, the two author dashboards and public
listings before another attempt. Allow for indexing delays. Do not retry
an uncertain POST. No upload is retried automatically. Narrow the
destination, profile and feature to just the confirmed missing files.
If Modrinth is already listed, supply the original main workflow run ID
to a CurseForge-only dispatch. For example, rehearse a missing Search
file with the following command.

~~~powershell
$sourceRun = Read-Host 'Original main run ID with listed Modrinth files'
gh workflow run modrinth-publish.yml --ref main -f dry_run=true -f destination=curseforge -f release_profiles=neoforge-1.21.11 -f release_features=search -f "modrinth_run_id=$sourceRun"
~~~

Recovery requires retained validated artifacts, successful selected jobs
in this repository at the same source SHA and matching listed Modrinth
metadata, filenames and SHA-512. It skips rebuilding and cannot send
a Modrinth POST. A missing Modrinth file can be targeted with
destination=modrinth. Obtain approval again before a live recovery.
The offline tests use mock responses for all write paths.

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
- For a dual release also link the public CurseForge projects and file IDs.
  Check the live files against the validated digests once visible. Leave
  pending moderation clearly marked.
- After creating the release, record the GitHub release URL in `TODO.md` and
  add a short repo-facing note to `CHANGELOG.md`.

Replace all placeholders in this release template before use.

```text
git tag -a "v<mod_version>" <released_commit> -m "Inventory Mods <mod_version>"
git push origin "v<mod_version>"
gh release create "v<mod_version>" --title "Inventory Mods <mod_version>" --notes-file <notes-file> --latest
```

## API References

- Modrinth API overview: `https://docs.modrinth.com/api/`
- Create version endpoint: `https://docs.modrinth.com/api/operations/createversion/`
