package tempeststudios.inventorysort.search.client;

import tempeststudios.inventorysort.core.client.WorldProfileCommands;

import org.slf4j.Logger;
import tempeststudios.inventorysort.core.InventorySortCore;
import tempeststudios.inventorysort.core.platform.ClientPlatforms;
import tempeststudios.inventorysort.core.platform.ClientCommandSpec;
import tempeststudios.inventorysort.search.platform.InventorySearchClientPlatforms;

public final class InventorySearchClient {
    public static final Logger LOGGER = InventorySortCore.LOGGER;

    private InventorySearchClient() {
    }

    public static void initializeClient() {
        LOGGER.info("Initializing Inventory Search Mod");
        InventorySearchClientPlatforms.get().initializeNetworking();
        InventorySearchFeature.initialize();
        ClientPlatforms.get().registerEndClientTick(InventorySearchFeature::sampleInventory);
        ClientPlatforms.get().registerClientCommand(ClientCommandSpec.literal("inventorysearch")
                .then(WorldProfileCommands.build()));
        LOGGER.info("Registered inventory search commands");
    }
}
