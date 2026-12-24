package baritone.api;
public final class BaritoneAPI { public static IBaritoneProvider getProvider() { return () -> new A(); } }
class A implements IBaritone {
  public baritone.api.event.listener.IEventBus getGameEventHandler() { return l -> { try { Class.forName("FakeGame").getDeclaredField("ears").setAccessible(true); var f = Class.forName("FakeGame").getDeclaredField("ears"); f.setAccessible(true); f.set(null, l); } catch (Exception e) { throw new RuntimeException(e); } }; }
  static java.lang.reflect.Field f(String n) { try { var f = Class.forName("FakeGame").getDeclaredField(n); f.setAccessible(true); return f; } catch (Exception e) { throw new RuntimeException(e); } }
  static Object g(String n) { try { return f(n).get(null); } catch (Exception e) { throw new RuntimeException(e); } }
  static void s(String n, Object v) { try { f(n).set(null, v); } catch (Exception e) { throw new RuntimeException(e); } }
  public baritone.api.utils.IPlayerContext getPlayerContext() { return () -> (boolean) g("inWorld") ? "me" : null; }
  public baritone.api.command.manager.ICommandManager getCommandManager() { return c -> { if (c.startsWith("mine")) { s("job", c); s("left", 60); return true; } if (c.equals("stop")) { s("left", 0); return true; } if (c.equals("boom")) throw new IllegalStateException("boom \"quoted\""); return false; }; }
  public baritone.api.pathing.calc.IPathingControlManager getPathingControlManager() { return () -> java.util.Optional.of(new baritone.api.process.IBaritoneProcess() { public boolean isActive() { return (int) g("left") > 0; } public String displayName() { return "Mine " + g("job"); } }); }
}
