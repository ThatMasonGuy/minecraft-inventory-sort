# Modrinth Project Pages

This file is the source-of-truth copy for public Modrinth project summaries and
description pages. Update it before changing live Modrinth project metadata.

## Lifetime Stat Tracker

- Modrinth project name: `Lifetime Stat Tracker`
- Project ID: `rJCvFZKh`
- Icon: `src/main/resources/assets/lifetime-stat-tracker/icon.png`
- Summary:

Track Minecraft player stats like play time, deaths, distance, and mob kills across worlds, servers, and Realms.

### Description Markdown

````markdown
Lifetime Stat Tracker records your Minecraft Java player stats across worlds,
servers, and Realms. See your lifetime play time, deaths, distance walked, and
mob kills alongside stats for each tracked world or server.

Minecraft normally stores stats per world. If a world is renamed, replaced,
deleted, or reset, that history can disappear. Lifetime Stat Tracker keeps a
separate local record in a shared per-user Tempest Studios data folder outside
`.minecraft`, with data separated by player profile. One Minecraft account can
keep building the same running total across launchers, while same-named
singleplayer worlds from different game directories stay distinct.

It works client-side for singleplayer, LAN, Realms, and multiplayer servers.
For unmodded servers, it tracks a safe server-level aggregate so stats are not
double-counted when the client cannot see the server's internal world identity.
For accurate per-world tracking on Fabric servers with resets, multiple worlds,
or proxy-style routing, install the mod on the server as well so the server can
send the client a reliable world identity.

## Features

- Persistent lifetime stats across worlds, saves, servers, Realms, and resets
- Per-world and per-server stat breakdowns
- Tracks play time, deaths, distance, jumps, mob kills, and more
- Tracks earned advancements while ignoring recipe unlock spam
- Client-only support for singleplayer, Realms, LAN, and multiplayer
- Optional server install for reliable per-world Fabric server identity
- Manual tools for correcting ambiguous unmodded server tracking
- Launcher-agnostic shared JSON storage scoped by player profile, with
  instance-aware singleplayer world handles and backups for destructive commands

## Good for

- Players who want long-term stat history
- Hardcore and challenge worlds
- Seasonal or reset-heavy singleplayer worlds
- Singleplayer world archives
- Long-running single-world servers
- Fabric servers that install the mod server-side for cleaner per-world tracking

## Install note

Install Fabric Loader, Fabric API, and the Lifetime Stat Tracker jar that
matches your Minecraft version.

Lifetime Stat Tracker reads the stats Minecraft sends to your client and saves
JSON history in a shared per-user Tempest Studios data folder outside
`.minecraft`:

```text
Windows: %APPDATA%\TempestStudios\Lifetime-Stat-Tracker\
macOS:   ~/Library/Application Support/TempestStudios/Lifetime-Stat-Tracker/
Linux:   $XDG_DATA_HOME/tempest-studios/lifetime-stat-tracker/ or ~/.local/share/tempest-studios/lifetime-stat-tracker/
```

This keeps one lifetime history for the same Minecraft account across different
launchers and launcher instances without merging different Minecraft accounts.
JSON files are stored under `profiles/<player profile>/` inside the shared root.
Singleplayer world handles include the active game directory namespace, so two
different instances with a world named `world` do not collide.

When upgrading from older storage layouts, the mod copies existing data into the
active player-profile folder on first run if that folder is still empty. It
checks unnamespaced shared-folder data first, then any instance-scoped `2.8.1`
pre-release test data, then `2.8.0` app-data, then older
`.minecraft/config/lifetime-stat-tracker/` data as a fallback. Each legacy
source is auto-imported only once, and old files are left in place as a backup.

The mod does not require a server install to be useful. Client-only installs
work for singleplayer, LAN, Realms, and multiplayer, but unmodded servers and
Realms cannot reliably expose their internal world identity to the client. In
that case, Lifetime Stat Tracker uses a safe aggregate server entry.

For accurate per-world tracking on servers with resets, multiple worlds, or
proxy routing, install the mod on the Fabric server as well.

## Downloads and compatibility

Fabric builds are available for Minecraft Java 26.3 and 26.4. Pick the file
that matches your exact Minecraft version and loader. Older builds are listed
on Modrinth.

- [Modrinth versions](https://modrinth.com/mod/lifetime-stat-tracker/versions)
- [CurseForge files](https://www.curseforge.com/minecraft/mc-mods/lifetime-stat-tracker/files/all)
````
