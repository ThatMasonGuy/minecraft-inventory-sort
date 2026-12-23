package tempeststudios.inventorysort.core.platform;

import java.util.Objects;

public final class ClientPlatforms {
    private static volatile ClientPlatform instance;

    private ClientPlatforms() {
    }

    public static synchronized void install(ClientPlatform platform) {
        Objects.requireNonNull(platform, "platform");
        if (instance != null && instance != platform) {
            throw new IllegalStateException("A different Inventory Sort client platform is already installed");
        }
        instance = platform;
    }

    public static ClientPlatform get() {
        ClientPlatform current = instance;
        if (current == null) {
            throw new IllegalStateException("Inventory Sort client platform has not been installed");
        }
        return current;
    }
}
