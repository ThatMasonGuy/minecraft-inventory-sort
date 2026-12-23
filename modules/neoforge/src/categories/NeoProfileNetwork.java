package tempeststudios.inventorysort.search.platform.neoforge;

import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.loading.FMLEnvironment;
import net.neoforged.neoforge.network.PacketDistributor;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;
import net.neoforged.neoforge.network.registration.PayloadRegistrar;

final class NeoProfileNetwork {
    static void register(IEventBus bus) {
        bus.addListener(NeoProfileNetwork::registerPayloadHandlers);
    }

    private static void registerPayloadHandlers(RegisterPayloadHandlersEvent event) {
        PayloadRegistrar registrar = event.registrar("1").optional();
        if (FMLEnvironment.getDist() == Dist.CLIENT) {
            registrar.playToClient(AutoWorldPayload.TYPE, AutoWorldPayload.CODEC,
                    (payload, context) -> NeoForgeInventorySearchClientPayloadHandler.handle(payload.profile()));
        } else {
            registrar.playToClient(AutoWorldPayload.TYPE, AutoWorldPayload.CODEC);
        }
    }

    static void send(ServerPlayer player, String profile) {
        if (player.connection.hasChannel(AutoWorldPayload.TYPE)) {
            PacketDistributor.sendToPlayer(player, new AutoWorldPayload(profile));
        }
    }

    public record AutoWorldPayload(String profile) implements CustomPacketPayload {
        public static final Type<AutoWorldPayload> TYPE = new Type<>(
                ResourceLocation.fromNamespaceAndPath("inventorysearch", "auto_world"));
        public static final StreamCodec<RegistryFriendlyByteBuf, AutoWorldPayload> CODEC =
                StreamCodec.composite(ByteBufCodecs.STRING_UTF8, AutoWorldPayload::profile, AutoWorldPayload::new);

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }
}
