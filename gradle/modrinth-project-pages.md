# Store summaries and descriptions

The three project sections below are the shared source. The listing
commands read each Summary and fenced Description Markdown only, stop
at Live Update Record and verify all project identities before editing.
Keep the loader and installation guidance in each project current when
adding support. Check exact game ranges against COMPATIBILITY.md.

## Read-only checks

Use Python 3.11 or newer from the project root.

~~~powershell
python -B -m unittest discover -s scripts
python -B scripts/sync_modrinth_page.py
python -B scripts/sync_curseforge_page.py
python -B scripts/sync_curseforge_page.py --project search
~~~

The CLI and workflow default to all three projects. To select one,
use --project with the CLI or -f project=search with gh workflow run.
Available choices are all, sort, search and catalogue. Exit zero means all selected fields match. Any error or drift
exits nonzero. Modrinth compares exact summary and Markdown. CurseForge
checks the summary separately against General and compares the rendered
description, including images, headings, lists, emphasis, code and links.
CFWidget reads are public and can lag by an hour. Set the separate
CURSEFORGE_CORE_API_KEY environment variable to request direct Core API
reads. Never give an author token to a public read endpoint.

Each gallery placeholder maps to a recorded description_url in
gallery/metadata.json. Each selected PNG must match the root gallery
copy and the hash in its verified CDN URL. The listing commands never
change icons, gallery order or uploads. If an image changes, follow
[the gallery guide](../gallery/README.md), verify the new hosted URL and
update the mapping. The older PowerShell gallery tool still needs its
own dry run before any authorized gallery operation.

## Read-only workflow checks after a separately approved merge

Run each command on the new default-branch commit. Let the first run
finish before starting the second.

~~~powershell
gh workflow run sync-store-pages.yml --ref main -f destination=both -f apply=false
gh workflow run sync-store-pages.yml --ref main -f destination=curseforge -f apply=false
gh run view <run-id> --json url,headSha,conclusion,jobs
gh run view <run-id> --log
~~~

Check the SHA against main, dispatch inputs, test results and both live
step conclusions. The first run must check all six listings. The second
must skip the live Modrinth step and check all three CurseForge projects.
Both run the same offline tests. Record run URLs, commit, conclusions
and observed differences under Live Update Record. In read-only mode
both stores are checked even when Modrinth differs.

## Authorized updates only

Review the diff, run the checks above, and get explicit approval for
the specific projects and destinations. The manual sync-store-pages
workflow defaults to both checks with apply=false. A write requires a
new dispatch on current main with apply=true. The CLI equivalents for
one selected project are shown below for future authorized work only.

~~~powershell
python -B scripts/sync_modrinth_page.py --project sort --apply
python -B scripts/sync_curseforge_page.py --project sort --apply
~~~

Set MODRINTH_TOKEN or CURSEFORGE_TOKEN only for the corresponding write
using the environment or this repository's ignored .env. Modrinth sends
one PATCH containing just the changed fields. CurseForge's undocumented
author endpoint accepts a POST to
https://minecraft.curseforge.com/api/projects/<id>/update-project with
X-Api-Token and a single multipart metadata field containing description
and descriptionType=markdown. The short summary stays check-only.
An apply run uses distinct public GET URLs before and after each
update to avoid reusing an old CDN response. Writes always use the
original project endpoint. Origin caches and moderation can still delay
public verification.

## Recovery

Writes stop on failure. After a rejection, redirect, timeout or stale
readback, check the author page and run the read-only commands again.
Allow up to an hour for CFWidget caching and time for moderation.
Resolve a summary discrepancy separately in General if authorized.
Confirm which projects changed before requesting approval for just the
remaining edits. Never repeat an uncertain POST automatically.
Use the project selector to isolate a remaining mod. For example,
check InvSearch on CurseForge with the read-only command below.

~~~powershell
gh workflow run sync-store-pages.yml --ref main -f destination=curseforge -f project=search -f apply=false
~~~

