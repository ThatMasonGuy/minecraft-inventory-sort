package tempeststudios.inventorysort.core.platform.forge;

import net.minecraftforge.client.event.AddGuiOverlayLayersEvent;
import tempeststudios.inventorysort.core.client.InventorySortDrawContexts;

final class ForgeHud {
    static void install() {
        AddGuiOverlayLayersEvent.BUS.addListener(event -> event.getLayeredDraw().add(
                ForgeKeys.hudId(), (graphics, delta) -> ForgeClientPlatform.drawProfile(InventorySortDrawContexts.wrap(graphics))));
    }
}
