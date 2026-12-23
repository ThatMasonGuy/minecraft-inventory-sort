package tempeststudios.inventorysort.core.platform.neoforge;

import net.neoforged.api.distmarker.Dist;
import net.neoforged.fml.common.Mod;
import net.neoforged.fml.loading.FMLEnvironment;

@Mod("inventorysort_core")
public final class InventorySortCoreNeoForgeClient {
    public InventorySortCoreNeoForgeClient() {
        if (FMLEnvironment.dist != Dist.CLIENT) return;
        NeoForgeClientPlatform.install(net.neoforged.fml.javafmlmod.FMLJavaModLoadingContext.get().getModEventBus());
    }
}
