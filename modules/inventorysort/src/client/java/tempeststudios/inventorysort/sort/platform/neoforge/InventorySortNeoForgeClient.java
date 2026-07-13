package tempeststudios.inventorysort.sort.platform.neoforge;

import net.neoforged.api.distmarker.Dist;
import net.neoforged.fml.common.Mod;
import tempeststudios.inventorysort.sort.client.InventorySortClient;

@Mod(value = "inventorysort", dist = Dist.CLIENT)
public final class InventorySortNeoForgeClient {
    public InventorySortNeoForgeClient() {
        InventorySortClient.initializeClient();
    }
}
