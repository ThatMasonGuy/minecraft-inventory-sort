package tempeststudios.inventorysort.core.client;

import net.minecraft.client.Minecraft;
import org.slf4j.Logger;
import tempeststudios.inventorysort.core.InventorySortCore;
import tempeststudios.inventorysort.core.platform.ClientPlatforms;

public final class InventorySortCoreClient {
    public static final Logger LOGGER = InventorySortCore.LOGGER;

    private InventorySortCoreClient() {
    }

    public static void initializeClient() {
        LOGGER.info("Initializing Inventory Sort Core");
        LegacyDataMigration.migrateLegacyData(Minecraft.getInstance());
        ServerWorldProfileManager.registerKeybindings();
        ClientPlatforms.get().registerEndClientTick(client -> {
            ServerWorldProfileManager manager = ServerWorldProfileManager.getInstance();
            manager.handleConfirmationInput(client);
            manager.markActiveUsed(client);
        });
        ClientPlatforms.get().registerWorldProfileHud();
        InventorySortSmokeTest.registerIfEnabled();
    }
}
