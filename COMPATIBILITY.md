# Minecraft Compatibility

## 3.5.0 release coverage

The 20 supported groups produce 60 public jars for stable Minecraft releases. Every group builds
InvSort, InvSearch and InvCatalogue with the same private nested Core.
See the [3.5.0 release record](gradle/verification/3.5.0-release.md)
for the launcher results, file IDs and published hashes.
Use [the store downloads](README.md#downloads) to check published files.

| Loader | Stable versions | Groups | Public jars |
| --- | --- | ---: | ---: |
| Fabric | 1.20 through 26.4.1 | 9 | 27 |
| NeoForge | 1.20.2 through 26.4.1 | 10 | 30 |
| Forge | 1.21.11 | 1 | 3 |

NeoForge starts at 1.20.2. The two older 1.20 releases remain Fabric
only. See [the NeoForge build guide](gradle/neoforge-porting.md) for
the specific API changes and [the runtime manifest](modules/neoforge/profiles.json)
for the tested loader pins. Some stable games require beta loader pins.
Forge remains at 61.1.9 for 1.21.11.

### Fabric groups

- `1.20` through `1.20.4` are covered by the grouped `1.20-1.20.4` jar.
- `1.20.5` and `1.20.6` are covered by the grouped `1.20.5-1.20.6` jar.
- `1.21` through `1.21.5` are covered by the grouped `1.21-1.21.5` jar.
- `1.21.6` through `1.21.8` are covered by the grouped `1.21.6-1.21.8` jar.
- `1.21.9` and `1.21.10` are covered by the grouped `1.21.9-1.21.10` jar.
- `1.21.11` is covered by the exact `1.21.11` jar.
- `26.1`, `26.1.1`, `26.1.2`, and final `26.2` are covered by the grouped
  `26.1-26.2` jar.
- Stable 26.3 uses SDL input and ships separately.
- The 26.4 overlay adapts widget, HUD and slot APIs. One build covers 26.4 and 26.4.1.

Do not mark `1.19.x` or older as compatible. Those versions remain out of scope
because the current UI and rendering code depends on newer Minecraft APIs.

## Release identity and metadata

Each group compiles three public feature jars on one anchor. Run every
advertised version against those exact files and use both loader and
group in the store version identifiers. [Group definitions](gradle/version-profiles/README.md)
explain Fabric's remapping boundary, shared compatibility sources and
the fields in this example.

~~~properties
profile_id=1.21.6-1.21.8
minecraft_version=1.21.6
minecraft_dependency=>=1.21.6 <=1.21.8
modrinth_game_versions=1.21.6,1.21.7,1.21.8
compat_group=1.21.6-1.21.8
loader_version=0.18.4
loom_version=1.14-SNAPSHOT
fabric_api_version=0.128.2+1.21.6
java_version=21
~~~

Only expand an existing group when the packaged suite passes every
runtime. A source, dependency, metadata or runtime conflict can require
a split. Never claim the intermediate versions without testing them.

## Default Development Profile Artifacts

The default development profile remains `1.21.11` so local/push builds stay
fast on Java 21. These artifacts can be built under
`build/release/<fabric|forge|neoforge>/1.21.11/`
with one build per loader. The Minecraft constraints in the table are
for Fabric. The native Forge and NeoForge files declare the exact game.

| Jar | Mod id | Minecraft dependency | Java dependency |
| --- | --- | --- | --- |
| `inventory-sort-<mod_version>.jar` | `inventorysort` | `~1.21.11` | `>=21` |
| `inventory-search-<mod_version>.jar` | `inventorysearch` | `~1.21.11` | `>=21` |
| `inventory-catalogue-<mod_version>.jar` | `inventorycatalogue` | `~1.21.11` | `>=21` |

These jars have been launch-tested on `1.21.11` in standalone and combined
install combinations.

## Current Supported Compatibility Artifacts

The supported profiles build public release jars under
`build/release/<loader_id>/<profile_id>/`. Each profile contains the three
public feature jars:

- `inventory-sort-<mod_version>.jar`
- `inventory-search-<mod_version>.jar`
- `inventory-catalogue-<mod_version>.jar`

Current supported Fabric profile metadata:

| Profile | Minecraft dependency | Java dependency | Smoke-tested game versions |
| --- | --- | --- | --- |
| `1.20-1.20.4` | `>=1.20 <=1.20.4` | `>=17` | `1.20`, `1.20.1`, `1.20.2`, `1.20.3`, `1.20.4` |
| `1.20.5-1.20.6` | `>=1.20.5 <=1.20.6` | `>=21` | `1.20.5`, `1.20.6` |
| `1.21-1.21.5` | `>=1.21 <=1.21.5` | `>=21` | `1.21`, `1.21.1`, `1.21.2`, `1.21.3`, `1.21.4`, `1.21.5` |
| `1.21.6-1.21.8` | `>=1.21.6 <=1.21.8` | `>=21` | `1.21.6`, `1.21.7`, `1.21.8` |
| `1.21.9-1.21.10` | `>=1.21.9 <=1.21.10` | `>=21` | `1.21.9`, `1.21.10` |
| `1.21.11` | `~1.21.11` | `>=21` | `1.21.11` |
| `26.1-26.2` | `>=26.1 <=26.2` | `>=25` | `26.1`, `26.1.1`, `26.1.2`, `26.2` |
| 26.3 | =26.3 | >=25 | 26.3 |
| 26.4-26.4.1 | >=26.4 <=26.4.1 | >=25 | 26.4, 26.4.1 |

All current supported groups passed automated client smoke launches as
Sort-only, Search-only, Catalogue-only, and all-three installs.

The NeoForge candidate matrix covered all four client installs and
the optional Search dedicated server on each of 24 games. See the
[verified runtime evidence](gradle/verification/neoforge-candidates.json)
and [reproduction steps](gradle/neoforge-porting.md). The same four
installations and Search server are required on Forge 1.21.11.

## Previously Published 3.0.0 Compatibility Artifacts

The `3.0.0` release lane previously covered Minecraft `1.20.x` and `1.21.x`.
Those same compatibility groups remain part of the unified current publish
lane:

| Profile | Minecraft dependency | Java dependency | Smoke-tested game versions |
| --- | --- | --- | --- |
| `1.21.11` | `~1.21.11` | `>=21` | `1.21.11` |
| `1.21.9-1.21.10` | `>=1.21.9 <=1.21.10` | `>=21` | `1.21.9`, `1.21.10` |
| `1.21.6-1.21.8` | `>=1.21.6 <=1.21.8` | `>=21` | `1.21.6`, `1.21.7`, `1.21.8` |
| `1.21-1.21.5` | `>=1.21 <=1.21.5` | `>=21` | `1.21`, `1.21.1`, `1.21.2`, `1.21.3`, `1.21.4`, `1.21.5` |
| `1.20.5-1.20.6` | `>=1.20.5 <=1.20.6` | `>=21` | `1.20.5`, `1.20.6` |
| `1.20-1.20.4` | `>=1.20 <=1.20.4` | `>=17` | `1.20`, `1.20.1`, `1.20.2`, `1.20.3`, `1.20.4` |

All `3.0.0` compatibility groups passed automated client smoke launches as
Sort-only, Search-only, Catalogue-only, and all-three installs before being
published.

## Compile probe method

[Smoke history](gradle/smoke-tests.json) records promotion eligibility.
The manual workflow rebuilds and launches every selected group and
checks every installation against the actual artifacts. See
[launcher checks](gradle/smoke-tests.md) for the complete gate.

The original Fabric probes used Loader 0.18.4 and Loom 1.14 for 1.20
and 1.21. The 26.x builds use a different non-remapping plugin. See
the exact runtime profiles for the current pins.

Probe command:

```powershell
.\gradlew.bat :inventorysort-core:compileClientJava :inventorysort:compileClientJava :inventorysearch:compileClientJava :inventorycatalogue:compileClientJava "-Pminecraft_version_profile=<version>" --no-daemon --console=plain
```

Final validation commands:

```powershell
.\gradlew.bat buildValidationVersions --no-daemon --console=plain
.\gradlew.bat ciValidation --no-daemon --console=plain
```

## Results

| Minecraft | Java | Compile result | Notes |
| --- | ---: | --- | --- |
| 26.4.1 | 25 | PASS | Grouped with 26.4. |
| 26.4 | 25 | PASS | Anchor for 26.4 through 26.4.1. |
| 26.3 | 25 | PASS | Separate stable profile. |
| 26.2 | 25 | PASS | Covered by grouped `26.1-26.2` profile. Automated client smoke launch passed. |
| 26.1.2 | 25 | PASS | Covered by grouped `26.1-26.2` profile. Automated client smoke launch passed. |
| 26.1.1 | 25 | PASS | Covered by grouped `26.1-26.2` profile. Automated client smoke launch passed. |
| 26.1 | 25 | PASS | Covered by grouped `26.1-26.2` profile. Automated client smoke launch passed. |
| 1.21.11 | 21 | PASS | Covered by default `1.21.11` profile. Automated client smoke launch passed. |
| 1.21.10 | 21 | PASS | Covered by grouped `1.21.9-1.21.10` profile. Automated client smoke launch passed. |
| 1.21.9 | 21 | PASS | Covered by grouped `1.21.9-1.21.10` profile. Automated client smoke launch passed. |
| 1.21.8 | 21 | PASS | Covered by grouped `1.21.6-1.21.8` profile. Automated client smoke launch passed. |
| 1.21.7 | 21 | PASS | Covered by grouped `1.21.6-1.21.8` profile. Automated client smoke launch passed. |
| 1.21.6 | 21 | PASS | Covered by grouped `1.21.6-1.21.8` profile. Automated client smoke launch passed. |
| 1.21.5 | 21 | PASS | Covered by grouped `1.21-1.21.5` profile. Automated client smoke launch passed. |
| 1.21.4 | 21 | PASS | Covered by grouped `1.21-1.21.5` profile. Automated client smoke launch passed. |
| 1.21.3 | 21 | PASS | Covered by grouped `1.21-1.21.5` profile. Automated client smoke launch passed. |
| 1.21.2 | 21 | PASS | Covered by grouped `1.21-1.21.5` profile. Automated client smoke launch passed. |
| 1.21.1 | 21 | PASS | Covered by grouped `1.21-1.21.5` profile. Automated client smoke launch passed. |
| 1.21 | 21 | PASS | Covered by grouped `1.21-1.21.5` profile. Automated client smoke launch passed. |
| 1.20.6 | 21 | PASS | Covered by grouped `1.20.5-1.20.6` profile. Automated client smoke launch passed. |
| 1.20.5 | 21 | PASS | Covered by grouped `1.20.5-1.20.6` profile. Automated client smoke launch passed. |
| 1.20.4 | 17 | PASS | Covered by grouped `1.20-1.20.4` profile. Automated client smoke launch passed. |
| 1.20.3 | 17 | PASS | Covered by grouped `1.20-1.20.4` profile. Automated client smoke launch passed. |
| 1.20.2 | 17 | PASS | Covered by grouped `1.20-1.20.4` profile. Automated client smoke launch passed. |
| 1.20.1 | 17 | PASS | Covered by grouped `1.20-1.20.4` profile. Automated client smoke launch passed. |
| 1.20 | 17 | PASS | Covered by grouped `1.20-1.20.4` profile. Automated client smoke launch passed. |
| 1.19.4 | 17 | FAIL | Missing `GuiGraphics` and newer widget/rendering APIs. |
| 1.19.3 | 17 | FAIL | Same drift class as 1.19.4. |
| 1.19.2 | 17 | FAIL | Same drift class as 1.19.4, with additional older widget API differences. |
| 1.19.1 | 17 | FAIL | Same drift class as 1.19.2. |
| 1.19 | 17 | FAIL | Same drift class as 1.19.2. |

## Porting Implications

- Check exact stable releases against Mojang's manifest before expanding any group.
- Future candidate groups should stay in their loader manifest's
  `candidate_minecraft_version_profiles` until their exact runtime smoke tests
  pass, then move to `supported_minecraft_version_profiles` before publishing.
- `26.x` uses Java 25 and the non-remapping Fabric Loom lane.
- `1.20.5` through 1.21.11 use Java 21. `1.20` through `1.20.4` use Java 17.
- `1.19.x` remains a larger backport because the current UI code depends
  heavily on newer rendering and widget APIs.

## Sources

- Mojang/Piston version metadata:
  `https://piston-meta.mojang.com/mc/game/version_manifest_v2.json`
- Fabric API Maven metadata:
  `https://maven.fabricmc.net/net/fabricmc/fabric-api/fabric-api/maven-metadata.xml`
- Fabric Loader/Fabric Loom metadata:
  `https://maven.fabricmc.net/net/fabricmc/fabric-loader/maven-metadata.xml`
  and `https://maven.fabricmc.net/net/fabricmc/fabric-loom/maven-metadata.xml`
- Fabric `fabric.mod.json` dependency range documentation:
  `https://docs.fabricmc.net/develop/loader/fabric-mod-json`
- Modrinth guidance for separate files per game version:
  `https://support.modrinth.com/en/articles/8793363-additional-files`
