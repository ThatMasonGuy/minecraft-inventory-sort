package tempeststudios.inventorysort.core.mixin;

import tempeststudios.inventorysort.core.client.RecipeBookAwareButtonScreen;

import net.minecraft.client.gui.GuiGraphicsExtractor;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Pseudo
@Mixin(targets = "net.minecraft.client.gui.screens.inventory.AbstractRecipeBookScreen")
public abstract class AbstractRecipeBookScreenMixin {
    @Inject(method = "extractRenderState", at = @At("HEAD"), require = 0)
    private void inventorySort$updateButtonsOnRecipeBookRender(GuiGraphicsExtractor guiGraphics, CallbackInfo ci) {
        if (this instanceof RecipeBookAwareButtonScreen buttonScreen) {
            buttonScreen.inventorysort$updateButtonPositionsFromRecipeBookRender();
            buttonScreen.inventorysearch$updateButtonPositionsFromRecipeBookRender();
        }
    }
}
