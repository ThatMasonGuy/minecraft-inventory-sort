package tempeststudios.inventorysort.platform.fabric;

import tempeststudios.inventorysort.compat.search.InventorySearchClientNetworking;
import tempeststudios.inventorysort.platform.InventorySearchClientPlatform;
import tempeststudios.inventorysort.platform.InventorySearchClientPlatforms;

public final class FabricInventorySearchClientPlatform implements InventorySearchClientPlatform {
    private static final FabricInventorySearchClientPlatform INSTANCE = new FabricInventorySearchClientPlatform();

    private FabricInventorySearchClientPlatform() {
    }

    public static void install() {
        InventorySearchClientPlatforms.install(INSTANCE);
    }

    @Override
    public void initializeNetworking() {
        InventorySearchClientNetworking.initialize();
    }
}
