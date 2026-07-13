package tempeststudios.inventorysort.search.platform.neoforge;

import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;
import net.neoforged.fml.loading.FMLEnvironment;
import tempeststudios.inventorysort.search.client.InventorySearchClient;
import tempeststudios.inventorysort.search.server.InventorySearchServer;

@Mod("inventorysearch")
public final class InventorySearchNeoForgeMod {
    public InventorySearchNeoForgeMod(IEventBus modEventBus) {
        NeoForgeInventorySearchPlatform.install(modEventBus);
        InventorySearchServer.initializeServer();
        if (FMLEnvironment.getDist() == Dist.CLIENT) {
            InventorySearchClient.initializeClient();
        }
    }
}
