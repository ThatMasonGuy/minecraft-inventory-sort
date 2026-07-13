package tempeststudios.inventorysort.search.platform.fabric;

import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.minecraft.server.MinecraftServer;
import tempeststudios.inventorysort.compat.search.InventorySearchServerNetworking;
import tempeststudios.inventorysort.search.platform.InventorySearchServerPlatform;
import tempeststudios.inventorysort.search.platform.InventorySearchServerPlatforms;

import java.util.function.Consumer;

public final class FabricInventorySearchServerPlatform implements InventorySearchServerPlatform {
    private static final FabricInventorySearchServerPlatform INSTANCE = new FabricInventorySearchServerPlatform();

    private FabricInventorySearchServerPlatform() {
    }

    public static void install() {
        InventorySearchServerPlatforms.install(INSTANCE);
    }

    @Override
    public void initializeNetworking() {
        InventorySearchServerNetworking.initialize();
    }

    @Override
    public void registerServerStarted(Consumer<MinecraftServer> callback) {
        ServerLifecycleEvents.SERVER_STARTED.register(callback::accept);
    }
}
