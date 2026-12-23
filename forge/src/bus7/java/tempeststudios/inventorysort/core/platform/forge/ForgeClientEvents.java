package tempeststudios.inventorysort.core.platform.forge;

import java.util.function.Consumer;
import net.minecraft.client.Minecraft;
import net.minecraftforge.client.event.RegisterClientCommandsEvent;
import net.minecraftforge.client.event.RegisterKeyMappingsEvent;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;

final class ForgeClientEvents {
    static void keys(Consumer<RegisterKeyMappingsEvent> register) {
        RegisterKeyMappingsEvent.getBus(FMLJavaModLoadingContext.get().getModBusGroup()).addListener(register);
    }

    static void tick(Consumer<Minecraft> tick) {
        TickEvent.ClientTickEvent.Post.BUS.addListener(event -> tick.accept(Minecraft.getInstance()));
    }

    static void commands(Consumer<RegisterClientCommandsEvent> register) {
        RegisterClientCommandsEvent.BUS.addListener(register);
    }
}
