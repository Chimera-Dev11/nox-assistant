package nox;

import java.io.IOException;
import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Proxy;
import java.nio.file.Files;
import java.nio.file.NoSuchFileException;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.util.Locale;
import java.util.Optional;
import java.util.concurrent.ConcurrentLinkedQueue;

/**
 * Nox's helper inside Minecraft. Nox writes a command in nox/command.txt, and this hands it to Baritone on the game's own thread.
 * It answers in nox/status.json: what it's doing, where you are, and when it's done.
 * It uses files, not a network port, so no website or other computer can talk to it.
 * It only uses Baritone's own names, through reflection, so one jar works on every Minecraft version Baritone's "api" jar works on.
 */
public final class Helper implements net.fabricmc.api.ClientModInitializer {
    private final Path folder;
    private final ConcurrentLinkedQueue<String[]> waiting = new ConcurrentLinkedQueue<>();
    private volatile String id = "", asked = "", result = "ready", doing = "", where = "", facing = "";
    private volatile boolean busy;
    private volatile long sentAt;
    private Object baritone;
    private int quiet, ticks;

    public Helper() {
        this(Path.of("nox"));
    }

    Helper(Path folder) {
        this.folder = folder;
    }

    @Override
    public void onInitializeClient() {
        Thread t = new Thread(this::watch, "nox-helper");
        t.setDaemon(true);
        t.start();
    }

    private void watch() {
        Path command = folder.resolve("command.txt");
        long wrote = 0;
        try {
            Files.createDirectories(folder);
            Files.deleteIfExists(command);                     // left over from the last game
        } catch (IOException e) {
            return;
        }
        while (true) {
            try {
                String[] lines = Files.readString(command).split("\n");
                Files.deleteIfExists(command);
                if (lines.length == 2 && lines[1].length() <= 300) {
                    take(lines[0].trim(), lines[1].trim());
                }
            } catch (NoSuchFileException e) {
                // nothing new
            } catch (IOException e) {
                result = "error: " + e.getMessage();
            }
            if (!waiting.isEmpty() && System.currentTimeMillis() - sentAt > 2500) {     // the game isn't ticking, so you're not in a world
                waiting.clear();
                result = "error: Join a world first";
            }
            long now = System.currentTimeMillis();
            if (now - wrote > 250) {
                wrote = now;
                write();
            }
            try {
                Thread.sleep(100);
            } catch (InterruptedException e) {
                return;
            }
        }
    }

    private void take(String newId, String words) {
        id = newId;
        asked = words;
        result = "waiting";
        busy = false;
        try {
            if (baritone == null) {
                attach();
            }
            sentAt = System.currentTimeMillis();
            waiting.add(new String[]{newId, words});
        } catch (ReflectiveOperationException | LinkageError e) {
            result = "error: I need Baritone's api jar, the one with \"api\" in its name";
        }
    }

    /** Asks Baritone to tell us about every game tick. By the time a command comes, Baritone has started. */
    private void attach() throws ReflectiveOperationException {
        Object found = call(Class.forName("baritone.api.BaritoneAPI").getMethod("getProvider").invoke(null), "getPrimaryBaritone", "baritone.api.IBaritoneProvider");
        Class<?> listener = Class.forName("baritone.api.event.listener.IGameEventListener");
        Object ears = Proxy.newProxyInstance(listener.getClassLoader(), new Class<?>[]{listener}, (me, method, args) -> switch (method.getName()) {
            case "onTick" -> {
                tick();
                yield null;
            }
            case "equals" -> me == args[0];
            case "hashCode" -> System.identityHashCode(me);
            case "toString" -> "Nox";
            default -> null;
        });
        baritone = found;
        Object bus = call(found, "getGameEventHandler", "baritone.api.IBaritone");
        Class.forName("baritone.api.event.listener.IEventBus").getMethod("registerEventListener", listener).invoke(bus, ears);
    }

    /** Calls a method by its name on the public interface, because Baritone's own classes are renamed. */
    private static Object call(Object on, String method, String face) throws ReflectiveOperationException {
        return Class.forName(face).getMethod(method).invoke(on);
    }

    private void tick() {
        try {
            Object context = call(baritone, "getPlayerContext", "baritone.api.IBaritone");
            if (call(context, "player", "baritone.api.utils.IPlayerContext") == null) {
                return;
            }
            String[] next = waiting.poll();
            boolean look = next != null && next[1].equals("nox look");      // only wants to know where you are
            if (next != null && !look) {
                Object commands = call(baritone, "getCommandManager", "baritone.api.IBaritone");
                Object ok = Class.forName("baritone.api.command.manager.ICommandManager").getMethod("execute", String.class).invoke(commands, next[1]);
                boolean good = Boolean.TRUE.equals(ok);
                quiet = 0;
                busy = good;
                result = good ? "doing" : "error: Baritone doesn't know that one";
            }
            if (++ticks % 5 != 0 && !look) {
                return;
            }
            Optional<?> process = (Optional<?>) call(call(baritone, "getPathingControlManager", "baritone.api.IBaritone"), "mostRecentInControl", "baritone.api.pathing.calc.IPathingControlManager");
            boolean active = process.isPresent() && Boolean.TRUE.equals(call(process.get(), "isActive", "baritone.api.process.IBaritoneProcess"));
            doing = active ? String.valueOf(call(process.get(), "displayName", "baritone.api.process.IBaritoneProcess")) : "";
            quiet = active ? 0 : quiet + 5;
            if (busy && quiet >= 40) {                         // two quiet seconds: it stopped by itself
                busy = false;
                result = "done";
            }
            Object feet = call(context, "playerFeet", "baritone.api.utils.IPlayerContext");
            Class<?> spot = feet.getClass();
            Object eyes = call(context, "playerRotations", "baritone.api.utils.IPlayerContext");
            facing = String.valueOf(Class.forName("baritone.api.utils.Rotation").getMethod("getYaw").invoke(eyes));
            where = spot.getField("x").getInt(feet) + " " + spot.getField("y").getInt(feet) + " " + spot.getField("z").getInt(feet);
            if (look) {
                result = "done";
            }
        } catch (InvocationTargetException e) {
            busy = false;
            result = "error: " + e.getCause();
        } catch (ReflectiveOperationException | RuntimeException e) {
            busy = false;
            result = "error: " + e;
        }
    }

    private void write() {
        String text = "{\"id\":" + quote(id) + ",\"asked\":" + quote(asked) + ",\"result\":" + quote(result) + ",\"busy\":" + busy
                + ",\"doing\":" + quote(doing) + ",\"where\":" + quote(where) + ",\"facing\":" + quote(facing) + "}";
        try {
            Path part = folder.resolve("status.part");
            Files.writeString(part, text);
            Files.move(part, folder.resolve("status.json"), StandardCopyOption.REPLACE_EXISTING, StandardCopyOption.ATOMIC_MOVE);
        } catch (IOException e) {
            // try again in a moment
        }
    }

    private static String quote(String s) {
        StringBuilder out = new StringBuilder("\"");
        for (char c : s.substring(0, Math.min(300, s.length())).toCharArray()) {
            if (c == '"' || c == '\\') {
                out.append('\\').append(c);
            } else if (c < ' ') {
                out.append(String.format(Locale.ROOT, "\\u%04x", (int) c));
            } else {
                out.append(c);
            }
        }
        return out.append('"').toString();
    }
}
