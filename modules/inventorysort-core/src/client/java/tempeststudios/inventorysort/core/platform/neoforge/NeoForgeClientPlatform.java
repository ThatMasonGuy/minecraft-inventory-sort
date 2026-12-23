package tempeststudios.inventorysort.core.platform.neoforge;

import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.builder.ArgumentBuilder;
import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import com.mojang.brigadier.context.CommandContext;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.commands.CommandSourceStack;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.client.event.RegisterClientCommandsEvent;
import net.neoforged.neoforge.client.event.RegisterKeyMappingsEvent;
import net.neoforged.neoforge.common.NeoForge;
import tempeststudios.inventorysort.core.platform.ClientCommandInvocation;
import tempeststudios.inventorysort.core.platform.ClientCommandSpec;
import tempeststudios.inventorysort.core.platform.ClientPlatform;
import tempeststudios.inventorysort.core.platform.ClientPlatforms;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Consumer;

public final class NeoForgeClientPlatform implements ClientPlatform {
    private final List<KeyMapping> pendingKeyMappings = new ArrayList<>();
    private boolean worldProfileHudEnabled;

    private NeoForgeClientPlatform(IEventBus modEventBus) {
        modEventBus.addListener(RegisterKeyMappingsEvent.class, event -> {
            NeoKeys.register(event);
            pendingKeyMappings.forEach(event::register);
        });
        NeoClientEvents.hud(modEventBus, () -> worldProfileHudEnabled);
    }

    // Older FML versions can construct a feature before its ordering dependency.
    // Finish registration in the construction phase, before the first key event.
    private static final List<Runnable> waiting = new ArrayList<>();
    private static boolean ready;

    public static synchronized void install(IEventBus modEventBus) {
        ClientPlatforms.install(new NeoForgeClientPlatform(modEventBus));
        tempeststudios.inventorysort.core.client.InventorySortCoreClient.initializeClient();
        ready = true;
        waiting.forEach(Runnable::run);
        waiting.clear();
    }

    public static synchronized void whenReady(Runnable initializer) {
        if (ready) initializer.run();
        else waiting.add(initializer);
    }

    @Override
    public void registerEndClientTick(Consumer<Minecraft> callback) {
        NeoClientEvents.tick(callback);
    }

    @Override
    public void registerClientCommand(ClientCommandSpec command) {
        NeoForge.EVENT_BUS.addListener(RegisterClientCommandsEvent.class,
                event -> event.getDispatcher().register(toLiteralBuilder(command)));
    }

    @Override
    public KeyMapping registerKeyBinding(String translationKey, int defaultKeyCode) {
        KeyMapping keyMapping = NeoKeys.key(translationKey, defaultKeyCode);
        pendingKeyMappings.add(keyMapping);
        return keyMapping;
    }

    @Override
    public void registerWorldProfileHud() {
        worldProfileHudEnabled = true;
    }

    @Override
    public String modVersion(String modId) {
        return ModList.get()
                .getModContainerById(modId)
                .map(container -> container.getModInfo().getVersion().toString())
                .orElse("not_present");
    }

    private static ArgumentBuilder<CommandSourceStack, ?> toBuilder(ClientCommandSpec spec) {
        ArgumentBuilder<CommandSourceStack, ?> builder = switch (spec.kind()) {
            case LITERAL -> LiteralArgumentBuilder.literal(spec.name());
            case WORD_ARGUMENT -> com.mojang.brigadier.builder.RequiredArgumentBuilder.argument(
                    spec.name(), StringArgumentType.word());
        };
        if (spec.executable()) {
            builder.executes(context -> spec.execute(new NeoForgeCommandInvocation(context)));
        }
        for (ClientCommandSpec child : spec.children()) {
            builder.then(toBuilder(child));
        }
        return builder;
    }

    @SuppressWarnings("unchecked")
    private static LiteralArgumentBuilder<CommandSourceStack> toLiteralBuilder(ClientCommandSpec spec) {
        if (spec.kind() != ClientCommandSpec.Kind.LITERAL) {
            throw new IllegalArgumentException("A root client command must be a literal: " + spec.name());
        }
        return (LiteralArgumentBuilder<CommandSourceStack>) toBuilder(spec);
    }

    private record NeoForgeCommandInvocation(CommandContext<CommandSourceStack> context)
            implements ClientCommandInvocation {
        @Override
        public String word(String name) {
            return StringArgumentType.getString(context, name);
        }

        @Override
        public void sendFeedback(net.minecraft.network.chat.Component message) {
            context.getSource().sendSuccess(() -> message, false);
        }

        @Override
        public void sendError(net.minecraft.network.chat.Component message) {
            context.getSource().sendFailure(message);
        }
    }
}
