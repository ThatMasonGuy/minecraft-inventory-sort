# Add Forge support to the current Minecraft mod

Work in the current **target mod's** repository. Implement and verify
Forge support end to end, preserving its existing behavior, public
artifacts, Fabric and NeoForge support, automation and store tooling.
Use the fewest proven jars across as many stable games as possible
from Minecraft 1.20 through the latest stable 26.4.x. No Minecraft
snapshots, pre-releases or release candidates.

## Reference and scope

Read the target's AGENTS.md and other project directions first. Use
InvSuite (InventorySort/inventory-sort) as a read-only reference. If
unavailable locally, use [InvSuite on GitHub](https://github.com/ThatMasonGuy/minecraft-inventory-sort/tree/main).
Read these files from the reference's main branch before implementing.

- `docs/forge-for-other-mods.md` for the porting sequence, real code,
  metadata examples and the single-mod adaptations.
- `gradle/forge-porting.md` for the setup, exact commands, group
  boundaries and troubleshooting.
- `forge/profiles.json`, `forge/build.gradle`, `gradle/native.gradle`,
  `scripts/validate.py` and `scripts/artifacts.py` for build and verification.
  The shared installed launcher lives in `modules/neoforge/` in
  `prepare.py`, `installed.py` and `smoke.py`. Look for `--forge`.
- `gradle/verification/3.6.0-release.md` and the linked index for a
  verified release. Tag `v3.6.0` pins the example implementation. The
  newer guides and release records are on main.

Confirm the working directory and Git remote before writing or
dispatching anything. Keep all changes, workflows and PRs in the
target repo. Reuse its working code. Adapt InvSuite's approach to this
mod's actual sides and features. Keep its own IDs, namespaces, licenses,
store projects, dependencies, secrets, summaries and gallery. Avoid
copying suite-specific Core packaging, group counts, filenames, test
markers, inventory actions or release evidence.

## Work through these checkpoints

1. **Baseline.** Check Git status, preserve existing work, inspect
   current CI, compatibility, public artifacts, player features and
   store setup. Run the existing tests and build. Use a working branch.
   Throughout the port, update the project's checkpoint and changelog,
   verify and commit each major step. Follow target versioning rules
   and keep player notes separate from engineering history.
2. **Pilot.** Reuse the loader-independent gameplay, config, persistence
   and APIs. Add a thin Forge adapter, native metadata and an isolated
   build path. Start with one available stable game. Build an unpublished
   candidate and prove the packaged jar on an actual Forge installation.
   Inspect side loading, mappings, mixins, resources and dependencies.
3. **Expand.** Verify stable game IDs in Mojang's manifest, available
   Forge installers, Java versions, required libraries and both store
   labels. Pin each exact game. Try broad groups and small adapters,
   including legacy SRG where needed. Explain every split or missing
   game with evidence. Never infer support from a range, another mod
   or a build alone. Retest every member when a group's jar changes.
4. **Automate.** Add fast build and metadata checks per loader, installed
   candidate jobs, and complete release validation. Test every advertised
   game on applicable sides using the identical jar bytes. Exercise
   the actual feature, optional peers, persistence and reconnect where
   relevant. Keep disposable test mods and worlds out of releases.
   Save the tested commit, pins, SHA-256, logs, workflow URLs and
   results. Only promote groups after auditing complete evidence.
5. **Rehearse.** Rebuild affected loaders and run regression tests.
   Extend existing guarded publishing to plan the same tested jars on
   Modrinth and CurseForge. Test rejection paths and mocked writes.
   Rehearse both stores in dry-run mode. Verify exact game lists,
   sides, project IDs, loader-specific dependencies, notes, file counts
   and hashes. Confirm the live step was skipped. Keep descriptions
   and summaries independent of publishing. Use read-only checks for
   listing sync and prepare any needed copy changes for review.
6. **Handoff.** Document setup, examples, next-version steps, exclusions,
   verification links and any real limits. Once verified, open a draft
   PR in the target repo with the coverage, jar counts, evidence and
   post-merge checklist. Include the exact local and hosted commands
   for the next stable game. Report blockers honestly and continue all
   independent work. Merging, tagging, creating a release, uploading
   to stores and changing live listings require explicit approval.
