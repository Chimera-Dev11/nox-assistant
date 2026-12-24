"""The Minecraft helper, run for real in Java against a pretend Baritone that has the real one's names."""
import json, shutil, subprocess, time
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
pytestmark = pytest.mark.skipif(not shutil.which("javac"), reason="needs Java")


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    out = tmp_path_factory.mktemp("java")
    test = ROOT / "mod/test"
    subprocess.run(["javac", "-sourcepath", f"{test}:{ROOT / 'mod/stub'}", "-d", str(out), str(test / "FakeGame.java"), str(test / "baritone/api/BaritoneAPI.java"),
                    *map(str, test.glob("baritone/api/*/*.java")), *map(str, test.glob("baritone/api/*/*/*.java"))], check=True, capture_output=True)
    return out


def play(built, tmp_path, kind="world"):
    box = tmp_path / "nox"
    return box, subprocess.Popen(["java", "-cp", f"{built}:{ROOT / 'nox-helper.jar'}", "FakeGame", str(box), kind], stdout=subprocess.DEVNULL)


def send(box, key, words):
    part = box / "command.part"
    part.write_text(f"{key}\n{words}")
    part.rename(box / "command.txt")


def until(box, good, seconds=12):
    end, said = time.time() + seconds, None
    while time.time() < end:
        try:
            said = json.loads((box / "status.json").read_text())
            if good(said):
                return said
        except (OSError, ValueError):
            pass
        time.sleep(.05)
    raise AssertionError(f"never happened: {said}")


def test_it_works_says_what_and_says_done(built, tmp_path):
    box, game = play(built, tmp_path)
    try:
        until(box, lambda s: s["result"] == "ready")
        send(box, "a1", "mine diamond_ore")
        s = until(box, lambda s: s["busy"] and s["doing"])
        assert s["id"] == "a1" and s["doing"] == "Mine mine diamond_ore" and s["where"] == "10 -58 7"
        assert until(box, lambda s: s["result"] == "done")["id"] == "a1"
        send(box, "look1", "nox look")
        assert until(box, lambda s: s["id"] == "look1" and s["result"] == "done")["facing"] == "-91.5"
        send(box, "a2", "dance")
        assert "doesn't know" in until(box, lambda s: s["id"] == "a2" and s["result"].startswith("error"))["result"]
        send(box, "a3", "boom")
        assert 'boom "quoted"' in until(box, lambda s: s["id"] == "a3" and s["result"].startswith("error"))["result"]
        send(box, "a4", "mine coal_ore")
        until(box, lambda s: s["id"] == "a4" and s["busy"])
    finally:
        game.kill()


@pytest.mark.parametrize("kind", ["menu", "frozen"])
def test_not_in_a_world(built, tmp_path, kind):
    box, game = play(built, tmp_path, kind)
    try:
        until(box, lambda s: s["result"] == "ready")
        send(box, "b1", "mine diamond_ore")
        assert "Join a world" in until(box, lambda s: s["result"].startswith("error"))["result"]
    finally:
        game.kill()


def test_no_baritone(built, tmp_path):
    box = tmp_path / "nox"
    code = tmp_path / "Alone.java"
    code.write_text('public class Alone { public static void main(String[] a) throws Exception { var c = Class.forName("nox.Helper").getDeclaredConstructor(java.nio.file.Path.class); c.setAccessible(true); ((net.fabricmc.api.ClientModInitializer) c.newInstance(java.nio.file.Path.of(a[0]))).onInitializeClient(); Thread.sleep(20000); } }')
    subprocess.run(["javac", "-sourcepath", str(ROOT / "mod/stub"), "-d", str(tmp_path / "o"), str(code)], check=True, capture_output=True)
    game = subprocess.Popen(["java", "-cp", f"{tmp_path / 'o'}:{ROOT / 'nox-helper.jar'}", "Alone", str(box)])
    try:
        until(box, lambda s: s["result"] == "ready")
        send(box, "c1", "stop")
        assert "api jar" in until(box, lambda s: s["result"].startswith("error"))["result"]
    finally:
        game.kill()


# ---- Nox and the helper together
def test_nox_talks_to_the_helper(built, tmp_path, monkeypatch):
    import sys
    sys.path.insert(0, str(ROOT))
    import nox
    monkeypatch.setattr(nox, "SETTINGS", tmp_path / "set.json")
    monkeypatch.setattr(nox, "game_folder", lambda: tmp_path)
    monkeypatch.setattr(nox, "minecraft_pid", lambda: 1)
    monkeypatch.setattr(nox, "has_baritone", lambda game: True)
    monkeypatch.setattr(nox, "Keyboard", lambda pid: pytest.fail("it shouldn't type"))
    monkeypatch.setitem(nox.AUTOPILOT, "active", False)
    assert nox.helper_says(tmp_path) is None
    box, game = play(built, tmp_path)
    try:
        until(box, lambda s: s["result"] == "ready")
        assert nox.autopilot("mine diamonds") == "Autopilot: mine diamonds" and nox.autopilot_running()
        time.sleep(1)
        assert "I'm on it: Mine mine" in nox.minecraft_news(tmp_path) and "10 -58 7" in nox.minecraft_news(tmp_path)
        until(box, lambda s: s["result"] == "done")
        assert not nox.autopilot_running() and nox.minecraft_news(tmp_path).startswith("Done")
        with pytest.raises(nox.NoxError, match="doesn't know"):
            nox.autopilot("#dance")
        (tmp_path / "logs").mkdir()
        (tmp_path / "logs/latest.log").write_text("Connecting to play.example.net, 25565\n")
        with pytest.raises(nox.NoxError, match="locked on play.example.net"):
            nox.autopilot("mine diamonds")
    finally:
        game.kill()
