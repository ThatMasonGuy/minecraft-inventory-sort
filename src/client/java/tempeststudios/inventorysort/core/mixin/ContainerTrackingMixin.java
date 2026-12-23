package tempeststudios.inventorysort.core.mixin;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.core.BlockPos;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import tempeststudios.inventorysort.core.client.ContainerIdentity;
import tempeststudios.inventorysort.core.client.ContainerPositionCapture;
import tempeststudios.inventorysort.core.client.InventorySortContainerContext;
import tempeststudios.inventorysort.core.client.PlayerInventorySnapshot;
import tempeststudios.inventorysort.core.InventorySortCore;
import tempeststudios.inventorysort.core.InventorySortEvents;

import java.util.ArrayList;
import java.util.List;

@Mixin(AbstractContainerScreen.class)
public abstract class ContainerTrackingMixin implements InventorySortContainerContext {

    @Shadow public AbstractContainerMenu menu;

    @Unique private ContainerIdentity inventorySort$capturedIdentity;
    @Unique private String inventorySort$capturedContainerType;
    @Unique private boolean inventorySort$isShulker;
    @Unique private String inventorySort$shulkerIdentifier;
    @Unique private boolean inventorySort$isPlayerInventory;
    @Unique private String inventorySort$screenClassName;
    @Unique private boolean inventorySort$skipTracking;

    @Inject(method = "init", at = @At("TAIL"))
    private void onContainerInit(CallbackInfo ci) {
        Minecraft client = Minecraft.getInstance();
        if (client == null || client.player == null || client.level == null) return;

        AbstractContainerScreen<?> screen = (AbstractContainerScreen<?>) (Object) this;
        inventorySort$screenClassName = screen.getClass().getSimpleName();
        String menuClassName = menu.getClass().getSimpleName();

        InventorySortCore.LOGGER.debug("Container screen opened: screen={}, menu={}, totalSlots={}",
                inventorySort$screenClassName, menuClassName, menu.slots.size());

        inventorySort$isPlayerInventory = inventorySort$screenClassName.equals("InventoryScreen") ||
                inventorySort$screenClassName.equals("CreativeModeInventoryScreen");
        inventorySort$skipTracking = false;

        if (!inventorySort$isPlayerInventory) {
            BlockPos containerPos = ContainerPositionCapture.getLastLookedAtBlock();

            if (containerPos != null) {
                inventorySort$capturedIdentity = ContainerIdentity.fromLookedAt(client, containerPos);

                // If we captured an identity, consume the interaction so other screens (like crafting tables)
                // don't accidentally reuse it.
                if (inventorySort$capturedIdentity != null) {
                    ContainerPositionCapture.clear();
                }
            }

            if (inventorySort$capturedIdentity == null) {
                inventorySort$capturedIdentity = ContainerPositionCapture.getLastInteractedEntityContainer();
                if (inventorySort$capturedIdentity != null) {
                    ContainerPositionCapture.clear();
                }
            }

            inventorySort$capturedContainerType = "Container";
            if (inventorySort$capturedIdentity != null) {
                inventorySort$capturedContainerType = inventorySort$capturedIdentity.getContainerType();
            } else if (containerPos != null) {
                try {
                    var blockState = client.level.getBlockState(containerPos);
                    var block = blockState.getBlock();
                    String blockName = block.getName().getString();
                    if (blockName.contains("Block{")) {
                        blockName = blockName.substring(blockName.indexOf("Block{") + 6, blockName.indexOf("}"));
                    }
                    if (blockName.contains(":")) {
                        blockName = blockName.substring(blockName.lastIndexOf(":") + 1);
                    }
                    if (!blockName.isEmpty()) {
                        inventorySort$capturedContainerType = blockName.substring(0, 1).toUpperCase() + blockName.substring(1);
                    }
                } catch (Exception ignored) {
                }
            }

            inventorySort$shulkerIdentifier = null;
            inventorySort$isShulker = false;

            if (inventorySort$capturedIdentity == null && containerPos == null && isPortableShulkerScreen(menuClassName)) {
                inventorySort$shulkerIdentifier = generateShulkerIdentifier(menu);
                inventorySort$isShulker = true;
                inventorySort$capturedContainerType = "Shulker Box";
            } else if (inventorySort$capturedIdentity == null) {
                inventorySort$skipTracking = true;
                InventorySortCore.LOGGER.info("Skipping transient or unsupported screen: {} (menu: {}, clicked block: {})",
                        inventorySort$screenClassName, menuClassName, containerPos);
            }
        }
    }

    @Inject(method = "removed", at = @At("HEAD"))
    private void onContainerClosed(CallbackInfo ci) {
        publishTrackingEvents();
    }

