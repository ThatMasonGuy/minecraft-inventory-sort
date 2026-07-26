package tempeststudios.inventorysort;

import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import org.lwjgl.glfw.GLFW;
import tempeststudios.inventorysort.compat.core.KeyBindingCompat;
import tempeststudios.inventorysort.compat.core.MinecraftApiCompat;

public final class InventorySearchKeybindings {
    private static KeyMapping openSearchKey;

    private InventorySearchKeybindings() {
    }

    public static void initialize() {
        if (openSearchKey != null) {
            return;
        }

        openSearchKey = KeyBindingCompat.register(
                "key.inventorysearch.open_search",
                GLFW.GLFW_KEY_R);
    }

    public static void handleInput(Minecraft client) {
        if (!consumeKeypress(openSearchKey)) {
            return;
        }
        if (client == null || client.player == null || client.level == null || MinecraftApiCompat.isScreenOpen(client)) {
            return;
        }

        MinecraftApiCompat.setScreen(client, new SearchModalScreen(null));
    }

    private static boolean consumeKeypress(KeyMapping key) {
        boolean clicked = false;
        while (key != null && key.consumeClick()) {
            clicked = true;
        }
        return clicked;
    }
}
