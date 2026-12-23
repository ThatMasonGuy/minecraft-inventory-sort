package tempeststudios.inventorysort.core.platform.forge;

import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.loading.FMLEnvironment;
import tempeststudios.inventorysort.core.client.InventorySortCoreClient;

@Mod("inventorysort_core")
public final class InventorySortCoreForgeMod {
    public InventorySortCoreForgeMod() {
        if (FMLEnvironment.dist == Dist.CLIENT) {
            ForgeClientPlatform.install();
            InventorySortCoreClient.initializeClient();
        }
    }
}
