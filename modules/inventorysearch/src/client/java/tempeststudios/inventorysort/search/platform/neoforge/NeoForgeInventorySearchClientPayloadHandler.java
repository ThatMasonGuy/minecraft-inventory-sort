package tempeststudios.inventorysort.search.platform.neoforge;

import net.minecraft.client.Minecraft;
import tempeststudios.inventorysort.core.client.ServerWorldProfileManager;

final class NeoForgeInventorySearchClientPayloadHandler {
    private NeoForgeInventorySearchClientPayloadHandler() {
    }

    static void handle(NeoForgeInventorySearchPlatform.AutoWorldPayload payload) {
        Minecraft client = Minecraft.getInstance();
        ServerWorldProfileManager.getInstance().applyAutoProfile(client, payload.profile());
    }
}
