package tempeststudios.inventorysort.compat.core;

import com.mojang.blaze3d.platform.InputConstants;
import net.minecraft.client.Minecraft;

import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Method;

/** 26.x keeps named classes, and changes from GLFW to SDL in stable 26.3. */
public final class KeyboardInputCompat {
    private static final Method SDL_IS_KEY_DOWN = findKeyDown(int.class);
    private static final Method GLFW_IS_KEY_DOWN = findKeyDown(long.class, int.class);

    private KeyboardInputCompat() {}

    public static InputConstants.Type keyType() {
        // SDL uses keyboard scancodes rather than GLFW key symbols.
        return InputConstants.Type.valueOf(SDL_IS_KEY_DOWN == null ? "KEYSYM" : "KEYBOARD");
    }

    public static int confirmKey() {
        return InputConstants.KEY_RETURN;
    }

    public static int openProfilesKey() {
        return InputConstants.KEY_BACKSPACE;
    }

    public static boolean controlDown(Minecraft client) {
        return isKeyDown(client, InputConstants.KEY_LCONTROL) || isKeyDown(client, InputConstants.KEY_RCONTROL);
    }

    public static boolean shiftDown(Minecraft client) {
        return isKeyDown(client, InputConstants.KEY_LSHIFT) || isKeyDown(client, InputConstants.KEY_RSHIFT);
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