## Inventory Sort

- Modrinth project name: `InvSort`
- Project ID: `V38RsqtI`
- Icon: `src/main/resources/assets/inventory-sort/invsort.jpg`
- Summary:

One-click inventory sorting for Fabric, NeoForge, and Forge. Sort chests, merge stacks, and set custom slot rules.

### Description Markdown

```markdown
InvSort adds one-click inventory sorting to Minecraft. Sort chests,
barrels, shulker boxes, and your own inventory without dragging every stack by
hand. Use the Sort button on supported screens, or right-click it to set rules
for what moves and what stays put.

## Choose your download

For InvSort 3.6.0, pick the file that matches your loader and stable Minecraft
version.

- **Fabric** supports 1.20 through 26.4.1.
- **NeoForge** supports 1.20.2 through 26.4.1.
- **Forge** supports 1.20 through 26.4.1, except 1.20.5 and 1.21.2.

Install **Fabric API** if you play on Fabric. Core comes bundled with
each mod, so NeoForge and Forge need no extra downloads.

## Sorting and slot rules

InvSort combines partial stacks, closes gaps and puts items in a predictable
order. Use it on its own or alongside InvSearch and InvCatalogue.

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

## Playing on a server

Install InvSort on your client. You can use it on a vanilla server.

It does not add blocks, items, or server mechanics. Server rules still apply,
so only use it where client-side utility mods are allowed.

## Feedback and feature requests

Is your Minecraft version missing, or is there a feature you’d like to see?
[Open a GitHub issue](https://github.com/ThatMasonGuy/minecraft-inventory-sort/issues/new). Include the mod name and Minecraft version so I can look into it.
```

## Inventory Search

- Modrinth project name: `InvSearch`
- Project ID: `wIOLlhbN`
- Icon: `src/main/resources/assets/inventory-sort/invsearch.jpg`
- Summary:

Find items in chests you’ve opened with in-game search, last-seen locations, and item counts. Supports Fabric, NeoForge, and Forge.

### Description Markdown

```markdown
InvSearch helps you find items in chests and other storage you've opened in
Minecraft. Search by name or item ID to see where the item was last seen and how
many were there. Chest search uses what you’ve already seen, so you do not
need to open every chest again to find a missing stack.

## Choose your download

For InvSearch 3.6.0, pick the file that matches your loader and stable Minecraft
version.

- **Fabric** supports 1.20 through 26.4.1.
- **NeoForge** supports 1.20.2 through 26.4.1.
- **Forge** supports 1.20 through 26.4.1, except 1.20.5 and 1.21.2.

Install **Fabric API** if you play on Fabric. Core comes bundled with
each mod, so NeoForge and Forge need no extra downloads.

## Finding your items

Open containers as you play, then search for items later to see their last
known locations and counts. Use it on its own or alongside InvSort and
InvCatalogue.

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
- Optional server support for automatic world profiles on Fabric, NeoForge
  and Forge, with manual overrides

## Good for

- Finding misplaced tools, blocks, and resources
- Large survival bases with too many storage chests
- Hardcore or seasonal worlds where storage changes often
- Players who want item search without requiring server-side changes
- Using alongside InvSort and InvCatalogue for broader inventory management

## Playing on a server

Install InvSearch on your client. You can use it on a vanilla server.

For automatic world profiles, server owners can also install InvSearch
for the same loader and Minecraft version. Fabric servers need Fabric API
too. The server sends its world name as an optional `auto` tracking profile.
Players can still switch back to `default` or choose a manual profile.

It remembers what your client has seen. If another player moves items while you
are away, reopen that storage so InvSearch can refresh its known location data.

## Feedback and feature requests

Is your Minecraft version missing, or is there a feature you’d like to see?
[Open a GitHub issue](https://github.com/ThatMasonGuy/minecraft-inventory-sort/issues/new). Include the mod name and Minecraft version so I can look into it.
```

## Inventory Catalogue

