package tempeststudios.inventorysort.core.platform.fabric;

import net.fabricmc.api.ClientModInitializer;
import tempeststudios.inventorysort.core.client.InventorySortCoreClient;

public final class InventorySortCoreFabricClient implements ClientModInitializer {
    @Override
    public void onInitializeClient() {
        FabricClientPlatform.install();
        InventorySortCoreClient.initializeClient();
    }
}
