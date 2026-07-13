package tempeststudios.inventorysort.catalogue.client;

import tempeststudios.inventorysort.core.InventorySortCore;

import net.minecraft.ChatFormatting;
import net.minecraft.client.Minecraft;
import net.minecraft.network.chat.Component;
import tempeststudios.inventorysort.compat.core.MinecraftApiCompat;
import tempeststudios.inventorysort.core.platform.ClientCommandInvocation;
import tempeststudios.inventorysort.core.platform.ClientCommandSpec;

public final class InventoryCatalogueCommands {

    private InventoryCatalogueCommands() {
    }

    public static ClientCommandSpec build() {
        return ClientCommandSpec.literal("inventorycatalogue")
                .then(ClientCommandSpec.literal("start")
                        .executes(context -> startCatalog(context, false))
                        .then(ClientCommandSpec.literal("includeInventory")
                                .executes(context -> startCatalog(context, true))
                        )
                )
                .then(ClientCommandSpec.literal("stop")
                        .executes(InventoryCatalogueCommands::stopCatalog)
                )
                .then(ClientCommandSpec.literal("status")
                        .executes(InventoryCatalogueCommands::catalogStatus)
                )
                .then(ClientCommandSpec.literal("report")
                        .executes(InventoryCatalogueCommands::catalogReport)
                )
                .then(ClientCommandSpec.literal("reports")
                        .executes(InventoryCatalogueCommands::openReports)
                )
                .then(ClientCommandSpec.literal("clear")
                        .executes(InventoryCatalogueCommands::clearCatalog)
                );
    }

    private static int startCatalog(ClientCommandInvocation context, boolean includeInventory) {
        if (CatalogSession.isActive()) {
            context.sendError(Component.literal("A catalog session is already active! Use /inventorycatalogue stop to end it."));
            return 0;
        }

        CatalogSession.start(includeInventory);

        context.sendFeedback(Component.literal("=".repeat(50)).withStyle(ChatFormatting.GREEN));
        context.sendFeedback(Component.literal("Catalog session started!").withStyle(ChatFormatting.GREEN, ChatFormatting.BOLD));
        context.sendFeedback(Component.literal("=".repeat(50)).withStyle(ChatFormatting.GREEN));
        context.sendFeedback(Component.empty());
        context.sendFeedback(Component.literal("World: " + CatalogSession.getActive().getNamespace()).withStyle(ChatFormatting.GRAY));
        context.sendFeedback(Component.literal("Open containers to catalog their contents.").withStyle(ChatFormatting.GRAY));
        context.sendFeedback(Component.literal(String.format("Include inventory: %s", includeInventory ? "Yes" : "No")).withStyle(ChatFormatting.GRAY));
        context.sendFeedback(Component.literal("Existing catalogue for this world is kept - use /inventorycatalogue clear to reset.").withStyle(ChatFormatting.GRAY));
        context.sendFeedback(Component.empty());
        context.sendFeedback(Component.literal("Use /inventorycatalogue stop when done.").withStyle(ChatFormatting.YELLOW));

        tempeststudios.inventorysort.core.InventorySortCore.LOGGER.info("Catalog session started (includeInventory: {})", includeInventory);
        return 1;
    }

    private static int stopCatalog(ClientCommandInvocation context) {
        if (!CatalogSession.isActive()) {
            context.sendError(Component.literal("No active catalog session! Use /inventorycatalogue start to begin."));
            return 0;
        }

        CatalogSession.StopResult result = CatalogSession.stop();

        for (Component line : result.report()) {
            context.sendFeedback(line);
        }
        if (result.reportId() != null) {
            openReports(context, result.reportId());
        }

        tempeststudios.inventorysort.core.InventorySortCore.LOGGER.info("Catalog session stopped and report generated");
        return 1;
    }

    private static int catalogStatus(ClientCommandInvocation context) {
        if (!CatalogSession.isActive()) {
            context.sendFeedback(Component.literal("No active catalog session.").withStyle(ChatFormatting.GRAY));
            return 0;
        }

        CatalogSession session = CatalogSession.getActive();
        if (session.shouldIncludeInventory()) {
            session.recordCurrentPlayerInventory();
        }

        context.sendFeedback(Component.literal("=".repeat(40)).withStyle(ChatFormatting.AQUA));
        context.sendFeedback(Component.literal("Catalog Session Status").withStyle(ChatFormatting.AQUA, ChatFormatting.BOLD));
        context.sendFeedback(Component.literal("=".repeat(40)).withStyle(ChatFormatting.AQUA));
        context.sendFeedback(Component.empty());
        context.sendFeedback(Component.literal("World: " + session.getNamespace()).withStyle(ChatFormatting.GRAY));
        context.sendFeedback(Component.literal(String.format("Locations catalogued: %d", session.getLocationCount())).withStyle(ChatFormatting.WHITE));
        context.sendFeedback(Component.literal(String.format("Unique items: %d", session.getUniqueItems())).withStyle(ChatFormatting.WHITE));
        context.sendFeedback(Component.literal(String.format("Total items: %,d", session.getTotalItems())).withStyle(ChatFormatting.WHITE));
        context.sendFeedback(Component.empty());
        context.sendFeedback(Component.literal("Use /inventorycatalogue stop to finish.").withStyle(ChatFormatting.GRAY));

        return 1;
    }

    private static int catalogReport(ClientCommandInvocation context) {
        if (!CatalogSession.isActive()) {
            return openReports(context);
        }

        CatalogSession session = CatalogSession.getActive();
        if (session.shouldIncludeInventory()) {
            session.recordCurrentPlayerInventory();
        }
        for (Component line : CatalogSession.getActive().buildReport(false)) {
            context.sendFeedback(line);
        }
        return 1;
    }

    private static int openReports(ClientCommandInvocation context) {
        return openReports(context, null);
    }

    private static int openReports(ClientCommandInvocation context, String reportId) {
        Minecraft client = Minecraft.getInstance();
        if (client == null) {
            context.sendError(Component.literal("Minecraft client is not ready yet."));
            return 0;
        }
        client.execute(() -> MinecraftApiCompat.setScreen(client, new CatalogReportBrowserScreen(null, reportId)));
        return 1;
    }

    private static int clearCatalog(ClientCommandInvocation context) {
        if (CatalogSession.isActive()) {
            context.sendError(Component.literal("Stop the active session before clearing (use /inventorycatalogue stop)."));
            return 0;
        }

        CatalogStore.getInstance().reloadForCurrentNamespace();
        int cleared = CatalogStore.getInstance().locationCount();
        CatalogStore.getInstance().clear();
        context.sendFeedback(Component.literal(String.format("Cleared catalogue for this world (%d locations removed).", cleared)).withStyle(ChatFormatting.GREEN));
        return 1;
    }
}
