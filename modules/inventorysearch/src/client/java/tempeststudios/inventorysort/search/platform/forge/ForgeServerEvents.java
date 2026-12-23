package tempeststudios.inventorysort.search.platform.forge;

import java.util.function.Consumer;
import net.minecraft.server.MinecraftServer;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.event.server.ServerStartedEvent;

final class ForgeServerEvents {
    static void login(Consumer<PlayerEvent.PlayerLoggedInEvent> callback) {
        PlayerEvent.PlayerLoggedInEvent.BUS.addListener(callback);
    }

    static void started(Consumer<MinecraftServer> callback) {
        ServerStartedEvent.BUS.addListener(event -> callback.accept(event.getServer()));
    }
}
