package tempeststudios.inventorysort.compat.core;

import com.mojang.blaze3d.platform.InputConstants;
import net.minecraft.client.Minecraft;

import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Method;

/** 26.x keeps named classes, and changes from GLFW to SDL in stable 26.3. */
public final class KeyboardInputCompat {
    private static final Method SDL_IS_KEY_DOWN = findKeyDown(int.class);
    private static final Method GLFW_IS_KEY_DOWN = findKeyDown(long.class, int.class);

    // javac otherwise inlines the anchor's GLFW or SDL values into every game.
    private static final int KEY_RETURN = code("KEY_RETURN");
    private static final int KEY_BACKSPACE = code("KEY_BACKSPACE");
    private static final int KEY_LCONTROL = code("KEY_LCONTROL");
    private static final int KEY_RCONTROL = code("KEY_RCONTROL");
    private static final int KEY_LSHIFT = code("KEY_LSHIFT");
    private static final int KEY_RSHIFT = code("KEY_RSHIFT");
    private static final int MOUSE_BUTTON_RIGHT = code("MOUSE_BUTTON_RIGHT");

    private KeyboardInputCompat() {}

    private static int code(String name) {
        try {
            return InputConstants.class.getField(name).getInt(null);
        } catch (ReflectiveOperationException e) {
            throw new IllegalStateException("Missing Minecraft input code " + name, e);
        }
    }

    public static int rightMouseButton() {
        return MOUSE_BUTTON_RIGHT;
    }

    public static InputConstants.Type keyType() {
        // SDL uses keyboard scancodes rather than GLFW key symbols.
        return InputConstants.Type.valueOf(SDL_IS_KEY_DOWN == null ? "KEYSYM" : "KEYBOARD");
    }

    public static int confirmKey() {
        return KEY_RETURN;
    }

    public static int openProfilesKey() {
        return KEY_BACKSPACE;
    }

    public static boolean controlDown(Minecraft client) {
        return isKeyDown(client, KEY_LCONTROL) || isKeyDown(client, KEY_RCONTROL);
    }

    public static boolean shiftDown(Minecraft client) {
        return isKeyDown(client, KEY_LSHIFT) || isKeyDown(client, KEY_RSHIFT);
    }

    private static boolean isKeyDown(Minecraft client, int key) {
        if (client == null) {
            return false;
        }
        try {
            if (SDL_IS_KEY_DOWN != null) {
                return (Boolean) SDL_IS_KEY_DOWN.invoke(null, key);
            }
            if (GLFW_IS_KEY_DOWN != null) {
                return (Boolean) GLFW_IS_KEY_DOWN.invoke(null, MinecraftApiCompat.windowHandle(client), key);
            }
        } catch (IllegalAccessException | InvocationTargetException e) {
            throw new IllegalStateException("Cannot query Minecraft keyboard state", e);
        }
        throw new IllegalStateException("No compatible Minecraft keyboard state method");
    }

    private static Method findKeyDown(Class<?>... parameterTypes) {
        try {
            return InputConstants.class.getMethod("isKeyDown", parameterTypes);
        } catch (NoSuchMethodException e) {
            return null;
        }
    }
}
