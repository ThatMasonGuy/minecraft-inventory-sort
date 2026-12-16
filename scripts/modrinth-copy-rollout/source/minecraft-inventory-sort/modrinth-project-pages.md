# Modrinth Project Pages

This file is the source-of-truth copy for public Modrinth project summaries and
description pages. Update it before changing live Modrinth project metadata.

## Inventory Sort

- Modrinth project name: `InvSort`
- Project ID: `V38RsqtI`
- Icon: `src/main/resources/assets/inventory-sort/invsort.jpg`
- Summary:

Sort chests and your Minecraft inventory in one click, with stack merging and custom slot rules.

### Description Markdown

```markdown
InvSort adds one-click inventory sorting to Minecraft on Fabric. Sort chests,
barrels, shulker boxes, and your own inventory without dragging every stack by
hand. Use the Sort button on supported screens, or right-click it to set rules
for what moves and what stays put.

It focuses on predictable survival-friendly sorting: restacking partial piles,
compacting empty gaps, and ordering items in a way that keeps common storage
readable. Use it on its own, or alongside InvSearch and InvCatalogue as part of
the wider inventory management suite.

Open supported inventories and containers to use the Sort button. Right-click
that button to open the rules screen, where you can lock or unlock slots,
assign exact items to specific slots, and control the order that categories or
exact items should follow. Hotbar slots are locked by default, but can be
unlocked for sorting or assigned to specific tools and supplies.

![InvSort slot rules](modrinth-gallery://InvSort/01_InvSort_Rules_Inventory_Slots.png)

The rules screen has separate Slots and Order views. Use Slots when you want
parts of an inventory or chest to stay untouched, or when one slot should only
receive a particular item. Use Order when you want logs, planks, tools, stone,
food, or exact items to appear in your preferred sequence.

![InvSort order rules](modrinth-gallery://InvSort/02_InvSort_Rules_Inventory_Order.png)

## Features

- Sort button for supported inventory and container screens
- Right-click rules screen for custom inventory and container layouts
- Locked slots that sorting will not move items into or out of
- Hotbar slots locked by default, with per-slot unlock and assignment controls
- Item-specific slots for keeping resources, tools, or building blocks in fixed
  places
- Custom category and exact-item sort ordering
- Per-world container defaults plus per-screen and per-container rule scopes
- Restacks partial piles before laying items out cleanly
- Compacts empty gaps so storage is easier to scan
- Practical default ordering by stack size, item category, and item id
- Hotbar-aware player inventory behavior
- Skips slot-sensitive screens such as hoppers, furnaces, and brewing stands
- Works client-side in singleplayer, LAN, Realms, and multiplayer where
  client-side utility mods are allowed

## Good for

- Cleaning up messy chests, barrels, and shulker boxes
- Keeping survival storage readable
- Resetting dump chests after a mining or building session
- Keeping hotbar supplies, building palettes, and tool slots where you expect
  them, including after recovering dropped gear
- Players who want predictable sorting without server-side changes
- Using alongside InvSearch and InvCatalogue for broader inventory management

## Install note

InvSort does not require a server install. Install Fabric Loader, Fabric API,
and the InvSort jar for your Minecraft version.

It does not add blocks, items, or server mechanics. Server rules still apply,
so only use it where client-side utility mods are allowed.

## Downloads and compatibility

Fabric builds are available for Minecraft Java 26.3 and 26.4. Pick the file
that matches your exact Minecraft version and loader. Older builds are listed
on Modrinth.

- [Modrinth versions](https://modrinth.com/mod/invsort/versions)
- [CurseForge files](https://www.curseforge.com/minecraft/mc-mods/invsort/files/all)
```

## Inventory Search

- Modrinth project name: `InvSearch`
- Project ID: `wIOLlhbN`
- Icon: `src/main/resources/assets/inventory-sort/invsearch.jpg`
- Summary:

Find items in chests you’ve opened with in-game search, last-seen locations, and item counts.

### Description Markdown

