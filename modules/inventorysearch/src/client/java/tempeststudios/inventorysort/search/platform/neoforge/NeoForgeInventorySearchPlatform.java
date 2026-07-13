package tempeststudios.inventorysort.search.platform.neoforge;

import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.Identifier;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.loading.FMLEnvironment;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.server.ServerStartedEvent;
import net.neoforged.neoforge.network.PacketDistributor;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;
import net.neoforged.neoforge.network.registration.PayloadRegistrar;
import tempeststudios.inventorysort.search.platform.InventorySearchClientPlatform;
import tempeststudios.inventorysort.search.platform.InventorySearchClientPlatforms;
import tempeststudios.inventorysort.search.platform.InventorySearchServerPlatform;
import tempeststudios.inventorysort.search.platform.InventorySearchServerPlatforms;

import java.util.function.Consumer;

public final class NeoForgeInventorySearchPlatform implements InventorySearchClientPlatform, InventorySearchServerPlatform {
    private static NeoForgeInventorySearchPlatform instance;

    private final IEventBus modEventBus;
    private boolean networkingInitialized;

    private NeoForgeInventorySearchPlatform(IEventBus modEventBus) {
        this.modEventBus = modEventBus;
    }

    public static synchronized void install(IEventBus modEventBus) {
        if (instance == null) {
            instance = new NeoForgeInventorySearchPlatform(modEventBus);
        }
        InventorySearchServerPlatforms.install(instance);
        if (FMLEnvironment.getDist() == Dist.CLIENT) {
            InventorySearchClientPlatforms.install(instance);
        }
    }

    @Override
    public synchronized void initializeNetworking() {
        if (networkingInitialized) {
            return;
        }
        networkingInitialized = true;
        modEventBus.addListener(this::registerPayloadHandlers);
        NeoForge.EVENT_BUS.addListener(this::onPlayerLoggedIn);
    }

    @Override
    public void registerServerStarted(Consumer<MinecraftServer> callback) {
        NeoForge.EVENT_BUS.addListener((ServerStartedEvent event) -> callback.accept(event.getServer()));
    }

    private void registerPayloadHandlers(RegisterPayloadHandlersEvent event) {
        PayloadRegistrar registrar = event.registrar("1").optional();
        if (FMLEnvironment.getDist() == Dist.CLIENT) {
            registrar.playToClient(AutoWorldPayload.TYPE, AutoWorldPayload.CODEC,
                    (payload, context) -> NeoForgeInventorySearchClientPayloadHandler.handle(payload));
        } else {
            registrar.playToClient(AutoWorldPayload.TYPE, AutoWorldPayload.CODEC);
        }
    }

    private void onPlayerLoggedIn(PlayerEvent.PlayerLoggedInEvent event) {
        if (event.getEntity() instanceof ServerPlayer player) {
            MinecraftServer server = player.level().getServer();
            if (server != null) {
                PacketDistributor.sendToPlayer(player, new AutoWorldPayload(profileName(server)));
            }
        }
    }

    private static String profileName(MinecraftServer server) {
        String levelName = server.getWorldData().getLevelName();
        return levelName == null || levelName.isBlank() ? "server" : levelName;
    }

    public record AutoWorldPayload(String profile) implements CustomPacketPayload {
        public static final Type<AutoWorldPayload> TYPE = new Type<>(
                Identifier.fromNamespaceAndPath("inventorysearch", "auto_world"));
        public static final StreamCodec<RegistryFriendlyByteBuf, AutoWorldPayload> CODEC =
                StreamCodec.composite(ByteBufCodecs.STRING_UTF8, AutoWorldPayload::profile, AutoWorldPayload::new);

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }
}
