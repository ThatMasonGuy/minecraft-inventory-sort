package tempeststudios.inventorysort.platform.fabric;

import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.minecraft.client.Minecraft;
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
}
