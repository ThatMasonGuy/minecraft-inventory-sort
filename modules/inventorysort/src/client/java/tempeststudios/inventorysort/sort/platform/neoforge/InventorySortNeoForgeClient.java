package tempeststudios.inventorysort.sort.platform.neoforge;

import net.neoforged.api.distmarker.Dist;
import net.neoforged.fml.common.Mod;
import tempeststudios.inventorysort.sort.client.InventorySortClient;
import tempeststudios.inventorysort.core.platform.neoforge.NeoForgeClientPlatform;

@Mod(value = "inventorysort", dist = Dist.CLIENT)
public final class InventorySortNeoForgeClient {
    public InventorySortNeoForgeClient() {
        NeoForgeClientPlatform.whenReady(InventorySortClient::initializeClient);
    }
}
