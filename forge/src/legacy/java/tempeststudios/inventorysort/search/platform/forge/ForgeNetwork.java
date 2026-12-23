package tempeststudios.inventorysort.search.platform.forge;

import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.fml.loading.FMLEnvironment;
import net.minecraftforge.network.NetworkRegistry;
import net.minecraft.resources.ResourceLocation;
import net.minecraftforge.network.NetworkDirection;
import net.minecraftforge.network.PacketDistributor;
import net.minecraftforge.network.simple.SimpleChannel;
import tempeststudios.inventorysort.search.platform.forge.ForgeInventorySearchPlatform.AutoWorldMessage;

final class ForgeNetwork {
    private static final SimpleChannel CHANNEL = NetworkRegistry.newSimpleChannel(
            new ResourceLocation("inventorysearch", "main"), () -> "1",
            NetworkRegistry.acceptMissingOr("1"), NetworkRegistry.acceptMissingOr("1"));

    static void register() {
        CHANNEL.messageBuilder(AutoWorldMessage.class, 0, NetworkDirection.PLAY_TO_CLIENT)
                .encoder((message, buffer) -> buffer.writeUtf(message.profile()))
                .decoder(buffer -> new AutoWorldMessage(buffer.readUtf()))
                .consumerMainThread((message, context) -> {
                    if (FMLEnvironment.dist == Dist.CLIENT) {
                        ForgeInventorySearchClientPayloadHandler.handle(message);
                    }
                }).add();
    }

    static void send(ServerPlayer player, AutoWorldMessage message) {
        if (CHANNEL.isRemotePresent(player.connection.connection)) {
            CHANNEL.send(PacketDistributor.PLAYER.with(() -> player), message);
        }
    }
}
