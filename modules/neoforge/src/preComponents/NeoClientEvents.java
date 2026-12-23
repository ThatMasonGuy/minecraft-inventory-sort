package tempeststudios.inventorysort.core.platform.neoforge;

import java.util.function.BooleanSupplier;
import java.util.function.Consumer;
import net.minecraft.client.Minecraft;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.RenderGuiEvent;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.TickEvent;
import tempeststudios.inventorysort.core.client.InventorySortDrawContexts;
import tempeststudios.inventorysort.core.client.ServerWorldProfileHud;

final class NeoClientEvents {
    static void tick(Consumer<Minecraft> callback) {
        NeoForge.EVENT_BUS.addListener((TickEvent.ClientTickEvent event) -> {
            if (event.phase == TickEvent.Phase.END) callback.accept(Minecraft.getInstance());
        });
    }

    static void hud(IEventBus bus, BooleanSupplier enabled) {
        NeoForge.EVENT_BUS.addListener((RenderGuiEvent.Post event) -> {
            if (enabled.getAsBoolean()) {
                ServerWorldProfileHud.render(InventorySortDrawContexts.wrap(event.getGuiGraphics()));
            }
        });
    }
}
