package tempeststudios.inventorysort.core.platform.forge;

import net.minecraftforge.client.event.RenderGuiEvent;
import net.minecraftforge.common.MinecraftForge;
import tempeststudios.inventorysort.core.client.InventorySortDrawContexts;

final class ForgeHud {
    static void install() {
        MinecraftForge.EVENT_BUS.addListener((RenderGuiEvent.Post event) ->
                ForgeClientPlatform.drawProfile(InventorySortDrawContexts.wrap(event.getGuiGraphics())));
    }
}
