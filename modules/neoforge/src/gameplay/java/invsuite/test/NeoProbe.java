package invsuite.test;

import net.minecraft.client.Minecraft;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.common.NeoForge;

@Mod(value = "invsuite_test", dist = Dist.CLIENT)
public final class NeoProbe {
    public NeoProbe() {
        NeoForge.EVENT_BUS.addListener(ClientTickEvent.Post.class, e -> InventoryActions.tick(Minecraft.getInstance()));
    }
}
