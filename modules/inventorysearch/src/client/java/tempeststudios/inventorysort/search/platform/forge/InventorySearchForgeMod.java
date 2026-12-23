package tempeststudios.inventorysort.search.platform.forge;

import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.fml.common.Mod;
import tempeststudios.inventorysort.core.platform.forge.ForgeClientPlatform;
import net.minecraftforge.fml.loading.FMLEnvironment;
import tempeststudios.inventorysort.search.client.InventorySearchClient;
import tempeststudios.inventorysort.search.server.InventorySearchServer;

@Mod("inventorysearch")
public final class InventorySearchForgeMod {
    public InventorySearchForgeMod() {
        ForgeInventorySearchPlatform.install();
        InventorySearchServer.initializeServer();
        if (FMLEnvironment.dist == Dist.CLIENT) {
            ForgeClientPlatform.whenReady(InventorySearchClient::initializeClient);
        }
    }
}
