package tempeststudios.inventorysort.catalogue.platform.neoforge;

import net.neoforged.api.distmarker.Dist;
import net.neoforged.fml.common.Mod;
import tempeststudios.inventorysort.catalogue.client.InventoryCatalogueClient;
import tempeststudios.inventorysort.core.platform.neoforge.NeoForgeClientPlatform;

@Mod(value = "inventorycatalogue", dist = Dist.CLIENT)
public final class InventoryCatalogueNeoForgeClient {
    public InventoryCatalogueNeoForgeClient() {
        NeoForgeClientPlatform.whenReady(InventoryCatalogueClient::initializeClient);
    }
}
