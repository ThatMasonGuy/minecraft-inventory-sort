package tempeststudios.inventorysort.core.platform.forge;

import java.util.function.Consumer;
import net.minecraft.client.Minecraft;
import net.minecraftforge.client.event.RegisterClientCommandsEvent;
import net.minecraftforge.client.event.RegisterKeyMappingsEvent;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;

final class ForgeClientEvents {
    static void keys(Consumer<RegisterKeyMappingsEvent> register) {
        FMLJavaModLoadingContext.get().getModEventBus().addListener(register);
    }

    static void tick(Consumer<Minecraft> tick) {
        MinecraftForge.EVENT_BUS.addListener((TickEvent.ClientTickEvent event) -> {
            if (event.phase == TickEvent.Phase.END) tick.accept(Minecraft.getInstance());
        });
    }

    static void commands(Consumer<RegisterClientCommandsEvent> register) {
        MinecraftForge.EVENT_BUS.addListener(register);
    }
}
