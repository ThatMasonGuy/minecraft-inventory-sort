package tempeststudios.inventorysort.search.platform.neoforge;

import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlerEvent;

final class NeoProfileNetwork {
    private static final ResourceLocation ID = new ResourceLocation("inventorysearch", "auto_world");

    static void register(IEventBus bus) {
        bus.addListener((RegisterPayloadHandlerEvent event) ->
                event.registrar("inventorysearch").versioned("1").optional().play(ID,
                        buf -> new Message(buf.readUtf()),
                        handlers -> handlers.client((message, context) -> context.workHandler().execute(() ->
                                NeoForgeInventorySearchClientPayloadHandler.handle(message.profile())))));
    }

    static void send(ServerPlayer player, String profile) {
        if (player.connection.isConnected(ID)) {
            player.connection.send(new Message(profile));
        }
    }

    private record Message(String profile) implements CustomPacketPayload {
        public ResourceLocation id() {
            return ID;
        }

        public void write(FriendlyByteBuf buf) {
            buf.writeUtf(profile);
        }
    }
}
