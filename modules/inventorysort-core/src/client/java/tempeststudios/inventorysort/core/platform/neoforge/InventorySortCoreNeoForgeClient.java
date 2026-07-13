package tempeststudios.inventorysort.core.platform.neoforge;

import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;
import tempeststudios.inventorysort.core.client.InventorySortCoreClient;

@Mod(value = "inventorysort_core", dist = Dist.CLIENT)
public final class InventorySortCoreNeoForgeClient {
    public InventorySortCoreNeoForgeClient(IEventBus modEventBus) {
        NeoForgeClientPlatform.install(modEventBus);
        InventorySortCoreClient.initializeClient();
    }
}