```markdown
InvSearch helps you find items in chests and other storage you've opened in
Minecraft. Search by name or item ID to see where the item was last seen and how
many were there. Chest search uses what you’ve already seen, so you do not
need to open every chest again to find a missing stack.

It works as a practical storage memory aid: open containers as you play, then
search later to see known-current item locations and counts. Use it on its own,
or alongside InvSort and InvCatalogue as part of the wider inventory management
suite.

Open the search modal from the in-game Search button on supported screens. Type
an item name or id to filter the known item list, then select an item to see
where it was last seen and how much is available.

![InvSearch search screen](modrinth-gallery://InvSearch/01_InvSearch_Search.png)

InvSearch now also understands category queries. Start a search with `:` to
match practical item groups from the shared sorting vocabulary, such as
`:wood`, `:stone`, `:tools`, `:food`, `:gear`, or `:storage`.

Search and tracking are also component/NBT-aware for known stacks. Enchanted
gear, potion variants, custom names, and other data-bearing stacks are tracked
separately from their base item. Start a query with `<` to search only known
enchanted, potion, or component-backed variants, such as `<sil` for Silk Touch.

![InvSearch selected result](modrinth-gallery://InvSearch/02_InvSearch_Search_Result.png)

## Features

- In-game search UI for inventory and known storage
- Live results while you type
- `:category` searches for broad groups such as wood, stone, tools, food, gear,
  storage, and redstone
- `<variant` searches known enchanted, potion, and component-backed stacks
- Known-current item location tracking
- Per-location item counts for searched stacks
- Held-versus-tracked counts so you can see what is on you and what is stored
  elsewhere
- Tracks standard containers, placed shulkers, ender chests, and storage
  minecarts through the shared inventory tracking system
- Keeps tracking data separated by singleplayer world or multiplayer server
- Works client-side in singleplayer, LAN, Realms, and multiplayer where
  client-side utility mods are allowed
- Optional Fabric server install can send an automatic world/profile name to
  clients, while still allowing manual profile overrides

## Good for

- Finding misplaced tools, blocks, and resources
- Large survival bases with too many storage chests
- Hardcore or seasonal worlds where storage changes often
- Players who want item search without requiring server-side changes
- Using alongside InvSort and InvCatalogue for broader inventory management

## Install note

InvSearch does not require a server install. Install Fabric Loader, Fabric API,
and the InvSearch jar for your Minecraft version.

Server owners may also install the InvSearch jar on a Fabric server. When
present, the server sends its world name to clients as an optional `auto`
tracking profile so players do not need to create/select that profile by hand.
Players can still switch back to `default` or choose a manual profile.

It remembers what your client has seen. If another player moves items while you
are away, reopen that storage so InvSearch can refresh its known location data.

## Downloads and compatibility

Fabric builds are available for Minecraft Java 26.3 and 26.4. Pick the file
that matches your exact Minecraft version and loader. Older builds are listed
on Modrinth.

- [Modrinth versions](https://modrinth.com/mod/wIOLlhbN/versions)
- [CurseForge files](https://www.curseforge.com/minecraft/mc-mods/invsearch-tempest-studios/files/all)
```

## Inventory Catalogue

- Modrinth project name: `InvCatalogue`
- Project ID: `rV7fRk8Z`
- Icon: `src/main/resources/assets/inventory-sort/invcatalogue.jpg`
- Summary:

Count items in chests you open and save searchable Minecraft storage reports.

### Description Markdown

```markdown
InvCatalogue helps you count items in chests and other storage around your
Minecraft base. Start a session, open the containers you want to count, then
save an itemised storage report you can search in-game.

It is built for end-of-world audits, hardcore resets, big storage rooms, and
those moments where you genuinely need to know how much stuff you have. Use it
on its own, or alongside InvSort and InvSearch as part of the wider inventory
management suite.

Use `/inventorycatalogue start` before walking through your storage. Open each
container you want counted, then use `/inventorycatalogue stop` to save and
open a report, or `/inventorycatalogue report` to check active-session totals.
Saved reports can be reopened in game with `/inventorycatalogue reports`.

![InvCatalogue report browser](modrinth-gallery://InvCatalogue/01_InvCatalogue_Report.png)

The report browser shows item totals in an icon grid, keeps old report
snapshots available for later review, and can filter by item text or shared
category queries such as `:wood`, `:stone`, and `:tools`.

Catalogue counts are component/NBT-aware too, so enchanted gear, potion
variants, custom names, and other data-bearing stacks are reported separately
from their base item instead of being merged into one total.

![InvCatalogue filtered report](modrinth-gallery://InvCatalogue/02_InvCatalogue_Report_Filtered.png)

## Features

- Start and stop catalogue sessions with `/inventorycatalogue start` and
  `/inventorycatalogue stop`
- Optional `includeInventory` mode for counting your own inventory, equipped
  armor, offhand, and carried stack too
- Counts standard containers, placed shulkers, ender chests, and storage
  minecarts through the shared inventory tracking system
- Deduplicates known container identities so reopening the same storage refreshes
  it instead of double-counting it
- Chat status and report commands for quick totals
- Plain-text reports written locally, with the new saved report opened in game
  after stopping a session
- Saved JSON report snapshots for the in-game report browser
- `/inventorycatalogue reports` for viewing previous catalogue snapshots in an
  item-grid UI
- Text and `:category` report filtering for quick audits
- Component/NBT-aware item totals for enchanted, potion, named, and other
  data-bearing stacks
- Keeps catalogue data separated by singleplayer world or multiplayer server

## Good for

- End-of-world storage audits
- Hardcore base exports and reset planning
- Big farms, warehouses, and shared storage systems
- Checking resource totals before large builds
- Players who want local reports without server-side changes

## Install note

InvCatalogue does not require a server install. Install Fabric Loader, Fabric
API, and the InvCatalogue jar for your Minecraft version.

It counts storage your client opens during catalogue sessions. For accurate
reports, walk through the storage you care about and open each container once.

## Downloads and compatibility

Fabric builds are available for Minecraft Java 26.3 and 26.4. Pick the file
that matches your exact Minecraft version and loader. Older builds are listed
on Modrinth.

- [Modrinth versions](https://modrinth.com/mod/invcatalogue/versions)
- [CurseForge files](https://www.curseforge.com/minecraft/mc-mods/invcatalogue/files/all)
```
