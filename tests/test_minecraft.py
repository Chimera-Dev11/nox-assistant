"""Nox plays in the practice world: he hears a sentence, asks, and types. The pretend game runs what he typed, and we look at what's there."""
import json, re, time
import pytest
import builds as B
import nox
import practice as P
from test_nox import sandbox, APPS     # noqa: F401  the same empty Nox folder for every test


class Game:
    """Minecraft, as far as Nox can tell: a folder, a log, a chat box, and the helper mod."""
    def __init__(self, folder, monkeypatch, cheats=True, seed=None):
        import nbtlib
        self.folder, self.world, self.at, self.yaw = folder, P.World(seed or 1, flat=seed is None), (5, 64, 5), 0.0
        self.save, self.typed, self.told, self.late, self.menu = folder / "saves/Base", [], [], [], False
        self.save.mkdir(parents=True)
        nbtlib.File({"Data": nbtlib.Compound({"allowCommands": nbtlib.Byte(int(cheats)), "LevelName": nbtlib.String("Base")})}, gzipped=True).save(self.save / "level.dat")
        (self.save / "session.lock").write_text("x")
        (folder / "logs").mkdir()
        (folder / "nox").mkdir()
        self.log("Loading Minecraft 1.21.8 with Fabric Loader 0.17.2")
        self.status("ready")
        monkeypatch.setattr(nox, "VANILLA", folder)
        monkeypatch.setattr(nox, "game_folder", lambda: folder)
        monkeypatch.setattr(nox, "minecraft_pid", lambda: 7)
        monkeypatch.setattr(nox, "has_baritone", lambda g: True)
        monkeypatch.setattr(nox, "pause", lambda s: self.tick())
        monkeypatch.setattr(nox, "Keyboard", lambda pid: self)

    def log(self, line):
        with open(self.folder / "logs/latest.log", "a") as f:
            f.write(line + "\n")

    def status(self, result, key="", asked=""):
        (self.folder / "nox/status.json").write_text(json.dumps({"id": key, "asked": asked, "result": result, "busy": result == "doing", "doing": "", "where": " ".join(map(str, self.at)), "facing": str(self.yaw)}))

    def tick(self):
        box = self.folder / "nox/command.txt"
        if box.exists():
            key, words = box.read_text().split("\n")
            box.unlink()
            self.told.append(words)
            self.status("done" if words == "nox look" else "doing", key, words)
        due, self.late = self.late, []
        for name in due:
            self.function(name)

    def chat(self, line):
        self.typed.append(line)
        if line.startswith("/function ") and not self.menu:
            self.function(line.split()[1])

    def function(self, name):
        for line in (self.save / "datapacks/nox/data/nox/function" / f"{name.removeprefix('nox:')}.mcfunction").read_text().splitlines():
            w = line.split()
            if w[0] == "schedule":
                assert w[1] == "function" and re.fullmatch(r"\d+s", w[3])
                self.late.append(w[2])
            elif w[0] == "function":
                self.function(w[1])
            elif w[0] == "forceload":
                assert w[1] in ("add", "remove") and len(w) == 6
            elif w[0] == "tellraw":
                self.log("[CHAT] " + json.loads(line.split(" ", 2)[2])["text"])
            else:
                self.world.run(line)


@pytest.fixture
def game(tmp_path, monkeypatch, sandbox):
    return Game(tmp_path / "play", monkeypatch)


SAID = {"house": ["make a little house", "build me a house", "can you build a big spruce house for me", "make a little house right here", "build a home in minecraft"], "castle": ["make a castle", "build a huge castle in front of me", "create a stone castle"], "lighthouse": ["build a lighthouse"],
        "treehouse": ["make me a tree house"], "greenhouse": ["build a green house"], "tower": ["put up a tower", "build a tall watch tower"], "barn": ["build a barn"], "farm": ["make a farm", "make a wheat farm"], "animal pen": ["make a pen for my cows", "build an animal pen"],
        "pool": ["make a swimming pool"], "fountain": ["build a fountain"], "garden": ["make a garden", "make a flower garden"], "bridge": ["build a bridge", "make a bridge 20 blocks long"], "wall": ["build a wall"], "pyramid": ["make a pyramid"], "well": ["build a well"],
        "staircase": ["build some stairs", "make a staircase"], "mine": ["make a mineshaft"], "nether portal": ["make a nether portal"], "shop": ["build a shop"], "statue": ["make a statue"], "arena": ["build an arena"]}


@pytest.mark.parametrize("kind, said", [(k, s) for k, l in SAID.items() for s in l])
def test_say_it_and_its_there(game, kind, said):
    asked = nox.handle(said)
    assert asked.startswith("Build a") and kind in asked and not game.typed                # nothing before the yes
    assert nox.handle("yes").endswith("is ready") and game.typed[0] == "/reload"
    last = nox.BUILD.book()["built"][-1]
    blocks = B.turn(B.plan(last["want"]), tuple(last["at"]), last["yaw"])
    assert last["want"]["kind"] == kind and all(game.world.at(*k) == b for k, b in blocks.items())


