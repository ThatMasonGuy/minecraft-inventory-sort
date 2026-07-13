package tempeststudios.inventorysort.platform;

import net.minecraft.client.Minecraft;

import java.util.function.Consumer;

public interface ClientPlatform {
    void registerEndClientTick(Consumer<Minecraft> callback);

    String modVersion(String modId);
}
