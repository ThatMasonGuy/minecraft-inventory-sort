package tempeststudios.inventorysort.search.platform.fabric;

import tempeststudios.inventorysort.core.platform.fabric.FabricClientPlatform;

import net.fabricmc.api.ClientModInitializer;
import tempeststudios.inventorysort.search.client.InventorySearchClient;

public final class InventorySearchFabricClient implements ClientModInitializer {
    @Override
    public void onInitializeClient() {
        FabricClientPlatform.install();
        FabricInventorySearchClientPlatform.install();
        InventorySearchClient.initializeClient();
    }
}