- Modrinth project name: `InvCatalogue`
- Project ID: `rV7fRk8Z`
- Icon: `src/main/resources/assets/inventory-sort/invcatalogue.jpg`
- Summary:

Count items in chests you open and save searchable Minecraft storage reports. Supports Fabric, NeoForge, and Forge.

### Description Markdown

```markdown
InvCatalogue helps you count items in chests and other storage around your
Minecraft base. Start a session, open the containers you want to count, then
save an itemised storage report you can search in-game.

## Choose your download

For InvCatalogue 3.6.0, pick the file that matches your loader and stable Minecraft
version.

- **Fabric** supports 1.20 through 26.4.1.
- **NeoForge** supports 1.20.2 through 26.4.1.
- **Forge** supports 1.20 through 26.4.1, except 1.20.5 and 1.21.2.

Install **Fabric API** if you play on Fabric. Core comes bundled with
each mod, so NeoForge and Forge need no extra downloads.

## Counting your storage

Use InvCatalogue to take stock before a world reset, audit a storage room
or check your supplies for a big build. Use it on its own or alongside
InvSort and InvSearch.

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

## Playing on a server

Install InvCatalogue on your client. You can use it on a vanilla server.

It counts storage your client opens during catalogue sessions. For accurate
reports, walk through the storage you care about and open each container once.

## Feedback and feature requests

Is your Minecraft version missing, or is there a feature you’d like to see?
[Open a GitHub issue](https://github.com/ThatMasonGuy/minecraft-inventory-sort/issues/new). Include the mod name and Minecraft version so I can look into it.
```

## Live Update Record

- 2026-12-23. All three parsed summaries and Markdown bodies matched
  f2de110 before CDN substitution. The three live Modrinth projects
  matched exactly. The three CFWidget summaries and rendered bodies
  matched, including the six description images. The gallery dry run
  found 21 gallery entries. No public writes. Both read-only workflow
  runs on main remain pending a separately approved merge.

