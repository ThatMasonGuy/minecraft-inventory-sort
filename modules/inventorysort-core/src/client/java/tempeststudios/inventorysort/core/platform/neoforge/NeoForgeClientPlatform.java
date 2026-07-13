package tempeststudios.inventorysort.core.platform.neoforge;

import com.mojang.blaze3d.platform.InputConstants;
import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.builder.ArgumentBuilder;
import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import com.mojang.brigadier.context.CommandContext;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.resources.Identifier;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RegisterClientCommandsEvent;
import net.neoforged.neoforge.client.event.RegisterGuiLayersEvent;
import net.neoforged.neoforge.client.event.RegisterKeyMappingsEvent;
import net.neoforged.neoforge.common.NeoForge;
import tempeststudios.inventorysort.core.client.InventorySortDrawContexts;
import tempeststudios.inventorysort.core.client.ServerWorldProfileHud;
import tempeststudios.inventorysort.core.platform.ClientCommandInvocation;
import tempeststudios.inventorysort.core.platform.ClientCommandSpec;
import tempeststudios.inventorysort.core.platform.ClientPlatform;
import tempeststudios.inventorysort.core.platform.ClientPlatforms;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Consumer;

public final class NeoForgeClientPlatform implements ClientPlatform {
    private static final Identifier HUD_LAYER_ID = Identifier.fromNamespaceAndPath("inventorysort_core", "world_profile");
    private static final KeyMapping.Category KEY_CATEGORY = new KeyMapping.Category(
            Identifier.fromNamespaceAndPath("inventorysort", "general")
    );

    private final List<KeyMapping> pendingKeyMappings = new ArrayList<>();
    private boolean worldProfileHudEnabled;

    private NeoForgeClientPlatform(IEventBus modEventBus) {
        modEventBus.addListener(RegisterKeyMappingsEvent.class, this::registerKeyMappings);
        modEventBus.addListener(RegisterGuiLayersEvent.class, this::registerGuiLayers);
    }

    public static void install(IEventBus modEventBus) {
        ClientPlatforms.install(new NeoForgeClientPlatform(modEventBus));
    }

    @Override
    public void registerEndClientTick(Consumer<Minecraft> callback) {
        NeoForge.EVENT_BUS.addListener(ClientTickEvent.Post.class,
                event -> callback.accept(Minecraft.getInstance()));
    }

    @Override
    public void registerClientCommand(ClientCommandSpec command) {
        NeoForge.EVENT_BUS.addListener(RegisterClientCommandsEvent.class,
                event -> event.getDispatcher().register(toLiteralBuilder(command)));
    }

    @Override
    public KeyMapping registerKeyBinding(String translationKey, int defaultKeyCode) {
        KeyMapping keyMapping = new KeyMapping(
                translationKey,
                InputConstants.Type.KEYSYM,
                defaultKeyCode,
                KEY_CATEGORY
        );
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

    private void registerKeyMappings(RegisterKeyMappingsEvent event) {
        event.registerCategory(KEY_CATEGORY);
        pendingKeyMappings.forEach(event::register);
    }

    private void registerGuiLayers(RegisterGuiLayersEvent event) {
        if (worldProfileHudEnabled) {
            event.registerAboveAll(HUD_LAYER_ID,
                    (graphics, deltaTracker) -> ServerWorldProfileHud.render(InventorySortDrawContexts.wrap(graphics)));
        }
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
