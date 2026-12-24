package baritone.api;
public interface IBaritone { baritone.api.event.listener.IEventBus getGameEventHandler(); baritone.api.utils.IPlayerContext getPlayerContext(); baritone.api.command.manager.ICommandManager getCommandManager(); baritone.api.pathing.calc.IPathingControlManager getPathingControlManager(); }