- 2026-12-23. PR [#9](https://github.com/ThatMasonGuy/minecraft-inventory-sort/pull/9)
  merged at 693fa0160aacedc91dc9017253c48df7130ae8ae. The
  [both-store check](https://github.com/ThatMasonGuy/minecraft-inventory-sort/actions/runs/51237166292)
  passed all 22 offline tests and all three public projects on each
  store. The [CurseForge-only check](https://github.com/ThatMasonGuy/minecraft-inventory-sort/actions/runs/51237230628)
  passed the same tests, skipped the Modrinth step and matched all three
  CurseForge projects. Both ran on that exact main commit with apply=false
  and the write guard skipped. No drift before the loader copy update.

- 2026-12-23. [Initial description update](https://github.com/ThatMasonGuy/minecraft-inventory-sort/actions/runs/51237585539)
  at b980ce5 received a successful Modrinth PATCH for InvSort but
  the immediate public GET returned a cached body. The workflow stopped
  before InvSearch, InvCatalogue and CurseForge. Both a slug GET and
  a fresh ID GET matched the new text, then the ordinary public check
  matched too. No repeat PATCH. No summaries or gallery entries changed.

- 2026-12-23. The targeted dispatches on 7f4b4fd for
  [InvSearch](https://github.com/ThatMasonGuy/minecraft-inventory-sort/actions/runs/51237951675)
  and [InvCatalogue](https://github.com/ThatMasonGuy/minecraft-inventory-sort/actions/runs/51238056511)
  updated and verified Modrinth. The
  [InvSort dispatch](https://github.com/ThatMasonGuy/minecraft-inventory-sort/actions/runs/51238129443)
  targeted only CurseForge. Each of the three workflows passed 24
  offline tests, submitted one CurseForge POST successfully and failed
  the immediate public readback. All three Modrinth bodies match.
  Recheck CFWidget for all three projects before considering any new
  author operation. Do not repeat these submissions on a stale read.

- 2026-12-23. Verified the new loader ranges and installation
  guidance on the public CurseForge pages for
  [InvSort](https://www.curseforge.com/minecraft/mc-mods/invsort),
  [InvSearch](https://www.curseforge.com/minecraft/mc-mods/invsearch-tempest-studios)
  and [InvCatalogue](https://www.curseforge.com/minecraft/mc-mods/invcatalogue).
  All three public Modrinth bodies matched the shared source exactly.
  Kept the three short summaries and all gallery assets unchanged.
  The InvSort summary still mentions Fabric. The long descriptions
  cover Fabric, NeoForge and Forge. CFWidget verification pending.

- 2026-12-23. Verified all six updated bodies against main commit
  a75bd03cd3b2a83a1bdea4d444120d92e4b92dff. The
  [both-store readback](https://github.com/ThatMasonGuy/minecraft-inventory-sort/actions/runs/51246514598)
  passed all 24 offline checks, three exact Modrinth comparisons and
  three rendered CurseForge comparisons, including summaries, links
  and images. The [CurseForge-only readback](https://github.com/ThatMasonGuy/minecraft-inventory-sort/actions/runs/51246572898)
  passed all 24 tests and the three CurseForge checks, skipping the
  live Modrinth step. Both used apply=false, with the write guard
  skipped. No second submission was necessary for any project.

- 2026-12-23 at 06:24 UTC. Both local read-only listing commands
  passed again. The public feeds now show all 20 versions per project
  on each store. See [the release record](verification/3.5.0-release.md)
  for the final file and download checks. No pending store actions.

- 2026-12-23. Updated only the InvSort summary from
  [0980d2c](https://github.com/ThatMasonGuy/minecraft-inventory-sort/commit/0980d2c82d07697c5439617e7f90e6c99bfea764).
  The [Modrinth run](https://github.com/ThatMasonGuy/minecraft-inventory-sort/actions/runs/51268485089)
  passed 24 tests, detected only a summary difference for V38RsqtI
  and verified both fields after the update. It skipped CurseForge.
  Saved the same text in General for CurseForge project 1866991.
  At 06:45 UTC the [public page](https://www.curseforge.com/minecraft/mc-mods/invsort)
  showed the full summary naming Fabric, NeoForge and Forge. CFWidget
  still served its 06:24 UTC copy. No second edit was needed.

- 2026-12-23 at 07:24 UTC. CFWidget refreshed. Both local commands
  matched all six summaries and descriptions. On 0980d2c the
  [both-store check](https://github.com/ThatMasonGuy/minecraft-inventory-sort/actions/runs/51275575569)
  confirmed all six matches. The [CurseForge-only check](https://github.com/ThatMasonGuy/minecraft-inventory-sort/actions/runs/51275654646)
  confirmed all three CurseForge listings and skipped Modrinth.
  Each run passed 24 offline tests and skipped the write guard
  with `apply=false`.

- 2026-12-23. Added "Supports Fabric, NeoForge, and Forge." to
  the InvSearch and InvCatalogue summaries in
  [d2e152c](https://github.com/ThatMasonGuy/minecraft-inventory-sort/commit/d2e152cfb7246cbec7d83b26d0c8e8fe86691954).
  The [InvSearch](https://github.com/ThatMasonGuy/minecraft-inventory-sort/actions/runs/51276859015)
  and [InvCatalogue](https://github.com/ThatMasonGuy/minecraft-inventory-sort/actions/runs/51276915563)
  Modrinth runs each passed 24 tests, changed only the selected
  summary and verified the full listing. Both skipped CurseForge.
  At 07:33 UTC the CurseForge author dashboard confirmed both
  saves in General for InvSearch (1866995) and InvCatalogue (1866996).
  The first public reads still showed the old summaries. CFWidget
  had cached both projects at 07:24 UTC.

- 2026-12-23. After CFWidget refreshed at 08:24 UTC, both local
  checks matched all six listings. Verified the exact summaries on
  the public [InvSearch](https://www.curseforge.com/minecraft/mc-mods/invsearch-tempest-studios)
  and [InvCatalogue](https://www.curseforge.com/minecraft/mc-mods/invcatalogue)
  pages. No further edits were needed.
  On d2e152c the [both-store check](https://github.com/ThatMasonGuy/minecraft-inventory-sort/actions/runs/51286128708)
  confirmed all six summaries and descriptions. The
  [CurseForge-only check](https://github.com/ThatMasonGuy/minecraft-inventory-sort/actions/runs/51286242020)
  matched all three projects and skipped Modrinth. Each run used
  `apply=false`, skipped the write guard and passed 24 offline tests.

- 2026-12-24 (local). After [PR #10](https://github.com/ThatMasonGuy/minecraft-inventory-sort/pull/10)
  merged at [bbfe12d](https://github.com/ThatMasonGuy/minecraft-inventory-sort/commit/bbfe12dc0ee111a21cea24cd697a9167afd0d120),
  [both stores](https://github.com/ThatMasonGuy/minecraft-inventory-sort/actions/runs/51457899020)
  matched all three summaries and descriptions. The
  [CurseForge-only run](https://github.com/ThatMasonGuy/minecraft-inventory-sort/actions/runs/51457904679)
  matched the same three CurseForge listings and skipped Modrinth.
  Both ran on that main commit with `apply=false`, passed 24 offline
  tests and skipped the write guard. CurseForge used public CFWidget
  data. The descriptions still reflected Forge 1.21.11 for 3.5.0.

- 2026-12-24 (local). [9e2611e](https://github.com/ThatMasonGuy/minecraft-inventory-sort/commit/9e2611e7785ec54bc4826cb9e8148f61a4250887)
  updated the 3.6.0 download instructions and Forge range. The gallery
  dry run found 21 entries. No summaries or gallery items changed.
  Separate runs for [InvSort](https://github.com/ThatMasonGuy/minecraft-inventory-sort/actions/runs/51465884656),
  [InvSearch](https://github.com/ThatMasonGuy/minecraft-inventory-sort/actions/runs/51465941333)
  and [InvCatalogue](https://github.com/ThatMasonGuy/minecraft-inventory-sort/actions/runs/51465993713)
  each passed 24 offline tests and the current-main guard, updated and
  verified the Modrinth body, and received a successful response to a
  single CurseForge description submission. The immediate CFWidget
  comparisons failed with old text. No submissions were repeated.
- At 23:43 UTC on 23 December the public pages for
  [InvSort](https://www.curseforge.com/minecraft/mc-mods/invsort),
  [InvSearch](https://www.curseforge.com/minecraft/mc-mods/invsearch-tempest-studios)
  and [InvCatalogue](https://www.curseforge.com/minecraft/mc-mods/invcatalogue)
  all showed 3.6.0 and Forge 1.20 through 26.4.1 except 1.20.5 and
  1.21.2. The local Modrinth command verified all summaries and
  Markdown bodies again. Wait for CFWidget before the last checks.

- 2026-12-24 at 00:42 UTC. Both local read-only commands passed for
  the full suite. On 9e2611e the [both-store verification](https://github.com/ThatMasonGuy/minecraft-inventory-sort/actions/runs/51475443423)
  confirmed three exact Modrinth comparisons and three rendered
  CurseForge comparisons. The [CurseForge-only verification](https://github.com/ThatMasonGuy/minecraft-inventory-sort/actions/runs/51475448598)
  passed for all three projects and skipped Modrinth. Both workflows
  used `apply=false`, passed 24 offline tests and skipped the write
  guard. No summary, gallery or follow-up body changes were needed.

- 2026-12-24 at 00:56 UTC. The final public audit matched 28 records
  per mod per store, including InvCatalogue's remaining 27 CurseForge
  records. All six summaries and descriptions still matched. See the
  [3.6.0 verification record](verification/3.6.0-release.md#public-verification).
