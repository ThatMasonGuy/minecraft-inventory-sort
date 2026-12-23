package tempeststudios.inventorysort.search.platform.neoforge;

import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.network.NetworkRegistry;
import net.neoforged.neoforge.network.PacketDistributor;
import net.neoforged.neoforge.network.PlayNetworkDirection;
import net.neoforged.neoforge.network.simple.SimpleChannel;

final class NeoProfileNetwork {
    private static final SimpleChannel CHANNEL = NetworkRegistry.ChannelBuilder
            .named(new ResourceLocation("inventorysearch", "auto_world"))
            .networkProtocolVersion(() -> "1")
            .clientAcceptedVersions(version -> true)
            .serverAcceptedVersions(version -> true)
            .simpleChannel();

    static void register(IEventBus bus) {
        CHANNEL.messageBuilder(Message.class, 0, PlayNetworkDirection.PLAY_TO_CLIENT)
                .encoder((message, buf) -> buf.writeUtf(message.profile()))
                .decoder(buf -> new Message(buf.readUtf()))
                .consumerMainThread((message, context) ->
                        NeoForgeInventorySearchClientPayloadHandler.handle(message.profile()))
                .add();
    }

    static void send(ServerPlayer player, String profile) {
        if (CHANNEL.isRemotePresent(player.connection.connection)) {
            CHANNEL.send(PacketDistributor.PLAYER.with(() -> player), new Message(profile));
        }
    }

    private record Message(String profile) {}
}
