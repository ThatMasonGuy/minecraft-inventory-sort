package tempeststudios.inventorysort.core.platform.forge;

import net.minecraft.client.KeyMapping;
import net.minecraft.resources.Identifier;
import tempeststudios.inventorysort.compat.core.KeyboardInputCompat;

final class ForgeKeys {
    private static final KeyMapping.Category CATEGORY = new KeyMapping.Category(
            Identifier.fromNamespaceAndPath("inventorysort", "general"));

    static KeyMapping key(String name, int code) {
        return new KeyMapping(name, KeyboardInputCompat.keyType(), code, CATEGORY);
    }

    static Identifier hudId() {
        return Identifier.fromNamespaceAndPath("inventorysort_core", "world_profile");
    }
}
