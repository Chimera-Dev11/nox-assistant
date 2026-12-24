package baritone.api.utils;
public interface IPlayerContext { Object player(); default BetterBlockPos playerFeet() { return new BetterBlockPos(); } }
