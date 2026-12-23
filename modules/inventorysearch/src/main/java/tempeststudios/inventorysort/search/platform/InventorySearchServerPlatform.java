package tempeststudios.inventorysort.search.platform;

import net.minecraft.server.MinecraftServer;

import java.util.function.Consumer;

public interface InventorySearchServerPlatform {
    void initializeNetworking();

    void registerServerStarted(Consumer<MinecraftServer> callback);
}
