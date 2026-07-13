package tempeststudios.inventorysort.platform.fabric;

import net.fabricmc.api.ClientModInitializer;
import tempeststudios.inventorysort.InventorySortCoreClient;

public final class InventorySortCoreFabricClient implements ClientModInitializer {
    @Override
    public void onInitializeClient() {
        FabricClientPlatform.install();
        InventorySortCoreClient.initializeClient();
    }
}
