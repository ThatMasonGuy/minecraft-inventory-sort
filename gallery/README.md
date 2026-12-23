# Modrinth Gallery Assets

This folder is the source of truth for Modrinth project gallery images.

## Layout

- `gallery/InvSort`
- `gallery/InvSearch`
- `gallery/InvCatalogue`

Each mod folder contains the images that should be uploaded to that mod's
Modrinth gallery. The leading number controls display order on Modrinth.

The `banner` and `description_images` folders are selectors, not separate
upload sets:

- `banner` contains the image that should be marked as the featured gallery
  image.
- `description_images` contains copies of gallery images that should be embedded
  in the long Modrinth description.

Do not upload the selector copies separately. The sync script uploads only the
root images in each mod folder, then resolves description image placeholders to
the uploaded Modrinth CDN URLs.

## Metadata

Image titles and descriptions live in `gallery/metadata.json`. Keep the image
file names aligned with that manifest.

Each description image has a description_url in this manifest. It is
the existing public Modrinth CDN URL matching the root PNG's SHA-1.
The Python commands check each selector, root image and URL before
comparing the pages. If the hosted URL changes, verify the new source
and update the matching metadata entry.

## Sync

Use [the store guide](../gradle/modrinth-project-pages.md) to check or
edit text on either store. Neither Python listing command uploads images.

For gallery changes, first inspect the local plan.

~~~powershell
.\scripts\sync-modrinth-project-pages.ps1 -DryRun
~~~

Only with separate authorization for live gallery and page changes,
run the same script without -DryRun. Use -ReplaceGallery only when the
local set should replace every live gallery image. The PowerShell
script also writes the Modrinth summaries and descriptions. It uses
MODRINTH_TOKEN from the environment or ignored .env file. After a
change, verify the CDN references and recheck the listings on both
stores. Gallery edits never publish a jar.

The manual modrinth project pages workflow always checks the gallery
first. Live changes require a new dispatch on the current main commit,
with dry_run=false and a separate replace_gallery switch. It shares
the listing workflow's concurrency group to avoid competing edits.
