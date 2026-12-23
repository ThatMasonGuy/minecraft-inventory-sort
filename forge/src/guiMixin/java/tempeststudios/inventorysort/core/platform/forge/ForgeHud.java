package tempeststudios.inventorysort.core.platform.forge;

// Forge has no working HUD registration event on 1.21, 1.21.6 and 1.21.7.
// ForgeHudMixin supplies the same callback across the whole group.
final class ForgeHud {
    static void install() {}
}
