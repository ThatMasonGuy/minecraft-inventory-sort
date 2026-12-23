package tempeststudios.inventorysort.core.mixin;

import net.minecraft.client.DeltaTracker;
import net.minecraft.client.gui.Gui;
import net.minecraft.client.gui.GuiGraphics;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import tempeststudios.inventorysort.core.client.InventorySortDrawContexts;
import tempeststudios.inventorysort.core.platform.forge.ForgeClientPlatform;

@Mixin(Gui.class)
abstract class ForgeHudMixin {
    @Inject(method = "render", at = @At("TAIL"))
    private void invsuite$renderProfile(GuiGraphics graphics, DeltaTracker delta, CallbackInfo ci) {
        ForgeClientPlatform.drawProfile(InventorySortDrawContexts.wrap(graphics));
    }
}
