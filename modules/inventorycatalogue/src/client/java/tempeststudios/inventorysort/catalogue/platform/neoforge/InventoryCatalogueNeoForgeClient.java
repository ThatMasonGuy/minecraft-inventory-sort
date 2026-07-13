package tempeststudios.inventorysort.catalogue.platform.neoforge;

import net.neoforged.api.distmarker.Dist;
import net.neoforged.fml.common.Mod;
import tempeststudios.inventorysort.catalogue.client.InventoryCatalogueClient;

@Mod(value = "inventorycatalogue", dist = Dist.CLIENT)
public final class InventoryCatalogueNeoForgeClient {
    public InventoryCatalogueNeoForgeClient() {
        InventoryCatalogueClient.initializeClient();
    }
}
