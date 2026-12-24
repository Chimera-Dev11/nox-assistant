import java.nio.file.*;
import java.util.*;

/** A pretend Baritone with the real one's names, ticking 20 times a second. Used by tests/test_mod.py. */
public class FakeGame {
    static volatile boolean inWorld = true;
    static volatile int left = 0;
    static volatile String job = "";
    static baritone.api.event.listener.IGameEventListener ears;

    public static void main(String[] args) throws Exception {
        inWorld = !args[1].equals("menu");
        var make = Class.forName("nox.Helper").getDeclaredConstructor(Path.class);
        make.setAccessible(true);
        ((net.fabricmc.api.ClientModInitializer) make.newInstance(Path.of(args[0]))).onInitializeClient();
        long end = System.currentTimeMillis() + 60000;
        while (System.currentTimeMillis() < end) {
            if (left > 0) left--;
            if (ears != null && !args[1].equals("frozen")) ears.onTick(null);
            Thread.sleep(50);
        }
    }
}
