package tempeststudios.inventorysort.sort.platform.forge;

import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.loading.FMLEnvironment;
import tempeststudios.inventorysort.sort.client.InventorySortClient;

@Mod("inventorysort")
public final class InventorySortForgeClient {
    public InventorySortForgeClient() {
        if (FMLEnvironment.dist == Dist.CLIENT) {
            InventorySortClient.initializeClient();
        }
    }
}
