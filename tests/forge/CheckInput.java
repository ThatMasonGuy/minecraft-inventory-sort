import com.mojang.blaze3d.platform.InputConstants;
import tempeststudios.inventorysort.compat.core.KeyboardInputCompat;

/** Source-file mode compiles fresh against the exact game's InputConstants. */
final class CheckInput {
    public static void main(String[] args) {
        String type = InputConstants.KEY_RETURN == 257 ? "KEYSYM" : "KEYBOARD";
        if (KeyboardInputCompat.confirmKey() != InputConstants.KEY_RETURN ||
            KeyboardInputCompat.openProfilesKey() != InputConstants.KEY_BACKSPACE ||
            KeyboardInputCompat.rightMouseButton() != InputConstants.MOUSE_BUTTON_RIGHT ||
            !KeyboardInputCompat.keyType().name().equals(type)) {
            throw new AssertionError("Mismatched input codes");
        }
        System.out.printf("%s enter=%s profiles=%s right=%s%n", type,
            KeyboardInputCompat.confirmKey(), KeyboardInputCompat.openProfilesKey(), KeyboardInputCompat.rightMouseButton());
    }
}
