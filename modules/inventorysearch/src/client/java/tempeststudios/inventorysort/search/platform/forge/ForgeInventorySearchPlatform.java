package tempeststudios.inventorysort.search.platform.forge;

import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.fml.loading.FMLEnvironment;
import tempeststudios.inventorysort.search.platform.InventorySearchClientPlatform;
import tempeststudios.inventorysort.search.platform.InventorySearchClientPlatforms;
import tempeststudios.inventorysort.search.platform.InventorySearchServerPlatform;
import tempeststudios.inventorysort.search.platform.InventorySearchServerPlatforms;

import java.util.function.Consumer;

public final class ForgeInventorySearchPlatform implements InventorySearchClientPlatform, InventorySearchServerPlatform {
    private static ForgeInventorySearchPlatform instance;

    private boolean networkingInitialized;

    private ForgeInventorySearchPlatform() {
    }

    public static synchronized void install() {
        if (instance == null) {
            instance = new ForgeInventorySearchPlatform();
        }
        InventorySearchServerPlatforms.install(instance);
        if (FMLEnvironment.dist == Dist.CLIENT) {
            InventorySearchClientPlatforms.install(instance);
        }
    }

    @Override
    public synchronized void initializeNetworking() {
        if (networkingInitialized) {
            return;
        }
        networkingInitialized = true;
        ForgeNetwork.register();
        ForgeServerEvents.login(this::onPlayerLoggedIn);
    }

    @Override
    public void registerServerStarted(Consumer<MinecraftServer> callback) {
        ForgeServerEvents.started(callback);
    }

    private void onPlayerLoggedIn(PlayerEvent.PlayerLoggedInEvent event) {
        if (event.getEntity() instanceof ServerPlayer player) {
            MinecraftServer server = player.level().getServer();
            if (server != null) {
                ForgeNetwork.send(player, new AutoWorldMessage(profileName(server)));
            }
        }
    }

    private static String profileName(MinecraftServer server) {
        String levelName = server.getWorldData().getLevelName();
        return levelName == null || levelName.isBlank() ? "server" : levelName;
    }

    public record AutoWorldMessage(String profile) {
    }
}
