package tempeststudios.inventorysort.core.platform.neoforge;

import net.minecraft.client.KeyMapping;
import net.minecraft.resources.Identifier;
import net.neoforged.neoforge.client.event.RegisterKeyMappingsEvent;
import tempeststudios.inventorysort.compat.core.KeyboardInputCompat;

final class NeoKeys {
    private static final KeyMapping.Category CATEGORY = new KeyMapping.Category(
            Identifier.fromNamespaceAndPath("inventorysort", "general"));

    static KeyMapping key(String name, int code) {
        return new KeyMapping(name, KeyboardInputCompat.keyType(), code, CATEGORY);
    }

    static void register(RegisterKeyMappingsEvent event) {
        event.registerCategory(CATEGORY);
    }
}
