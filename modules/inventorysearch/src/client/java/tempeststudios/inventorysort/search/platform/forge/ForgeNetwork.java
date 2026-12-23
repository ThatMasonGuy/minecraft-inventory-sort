package tempeststudios.inventorysort.search.platform.forge;

import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.fml.loading.FMLEnvironment;
import net.minecraftforge.network.ChannelBuilder;
import net.minecraftforge.network.NetworkDirection;
import net.minecraftforge.network.PacketDistributor;
import net.minecraftforge.network.SimpleChannel;
import tempeststudios.inventorysort.search.platform.forge.ForgeInventorySearchPlatform.AutoWorldMessage;

final class ForgeNetwork {
    private static final SimpleChannel CHANNEL = ChannelBuilder.named("inventorysearch:main")
            .networkProtocolVersion(1).optional().simpleChannel();

    static void register() {
        CHANNEL.messageBuilder(AutoWorldMessage.class, NetworkDirection.PLAY_TO_CLIENT)
                .encoder((message, buffer) -> buffer.writeUtf(message.profile()))
                .decoder(buffer -> new AutoWorldMessage(buffer.readUtf()))
                .consumerMainThread((message, context) -> {
                    if (FMLEnvironment.dist == Dist.CLIENT) {
                        ForgeInventorySearchClientPayloadHandler.handle(message);
                    }
                }).add();
    }

    static void send(ServerPlayer player, AutoWorldMessage message) {
        if (CHANNEL.isRemotePresent(player.connection.getConnection())) {
            CHANNEL.send(message, PacketDistributor.PLAYER.with(player));
        }
    }
}
