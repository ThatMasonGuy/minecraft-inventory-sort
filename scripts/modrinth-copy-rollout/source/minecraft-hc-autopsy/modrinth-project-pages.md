# Modrinth Project Pages

This file is the source-of-truth copy for public Modrinth project summaries and
description pages. Update it before changing live Modrinth project metadata.

## HC Autopsy

- Modrinth project name: `HC Autopsy`
- Project ID: `4eBkeUAl`
- Icon: `src/main/resources/assets/hc-autopsy/icon.png`
- Summary:

Track Hardcore deaths, player stats, run history and leaderboards on a Fabric server. Optional Discord wipe summaries.

### Description Markdown

```markdown
What happened when your Hardcore Minecraft run ended? HC Autopsy logs the first player death as a wipe, saves the death details and snapshots every player’s vanilla stats. Compare runs and lifetime totals after a server reset without digging through old saves or chat logs.

After each wipe, the mod posts an in-game summary and category-coloured leaderboards for playtime, blocks broken, damage taken, damage dealt and diamond ore mined. A Discord webhook can optionally post the results too. HC Autopsy runs on the dedicated Fabric server only; players do not need a client mod.

## Features

- Persistent Hardcore wipe history across server resets
- First-death wipe detection for active runs
- Death message, damage source, attacker, player, and world metadata
- Raw vanilla player stat snapshots for complete stat fidelity
- Stores per-run metadata, per-player snapshots, aggregated run totals, and
  cached player names
- Maintains lifetime player and server totals across wiped runs
- In-game wipe summary and post-wipe stat leaderboard after stat capture
  completes
- `/hcautopsy` commands for status, run history, cached players, player totals,
  server totals, and lifetime leaderboards
- Operator/console-safe tools for continuing a wiped run, recalculating
  lifetime totals, reloading config, broadcasting full post-wipe leaderboards,
  and testing Discord webhooks
- Optional Discord webhook notifications for wipe summaries and category-colored
  post-wipe leaderboards
- Automatic post-wipe awards for playtime, blocks broken, damage taken, damage
  dealt, and diamonds mined
- Launcher-agnostic app-data storage with first-launch migration from the old
  `config/hc-autopsy/` folder
- Defensive config/data loading and atomic writes for persisted HC Autopsy data
- Server-only install; no client mod required

## Good for

- Hardcore Fabric servers
- Challenge and limited-life runs
- Community worlds with seasonal resets
- Post-wipe stat review
- Comparing lifetime playtime, deaths, distance walked, and jumps
- Calling out the run's biggest post-wipe stat winners
- Rebroadcasting full post-wipe rankings to game chat and Discord
- Long-term server history
- Discord communities that want automatic wipe summaries
- Players who want the receipts after a run goes wrong

## Install note

Install Fabric Loader, Fabric API, and the HC Autopsy jar that matches your
Minecraft version.

HC Autopsy is designed for server-side use. Install it in the dedicated Fabric
server `mods` folder. It does not need to be installed on players' clients.

HC Autopsy stores config and run history outside launcher-local `.minecraft`
folders:

- Windows: `%APPDATA%\TempestStudios\HC-Autopsy\`
- macOS: `~/Library/Application Support/TempestStudios/HC-Autopsy/`
- Linux: `$XDG_DATA_HOME/tempest-studios/hc-autopsy/` or
  `~/.local/share/tempest-studios/hc-autopsy/`

On first launch, existing `config/hc-autopsy/` data is copied to the new
app-data folder when the new folder is empty. Old files stay in place as a
backup.

## Downloads and compatibility

Fabric builds are available for Minecraft Java 26.3 and 26.4. Pick the file that matches your exact Minecraft version and loader. Older builds are listed on Modrinth.

- [Modrinth versions](https://modrinth.com/mod/4eBkeUAl/versions)
- [CurseForge files](https://www.curseforge.com/minecraft/mc-mods/hc-autopsy/files/all)
```
