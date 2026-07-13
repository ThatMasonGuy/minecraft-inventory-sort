package tempeststudios.inventorysort.sort.client;

import org.slf4j.Logger;
import tempeststudios.inventorysort.core.InventorySortCore;

public final class InventorySortClient {
	public static final String MOD_ID = InventorySortCore.MOD_ID;
	public static final Logger LOGGER = InventorySortCore.LOGGER;

	private InventorySortClient() {
	}

	public static void initializeClient() {
		LOGGER.info("Initializing Inventory Sort Mod");
		LOGGER.info("Sort button will render on all container screens");
		LOGGER.info("Click handling via mixins");
	}
}
