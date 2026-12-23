package tempeststudios.inventorysort.compat.sort;

import net.minecraft.client.gui.components.inventory.SlotGroup;
import net.minecraft.client.gui.components.inventory.SlotWidget;
import net.minecraft.world.inventory.ContainerInput;
import net.minecraft.world.inventory.Slot;
import tempeststudios.inventorysort.core.mixin.AbstractContainerScreenInvoker;

public final class ContainerClickCompat {
    private ContainerClickCompat() {}

    public static void pickup(AbstractContainerScreenInvoker invoker, Slot slot) {
        click(invoker, slot, 0, ContainerInput.PICKUP);
    }

    public static void quickMove(AbstractContainerScreenInvoker invoker, Slot slot) {
        click(invoker, slot, 0, ContainerInput.QUICK_MOVE);
    }

    public static void hotbarSwap(AbstractContainerScreenInvoker invoker, Slot slot, int hotbarIndex) {
        click(invoker, slot, hotbarIndex, ContainerInput.SWAP);
    }

    private static void click(AbstractContainerScreenInvoker invoker, Slot slot, int button, ContainerInput input) {
        // 26.4 uses a widget for focus, animation and quick-move bookkeeping.
        // Preserve the vanilla screen path and pass the menu's slot id even
        // when there is no visual widget for that slot. Vanilla's method
        // deliberately handles a null widget and still sends the menu input.
        SlotWidget widget = null;
        for (SlotGroup group : invoker.inventorysort$getSlotGroups()) {
            for (SlotWidget candidate : group.children()) {
                if (candidate.slot() == slot) {
                    widget = candidate;
                    break;
                }
            }
            if (widget != null) {
                break;
            }
        }
        invoker.invokeSlotClicked(widget, slot.index, button, input);
    }
}
