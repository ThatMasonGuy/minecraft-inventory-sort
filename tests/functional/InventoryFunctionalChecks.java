package tempeststudios.inventorysort;

import com.mojang.blaze3d.platform.InputConstants;
import net.minecraft.SharedConstants;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.data.registries.VanillaRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.server.Bootstrap;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.inventory.ContainerInput;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import tempeststudios.inventorysort.compat.core.KeyboardInputCompat;
import tempeststudios.inventorysort.compat.sort.ContainerClickCompat;
import tempeststudios.inventorysort.core.mixin.AbstractContainerScreenInvoker;
import tempeststudios.inventorysort.core.client.InventorySortCategories;
import tempeststudios.inventorysort.core.client.ItemStackIdentity;
import tempeststudios.inventorysort.sort.client.InventorySorter;
import tempeststudios.inventorysort.sort.client.SortRuleStore;
import tempeststudios.inventorysort.search.client.ItemLocationTracker;
import tempeststudios.inventorysort.catalogue.client.CatalogStore;

import java.lang.reflect.Method;
import java.lang.reflect.Proxy;
import java.util.ArrayList;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.Map;

/**
 * Headless feature assertions against actual Minecraft ItemStacks and mod code.
 * This is not a GUI, network, Mixin or release-jar smoke test.
 */
public final class InventoryFunctionalChecks {
    public static void main(String[] args) throws Exception {
        String os = System.getProperty("os.name").toLowerCase(java.util.Locale.ROOT);
        if (!(os.contains("linux") || os.startsWith("windows")) || !Boolean.getBoolean("inventorysort.isolatedFunctionalTest")) {
            throw new IllegalStateException("Use an isolated test working directory and XDG_DATA_HOME");
        }
        String dataHome = System.getenv(os.startsWith("windows") ? "APPDATA" : "XDG_DATA_HOME");
        if (dataHome == null || !Files.isDirectory(Path.of(dataHome))) {
            throw new IllegalStateException("Missing isolated XDG_DATA_HOME");
        }
        try (var entries = Files.list(Path.of(dataHome))) {
            check(entries.findAny().isEmpty(), "test data directory must start empty");
        }
        SharedConstants.tryDetectVersion();
        Bootstrap.bootStrap();
        BuiltInRegistries.DATA_COMPONENT_INITIALIZERS.build(VanillaRegistries.createWorldLookup())
                .forEach(component -> component.apply());
        inputMapping();
        sortPlanning();
        clickDispatch();
        searchSnapshot();
        catalogueSnapshot();
        System.out.println("INVENTORYSORT_FUNCTIONAL_TEST_PASS");
    }

    private static void inputMapping() {
        check(KeyboardInputCompat.keyType() == InputConstants.Type.KEYBOARD, "SDL keyboard mode");
        check(KeyboardInputCompat.confirmKey() == InputConstants.KEY_RETURN, "confirm uses SDL return");
        check(KeyboardInputCompat.openProfilesKey() == InputConstants.KEY_BACKSPACE, "profiles uses SDL backspace");
        check(KeyboardInputCompat.rightMouseButton() == InputConstants.MOUSE_BUTTON_RIGHT
                && InputConstants.MOUSE_BUTTON_RIGHT == 3, "SDL right button");
        System.out.println("PASS SDL binding constants");
    }

    @SuppressWarnings("unchecked")
    private static void sortPlanning() throws Exception {
        SimpleContainer container = new SimpleContainer(
                new ItemStack(Items.STONE, 32), ItemStack.EMPTY,
                new ItemStack(Items.OAK_LOG, 16), new ItemStack(Items.DIAMOND_SWORD));
        List<Slot> slots = List.of(testSlot(container, 0), testSlot(container, 1),
                testSlot(container, 2), testSlot(container, 3));
        Method method = InventorySorter.class.getDeclaredMethod("buildDesiredLayout", List.class, SortRuleStore.SortRules.class);
        method.setAccessible(true);
        List<ItemStack> ordered = (List<ItemStack>) method.invoke(null, slots, new SortRuleStore.SortRules());
        check(ordered.get(0).is(Items.OAK_LOG) && ordered.get(0).getCount() == 16, "wood before stone");
        check(ordered.get(1).is(Items.STONE) && ordered.get(1).getCount() == 32, "stone retained");
        check(ordered.get(2).is(Items.DIAMOND_SWORD), "unstackable item retained");
        check(ordered.get(3).isEmpty(), "empty moved to end");
        check(container.getItem(0).is(Items.STONE), "planning did not mutate source slots");

        SortRuleStore.SortRules rules = new SortRuleStore.SortRules();
        rules.absoluteItemOrder = true;
        rules.itemOrder.add("minecraft:diamond_sword");
        List<ItemStack> custom = (List<ItemStack>) method.invoke(null, slots, rules);
        check(custom.get(0).is(Items.DIAMOND_SWORD), "absolute custom order");
        check(InventorySortCategories.categoryQuery(":wood").matches(Items.OAK_LOG), "wood category");
        check(!InventorySortCategories.categoryQuery(":wood").matches(Items.STONE), "non-wood excluded");
        System.out.println("PASS InvSort sort planning and category matching");
    }

