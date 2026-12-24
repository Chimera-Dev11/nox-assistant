package net.fabricmc.api;

/** Only so the helper compiles without Fabric. It isn't put in the jar: the real one comes with Fabric Loader. */
public interface ClientModInitializer {
    void onInitializeClient();
}
