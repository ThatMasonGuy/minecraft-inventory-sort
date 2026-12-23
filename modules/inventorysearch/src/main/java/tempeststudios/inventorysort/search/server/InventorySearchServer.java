package tempeststudios.inventorysort.search.server;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import tempeststudios.inventorysort.search.platform.InventorySearchServerPlatforms;

public final class InventorySearchServer {
    public static final Logger LOGGER = LoggerFactory.getLogger("InventorySearch");
    private static final String SERVER_SMOKE_PROPERTY = "inventorysearch.serverSmokeTest";

    private InventorySearchServer() {
    }

    public static void initializeServer() {
        LOGGER.info("Initializing Inventory Search server hooks");
        InventorySearchServerPlatforms.get().initializeNetworking();
        registerServerSmokeHook();
    }

    private static void registerServerSmokeHook() {
        if (!Boolean.getBoolean(SERVER_SMOKE_PROPERTY)) {
            return;
        }
        InventorySearchServerPlatforms.get().registerServerStarted(server -> {
            LOGGER.info("INVENTORYSEARCH_SERVER_SMOKE_TEST_PASS");
            server.halt(false);
        });
    }
}
