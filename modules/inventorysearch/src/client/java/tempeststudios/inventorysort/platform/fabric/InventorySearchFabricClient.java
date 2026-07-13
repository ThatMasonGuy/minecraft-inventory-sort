package tempeststudios.inventorysort.platform.fabric;

import net.fabricmc.api.ClientModInitializer;
import tempeststudios.inventorysort.InventorySearchClient;

public final class InventorySearchFabricClient implements ClientModInitializer {
    @Override
    public void onInitializeClient() {
        FabricClientPlatform.install();
        FabricInventorySearchClientPlatform.install();
        InventorySearchClient.initializeClient();
    }
}
