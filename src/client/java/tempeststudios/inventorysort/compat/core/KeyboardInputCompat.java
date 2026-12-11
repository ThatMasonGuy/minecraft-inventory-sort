package tempeststudios.inventorysort.compat.core;

import com.mojang.blaze3d.platform.InputConstants;
import org.lwjgl.glfw.GLFW;

/** GLFW-backed keyboard mapping for Minecraft 1.x. */
public final class KeyboardInputCompat {
    private KeyboardInputCompat() {}

    public static InputConstants.Type keyType() {
        return InputConstants.Type.KEYSYM;
    }

    public static int confirmKey() {
        return GLFW.GLFW_KEY_ENTER;
    }

    public static int openProfilesKey() {
        return GLFW.GLFW_KEY_BACKSPACE;
    }
}