    private void publishTrackingEvents() {
        Minecraft client = Minecraft.getInstance();
        if (client == null || client.player == null || client.level == null) return;

        InventorySortCore.LOGGER.debug("Tracking screen on close: {} (isPlayerInventory: {})",
                inventorySort$screenClassName, inventorySort$isPlayerInventory);

        if (inventorySort$isPlayerInventory) {
            InventorySortEvents.INVENTORY_SNAPSHOT.invoker().onInventorySnapshot(
                    new InventorySortEvents.InventorySnapshotContext(client, collectPlayerInventoryItems(client)));
        } else if (inventorySort$skipTracking) {
            InventorySortCore.LOGGER.debug("Skipped tracking transient or unsupported screen: {}", inventorySort$screenClassName);
        } else {
            publishContainerSnapshot(client);
        }
    }

    private void publishContainerSnapshot(Minecraft client) {
        int containerSlots = menu.slots.size() - 36; // Subtract player inventory

        InventorySortCore.LOGGER.debug("Scanning {} container slots for items on close", containerSlots);

        // Validation: If we have a captured identity, ensure the slot count matches the container type.
        // This prevents "ghost" tracking where a different screen (like a crafting table) uses the
        // last-interacted-block identity and wipes its data.
        if (inventorySort$capturedIdentity != null) {
            int expected = inventorySort$capturedIdentity.getExpectedSlotCount();
            if (expected != -1 && expected != containerSlots) {
                InventorySortCore.LOGGER.warn("Rejecting tracking for {} - slot count mismatch (got {}, expected {})",
                        inventorySort$capturedIdentity.getPositionLabel(), containerSlots, expected);
                return;
            }
        }

        List<ItemStack> items = collectContainerItems();
        if (items.isEmpty()) {
            InventorySortCore.LOGGER.debug("No items found in {} (container is empty)", inventorySort$capturedContainerType);
        } else {
            InventorySortCore.LOGGER.debug("Captured {} item stacks from {} container",
                    items.size(), inventorySort$capturedContainerType);
        }

        InventorySortEvents.CONTAINER_SNAPSHOT.invoker().onContainerSnapshot(
                new InventorySortEvents.ContainerSnapshotContext(
                        client,
                        inventorySort$screenClassName,
                        inventorySort$capturedContainerType,
                        inventorySort$capturedIdentity,
                        inventorySort$isShulker,
                        inventorySort$shulkerIdentifier,
                        items));
    }

    /**
     * Generate identifier for portable shulkers (in inventory or being carried)
     */
    private String generateShulkerIdentifier(AbstractContainerMenu menu) {
        // Use a hash of the container structure and some items
        return "shulker_portable_" + generateContainerHash(menu);
    }

    private boolean isPortableShulkerScreen(String menuClassName) {
        boolean screenLooksLikeShulker = inventorySort$screenClassName != null
                && inventorySort$screenClassName.toLowerCase(java.util.Locale.ROOT).contains("shulker");
        boolean menuLooksLikeShulker = menuClassName != null
                && menuClassName.toLowerCase(java.util.Locale.ROOT).contains("shulker");
        return screenLooksLikeShulker || menuLooksLikeShulker;
    }

    /**
     * Generate a hash based on container contents to identify it
     */
    private String generateContainerHash(AbstractContainerMenu menu) {
        int containerSlots = menu.slots.size() - 36;

        // Hash first few items to create a semi-stable ID
        int itemHash = 0;
        for (int i = 0; i < Math.min(5, containerSlots); i++) {
            Slot slot = menu.slots.get(i);
            ItemStack stack = slot.getItem();
            if (!stack.isEmpty()) {
                itemHash = itemHash * 31 + stack.getItem().hashCode();
                itemHash = itemHash * 31 + stack.getCount();
            }
        }

        return Integer.toHexString(Math.abs(itemHash));
    }

    private List<ItemStack> collectPlayerInventoryItems(Minecraft client) {
        ItemStack carried = client.player.containerMenu == null
                ? ItemStack.EMPTY
                : client.player.containerMenu.getCarried();
        return PlayerInventorySnapshot.collect(client.player.getInventory(), carried);
    }

    private List<ItemStack> collectContainerItems() {
        int containerSlots = menu.slots.size() - 36;
        List<ItemStack> items = new ArrayList<>();
        for (int i = 0; i < containerSlots; i++) {
            ItemStack stack = menu.slots.get(i).getItem();
            if (!stack.isEmpty()) {
                items.add(stack.copy());
            }
        }
        return items;
    }

    @Override
    public ContainerIdentity inventorysort$getContainerIdentity() {
        return inventorySort$capturedIdentity;
    }

    @Override
    public String inventorysort$getContainerType() {
        return inventorySort$capturedContainerType;
    }

    @Override
    public String inventorysort$getScreenClassName() {
        return inventorySort$screenClassName;
    }
}
