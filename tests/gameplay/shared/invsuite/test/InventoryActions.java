package invsuite.test;

import java.util.List;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.inventory.InventoryScreen;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import tempeststudios.inventorysort.catalogue.client.CatalogStore;
import tempeststudios.inventorysort.core.client.ItemStackIdentity;
import tempeststudios.inventorysort.core.client.TrackingNamespace;
import tempeststudios.inventorysort.search.client.ItemLocationTracker;
import tempeststudios.inventorysort.sort.client.InventorySorter;

/** Test mod only. Run against the disposable 1.21.1 loopback fixture. */
public final class InventoryActions {
    private static int ticks;
    private static boolean sorted;
    private static final boolean RECONNECT = Boolean.getBoolean("invsuite.reconnect");

    public static void tick(Minecraft mc) {
        if (mc.player == null || mc.level == null || mc.getCurrentServer() == null) return;
        if (!mc.getCurrentServer().ip.equals(System.getProperty("invsuite.loopback"))
                || !mc.getCurrentServer().ip.startsWith("127.0.0.1:")) {
            throw new IllegalStateException("Expected the loopback fixture");
        }
        Inventory inv = mc.player.getInventory();
        if (!inv.getItem(0).is(Items.DIAMOND) || (!inv.getItem(9).is(Items.STONE) && !sorted && !RECONNECT)) return;
        if (++ticks < 40) return;
        var store = CatalogStore.getInstance();
        var stone = ItemStackIdentity.key(new ItemStack(Items.STONE));
        if (!sorted && !RECONNECT) {
            check(inv.getItem(14).is(Items.OAK_LOG) && inv.getItem(18).getCount() == 3, "fixture");
            check(store.record("probe", "Chest", "0,0,0", "minecraft:overworld",
                    List.of(new ItemStack(Items.STONE, 12))), "new chest");
            check(!store.record("probe", "Chest", "0,0,0", "minecraft:overworld",
                    List.of(new ItemStack(Items.STONE, 5))), "reopened chest");
            store.save();
            var screen = new InventoryScreen(mc.player);
            mc.setScreen(screen);
            InventorySorter.sortPlayerInventory(screen, mc.player);
            sorted = true;
            ticks = 0;
            return;
        }
        check(inv.getItem(0).is(Items.DIAMOND) && inv.getItem(0).getCount() == 1, "locked hotbar");
        check(inv.getItem(9).is(Items.OAK_LOG) && inv.getItem(9).getCount() == 4, "wood first");
        check(inv.getItem(10).is(Items.STONE) && inv.getItem(10).getCount() == 5, "merged stone");
        for (int i = 11; i < 36; i++) check(inv.getItem(i).isEmpty(), "unexpected leftover");
        check(mc.player.containerMenu.getCarried().isEmpty(), "cursor");
        var locations = ItemLocationTracker.getInstance().getLocationsByKey(stone);
        check(locations.size() == 1 && locations.get(0).getCount() == 5, "tracked stone");
        check(store.locationCount() == 1 && store.aggregateTotals().get(stone) == 5, "saved catalogue");
        check(store.currentNamespace().equals(TrackingNamespace.current(mc)), "world scope");
        System.out.println("INVSUITE_GAMEPLAY_PASS reconnect=" + RECONNECT + " hotbar=1 logs=4 stone=5");
        mc.stop();
    }

    private static void check(boolean ok, String name) {
        if (!ok) throw new AssertionError("Inventory test failed at " + name);
    }
}
