package tempeststudios.inventorysort.core.platform;

import net.minecraft.network.chat.Component;

public interface ClientCommandInvocation {
    String word(String name);

    void sendFeedback(Component message);

    void sendError(Component message);
}
