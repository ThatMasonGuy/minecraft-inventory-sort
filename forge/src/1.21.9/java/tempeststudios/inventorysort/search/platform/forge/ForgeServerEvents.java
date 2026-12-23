package tempeststudios.inventorysort.search.platform.forge;

import java.util.function.Consumer;
import net.minecraft.server.MinecraftServer;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.event.server.ServerStartedEvent;
import net.minecraftforge.event.server.ServerStoppedEvent;
import net.minecraftforge.fml.config.ConfigTracker;
import net.minecraftforge.versions.forge.ForgeVersion;

final class ForgeServerEvents {
    static void login(Consumer<PlayerEvent.PlayerLoggedInEvent> callback) {
        PlayerEvent.PlayerLoggedInEvent.BUS.addListener(callback);
    }

    static void started(Consumer<MinecraftServer> callback) {
        ServerStartedEvent.BUS.addListener(event -> callback.accept(event.getServer()));
        // 59.0.5 calls forceUnload in its GUI path. Use the same cleanup at
        // shutdown for our headless test. 60.x already does this itself.
        if (Boolean.getBoolean("inventorysearch.serverSmokeTest") && "59.0.5".equals(ForgeVersion.getVersion())) {
            ServerStoppedEvent.BUS.addListener(event -> ConfigTracker.INSTANCE.forceUnload());
        }
    }
}
