package tempeststudios.inventorysort;

import net.fabricmc.fabric.api.client.command.v2.ClientCommandRegistrationCallback;
import org.slf4j.Logger;
import tempeststudios.inventorysort.core.InventorySortCore;

public final class InventoryCatalogueClient {
    public static final Logger LOGGER = InventorySortCore.LOGGER;

    private InventoryCatalogueClient() {
    }

    public static void initializeClient() {
        LOGGER.info("Initializing Inventory Catalogue Mod");
        InventoryCatalogueFeature.initialize();
        ClientCommandRegistrationCallback.EVENT.register((dispatcher, registryAccess) -> {
            dispatcher.register(InventoryCatalogueCommands.build()
                    .then(WorldProfileCommands.build()));
            LOGGER.info("Registered inventory catalogue commands");
        });
    }
}
