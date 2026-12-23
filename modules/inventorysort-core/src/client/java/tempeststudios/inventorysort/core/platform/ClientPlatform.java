package tempeststudios.inventorysort.core.platform;

import net.minecraft.client.Minecraft;
import net.minecraft.client.KeyMapping;

import java.util.function.Consumer;

public interface ClientPlatform {
    void registerEndClientTick(Consumer<Minecraft> callback);

    void registerClientCommand(ClientCommandSpec command);

    KeyMapping registerKeyBinding(String translationKey, int defaultKeyCode);

    void registerWorldProfileHud();

    String modVersion(String modId);
}
