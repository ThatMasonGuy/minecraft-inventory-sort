package tempeststudios.inventorysort.catalogue.platform.neoforge;

import net.neoforged.api.distmarker.Dist;
import net.neoforged.fml.common.Mod;
import net.neoforged.fml.loading.FMLEnvironment;
import tempeststudios.inventorysort.catalogue.client.InventoryCatalogueClient;
import tempeststudios.inventorysort.core.platform.neoforge.NeoForgeClientPlatform;

@Mod("inventorycatalogue")
public final class InventoryCatalogueNeoForgeClient {
    public InventoryCatalogueNeoForgeClient() {
        if (FMLEnvironment.dist != Dist.CLIENT) return;
        NeoForgeClientPlatform.whenReady(InventoryCatalogueClient::initializeClient);
    }
}
