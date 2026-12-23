package tempeststudios.inventorysort.search.platform.neoforge;

import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.server.ServerStartedEvent;
import tempeststudios.inventorysort.search.platform.InventorySearchClientPlatform;
import tempeststudios.inventorysort.search.platform.InventorySearchClientPlatforms;
import tempeststudios.inventorysort.search.platform.InventorySearchServerPlatform;
import tempeststudios.inventorysort.search.platform.InventorySearchServerPlatforms;

import java.util.function.Consumer;

public final class NeoForgeInventorySearchPlatform implements InventorySearchClientPlatform, InventorySearchServerPlatform {
    private static NeoForgeInventorySearchPlatform instance;

    private final IEventBus modEventBus;
    private boolean networkingInitialized;

    private NeoForgeInventorySearchPlatform(IEventBus modEventBus) {
        this.modEventBus = modEventBus;
    }

    public static synchronized void install(IEventBus modEventBus, boolean client) {
        if (instance == null) {
            instance = new NeoForgeInventorySearchPlatform(modEventBus);
        }
        InventorySearchServerPlatforms.install(instance);
        if (client) {
            InventorySearchClientPlatforms.install(instance);
        }
    }

    @Override
    public synchronized void initializeNetworking() {
        if (networkingInitialized) {
            return;
        }
        networkingInitialized = true;
        NeoProfileNetwork.register(modEventBus);
        NeoForge.EVENT_BUS.addListener(this::onPlayerLoggedIn);
    }

    @Override
    public void registerServerStarted(Consumer<MinecraftServer> callback) {
        NeoForge.EVENT_BUS.addListener((ServerStartedEvent event) -> callback.accept(event.getServer()));
    }

    private void onPlayerLoggedIn(PlayerEvent.PlayerLoggedInEvent event) {
        if (event.getEntity() instanceof ServerPlayer player) {
            MinecraftServer server = net.neoforged.neoforge.server.ServerLifecycleHooks.getCurrentServer();
            if (server != null) {
                NeoProfileNetwork.send(player, profileName(server));
            }
        }
    }

    private static String profileName(MinecraftServer server) {
        String levelName = server.getWorldData().getLevelName();
        return levelName == null || levelName.isBlank() ? "server" : levelName;
    }
}
