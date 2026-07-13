package tempeststudios.inventorysort.sort.platform.fabric;

import tempeststudios.inventorysort.core.platform.fabric.FabricClientPlatform;

import net.fabricmc.api.ClientModInitializer;
import tempeststudios.inventorysort.sort.client.InventorySortClient;

public final class InventorySortFabricClient implements ClientModInitializer {
    @Override
    public void onInitializeClient() {
        FabricClientPlatform.install();
        InventorySortClient.initializeClient();
    }
}
