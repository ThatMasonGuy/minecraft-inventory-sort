package tempeststudios.inventorysort.search.platform.fabric;

import net.fabricmc.api.EnvType;
import net.fabricmc.api.ModInitializer;
import net.fabricmc.loader.api.FabricLoader;
import tempeststudios.inventorysort.search.server.InventorySearchServer;

public final class InventorySearchFabricMod implements ModInitializer {
    @Override
    public void onInitialize() {
        if (FabricLoader.getInstance().getEnvironmentType() == EnvType.CLIENT) {
            return;
        }
        FabricInventorySearchServerPlatform.install();
        InventorySearchServer.initializeServer();
    }
}
