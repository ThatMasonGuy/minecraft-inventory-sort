# Inventory Sort

A lightweight Minecraft inventory mod suite that adds robust sorting capabilities and powerful inventory tracking to container screens. Intelligently organize your items, find misplaced gear, and keep tabs on your storage.

## 3.6.0 compatibility

| Loader | Minecraft | Extra download |
| --- | --- | --- |
| Fabric | Stable 1.20 through 26.4.1 | Fabric API |
| NeoForge | Stable 1.20.2 through 26.4.1 | None |
| Forge | Stable 1.20 through 26.4.1 except 1.20.5 and 1.21.2 | None |

Install any one of InvSort, InvSearch or InvCatalogue, or combine them.
Each file includes Core. All three work on vanilla servers. A matching
InvSearch server install can supply the optional world profile hint.
Use Java 17 through 1.20.4, Java 21 for 1.20.5 through 1.21.11 and
Java 25 for 26.x. See [compatibility](COMPATIBILITY.md) for exact groups.
The [3.6.0 release](https://github.com/ThatMasonGuy/minecraft-inventory-sort/releases/tag/v3.6.0)
links every tested file on Modrinth and CurseForge.

- **License:** LGPL-3.0-only

## Downloads

- **InvSort:** [Modrinth](https://modrinth.com/mod/invsort/versions) · [CurseForge](https://www.curseforge.com/minecraft/mc-mods/invsort/files)
- **InvSearch:** [Modrinth](https://modrinth.com/mod/wIOLlhbN/versions) · [CurseForge](https://www.curseforge.com/minecraft/mc-mods/invsearch-tempest-studios/files)
- **InvCatalogue:** [Modrinth](https://modrinth.com/mod/invcatalogue/versions) · [CurseForge](https://www.curseforge.com/minecraft/mc-mods/invcatalogue/files)

Choose the file matching both the loader and exact game version.

## Features

### 1. Sorting Capabilities

- **Inventory & Container Sorting:** Adds a **Sort** button to supported container screens, letting you organize any supported GUI instantly. Works on chests, barrels, shulker boxes, droppers, and dispensers (hoppers, furnaces, and brewing stands are skipped - their slots are functional).
- **Hotbar-Aware Sorting Rules:** Hotbar slots are locked by default. Open the
  InvSort rules menu to unlock specific hotbar slots for sorting or assign
  exact items to them so tools and key supplies can snap back into place.
- **Restacking and Compaction:** Performs restacking and stable compaction so full stacks and empties are arranged cleanly, leaving no awkward gaps.
- **Practical Category-based Ordering:** Sorts items by practical priorities:
  1. Higher max stack size first (e.g., 64-stack items before low-stack items)
  2. Category grouping (wood, stone/terrain, ores, redstone, building blocks, tools/combat, misc)
  3. Alphabetical item ID ordering
- **Per-World Sorting Rules:** Right-click the Sort button to define protected
  slots, item-specific slots, category order, and exact item priorities for the
  current world or multiplayer tracked-world profile.
- Keeps the hotbar intentional by default, while allowing unlocked or assigned
  hotbar slots to participate in one-click player inventory organization.

### 2. Inventory Search

- **Searchable Inventory:** Quickly search for items across your immediate inventory and previously tracked containers.
- **Known-current Item Location Tracking:** Remembers where you last saw an item, acting as an intelligent memory aid for your storage systems.
- **Per-location Counts:** Displays exact quantities of searched items at each specific location.
- **Live Inventory Results:** Real-time search updating as you type.
- **Category Shortcuts:** Prefix a query with `:` to search practical groups
  such as `:wood`, `:stone`, `:tools`, `:gear`, or `:storage`.
- **Component/NBT-Aware Variants:** Enchanted gear, potion variants, custom
  names, and other data-bearing stacks are tracked separately from their base
  item. Prefix a query with `<` to search only known enchanted, potion, or
  component-backed variants, such as `<sil` for Silk Touch.
- **Optional Server Auto Profile:** InvSearch does not need a server install,
  but if it is installed on a matching-loader server it can send the active world name
  to clients so tracking can select an `auto` world/profile without manual
  setup.
- **Expanded Location/Details View:** View detailed context about where your items are stored to easily locate them in a massive base.

### 3. Tracked Storage & Known Locations

- **Fixed Block Containers:** Automatically tracks the contents of standard chests, barrels, and other block-based storage.
- **Ender Chest Tracking:** Treats Ender Chests as player-scoped storage, tracking them properly across dimensions.
- **Placed Shulkers:** Dynamically updates contents when you interact with placed shulker boxes.
- **Minecart Storage:** Properly tracks Chest Minecarts and Hopper Minecarts.
- **Multiplayer Server & World Profiles:** Maintains separate tracking databases per server or single-player world. Essential for multiplayer hardcore resets!
- **World Confirmation HUD:** Uses a non-intrusive HUD prompt to confirm the world/profile context, preventing writes to the wrong database until confirmed without blocking your gameplay.
- **Launcher-Safe Data:** Persistent mod data is stored in OS app-data under a shared Tempest Studios folder, with separate `InvSort`, `InvSearch`, `InvCatalogue`, and `InvCore` folders. Legacy `.minecraft/inventorysort` data is copied forward once on first launch.

### 4. Catalogue Mode

- **Cataloguing Sessions:** Start a session with `/inventorycatalogue start` (use `/inventorycatalogue start includeInventory` to also count your own inventory), then walk your base opening every chest, shulker, ender chest, minecart, and other storage. Finish with `/inventorycatalogue stop` to get a deduplicated tally of everything you own.
- **Identity-Based Deduplication:** Built on the same container-identity system as Tracked Storage, so single vs. double chests, individual shulkers, per-player ender chests, and minecarts are each counted once. Reopening a container refreshes its snapshot instead of double-counting it.
- **Per-World & Persistent:** Catalogue data is scoped per server/world profile and saved to disk, so a tally accumulates across play sessions and survives restarts - perfect for seeing exactly how much of everything you hoarded by the end of a world. Reset a world's catalogue with `/inventorycatalogue clear`.
- **Reports:** `/inventorycatalogue status` and `/inventorycatalogue report` show running totals in chat; `/inventorycatalogue reports` opens an in-game browser for saved reports with item icons, counts, `:category` filters, and exact enchanted/potion/component variant totals; `/inventorycatalogue stop` saves a full report and opens the new report for review.

## Persistent Data

Inventory Mods stores cross-instance data outside the launcher instance folder:

- Windows: `%APPDATA%\TempestStudios\InvSort\`, `InvSearch\`, `InvCatalogue\`, and `InvCore\`
- macOS: `~/Library/Application Support/TempestStudios/InvSort/`, `InvSearch/`, `InvCatalogue/`, and `InvCore/`
- Linux: `$XDG_DATA_HOME/tempest-studios/inv-sort/`, `inv-search/`, `inv-catalogue/`, and `inv-core/`, or `~/.local/share/tempest-studios/...` when `XDG_DATA_HOME` is not set

Single-player tracking namespaces include a stable launcher-instance id so two different instances can each have a world named `world` without sharing storage. Multiplayer server namespaces stay shared across instances for the same Minecraft account, and separated for different accounts on the same computer.

When InvSearch is also installed on a matching Fabric, Forge, or NeoForge server, it sends the server world
name to clients as an optional auto profile. The tracked-world selector can use
that `auto` profile when available, fall back to `default`, or keep any manual
profile the player selects.

## Compatibility & Scope

- **No Server Required:** InvSort, InvSearch, and InvCatalogue all work as
  client-side utility mods where such mods are allowed. InvSearch may also be
  installed on a matching-loader server to send the optional auto world/profile hint to
  clients, but it adds no blocks, items, or gameplay mechanics.
- **"Known Current Locations":** The tracking features rely on what your client has *seen*. It provides "known current locations," not guaranteed live server truth. If another player empties a chest while you are away, your client will still remember the old contents until you reopen and rescan that container.

## Future Plans

- **Custom Sorting Rules:** Define your own sorting priorities and categories.
- **Custom Sorting per Chest:** Save specific sorting configurations for individual containers.
- **Hotbar Presets:** Continue refining faster setup flows for common tool and
  building hotbar layouts.
- **Portable Shulker Improvements:** Better tracking for shulker boxes opened directly from your inventory.
- **Profile Selector Polish:** Improve the UI for managing numerous server/world profiles.

## Installation

1. Install **Fabric Loader**, **Forge**, or **NeoForge** for the Minecraft
   version and loader named by the download.
2. For Fabric only, install **Fabric API** matching your game version.
3. Place the matching-loader mod JAR into your `.minecraft/mods` folder.
4. Launch the game with that loader profile.

## Building from Source

Use the root wrapper with Python 3.11+ and JDKs 17, 21 and 25. Set
`JAVA_HOME_17_X64`, `JAVA_HOME_21_X64` and `JAVA_HOME_25_X64` for the
launcher checks. Run Gradle on Java 25 for the complete matrix. The default build uses Fabric 1.21.11.

~~~powershell
.\gradlew.bat buildAllMods --no-daemon --console=plain
.\gradlew.bat buildAllMods "-Pminecraft_version_profile=26.x"
.\gradlew.bat buildAllMods "-Pminecraft_loader=neoforge" "-Pminecraft_version_profile=26.4-26.4.1"
.\gradlew.bat buildAllMods "-Pminecraft_loader=forge" "-Pminecraft_version_profile=26.1-26.3"
python -B -m unittest discover -s scripts
~~~

On Linux use `./gradlew` and `python3`. Use `buildAllVersions` for every
supported group of the selected loader. The output in
`build/release/<loader>/<group>/` contains three standalone feature jars.
Each contains the same private Core. The 28 supported groups produce
84 jars for the suite, with 28 files per mod.

## Testing and releasing

- [Profiles](gradle/version-profiles/README.md) explain the compile anchors
  and exact runtimes. The [Forge](gradle/forge-porting.md) and
  [NeoForge](gradle/neoforge-porting.md) guides cover installed
  launchers and version-specific adapters.
- [Smoke tests](gradle/smoke-tests.md) cover the four client installs and
  dedicated Search server on every game. For one group run
  `python -B scripts/validate.py neoforge-1.21.11`. The
  [gameplay checks](docs/functional-compatibility-tests.md) exercise
  inventory actions on a vanilla 1.21.1 server and verify a reconnect.
- [Release publishing](gradle/modrinth-publishing.md) explains the manual
  `modrinth publish` workflow for Modrinth and CurseForge. It defaults to
  a dry run. Push and PR builds check 1.21.11 on each loader. Only the
  manual workflow runs the full matrix and prepares store uploads.
- [Store descriptions](gradle/modrinth-project-pages.md) are independent
  of file releases. Use `python -B scripts/sync_modrinth_page.py` and
  `python -B scripts/sync_curseforge_page.py` for read-only comparisons.

## Development

To add Forge to another mod, use the [porting guide](docs/forge-for-other-mods.md)
and [reusable Codex prompt](docs/next-mod-forge.md). To update InvSuite,
start with [Forge setup and examples](gradle/forge-porting.md).

Run the default Fabric client for local testing.

```bash
./gradlew :inventorysort:runClient
```

### Button Slot API

Shared Core exposes `tempeststudios.inventorysort.api.InventoryScreenButtonSlots`
for right-side inventory-screen button placement. Mods can reserve
`PLAYER_INVENTORY` or `CONTAINER` slots with a stable owner id, slot id, and
priority, then use the returned placement to set their button coordinates each
render. Capacity helpers such as `getRightSlotAvailability(...)`,
`getAvailableRightSlotCount(...)`, and `canFitNextRightSlot(...)` expose whether
additional buttons fit in the current screen geometry. See
[`docs/button-slot-api.md`](docs/button-slot-api.md) for examples and the stable
InvSort/InvSearch reservation order.

Additional developer-facing docs are indexed in [`docs/README.md`](docs/README.md).

## Project Structure

- `src/client/java/.../InventorySorter.java` - Core logic for sorting, restacking, hotbar top-ups, and layout organization.
- `src/client/java/.../ItemLocationTracker.java` - The engine powering known-current item location tracking and container snapshots.
- `src/client/java/.../SearchModalScreen.java` - UI implementation for the live inventory and container search feature.
- `src/client/java/.../CatalogSession.java` - Cataloguing session lifecycle (start/stop/status/report) and report generation.
- `src/client/java/.../CatalogStore.java` - Persistent, per-world catalogue store keyed by container identity.
- `src/client/java/.../ServerWorldProfileManager.java` - Manages different tracking databases across multiplayer servers and single-player worlds.
- `src/client/java/.../mixin/HandledScreenMixin.java` - Injects and renders the **Sort** and transfer buttons into existing container screens.
- `src/client/java/.../mixin/SearchButtonMixin.java` - Injects the inventory search button independently from the sorting feature.
- `src/compat/<compat_group>/` - Optional compatibility overlays selected by Minecraft version profile.
- `docs/` - Developer-facing docs such as the shared button-slot API contract.
- `modules/` - Gradle subprojects for Core, Sort, Search, and Catalogue release artifacts.

## Credits

Created by **Tempest Studios**.
