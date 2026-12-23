package tempeststudios.inventorysort.core.platform.neoforge;

import net.minecraft.client.KeyMapping;
import net.neoforged.neoforge.client.event.RegisterKeyMappingsEvent;
import tempeststudios.inventorysort.compat.core.KeyboardInputCompat;

final class NeoKeys {
    private static final String CATEGORY = "key.categories.inventorysort.general";

    static KeyMapping key(String name, int code) {
        return new KeyMapping(name, KeyboardInputCompat.keyType(), code, CATEGORY);
    }

    static void register(RegisterKeyMappingsEvent event) {
    }
}
