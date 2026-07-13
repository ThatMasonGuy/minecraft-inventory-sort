package tempeststudios.inventorysort.core.mixin;

import net.minecraft.client.gui.GuiGraphics;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import tempeststudios.inventorysort.core.client.RecipeBookAwareButtonScreen;

@Pseudo
@Mixin(targets = "net.minecraft.client.gui.screens.inventory.AbstractRecipeBookScreen")
public abstract class AbstractRecipeBookScreenMixin {
	@Inject(method = "render", at = @At("HEAD"), require = 0)
	private void inventorySort$updateButtonsOnRecipeBookRender(GuiGraphics guiGraphics, int mouseX, int mouseY, float partialTick, CallbackInfo ci) {
		if (this instanceof RecipeBookAwareButtonScreen buttonScreen) {
			buttonScreen.inventorysort$updateButtonPositionsFromRecipeBookRender();
			buttonScreen.inventorysearch$updateButtonPositionsFromRecipeBookRender();
		}
	}
}
