# Port another mod to Forge

Use this guide in the **target mod's checkout**. Treat InvSuite as a
read-only reference. Use the [ready-to-paste Codex request](next-mod-forge.md)
to start a port. For commands that run **in InvSuite**, see
[setup, builds and audits](../gradle/forge-porting.md).

For a concrete example, follow [one group from source to jar](#one-group-from-source-to-jar).
For an existing Forge port, skip to [expanding coverage](#4-expand-to-the-fewest-proven-groups)
or [packaged tests](#5-prove-the-packaged-behavior).

The [3.6.0 source](https://github.com/ThatMasonGuy/minecraft-inventory-sort/tree/v3.6.0)
is a working example. The [release evidence](../gradle/verification/3.6.0-release.md)
covers 24 stable games, 9 Forge groups per mod and 120 Forge smoke launches.
Those counts depend on InvSuite's APIs and sides. A small mod may need
fewer groups. Derive coverage and prove the target's own files.

## 1. Map the existing mod first

Read the target's instructions, current checkpoint, compatibility,
smoke, publishing and listing docs. Check Git status, remotes and the
latest green commit. Preserve local work. Use a working branch. Record
the baseline in the target's handoff and run its normal build and tests.

| Find in the target | Keep or decide before coding |
| --- | --- |
| Shared initializers, registries, callbacks, mixins, config and saved data | Preserve the behavior, paths and serialized formats. List the few calls that actually depend on a loader. |
| Existing Fabric and NeoForge builds, wrappers and scripts | Extend existing selectors and validators. Keep each loader's plugin classpath, source selection and outputs separate. |
| Client, logical server, dedicated server, optional integrations | Decide which parties need the mod, what happens without it and what action proves success on each side. |
| Published artifacts, required APIs and embedded libraries | Preserve mod IDs, namespaces, license, dependency rules and public download count. A single mod typically needs one jar per group. |
| Project IDs, release notes, store workflows and protection rules | Retain the target's allowlists, secret names, permissions, read-only checks and recovery procedure. Check which repo each CLI command addresses. |

For example, in **Bigger Boats**, trace `modules/neoforge/smoke.py` and
`vanilla_ride_test.py`. Preserve passenger capacity, placement and server
configuration checks. In **Lifetime Stat Tracker**, start with
`scripts/build.py`, `matrix.py`, `runtime.py`, `evidence.py` and `gameplay.py`.
Keep the client-only path and server behavior tests. Check the current
checkout for changes. Neither needs a copy of InvSuite's inventory probe.

## 2. Build one candidate end to end

Start on a stable game already covered by the target and available for
Forge. InvSuite's compact pilot is `1.21.11`, pin `61.1.9`, Java 21, no
Forge overrides. Prove one jar on the actual installed runtime before
expanding coverage.

| Follow this path in InvSuite | Adaptation for one public mod |
| --- | --- |
| [settings.gradle](../settings.gradle) → [native.gradle](../gradle/native.gradle) → [validate.py](../scripts/validate.py) | Route `forge` before configuring Loom. If a Python selector already drives NeoForge, extend it with explicit Forge routing. Preserve the default loader. |
| [Forge settings](../forge/settings.gradle), [properties](../forge/gradle.properties) and [build](../forge/build.gradle) | Reuse the root wrapper. Isolate plugin resolution, point the Forge project at shared sources and add only its own adapter and resources. One Java project is sufficient for one jar. |
| [JSON groups](../forge/profiles.json), [manifest](../gradle/loader-profiles/forge.properties), [profile reader](../scripts/profiles.py) | Keep one authoritative map of exact games to pins and disjoint candidate and supported sets. Adapt the target's existing schema. Reject unknown keys and accidental fallback to Fabric. |
| [Launcher](../modules/neoforge/installed.py), [installer](../modules/neoforge/prepare.py), [smoke worker](../modules/neoforge/smoke.py) | Share download, classpath, isolation and timeout code where possible. Give Forge its own installer coordinates, version IDs, flags, cache and profile map. |
| [Packaging checks](../scripts/artifacts.py), [candidate audit](../scripts/audit_candidates.py), [rehearsal audit](../scripts/audit_rehearsal.py) | Derive the expected files, entrypoints, dependency graph and install sets from this mod. Replace suite-specific CLI repository constants and job names. |

Keep experimental output in a separate directory and use a candidate
version suffix. Only promoted groups may stage release output. Wire the
candidate path before enabling supported releases. In InvSuite the root
`buildAllMods` and `buildAllVersions` accept supported groups. Pending
native groups use `validate.py --candidate`. The target can use its own
command names as long as the separation holds.

### Choose the build path

These are the tested settings from [forge/build.gradle](../forge/build.gradle)
and [the wrapper](../gradle/wrapper/gradle-wrapper.properties), pinned for
this example. Verify compatibility with the target's wrapper, dependencies
and mappings before changing its toolchain.

| InvSuite games | Game JDK | Class and Mixin target | Production path |
| --- | ---: | ---: | --- |
| 1.20 through 1.20.4 | 17 | 17 | ForgeGradle 7.0.42 with official development names, renamer 1.1.8 to SRG, Mixin 0.8.5 processor where needed |
| 1.20.6 | 21 | 17 | Installed anchor, official runtime names. Forge 50 still bundles Mixin 0.8.5 |
| Supported 1.21.x | 21 | 21 | Installed anchor, official runtime names |
| Supported 26.x | 25 | 21 | Installed anchor, official runtime names |

- The Gradle 9.8.0 wrapper runs on JDK 25 for the full matrix. The game
  JDK, compiler's `--release` and Mixin compatibility level are separate
  choices. Check the launcher JDK selection in `java_for` as well as the
  build profile. The Forge 56+ groups here add `eventbus-validator:7.0.1`.
- Check the namespace of shared sources and mixin targets first. Code
  written against Fabric intermediary or Yarn names needs translation
  before an official-name Forge compile. Prefer the shared official-name
  code already used by NeoForge when available. Check method descriptors
  and runtime remapping as well as Java imports.
- For Java 17 games, inspect `renameJar`, the generated refmap, and the
  final mapped classes. InvSuite remaps both the outer and nested jars.
  Its generic `ScreenAccessor.addRenderableWidget` needs one mapping read
  from the anchor's TSRG. Carry that fix only for the same diagnosed
  failure. A mod without mixins can omit Mixin tooling.
- For newer games the worker prepares the official anchor installation,
  runs `installed.py --forge` to get compile paths, then compiles with
  `compileOnly`. Keep game and loader classes out of the upload. Keep
  ForgeGradle's development runs separate from installed-jar evidence.
- A plain single mod can stage the mapped jar on SRG versions and the
  regular production jar on official-name versions. Use JarJar only
  for actual embedded dependencies. Here JarJar 0.2.3 embeds Core and
  `srgBundle` substitutes the remapped Core on old games. Omit the three
  feature projects, Core dependency, suite size cap and combined installs
  in a standalone project without that structure.

## 3. Implement only the loader boundary

Follow the registration from `@Mod` into the shared initializer. Keep
client classes out of common static fields, signatures and dedicated
server initialization. A logical server can also run in a client process.
Preserve integrated-server behavior where the feature requires it.

**Client entrypoint.** [InvSort](../modules/inventorysort/src/client/java/tempeststudios/inventorysort/sort/platform/forge/InventorySortForgeClient.java)
and [InvCatalogue](../modules/inventorycatalogue/src/client/java/tempeststudios/inventorysort/catalogue/platform/forge/InventoryCatalogueForgeClient.java)
guard client startup. The example uses `net.minecraftforge.fml.common.Mod`,
`net.minecraftforge.fml.loading.FMLEnvironment` and
`net.minecraftforge.api.distmarker.Dist`.

~~~java
@Mod("inventorysort")
public final class InventorySortForgeClient {
    public InventorySortForgeClient() {
        if (FMLEnvironment.dist == Dist.CLIENT) {
            ForgeClientPlatform.whenReady(InventorySortClient::initializeClient);
        }
    }
}
~~~

[Core](../modules/inventorysort-core/src/client/java/tempeststudios/inventorysort/core/platform/forge/InventorySortCoreForgeMod.java)
installs [ForgeClientPlatform](../modules/inventorysort-core/src/client/java/tempeststudios/inventorysort/core/platform/forge/ForgeClientPlatform.java).
Its synchronized queue handles feature construction before Core, even with
`ordering="AFTER"`. A single mod can install its adapter and invoke its
own client initializer directly inside the client guard.

**Optional server.** [InvSearch](../modules/inventorysearch/src/client/java/tempeststudios/inventorysort/search/platform/forge/InventorySearchForgeMod.java)
installs its platform and initializes server hooks before any client work.

~~~java
@Mod("inventorysearch")
public final class InventorySearchForgeMod {
    public InventorySearchForgeMod() {
        ForgeInventorySearchPlatform.install();
        InventorySearchServer.initializeServer();
        if (FMLEnvironment.dist == Dist.CLIENT) {
            ForgeClientPlatform.whenReady(InventorySearchClient::initializeClient);
        }
    }
}
~~~

[ForgeNetwork](../modules/inventorysearch/src/client/java/tempeststudios/inventorysort/search/platform/forge/ForgeNetwork.java)
uses an optional channel, checks remote presence before sending and handles
the client payload on the main thread. Compare the [1.20 and 1.20.1 adapter](../forge/src/legacy/java/tempeststudios/inventorysort/search/platform/forge/ForgeNetwork.java)
for string protocol and packet distribution changes. Preserve the target's
actual network contract. Skip networking entirely if the mod has none.

**Event wiring.** Compare [old event bus](../forge/src/bus6/java/tempeststudios/inventorysort/core/platform/forge/ForgeClientEvents.java),
[early EventBus 7](../forge/src/bus7/java/tempeststudios/inventorysort/core/platform/forge/ForgeClientEvents.java)
and [default hooks](../modules/inventorysort-core/src/client/java/tempeststudios/inventorysort/core/platform/forge/ForgeClientEvents.java).
The first filters client ticks to `END`. The latter two use `Post.BUS`.
Key registration moves from the mod event bus to a bus group and then
to the event's `BUS`. All three invoke the same callbacks. Test that a
single input produces one action and that reconnects do not add listeners.

### One group from source to jar

This is one entry from [forge/profiles.json](../forge/profiles.json) at
3.6.0. It demonstrates a real gap and an anchor inside the group.

~~~json
{
  "1.21-1.21.5": {
    "anchor": "1.21.1",
    "compat": "1.21-1.21.5",
    "java": 21,
    "sources": ["bus6", "stringKeys", "guiMixin", "1.21"],
    "runtimes": {
      "1.21": "51.0.33",
      "1.21.1": "52.1.22",
      "1.21.3": "53.1.16",
      "1.21.4": "54.1.22",
      "1.21.5": "55.1.18"
    },
    "pack": [34, 71]
  }
}
~~~

1. Compile once against `1.21.1-52.1.22`. The **keys** in `runtimes`
   are the exact games for smoke tests, metadata and both stores. The
   **values** pin each installed Forge build. The label is for selection
   and display. There is no 1.21.2 row.
2. Start with the module's shared Java roots and
   `src/compat/<compat>/client/java`. The suite then applies the extra
   shared 26.4 root if requested, followed by `forge/src/<source>/java`
   in array order. In this group [bus6](../forge/src/bus6/java/)
   supplies events, [stringKeys](../forge/src/stringKeys/java/) adapts
   categories and [guiMixin](../forge/src/guiMixin/java/) selects HUD
   injection. The last [1.21 override](../forge/src/1.21/java/tempeststudios/inventorysort/search/platform/forge/ForgeServerEvents.java)
   wins over the earlier `ForgeServerEvents.java`. The selection map uses
   **file name** before include/exclude filters. Check collisions. Use
   relative package paths in another project if names repeat. Exclude
   foreign adapters, loader descriptors and test sources.
3. Compare [Sort's template](../modules/inventorysort/src/main/resources/META-INF/mods.toml)
   with [Search's](../modules/inventorysearch/src/main/resources/META-INF/mods.toml).
   Match `modId` to `@Mod`, supply the target's license, assets and
   dependencies, and select the correct sides. Sort sets `clientSideOnly`
   and client dependencies. Search uses both sides. The suite's
   `processResources` replaces the `loaderVersion=` line and lines containing
   `loader_version` or `minecraft_version` before expanding placeholders.
   Check the rendered descriptor after changing whitespace or templates.
4. Keep game order and the lowest tested Forge pin first within each
   major. Here the first major determines the FML floor. Each Forge
   interval starts at its first pin and ends before the next major. Two
   games sharing Forge 49 use one interval. The interval describes allowed
   dependencies. Only the recorded pins were exercised.
5. Generate `pack.mcmeta` for the group's actual resource and data
   formats. `[34,71]` becomes `pack_format=34` with
   `supported_formats=[34,71]`. A pair of pairs such as
   `[[94,1],[94,1]]` uses `min_format` and `max_format`. Check both sides
   for load warnings. Keep actual mixin configs, referenced classes,
   manifest `MixinConfigs` and any required refmap in the final jar.

Excerpt from `META-INF/mods.toml` inside the **shipped**
`inventory-sort-3.6.0.jar` for this group. The example omits the mod,
Core and mixin sections. Use the complete source template above.

~~~toml
modLoader="javafml"
loaderVersion="[51,)"
license="LGPL-3.0-only"
clientSideOnly=true

[[dependencies.inventorysort]]
modId="forge"
mandatory=true
versionRange="[51.0.33,52),[52.1.22,53),[53.1.16,54),[54.1.22,55),[55.1.18,56)"
ordering="NONE"
side="CLIENT"

[[dependencies.inventorysort]]
modId="minecraft"
mandatory=true
versionRange="[1.21],[1.21.1],[1.21.3],[1.21.4],[1.21.5]"
ordering="NONE"
side="CLIENT"
~~~

To reproduce the inspection from the InvSuite root after [setup](../gradle/forge-porting.md#set-up-a-checkout),
build the supported group and read the jar in place. This uses the
current checkout's version. Compare against the example at `v3.6.0`.

~~~powershell
python -B scripts/validate.py forge-1.21-1.21.5 --build-only
python -B scripts/artifacts.py forge-1.21-1.21.5
@'
from pathlib import Path
from zipfile import ZipFile

folder = Path("build/release/forge/1.21-1.21.5")
[jar] = folder.glob("inventory-sort-*.jar")
with ZipFile(jar) as archive:
    for name in ("META-INF/mods.toml", "pack.mcmeta", "META-INF/jarjar/metadata.json"):
        print(name, archive.read(name).decode(), sep="\n")
'@ | python -B -
~~~

A single-mod port of this pattern would build one jar, record one SHA-256
and exercise five exact games. For a client and dedicated-server mod that
is five clients and five servers, plus its gameplay tests. If it never
uses keys, HUD or networking, the respective adapters and boundaries may
disappear. Recompute the group from that mod's results.

## 4. Expand to the fewest proven groups

- Start at stable 1.20 and work through the latest stable 26.4.x in
  scope. Check [Mojang releases](https://piston-meta.mojang.com/mc/game/version_manifest_v2.json),
  [Forge versions](https://maven.minecraftforge.net/net/minecraftforge/forge/maven-metadata.xml),
  actual [installers](https://files.minecraftforge.net/net/minecraftforge/forge/),
  required dependency artifacts and labels on both stores. Record a
  reason per gap. 3.6.0 excluded 1.20.5 and 1.21.2 on Forge. Recheck
  availability for the target. A loader's release channel is independent
  of Minecraft's. Exclude snapshots, pre-releases and release candidates.
- Try the nearest anchor and existing adapters first. Add exact pins,
  update metadata, then test the same newly built bytes across every
  member. A metadata-only change also changes the tested jar. If widening
  fails, distinguish a missing installer, dependency outage or harness
  problem from an actual incompatibility. Save the failing signature,
  version and log. Try a small shared adapter or another anchor before
  splitting. Recheck adjacent groups for possible consolidation.
- See [InvSuite's split reasons](../gradle/forge-porting.md#why-these-groups-exist).
  For example, changing input constants across GLFW and SDL did **not**
  require splitting 26.1 through 26.3. The [input check](../tests/forge/CheckInput.java)
  exercises the packaged implementation against each game's constants.
  A widget, slot and rendering change did require a 26.4 group here.

## 5. Prove the packaged behavior

Use disposable installations for every exact game and pin. Run a real
client on a display or Xvfb and a dedicated server wherever applicable.
Use an accepted test EULA, isolated configs, local-only connections and
fresh worlds. Preserve separate work directories and timeouts. Avoid
a player's Minecraft directory. Keep automated probes out of uploads.

| Target's support promise | Minimum useful exercise |
| --- | --- |
| Client only | Launch the installed client jar. Trigger the feature and check the result. Join an unmodified server if advertised. |
| Server only | Boot a dedicated server, trigger the server action, verify state and clean shutdown. Test an unmodified client if supported. |
| Mod required on both sides | Boot both with the same tested build, join, exercise the networked feature and reconnect. Exercise integrated play if supported. |
| Optional server or optional client | Prove operation with the peer absent and the enhanced behavior with both installed. Verify the absent peer receives no required custom payload. |
| Multiple independently installable features | Test each alone and the supported combinations. Confirm that only the expected modules load. |

Use [the release worker](../scripts/validate.py) and [installed smoke checks](../modules/neoforge/smoke.py)
as examples. Fail on wrong game or pin, missing initialization, mixin
errors, missing pass marker, timeout, unexpected exit or changed bytes.
Capture the actual log, game, pin, install set, file digest and run source.
Inspect the jar for metadata, sides, dependencies, assets, class versions
and foreign loader files. Inspect embedded libraries recursively if present.

Launch checks and feature checks answer different questions. InvSuite
runs five installations on **each** game and tests real inventory actions
on **1.21.1** with [a test-only Forge mod](../forge/src/gameplay/java/invsuite/test/ForgeProbe.java),
[shared assertions](../tests/gameplay/shared/) and [a stock server](../scripts/gameplay.py).
Pick a meaningful action for the target. Assert an observable result
and persistence after reconnect when relevant. Record which games got
functional coverage and any manual checks still needed.

## 6. Connect CI, promotion and both stores

1. **Fast checks.** Keep [push and PR builds](../.github/workflows/build.yml)
   free of store credentials. Build a representative group per loader.
   Test rejection of unknown, duplicate, candidate and non-release
   selections, stale evidence and wrong loader metadata. See the
   [profile tests](../scripts/test_profiles.py), [artifact tests](../scripts/test_artifacts.py)
   and [store gap regression](../scripts/test_publish.py).
2. **Candidates.** Extend the target's manual validation workflow.
   [InvSuite's matrix](../.github/workflows/compatibility-validation.yml)
   runs one job per group with the [installed runtime setup](../.github/actions/installed-runtime/action.yml).
   Upload logs, reports and the actual jars, including evidence on
   failure. [Audit the selected jobs](../gradle/forge-porting.md#test-and-audit-on-github)
   against the correct checkout, commit and attempt. Review later diffs.
   Preserve a [small verification record](../gradle/verification/forge-candidates.json)
   before temporary artifacts expire. Promote exact rows and group
   eligibility together. Keep failed or partial groups out of release plans.
3. **Rehearsal.** Rebuild all affected loaders, including existing ones.
   Update the proposed version and player notes according to target rules.
   Run the guarded [both-store dry run](../gradle/modrinth-publishing.md#rehearse)
   using the target workflow. Verify complete, fresh release logs and
   matching bytes in both plans, plus an explicitly skipped upload step.
   The [publisher](../scripts/publish.py) consumes validated artifacts
   without rebuilding. Candidate hashes and rehearsal hashes do not
   establish which files were later released.
4. **Inspect plans.** For the example above Modrinth gets
   `3.6.0+forge-mc1.21-1.21.5`, `["forge"]` and the five exact games.
   CurseForge gets unique numeric IDs for the same games, Forge and
   the applicable sides. Resolve IDs from the live catalog and reject
   ambiguous matches. Only Fabric uses Fabric API here. Check the
   target's actual required libraries. Verify project ID, file name,
   changelog, channel and hash. Count one upload per public jar per
   store. Keep credentials out of builds, logs and prompts.
5. **Handoff.** Update the target's docs, checkpoint and changelog with
   exact commands, counts, gaps, run URLs, hashes and any untested claims.
   Test listing tools with mocks and read-only comparisons. Open a draft
   PR when verified. Keep merge, publishing, tagging and live edits for
   explicit authorization. After an authorized merge, verify the merged
   commit and repeat affected checks before release. See
   [recovery](../gradle/modrinth-publishing.md#recovery-after-an-interruption)
   for partial uploads and [listing sync](../gradle/modrinth-project-pages.md)
   for the independent description workflow. Reconcile existing receipts
   before retrying any missing file.

Before opening the draft, search the target for copied InvSuite IDs,
package paths, test markers, hard-coded repository names, stale loader
lists, concurrency groups, gallery URLs and size limits. Verify that
actions, audit tools and store clients address the **target** project.
