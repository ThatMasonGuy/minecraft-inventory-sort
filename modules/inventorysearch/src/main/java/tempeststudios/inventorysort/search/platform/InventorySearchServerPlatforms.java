package tempeststudios.inventorysort.search.platform;

import java.util.Objects;

public final class InventorySearchServerPlatforms {
    private static volatile InventorySearchServerPlatform instance;

    private InventorySearchServerPlatforms() {
    }

    public static synchronized void install(InventorySearchServerPlatform platform) {
        Objects.requireNonNull(platform, "platform");
        if (instance != null && instance != platform) {
            throw new IllegalStateException("A different InvSearch server platform is already installed");
        }
        instance = platform;
    }

    public static InventorySearchServerPlatform get() {
        InventorySearchServerPlatform current = instance;
        if (current == null) {
            throw new IllegalStateException("InvSearch server platform has not been installed");
        }
        return current;
    }
}
