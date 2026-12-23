# Loader and Minecraft Version Profiles

Loader status and its supported/candidate Minecraft profile sets live in
`gradle/loader-profiles/<loader>.properties`. Select a loader with
`-Pminecraft_loader=<fabric|forge|neoforge>`. All three loaders are supported:
Fabric has ten groups, Forge has the 1.21.11 build and NeoForge has ten
groups. Use [the NeoForge manifest](../../modules/neoforge/profiles.json)
for that loader's exact pins and adapter order. Its driver uses
ModDevGradle and the installed legacy classpath. The properties files in
this directory describe the Loom builds and exact Fabric runtimes.

Stable Minecraft 26.3 and 26.4 passed exact packaged client and dedicated-server validation on 2026-12-11. Promoted 26.3,26.4 to supported release profiles for 3.4.1. Evidence: 26.3: https://github.com/ThatMasonGuy/minecraft-inventory-sort/actions/runs/48719869849; 26.4: https://github.com/ThatMasonGuy/minecraft-inventory-sort/actions/runs/48719940491; InvSearch server runs 48721531657 and 48721501635.

Build profiles keep one source tree while letting Gradle swap the Minecraft,
Fabric Loader, Fabric API, Loom, and Java target versions.

Profiles are **release compatibility groups**. A profile is not necessarily one
exact Minecraft patch version; it can represent one compiled jar that is tested
and published for several compatible Minecraft versions.

The default profile is configured in `gradle.properties`:

```properties
minecraft_loader=fabric
supported_minecraft_loaders=fabric,forge,neoforge
candidate_minecraft_loaders=
minecraft_version_profile=1.21.11
```

The supported/candidate lists contain profile file names without the
`.properties` extension. Release output folders and Modrinth version suffixes
use the profile's `profile_id`, so a file such as `26.x.properties` can build
and publish under `build/release/fabric/26.1-26.2/`.

Use the fewest supported build profiles that can honestly cover the tested
runtime set. Prefer broadening a compatibility group when one compiled jar can
pass every exact runtime smoke test; keep exact per-version profiles as
runtime-only smoke profiles unless their jar must be published separately.

Useful commands:

```powershell
.\gradlew.bat printVersionProfile
.\gradlew.bat buildAllMods
.\gradlew.bat buildAllMods "-Pminecraft_loader=forge" "-Ploom.platform=forge"
.\gradlew.bat buildAllMods "-Pminecraft_loader=neoforge" "-Ploom.platform=neoforge"
.\gradlew.bat buildAllMods "-Pminecraft_version_profile=1.21.9-1.21.10"
.\gradlew.bat buildAllMods "-Pminecraft_version_profile=1.20-1.20.4"
.\gradlew.bat buildAllMods "-Pminecraft_version_profile=26.x"
.\gradlew.bat smokeTestSelectedClients "-Pinventorysort_smoke_profiles=26.1-26.2"
.\gradlew.bat buildAllVersions
.\gradlew.bat ciValidation
```

Gradle uses the active profile's `java_version` as a Java toolchain request for
compile and client-run tasks. The `1.20-1.20.4` lane uses Java 17,
`1.20.5+`/`1.21.x` lanes use Java 21, and Minecraft `26.x` profiles request
Java 25. Local compile/run work needs the relevant JDKs installed or exposed
through one of `JAVA_HOME`, `JAVA_HOME_17_X64`, `JAVA_HOME_21_X64`, or
`JAVA_HOME_25_X64`. GitHub Actions installs the needed toolchains for manual
compatibility validation and publishing.

Release jars are collected under
`build/release/<loader_id>/<profile_id>/`. Loader status is independent from
Minecraft-profile status, so a candidate loader can never publish a profile
merely because the same profile is supported on Fabric.
Each loader manifest also owns `public_release_max_jar_size_bytes`, allowing
native metadata and jar-in-jar overhead to be bounded independently.
The Forge root lane delegates its compile, JarJar, and runtime work to the
isolated native ForgeGradle driver under `forge/`; callers continue to use the
same root tasks and loader-qualified release paths.

Compatibility-group profiles support these fields:

```properties
profile_id=1.21.6-1.21.11
minecraft_version=1.21.11
minecraft_dependency=>=1.21.6 <=1.21.11
modrinth_game_versions=1.21.6,1.21.7,1.21.8,1.21.9,1.21.10,1.21.11
compat_group=1.21_late
unobfuscated_minecraft=false
```

