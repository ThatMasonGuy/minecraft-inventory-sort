package tempeststudios.inventorysort.core.platform.forge;

import net.minecraft.client.KeyMapping;
import net.minecraft.resources.ResourceLocation;
import tempeststudios.inventorysort.compat.core.KeyboardInputCompat;

final class ForgeKeys {
    private static final KeyMapping.Category CATEGORY = new KeyMapping.Category(
            ResourceLocation.fromNamespaceAndPath("inventorysort", "general"));

    static KeyMapping key(String name, int code) {
        return new KeyMapping(name, KeyboardInputCompat.keyType(), code, CATEGORY);
    }

    static ResourceLocation hudId() {
        return ResourceLocation.fromNamespaceAndPath("inventorysort_core", "world_profile");
    }
}
