package tempeststudios.inventorysort;

import org.slf4j.Logger;
import tempeststudios.inventorysort.core.InventorySortCore;
import tempeststudios.inventorysort.platform.ClientPlatforms;
import tempeststudios.inventorysort.platform.ClientCommandSpec;
import tempeststudios.inventorysort.platform.InventorySearchClientPlatforms;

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
