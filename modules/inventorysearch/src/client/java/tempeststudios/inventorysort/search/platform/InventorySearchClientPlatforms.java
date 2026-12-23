package tempeststudios.inventorysort.search.platform;

import java.util.Objects;

public final class InventorySearchClientPlatforms {
    private static volatile InventorySearchClientPlatform instance;

    private InventorySearchClientPlatforms() {
    }

    public static synchronized void install(InventorySearchClientPlatform platform) {
        Objects.requireNonNull(platform, "platform");
        if (instance != null && instance != platform) {
            throw new IllegalStateException("A different InvSearch client platform is already installed");
        }
        instance = platform;
    }

    public static InventorySearchClientPlatform get() {
        InventorySearchClientPlatform current = instance;
        if (current == null) {
            throw new IllegalStateException("InvSearch client platform has not been installed");
        }
        return current;
    }
}
