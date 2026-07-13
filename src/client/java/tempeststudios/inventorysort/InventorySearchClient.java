package tempeststudios.inventorysort;

import net.fabricmc.fabric.api.client.command.v2.ClientCommandRegistrationCallback;
import org.slf4j.Logger;
import tempeststudios.inventorysort.compat.core.ClientCommandCompat;
import tempeststudios.inventorysort.compat.search.InventorySearchClientNetworking;
import tempeststudios.inventorysort.core.InventorySortCore;
import tempeststudios.inventorysort.platform.ClientPlatforms;

public final class InventorySearchClient {
    public static final Logger LOGGER = InventorySortCore.LOGGER;

    private InventorySearchClient() {
    }

    public static void initializeClient() {
        LOGGER.info("Initializing Inventory Search Mod");
        InventorySearchClientNetworking.initialize();
        InventorySearchFeature.initialize();
        ClientPlatforms.get().registerEndClientTick(InventorySearchFeature::sampleInventory);
        ClientCommandRegistrationCallback.EVENT.register((dispatcher, registryAccess) -> {
            dispatcher.register(ClientCommandCompat.literal("inventorysearch")
                    .then(WorldProfileCommands.build()));
            LOGGER.info("Registered inventory search commands");
        });
    }
}
