package tempeststudios.inventorysort.core.platform.neoforge;

import java.util.function.BooleanSupplier;
import java.util.function.Consumer;
import net.minecraft.client.Minecraft;
import net.minecraft.resources.Identifier;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RegisterHudLayersEvent;
import net.neoforged.neoforge.common.NeoForge;
import tempeststudios.inventorysort.core.client.InventorySortDrawContexts;
import tempeststudios.inventorysort.core.client.ServerWorldProfileHud;

final class NeoClientEvents {
    static void tick(Consumer<Minecraft> callback) {
        NeoForge.EVENT_BUS.addListener(ClientTickEvent.Post.class, event -> callback.accept(Minecraft.getInstance()));
    }

    static void hud(IEventBus bus, BooleanSupplier enabled) {
        bus.addListener(RegisterHudLayersEvent.class, event -> {
            if (enabled.getAsBoolean()) {
                event.registerAboveAll(Identifier.fromNamespaceAndPath("inventorysort_core", "world_profile"),
                        graphics -> ServerWorldProfileHud.render(InventorySortDrawContexts.wrap(graphics)));
            }
        });
    }
}
