package tempeststudios.inventorysort.core.platform.forge;

import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.builder.ArgumentBuilder;
import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import com.mojang.brigadier.context.CommandContext;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.commands.CommandSourceStack;
import net.minecraftforge.client.event.RegisterKeyMappingsEvent;
import tempeststudios.inventorysort.core.platform.ClientCommandInvocation;
import tempeststudios.inventorysort.core.platform.ClientCommandSpec;
import tempeststudios.inventorysort.core.platform.ClientPlatform;
import tempeststudios.inventorysort.core.platform.ClientPlatforms;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Consumer;

public final class ForgeClientPlatform implements ClientPlatform {
    // FML may construct a feature before Core, even with AFTER in mods.toml.
    private static final List<Runnable> waiting = new ArrayList<>();
    private static boolean ready;
    private static boolean worldProfileHudEnabled;

    private final List<KeyMapping> pendingKeyMappings = new ArrayList<>();

    private ForgeClientPlatform() {
        ForgeClientEvents.keys(this::registerKeyMappings);
        ForgeHud.install();
    }

    public static synchronized void install() {
        ClientPlatforms.install(new ForgeClientPlatform());
        tempeststudios.inventorysort.core.client.InventorySortCoreClient.initializeClient();
        ready = true;
        waiting.forEach(Runnable::run);
        waiting.clear();
    }

    public static synchronized void whenReady(Runnable initializer) {
        if (ready) initializer.run();
        else waiting.add(initializer);
    }

    public static void drawProfile(tempeststudios.inventorysort.core.client.InventorySortDrawContext context) {
        if (worldProfileHudEnabled) {
            tempeststudios.inventorysort.core.client.ServerWorldProfileHud.render(context);
        }
    }

    @Override
    public void registerEndClientTick(Consumer<Minecraft> callback) {
        ForgeClientEvents.tick(callback);
    }

    @Override
    public void registerClientCommand(ClientCommandSpec command) {
        ForgeClientEvents.commands(
                event -> event.getDispatcher().register(toLiteralBuilder(command)));
    }

    @Override
    public KeyMapping registerKeyBinding(String translationKey, int defaultKeyCode) {
        KeyMapping keyMapping = ForgeKeys.key(translationKey, defaultKeyCode);
        pendingKeyMappings.add(keyMapping);
        return keyMapping;
    }

    @Override
    public void registerWorldProfileHud() {
        worldProfileHudEnabled = true;
    }

    @Override
    public String modVersion(String modId) {
        return ForgeVersions.version(modId);
    }

    private void registerKeyMappings(RegisterKeyMappingsEvent event) {
        pendingKeyMappings.forEach(event::register);
    }

    private static ArgumentBuilder<CommandSourceStack, ?> toBuilder(ClientCommandSpec spec) {
        ArgumentBuilder<CommandSourceStack, ?> builder = switch (spec.kind()) {
            case LITERAL -> LiteralArgumentBuilder.literal(spec.name());
            case WORD_ARGUMENT -> com.mojang.brigadier.builder.RequiredArgumentBuilder.argument(
                    spec.name(), StringArgumentType.word());
        };
        if (spec.executable()) {
            builder.executes(context -> spec.execute(new ForgeCommandInvocation(context)));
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

    private record ForgeCommandInvocation(CommandContext<CommandSourceStack> context)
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
