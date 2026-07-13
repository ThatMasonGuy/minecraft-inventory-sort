package tempeststudios.inventorysort.platform.fabric;

import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.minecraft.client.Minecraft;
import net.fabricmc.loader.api.FabricLoader;
import tempeststudios.inventorysort.platform.ClientPlatform;
import tempeststudios.inventorysort.platform.ClientPlatforms;

import java.util.function.Consumer;

public final class FabricClientPlatform implements ClientPlatform {
    private static final FabricClientPlatform INSTANCE = new FabricClientPlatform();

    private FabricClientPlatform() {
    }

    public static void install() {
        ClientPlatforms.install(INSTANCE);
    }

    @Override
    public void registerEndClientTick(Consumer<Minecraft> callback) {
        ClientTickEvents.END_CLIENT_TICK.register(callback::accept);
    }

    @Override
    public String modVersion(String modId) {
        return FabricLoader.getInstance()
                .getModContainer(modId)
                .map(container -> container.getMetadata().getVersion().getFriendlyString())
                .orElse("not_present");
    }
}
