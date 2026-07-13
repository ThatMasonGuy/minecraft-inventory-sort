package tempeststudios.inventorysort.platform.fabric;

import net.fabricmc.api.ClientModInitializer;
import tempeststudios.inventorysort.InventoryCatalogueClient;

public final class InventoryCatalogueFabricClient implements ClientModInitializer {
    @Override
    public void onInitializeClient() {
        FabricClientPlatform.install();
        InventoryCatalogueClient.initializeClient();
    }
}
