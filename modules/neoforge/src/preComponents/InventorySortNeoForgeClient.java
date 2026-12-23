package tempeststudios.inventorysort.sort.platform.neoforge;

import net.neoforged.api.distmarker.Dist;
import net.neoforged.fml.common.Mod;
import net.neoforged.fml.loading.FMLEnvironment;
import tempeststudios.inventorysort.sort.client.InventorySortClient;
import tempeststudios.inventorysort.core.platform.neoforge.NeoForgeClientPlatform;

@Mod("inventorysort")
public final class InventorySortNeoForgeClient {
    public InventorySortNeoForgeClient() {
        if (FMLEnvironment.dist != Dist.CLIENT) return;
        NeoForgeClientPlatform.whenReady(InventorySortClient::initializeClient);
    }
}
