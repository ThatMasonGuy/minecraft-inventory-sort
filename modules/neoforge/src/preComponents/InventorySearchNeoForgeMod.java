package tempeststudios.inventorysort.search.platform.neoforge;

import net.neoforged.api.distmarker.Dist;
import net.neoforged.fml.javafmlmod.FMLJavaModLoadingContext;
import net.neoforged.fml.common.Mod;
import net.neoforged.fml.loading.FMLEnvironment;
import tempeststudios.inventorysort.search.client.InventorySearchClient;
import tempeststudios.inventorysort.search.server.InventorySearchServer;
import tempeststudios.inventorysort.core.platform.neoforge.NeoForgeClientPlatform;

@Mod("inventorysearch")
public final class InventorySearchNeoForgeMod {
    public InventorySearchNeoForgeMod() {
        NeoForgeInventorySearchPlatform.install(FMLJavaModLoadingContext.get().getModEventBus(), FMLEnvironment.dist == Dist.CLIENT);
        InventorySearchServer.initializeServer();
        if (FMLEnvironment.dist == Dist.CLIENT) {
            NeoForgeClientPlatform.whenReady(InventorySearchClient::initializeClient);
        }
    }
}
