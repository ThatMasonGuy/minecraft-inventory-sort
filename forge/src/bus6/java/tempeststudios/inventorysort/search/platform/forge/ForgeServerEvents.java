package tempeststudios.inventorysort.search.platform.forge;

import java.util.function.Consumer;
import net.minecraftforge.common.MinecraftForge;
import net.minecraft.server.MinecraftServer;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.event.server.ServerStartedEvent;

final class ForgeServerEvents {
    static void login(Consumer<PlayerEvent.PlayerLoggedInEvent> callback) {
        MinecraftForge.EVENT_BUS.addListener((PlayerEvent.PlayerLoggedInEvent event) -> callback.accept(event));
    }

    static void started(Consumer<MinecraftServer> callback) {
        MinecraftForge.EVENT_BUS.addListener((ServerStartedEvent event) -> callback.accept(event.getServer()));
    }
}
