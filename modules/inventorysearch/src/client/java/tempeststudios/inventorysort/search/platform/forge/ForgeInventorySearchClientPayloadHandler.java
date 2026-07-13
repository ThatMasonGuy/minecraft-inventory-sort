package tempeststudios.inventorysort.search.platform.forge;

import net.minecraft.client.Minecraft;
import tempeststudios.inventorysort.core.client.ServerWorldProfileManager;

final class ForgeInventorySearchClientPayloadHandler {
    private ForgeInventorySearchClientPayloadHandler() {
    }

    static void handle(ForgeInventorySearchPlatform.AutoWorldMessage message) {
        Minecraft client = Minecraft.getInstance();
        ServerWorldProfileManager.getInstance().applyAutoProfile(client, message.profile());
    }
}