def test_take_it_down(game):
    nox.handle("make a castle")
    nox.handle("yes")
    assert nox.handle("take down the castle") == "Take down the castle?" and nox.handle("yes") == "The castle is gone"
    assert not any(P.name(b) in ("stone_bricks", "stone_brick_stairs", "ladder") for b in game.world.b.values())
    with pytest.raises(nox.NoxError, match="don't remember"):
        nox.handle("undo the last build")


@pytest.mark.parametrize("said, end", [("make a road to 90 40", (90, 40)), ("make a roadway to 60, 70, minus 30", (60, -30)), ("build a path 50 blocks long", (5, 55)), ("make a road to my house", (120, 5))])
def test_roads(tmp_path, monkeypatch, sandbox, said, end):
    g = Game(tmp_path / "play", monkeypatch, seed=4)
    nox.BUILD.note(places={"house": {"at": [120, 70, 5], "world": "Base"}})
    assert nox.handle(said).startswith("Make a road") and "road is ready" in nox.handle("yes")
    x, z = end
    assert P.name(g.world.at(x, g.world.top(x, z) - 1, z)) in ("dirt_path", "oak_planks")


def test_a_very_long_road(game):
    nox.handle("make a road to 900 5")
    assert "it takes about" in nox.handle("yes")
    for _ in range(40):
        game.tick()
    assert P.name(game.world.at(900, 63, 5)) == "dirt_path" and not game.late


def test_places(game):
    assert nox.handle("remember this place as my secret base").startswith("Got it, this is secret base")
    game.at = (300, 70, 300)
    assert nox.handle("make a road to my secret base") == "Make a road to your secret base?"
    nox.handle("no")
    assert nox.handle("go to my secret base") == "Going to secret base" and game.told[-1] == "goto 5 64 5"
    with pytest.raises(nox.NoxError, match="don't know where"):
        nox.handle("make a road to grandma")


def test_without_cheats_he_builds_by_hand(tmp_path, monkeypatch, sandbox):
    g = Game(tmp_path / "play", monkeypatch, cheats=False)
    nox.handle("build a little house")
    assert "Cheats are off" in nox.PENDING.now["body"] and "oak planks" in nox.PENDING.now["body"]
    assert "I'm building the little oak house" in nox.handle("yes") and not g.typed
    assert re.fullmatch(r"build nox-build\.schem -?\d+ -?\d+ -?\d+", g.told[-1]) and (g.folder / "schematics/nox-build.schem").exists()
    with pytest.raises(nox.NoxError, match="turn on cheats"):
        nox.handle("make a road to 100 100")


def test_turn_on_cheats(tmp_path, monkeypatch, sandbox):
    g = Game(tmp_path / "play", monkeypatch, cheats=False)
    with pytest.raises(nox.NoxError, match="Close Minecraft"):
        nox.handle("turn on cheats in my world")
    monkeypatch.setattr(nox, "minecraft_pid", lambda: None)
    monkeypatch.setattr(nox.LAUNCHERS, "games", lambda only="": [nox.Game("minecraft", "a", "a", g.folder, "1.21.8", "", 0)])
    assert not nox.BUILD.cheats(g.save) and nox.handle("turn on cheats in my world") == "Turn on cheats in “Base”?" and nox.handle("yes") == "Cheats are on in Base" and nox.BUILD.cheats(g.save)


def test_a_menu_is_open(game):
    game.menu = True
    nox.handle("make a well")
    with pytest.raises(nox.NoxError, match="Close any menu"):
        nox.handle("yes")
    assert not nox.BUILD.book()["built"]


def test_never_on_somebody_elses_server(game):
    game.log("Connecting to play.example.net, 25565")
    with pytest.raises(nox.NoxError, match="don't build on play.example.net"):
        nox.handle("make a house")


def test_no_helper_mod(game):
    (game.folder / "nox/status.json").unlink()
    with pytest.raises(nox.NoxError, match="helper mod"):
        nox.handle("make a house")


@pytest.mark.parametrize("said", ["make a study mode", "make a list", "make a new world", "make me a sandwich", "build a widget", "make a playlist", "go to youtube", "make a timer for 10 minutes", "delete the csv", "create a folder"])
def test_other_makes_are_left_alone(game, said):
    assert nox.BUILD.talk(said) is None


def test_not_in_the_game(monkeypatch, sandbox):
    monkeypatch.setattr(nox, "minecraft_pid", lambda: None)
    assert nox.BUILD.talk("make a house") is None
    with pytest.raises(nox.NoxError, match="Open Minecraft"):
        nox.BUILD.talk("make a house in minecraft")
    assert "lighthouse" in nox.handle("what can you build in Minecraft?")
