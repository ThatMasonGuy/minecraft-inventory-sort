package tempeststudios.inventorysort;

import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.command.v2.ClientCommandRegistrationCallback;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import org.slf4j.Logger;
import tempeststudios.inventorysort.compat.core.ClientCommandCompat;
import tempeststudios.inventorysort.compat.search.InventorySearchClientNetworking;
import tempeststudios.inventorysort.core.InventorySortCore;

public class InventorySearchClient implements ClientModInitializer {
    public static final Logger LOGGER = InventorySortCore.LOGGER;

    @Override
    public void onInitializeClient() {
        LOGGER.info("Initializing Inventory Search Mod");
        InventorySearchClientNetworking.initialize();
        InventorySearchFeature.initialize();
        ChestHighlightRenderer.initialize();
        InventorySearchKeybindings.initialize();
        ClientTickEvents.END_CLIENT_TICK.register(client -> {
            InventorySearchFeature.sampleInventory(client);
            InventorySearchKeybindings.handleInput(client);
        });
        ClientCommandRegistrationCallback.EVENT.register((dispatcher, registryAccess) -> {
            dispatcher.register(ClientCommandCompat.literal("inventorysearch")
                    .then(WorldProfileCommands.build()));
            LOGGER.info("Registered inventory search commands");
        });
    }
}
