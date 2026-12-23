package tempeststudios.inventorysort.core.platform;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Objects;
import java.util.function.ToIntFunction;

public final class ClientCommandSpec {
    public enum Kind {
        LITERAL,
        WORD_ARGUMENT
    }

    private final Kind kind;
    private final String name;
    private final List<ClientCommandSpec> children = new ArrayList<>();
    private ToIntFunction<ClientCommandInvocation> handler;

    private ClientCommandSpec(Kind kind, String name) {
        this.kind = kind;
        this.name = Objects.requireNonNull(name, "name");
    }

    public static ClientCommandSpec literal(String name) {
        return new ClientCommandSpec(Kind.LITERAL, name);
    }

    public static ClientCommandSpec word(String name) {
        return new ClientCommandSpec(Kind.WORD_ARGUMENT, name);
    }

    public ClientCommandSpec then(ClientCommandSpec child) {
        children.add(Objects.requireNonNull(child, "child"));
        return this;
    }

    public ClientCommandSpec executes(ToIntFunction<ClientCommandInvocation> command) {
        handler = Objects.requireNonNull(command, "command");
        return this;
    }

    public Kind kind() {
        return kind;
    }

    public String name() {
        return name;
    }

    public List<ClientCommandSpec> children() {
        return Collections.unmodifiableList(children);
    }

    public boolean executable() {
        return handler != null;
    }

    public int execute(ClientCommandInvocation invocation) {
        if (handler == null) {
            throw new IllegalStateException("Command node is not executable: " + name);
        }
        return handler.applyAsInt(invocation);
    }
}
