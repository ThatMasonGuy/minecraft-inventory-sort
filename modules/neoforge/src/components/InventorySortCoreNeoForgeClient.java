package tempeststudios.inventorysort.core.platform.neoforge;

import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;
import net.neoforged.fml.loading.FMLEnvironment;

@Mod(value = "inventorysort_core", dist = Dist.CLIENT)
public final class InventorySortCoreNeoForgeClient {
    public InventorySortCoreNeoForgeClient(IEventBus modEventBus) {
        if (FMLEnvironment.dist != Dist.CLIENT) return;
        NeoForgeClientPlatform.install(modEventBus);
    }
}