- `minecraft_version` is the compile anchor used by Loom and Mojang mappings.
- `minecraft_dependency` is the Fabric Loader dependency range written into
  `fabric.mod.json`.
- `modrinth_game_versions` is the exact set of versions to publish for that jar.
- `compat_group` selects any version-specific source overlay needed for that API
  shape.
- `profile_id` should be used for release output folders when it differs from
  the compile anchor.
- `unobfuscated_minecraft=true` selects the non-remapping Loom plugin, normal
  `implementation` dependencies, and plain `jar` release artifacts. Use this for
  Minecraft 26.x profiles only; 1.20.x and 1.21.x profiles should keep the
  remapped default.

Compatibility-specific code is selected from:

```text
src/compat/<compat_group>/client/java/
src/compat/<compat_group>/client/resources/
```

Only list versions in `modrinth_game_versions` after that exact jar passes launch
smoke testing on those versions.

Exact runtime-only profiles may also exist for smoke testing. For example,
`1.21.9.properties`, `1.21.10.properties`, `1.20.properties`, and
`1.20.4.properties` select exact Minecraft/Fabric runtimes used by
`smokeTestValidationClients`, but they are not release profiles and should not
be added to `supported_minecraft_version_profiles` or
`candidate_minecraft_version_profiles`.

Current 26.x release range plan:

- `26.x.properties` is the single supported release profile for the final 26.2
  lane. It compiles from the final `26.2` anchor, uses the shared `26.x`
  compatibility overlay, and publishes under profile id `26.1-26.2`.
- `26.1.properties`, `26.1.1.properties`, `26.1.2.properties`, and
  `26.2.properties` are exact runtime-only smoke profiles. Keep them out
  of `supported_minecraft_version_profiles` and
  `candidate_minecraft_version_profiles`.
- The release profile lists Modrinth game versions `26.1`, `26.1.1`,
  `26.1.2`, and `26.2`.
- `26.3-snapshot-1.properties` is a separate supported snapshot release
  profile. It uses the same `26.x` compatibility overlay, Fabric API
  `0.153.1+26.3`, Fabric API's `~26.3-` Minecraft dependency string, and the
  Modrinth game-version label `26.3-snapshot-1`.

Only add a profile to `supported_minecraft_version_profiles` after it compiles
and launches cleanly. The current supported publish lane includes the
smoke-passed `1.20.x`, `1.21.x`, final `26.2`, and `26.3-snapshot-1`
compatibility groups.
`ciValidation` builds supported and candidate profiles, runs automated client
smoke launches, and only allows supported profiles to publish when their smoke
records are `pass`.

The 26.x profiles now configure through the non-remapping build lane. The manual
GitHub Actions Modrinth workflow installs Java 17, Java 21, and Java 25 before
the guarded publish gate without changing the fast push/PR workflow.


Stable 26.3 and 26.4-26.4.1 are supported profiles. The latter uses
`compat_group=26.x` plus `compat_overlay_group=26.4`: Java files in the
overlay replace same-relative-path files from the base compatibility group.
This avoids copying unchanged 26.x adapters. The build also filters these
paths in sources JARs. No candidate is promoted until verified.
For targeted candidate acceptance commands, see
[`docs/functional-compatibility-tests.md`](../../docs/functional-compatibility-tests.md).

## Fabric 26.4 and 26.4.1 checkpoint

On 2026-12-23 the same 3.5.0 jars built from 26.4 passed each standalone
install, the combined client and the Search dedicated server on both
patches. The 26.4.1 runtime uses Fabric Loader 0.20.1 and Fabric API
0.169.4+26.4.1. Both exact files are for launching tests. Use
26.4-26.4.1 for releases. The original 26.4-only test record was run
48719940491 with server run 48721501635.

| Feature | Local candidate SHA-256 |
| --- | --- |
| InvSort | 56d465e52729af7bb9d30552ef6ff7904f3b2f5b8ca9dd1e2fec481f81fa8526 |
| InvSearch | e0d339f3fa37d3a70c3010691c8874a8c52277b02c7090d995e0bbe13c522d35 |
| InvCatalogue | d6daa6df7bb3eae2ae2a4602af209ec43ee71218d7236ac56d96c992af717c60 |
