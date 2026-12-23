package tempeststudios.inventorysort.core.platform.forge;

import net.minecraft.client.KeyMapping;
import tempeststudios.inventorysort.compat.core.KeyboardInputCompat;

final class ForgeKeys {
    static KeyMapping key(String name, int code) {
        return new KeyMapping(name, KeyboardInputCompat.keyType(), code, "key.categories.inventorysort.general");
    }
}
