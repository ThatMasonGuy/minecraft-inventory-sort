package tempeststudios.inventorysort.core.client;

import net.minecraft.ChatFormatting;
import net.minecraft.client.Minecraft;
import net.minecraft.network.chat.Component;
import tempeststudios.inventorysort.core.platform.ClientCommandInvocation;
import tempeststudios.inventorysort.core.platform.ClientCommandSpec;

public final class WorldProfileCommands {

    private WorldProfileCommands() {
    }

    public static ClientCommandSpec build() {
        return ClientCommandSpec.literal("world")
                .then(ClientCommandSpec.literal("list")
                        .executes(WorldProfileCommands::listWorldProfiles)
                )
                .then(ClientCommandSpec.literal("use")
                        .then(ClientCommandSpec.word("name")
                                .executes(context -> useWorldProfile(context, context.word("name")))
                        )
                )
                .then(ClientCommandSpec.literal("default")
                        .executes(context -> useWorldProfile(context, "default"))
                )
                .then(ClientCommandSpec.literal("current")
                        .executes(WorldProfileCommands::currentWorldProfile)
                );
    }

    private static int listWorldProfiles(ClientCommandInvocation context) {
        String serverKey = currentServerKeyOrError(context);
        if (serverKey == null) {
            return 0;
        }

        ServerWorldProfileManager manager = ServerWorldProfileManager.getInstance();
        String active = manager.getActiveProfile(serverKey);
        context.sendFeedback(Component.literal("Tracked worlds for " + serverKey + ":").withStyle(ChatFormatting.AQUA));
        for (String profile : manager.getProfiles(serverKey)) {
            ChatFormatting style = profile.equals(active) ? ChatFormatting.GREEN : ChatFormatting.GRAY;
            String prefix = profile.equals(active) ? "* " : "  ";
            context.sendFeedback(Component.literal(prefix + manager.displayName(profile)).withStyle(style));
        }
        return 1;
    }

    private static int currentWorldProfile(ClientCommandInvocation context) {
        String serverKey = currentServerKeyOrError(context);
        if (serverKey == null) {
            return 0;
        }

        String active = ServerWorldProfileManager.getInstance().getActiveProfile(serverKey);
        context.sendFeedback(Component.literal("Current tracked world: " + active).withStyle(ChatFormatting.GREEN));
        context.sendFeedback(Component.literal("Namespace: " + TrackingNamespace.current(Minecraft.getInstance())).withStyle(ChatFormatting.GRAY));
        return 1;
    }

    private static int useWorldProfile(ClientCommandInvocation context, String profileName) {
        String serverKey = currentServerKeyOrError(context);
        if (serverKey == null) {
            return 0;
        }

        ServerWorldProfileManager manager = ServerWorldProfileManager.getInstance();
        manager.setActiveProfile(serverKey, profileName);
        manager.confirmActiveProfile(serverKey);
        String active = manager.getActiveProfile(serverKey);
        context.sendFeedback(Component.literal("Tracking server world: " + active).withStyle(ChatFormatting.GREEN));
        context.sendFeedback(Component.literal("Namespace: " + TrackingNamespace.current(Minecraft.getInstance())).withStyle(ChatFormatting.GRAY));
        return 1;
    }

    private static String currentServerKeyOrError(ClientCommandInvocation context) {
        String serverKey = TrackingNamespace.currentServerKey(Minecraft.getInstance());
        if (serverKey == null) {
            context.sendError(Component.literal("Server world profiles are only available on multiplayer servers."));
            return null;
        }
        return serverKey;
    }
}
