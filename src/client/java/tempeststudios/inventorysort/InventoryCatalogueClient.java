package tempeststudios.inventorysort;

import org.slf4j.Logger;
import tempeststudios.inventorysort.core.InventorySortCore;
import tempeststudios.inventorysort.platform.ClientPlatforms;

public final class InventoryCatalogueClient {
    public static final Logger LOGGER = InventorySortCore.LOGGER;

    private InventoryCatalogueClient() {
    }

    public static void initializeClient() {
        LOGGER.info("Initializing Inventory Catalogue Mod");
        InventoryCatalogueFeature.initialize();
        ClientPlatforms.get().registerClientCommand(InventoryCatalogueCommands.build()
                .then(WorldProfileCommands.build()));
        LOGGER.info("Registered inventory catalogue commands");
    }
}
