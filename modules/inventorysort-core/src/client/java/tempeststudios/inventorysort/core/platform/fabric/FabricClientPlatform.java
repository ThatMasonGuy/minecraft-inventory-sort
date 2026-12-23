package tempeststudios.inventorysort.core.platform.fabric;

import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.command.v2.ClientCommandRegistrationCallback;
import net.fabricmc.fabric.api.client.command.v2.FabricClientCommandSource;
import net.minecraft.client.Minecraft;
import net.fabricmc.loader.api.FabricLoader;
import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.builder.ArgumentBuilder;
import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import com.mojang.brigadier.context.CommandContext;
import tempeststudios.inventorysort.compat.core.ClientCommandCompat;
import tempeststudios.inventorysort.compat.core.HudCompat;
import tempeststudios.inventorysort.compat.core.KeyBindingCompat;
import tempeststudios.inventorysort.core.platform.ClientCommandInvocation;
import tempeststudios.inventorysort.core.platform.ClientCommandSpec;
import tempeststudios.inventorysort.core.platform.ClientPlatform;
import tempeststudios.inventorysort.core.platform.ClientPlatforms;

import java.util.function.Consumer;

public final class FabricClientPlatform implements ClientPlatform {
    private static final FabricClientPlatform INSTANCE = new FabricClientPlatform();

    private FabricClientPlatform() {
    }

    public static void install() {
        ClientPlatforms.install(INSTANCE);
    }

    @Override
    public void registerEndClientTick(Consumer<Minecraft> callback) {
        ClientTickEvents.END_CLIENT_TICK.register(callback::accept);
    }

    @Override
    public void registerClientCommand(ClientCommandSpec command) {
        ClientCommandRegistrationCallback.EVENT.register((dispatcher, registryAccess) ->
                dispatcher.register(toLiteralBuilder(command))
        );
    }

    @Override
    public net.minecraft.client.KeyMapping registerKeyBinding(String translationKey, int defaultKeyCode) {
        return KeyBindingCompat.register(translationKey, defaultKeyCode);
    }

    @Override
    public void registerWorldProfileHud() {
        HudCompat.registerWorldProfileHud();
    }

    @Override
    public String modVersion(String modId) {
        return FabricLoader.getInstance()
                .getModContainer(modId)
                .map(container -> container.getMetadata().getVersion().getFriendlyString())
                .orElse("not_present");
    }

    private static ArgumentBuilder<FabricClientCommandSource, ?> toBuilder(ClientCommandSpec spec) {
        ArgumentBuilder<FabricClientCommandSource, ?> builder = switch (spec.kind()) {
            case LITERAL -> ClientCommandCompat.literal(spec.name());
            case WORD_ARGUMENT -> ClientCommandCompat.argument(spec.name(), StringArgumentType.word());
        };
        if (spec.executable()) {
            builder.executes(context -> spec.execute(new FabricCommandInvocation(context)));
        }
        for (ClientCommandSpec child : spec.children()) {
            builder.then(toBuilder(child));
        }
        return builder;
    }

    @SuppressWarnings("unchecked")
    private static LiteralArgumentBuilder<FabricClientCommandSource> toLiteralBuilder(ClientCommandSpec spec) {
        if (spec.kind() != ClientCommandSpec.Kind.LITERAL) {
            throw new IllegalArgumentException("A root client command must be a literal: " + spec.name());
        }
        return (LiteralArgumentBuilder<FabricClientCommandSource>) toBuilder(spec);
    }

    private record FabricCommandInvocation(CommandContext<FabricClientCommandSource> context)
            implements ClientCommandInvocation {
        @Override
        public String word(String name) {
            return StringArgumentType.getString(context, name);
        }

        @Override
        public void sendFeedback(net.minecraft.network.chat.Component message) {
            context.getSource().sendFeedback(message);
        }

        @Override
        public void sendError(net.minecraft.network.chat.Component message) {
            context.getSource().sendError(message);
        }
    }
}
