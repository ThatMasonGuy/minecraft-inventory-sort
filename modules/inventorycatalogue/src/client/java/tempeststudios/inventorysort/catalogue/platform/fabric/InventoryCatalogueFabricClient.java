package tempeststudios.inventorysort.catalogue.platform.fabric;

import tempeststudios.inventorysort.core.platform.fabric.FabricClientPlatform;

import net.fabricmc.api.ClientModInitializer;
import tempeststudios.inventorysort.catalogue.client.InventoryCatalogueClient;

public final class InventoryCatalogueFabricClient implements ClientModInitializer {
    @Override
    public void onInitializeClient() {
        FabricClientPlatform.install();
        InventoryCatalogueClient.initializeClient();
    }
}
