package tempeststudios.inventorysort.platform.fabric;

import net.fabricmc.api.ClientModInitializer;
import tempeststudios.inventorysort.InventorySortClient;

public final class InventorySortFabricClient implements ClientModInitializer {
    @Override
    public void onInitializeClient() {
        FabricClientPlatform.install();
        InventorySortClient.initializeClient();
    }
}
