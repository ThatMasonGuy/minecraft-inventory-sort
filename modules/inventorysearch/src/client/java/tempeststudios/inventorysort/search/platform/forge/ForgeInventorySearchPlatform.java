package tempeststudios.inventorysort.search.platform.forge;

import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.resources.Identifier;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.event.server.ServerStartedEvent;
import net.minecraftforge.fml.loading.FMLEnvironment;
import net.minecraftforge.network.ChannelBuilder;
import net.minecraftforge.network.PacketDistributor;
import net.minecraftforge.network.SimpleChannel;
import tempeststudios.inventorysort.search.platform.InventorySearchClientPlatform;
import tempeststudios.inventorysort.search.platform.InventorySearchClientPlatforms;
import tempeststudios.inventorysort.search.platform.InventorySearchServerPlatform;
import tempeststudios.inventorysort.search.platform.InventorySearchServerPlatforms;

import java.util.function.Consumer;

public final class ForgeInventorySearchPlatform implements InventorySearchClientPlatform, InventorySearchServerPlatform {
    private static final SimpleChannel CHANNEL = ChannelBuilder
            .named(Identifier.fromNamespaceAndPath("inventorysearch", "main"))
            .networkProtocolVersion(1)
            .optional()
            .simpleChannel();
    private static ForgeInventorySearchPlatform instance;

    private boolean networkingInitialized;

    private ForgeInventorySearchPlatform() {
    }

    public static synchronized void install() {
        if (instance == null) {
            instance = new ForgeInventorySearchPlatform();
        }
        InventorySearchServerPlatforms.install(instance);
        if (FMLEnvironment.dist == Dist.CLIENT) {
            InventorySearchClientPlatforms.install(instance);
        }
    }

    @Override
    public synchronized void initializeNetworking() {
        if (networkingInitialized) {
            return;
        }
        networkingInitialized = true;
        CHANNEL.play().clientbound().addMain(
                AutoWorldMessage.class,
                AutoWorldMessage.CODEC,
                (message, context) -> {
                    if (FMLEnvironment.dist == Dist.CLIENT) {
                        ForgeInventorySearchClientPayloadHandler.handle(message);
                    }
                }
        ).build();
        PlayerEvent.PlayerLoggedInEvent.BUS.addListener(this::onPlayerLoggedIn);
    }

    @Override
    public void registerServerStarted(Consumer<MinecraftServer> callback) {
        ServerStartedEvent.BUS.addListener(event -> callback.accept(event.getServer()));
    }

    private void onPlayerLoggedIn(PlayerEvent.PlayerLoggedInEvent event) {
        if (event.getEntity() instanceof ServerPlayer player) {
            MinecraftServer server = player.level().getServer();
            if (server != null) {
                CHANNEL.send(new AutoWorldMessage(profileName(server)), PacketDistributor.PLAYER.with(player));
            }
        }
    }

    private static String profileName(MinecraftServer server) {
        String levelName = server.getWorldData().getLevelName();
        return levelName == null || levelName.isBlank() ? "server" : levelName;
    }

    public record AutoWorldMessage(String profile) {
        public static final StreamCodec<RegistryFriendlyByteBuf, AutoWorldMessage> CODEC =
                StreamCodec.composite(ByteBufCodecs.STRING_UTF8, AutoWorldMessage::profile, AutoWorldMessage::new);
    }
}
