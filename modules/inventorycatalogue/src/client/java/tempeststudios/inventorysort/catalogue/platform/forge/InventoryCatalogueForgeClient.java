package tempeststudios.inventorysort.catalogue.platform.forge;

import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.loading.FMLEnvironment;
import tempeststudios.inventorysort.catalogue.client.InventoryCatalogueClient;

@Mod("inventorycatalogue")
public final class InventoryCatalogueForgeClient {
    public InventoryCatalogueForgeClient() {
        if (FMLEnvironment.dist == Dist.CLIENT) {
            InventoryCatalogueClient.initializeClient();
        }
    }
}
