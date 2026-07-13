package tempeststudios.inventorysort;

import org.slf4j.Logger;
import tempeststudios.inventorysort.compat.search.InventorySearchClientNetworking;
import tempeststudios.inventorysort.core.InventorySortCore;
import tempeststudios.inventorysort.platform.ClientPlatforms;
import tempeststudios.inventorysort.platform.ClientCommandSpec;

public final class InventorySearchClient {
    public static final Logger LOGGER = InventorySortCore.LOGGER;

    private InventorySearchClient() {
    }

    public static void initializeClient() {
        LOGGER.info("Initializing Inventory Search Mod");
        InventorySearchClientNetworking.initialize();
        InventorySearchFeature.initialize();
        ClientPlatforms.get().registerEndClientTick(InventorySearchFeature::sampleInventory);
        ClientPlatforms.get().registerClientCommand(ClientCommandSpec.literal("inventorysearch")
                .then(WorldProfileCommands.build()));
        LOGGER.info("Registered inventory search commands");
    }
}
