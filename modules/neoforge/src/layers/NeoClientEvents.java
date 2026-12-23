package tempeststudios.inventorysort.core.platform.neoforge;

import java.util.function.BooleanSupplier;
import java.util.function.Consumer;
import net.minecraft.client.Minecraft;
import net.minecraft.resources.ResourceLocation;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RegisterGuiLayersEvent;
import net.neoforged.neoforge.common.NeoForge;
import tempeststudios.inventorysort.core.client.InventorySortDrawContexts;
import tempeststudios.inventorysort.core.client.ServerWorldProfileHud;

final class NeoClientEvents {
    static void tick(Consumer<Minecraft> callback) {
        NeoForge.EVENT_BUS.addListener(ClientTickEvent.Post.class, event -> callback.accept(Minecraft.getInstance()));
    }

    static void hud(IEventBus bus, BooleanSupplier enabled) {
        bus.addListener(RegisterGuiLayersEvent.class, event -> {
            if (enabled.getAsBoolean()) {
                event.registerAboveAll(ResourceLocation.fromNamespaceAndPath("inventorysort_core", "world_profile"),
                        (graphics, deltaTracker) -> ServerWorldProfileHud.render(InventorySortDrawContexts.wrap(graphics)));
            }
        });
    }
}
