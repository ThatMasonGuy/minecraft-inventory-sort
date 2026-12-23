package tempeststudios.inventorysort.core.mixin;

import net.minecraft.client.gui.components.inventory.SlotGroup;
import net.minecraft.client.gui.components.inventory.SlotWidget;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.world.inventory.ContainerInput;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;
import org.spongepowered.asm.mixin.gen.Invoker;

import java.util.List;

@Mixin(AbstractContainerScreen.class)
public interface AbstractContainerScreenInvoker {
    @Accessor("slotGroups")
    List<SlotGroup> inventorysort$getSlotGroups();

    @Invoker("slotClicked")
    void invokeSlotClicked(SlotWidget widget, int slotId, int mouseButton, ContainerInput input);
}
