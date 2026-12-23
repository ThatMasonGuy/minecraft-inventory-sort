package tempeststudios.inventorysort.search.platform.neoforge;

import net.minecraft.client.Minecraft;
import tempeststudios.inventorysort.core.client.ServerWorldProfileManager;

final class NeoForgeInventorySearchClientPayloadHandler {
    private NeoForgeInventorySearchClientPayloadHandler() {
    }

    static void handle(String profile) {
        Minecraft client = Minecraft.getInstance();
        ServerWorldProfileManager.getInstance().applyAutoProfile(client, profile);
    }
}
