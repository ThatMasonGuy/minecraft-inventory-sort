package invsuite.test;

import net.minecraft.client.Minecraft;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.fml.common.Mod;

@Mod("invsuite_test")
public final class ForgeProbe {
    public ForgeProbe() {
        MinecraftForge.EVENT_BUS.addListener((TickEvent.ClientTickEvent.Post event) ->
                InventoryActions.tick(Minecraft.getInstance()));
    }
}