    private static void clickDispatch() throws Exception {
        SimpleContainer container = new SimpleContainer(new ItemStack(Items.STONE, 8));
        Slot slot = testSlot(container, 0);
        List<Object[]> dispatches = new ArrayList<>();
        AbstractContainerScreenInvoker recording = (AbstractContainerScreenInvoker) Proxy.newProxyInstance(
                AbstractContainerScreenInvoker.class.getClassLoader(),
                new Class<?>[]{AbstractContainerScreenInvoker.class}, (proxy, method, args) -> {
                    if (method.getName().equals("inventorysort$getSlotGroups")) return List.of();
                    if (method.getName().equals("invokeSlotClicked")) {
                        dispatches.add(args);
                        return null;
                    }
                    throw new AssertionError("Unexpected invoker call: " + method);
                });
        ContainerClickCompat.pickup(recording, slot);
        ContainerClickCompat.quickMove(recording, slot);
        ContainerClickCompat.hotbarSwap(recording, slot, 4);
        check(dispatches.size() == 3, "three click dispatches");
        check(dispatches.get(0)[1].equals(slot.index) && dispatches.get(0)[2].equals(0)
                && dispatches.get(0)[3] == ContainerInput.PICKUP, "pickup routed as vanilla left click");
        check(dispatches.get(1)[1].equals(slot.index) && dispatches.get(1)[2].equals(0)
                && dispatches.get(1)[3] == ContainerInput.QUICK_MOVE, "quick move routed");
        check(dispatches.get(2)[1].equals(slot.index) && dispatches.get(2)[2].equals(4)
                && dispatches.get(2)[3] == ContainerInput.SWAP, "hotbar index routed");
        System.out.println("PASS InvSort click dispatch (recording invoker, not live screen)");
    }

    @SuppressWarnings({"unchecked", "rawtypes"})
    private static Slot testSlot(SimpleContainer container, int index) throws Exception {
        // 26.4 introduces a mandatory section argument for keyboard navigation.
        try {
            return Slot.class.getConstructor(net.minecraft.world.Container.class, int.class, int.class, int.class)
                    .newInstance(container, index, 0, 0);
        } catch (NoSuchMethodException e) {
            Class section = Class.forName("net.minecraft.world.inventory.Slot$Section");
            return Slot.class.getConstructor(net.minecraft.world.Container.class, int.class, int.class, int.class, section)
                    .newInstance(container, index, 0, 0, Enum.valueOf(section, "CONTAINER"));
        }
    }

    private static ItemStack namedStone() {
        ItemStack stone = new ItemStack(Items.STONE, 2);
        stone.set(DataComponents.CUSTOM_NAME, Component.literal("Sentinel Stone"));
        return stone;
    }

    private static void searchSnapshot() {
        ItemLocationTracker tracker = ItemLocationTracker.getInstance();
        ItemStack variant = namedStone();
        tracker.replaceInventorySnapshot(List.of(new ItemStack(Items.STONE, 3),
                new ItemStack(Items.STONE, 5), variant));
        String plainKey = ItemStackIdentity.key(new ItemStack(Items.STONE));
        String variantKey = ItemStackIdentity.key(variant);
        check(!plainKey.equals(variantKey), "component-backed variant separated");
        check(tracker.getLocationsByKey(plainKey).size() == 1, "one plain inventory location");
        check(tracker.getLocationsByKey(plainKey).getFirst().getCount() == 8, "plain stacks aggregated");
        check(tracker.getLocationsByKey(variantKey).getFirst().getCount() == 2, "variant count independent");
        tracker.replaceInventorySnapshot(List.of(new ItemStack(Items.STONE, 4)));
        check(tracker.getLocationsByKey(plainKey).getFirst().getCount() == 4, "new snapshot updates count");
        check(tracker.getLocationsByKey(variantKey).isEmpty(), "removed variant no longer shown");
        System.out.println("PASS InvSearch snapshot replacement and identity");
    }

    private static void catalogueSnapshot() throws Exception {
        CatalogStore store = CatalogStore.getInstance();
        String plainKey = ItemStackIdentity.key(new ItemStack(Items.STONE));
        String variantKey = ItemStackIdentity.key(namedStone());
        check(store.record("chest-a", "Chest", "0,0,0", "minecraft:overworld",
                List.of(new ItemStack(Items.STONE, 12), namedStone())), "first unique chest");
        check(store.record("chest-b", "Chest", "1,0,0", "minecraft:overworld",
                List.of(new ItemStack(Items.STONE, 6))), "second unique chest");
        check(!store.record("chest-a", "Chest", "0,0,0", "minecraft:overworld",
                List.of(new ItemStack(Items.STONE, 3), namedStone())), "existing chest replaced");
        check(store.locationCount() == 2, "no duplicate location");
        Map<String, Integer> totals = store.aggregateTotals();
        check(totals.get(plainKey) == 9 && totals.get(variantKey) == 2, "correct totals after replacement");
        store.save();
        var constructor = CatalogStore.class.getDeclaredConstructor();
        constructor.setAccessible(true);
        store = constructor.newInstance();
        check(store.locationCount() == 2 && store.aggregateTotals().equals(totals), "catalogue survived reload");
        check(Files.isDirectory(store.catalogDirectory()), "catalogue data folder exists");
        System.out.println("PASS InvCatalogue deduplication and item totals");
    }

    private static void check(boolean condition, String message) {
        if (!condition) {
            throw new AssertionError(message);
        }
    }
}
