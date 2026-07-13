package tempeststudios.inventorysort.search.platform.fabric;

import tempeststudios.inventorysort.compat.search.InventorySearchClientNetworking;
import tempeststudios.inventorysort.search.platform.InventorySearchClientPlatform;
import tempeststudios.inventorysort.search.platform.InventorySearchClientPlatforms;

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
