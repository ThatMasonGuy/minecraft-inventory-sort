# Modrinth Project Page Copy

## Quick Stack Nearby

- Modrinth project name: `Quick Stack Nearby`
- Project ID: `5Hu4HCfZ`
- Summary:

Quick stack matching items from your inventory into nearby chests with a button or keybind.

### Description Markdown

```markdown
![Quick Stack Nearby](modrinth-gallery://QuickStackNearby/01_quick_stack_nearby.png)

Quick Stack Nearby brings Terraria-style quick stacking to Minecraft Java.
Press the inventory button or the default `B` key to deposit matching items
into nearby chests and other containers that already hold those items.

## Features

- Adds a quick-stack button to the player inventory.
- Adds a `B`-by-default quick-stack keybind that can be held while moving
  around the world, and ignores the key while any UI screen is open.
- Moves matching main-inventory stacks into nearby containers that already hold
  those item types.
- Lets players right-click the button to lock main-inventory slots or keep a
  chosen count behind while quick stacking.
- Fixes right-clicking the quick-stack button so the slot rules screen opens
  correctly before inventory slot handling can consume the click.
- Adds server-operator commands for inspecting, changing, and reloading the
  nearby-container scan range.
- Keeps item movement server-authoritative for multiplayer.
- Uses the Inv+ button-slot API when an Inventory Mods companion is installed.
- Falls back to a local InventorySort-style button placement when Inv+ is not
  installed.

![Quick Stack Nearby rules](modrinth-gallery://QuickStackNearby/02_quick_stack_nearby.png)

## Install Note

Multiplayer quick stacking requires Quick Stack Nearby on both the server and
client. If the client is installed without the server mod, the button shows a
clear unavailable message instead of moving items.

Offline singleplayer works from a client install because the integrated server
runs the common mod logic in the same process.

Hotbar, armor, offhand, and carried shulker contents are intentionally left alone.

Fabric API is required.

## Downloads and compatibility

Fabric builds are available for Minecraft Java 26.3 and 26.4. Pick the file
that matches your exact Minecraft version and loader. Older builds are listed
on Modrinth.

- [Modrinth versions](https://modrinth.com/mod/quick-stack-nearby/versions)
- [CurseForge files](https://www.curseforge.com/minecraft/mc-mods/quick-stack-nearby/files/all)
```

### Project Metadata

- Client side: `required`
- Server side: `required`
- License ID: `LGPL-3.0-or-later`
- Source URL: `https://github.com/ThatMasonGuy/minecraft-quick-stack-nearby`
- Issues URL: `https://github.com/ThatMasonGuy/minecraft-quick-stack-nearby/issues`
- Icon: `src/main/resources/assets/quick-stack-nearby/icon.jpg`

## Live Update Record

- 2026-06-19: Authenticated Modrinth readback confirmed project id `5Hu4HCfZ`,
  slug `quick-stack-nearby`, title `Quick Stack Nearby`, status `draft`,
  client/server metadata `unknown`, and license `LicenseRef-Unknown`.
- 2026-06-22: Live page sync completed after the `0.3.0` publish; authenticated
  readback confirmed project status `draft`, requested status `approved`,
  required client/server metadata, LGPL-3.0-or-later license, source/issues
  URLs, and seven listed `0.3.0` Modrinth versions.
- 2026-06-22: Live gallery refresh replaced the Modrinth gallery from local
  source with four images, kept `Quick Stack Result` featured, added the rules
  screenshot to the description, and authenticated readback confirmed the UI
  improvements note in the body.
- 2026-06-26: Live page sync completed after the `0.3.1` publish; authenticated
  readback confirmed project status `processing`, requested status `approved`,
  required client/server metadata, LGPL-3.0-or-later license, four gallery
  images, the `0.3.1` support text in the body, and seven listed `0.3.1`
  Modrinth versions.
