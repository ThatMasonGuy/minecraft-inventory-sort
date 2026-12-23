package tempeststudios.inventorysort.search.platform.forge;

import com.electronwill.nightconfig.core.file.FileWatcher;
import java.util.function.Consumer;
import net.minecraft.server.MinecraftServer;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.event.server.ServerStartedEvent;
import net.minecraftforge.event.server.ServerStoppedEvent;
import net.minecraftforge.versions.forge.ForgeVersion;

final class ForgeServerEvents {
    static void login(Consumer<PlayerEvent.PlayerLoggedInEvent> callback) {
        MinecraftForge.EVENT_BUS.addListener((PlayerEvent.PlayerLoggedInEvent event) -> callback.accept(event));
    }

    static void started(Consumer<MinecraftServer> callback) {
        MinecraftForge.EVENT_BUS.addListener((ServerStartedEvent event) -> callback.accept(event.getServer()));
        // Forge 51 uses NightConfig's global watcher and leaves its executor
        // alive after stop. Only finish it on the disposable test server.
        if (Boolean.getBoolean("inventorysearch.serverSmokeTest") && "51.0.33".equals(ForgeVersion.getVersion())) {
            MinecraftForge.EVENT_BUS.addListener((ServerStoppedEvent event) -> FileWatcher.defaultInstance().stop());
        }
    }
}
