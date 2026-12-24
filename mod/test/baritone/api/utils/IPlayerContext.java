package baritone.api.utils;
public interface IPlayerContext { Object player(); default Rotation playerRotations() { return new Rotation(); } default BetterBlockPos playerFeet() { return new BetterBlockPos(); } }
