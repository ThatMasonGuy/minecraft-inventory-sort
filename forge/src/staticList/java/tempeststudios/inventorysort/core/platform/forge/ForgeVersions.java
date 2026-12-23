package tempeststudios.inventorysort.core.platform.forge;

import net.minecraftforge.fml.ModList;

final class ForgeVersions {
    static String version(String modId) {
        return ModList.getModContainerById(modId)
                .map(container -> container.getModInfo().getVersion().toString())
                .orElse("not_present");
    }
}
