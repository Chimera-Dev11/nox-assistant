"""What went wrong on the first real day, in the words that were really heard."""
import pytest
import mac, nox


@pytest.fixture
def m(monkeypatch):
    return mac.Mac(monkeypatch.setattr)


def his_mac(monkeypatch, tmp_path):
    names = ("Claude", "Claude Duet", "Safari", "Chess", "Phone", "GarageBand", "iMovie", "Notes", "Discord")
    apps, ran = {n: f"/Applications/{n}.app" for n in names}, []
    monkeypatch.setattr(nox, "installed_apps", lambda: apps)
    monkeypatch.setattr(nox, "run", lambda c, **k: ran.append(c) or "")
    return apps, ran


@pytest.mark.parametrize("said, app", [("Open Cloud.", "Claude"), ("I said open cloud.", "Claude"), ("No, I said open Claude", "Claude"), ("open clawed", "Claude"), ("Open Claude", "Claude"), ("open claude duet", "Claude Duet"), ("open notes", "Notes")])
def test_an_app_that_was_heard_a_little_wrong(m, monkeypatch, tmp_path, said, app):
    apps, ran = his_mac(monkeypatch, tmp_path)
    assert nox.handle(said) == f"Opened {app}" and ran[-1] == ["open", apps[app]]


@pytest.mark.parametrize("said", ["chase", "the door", "zebra", "dropbox", "youtube", "downloads", "chrome", "a cloud storage website"])
def test_other_words_dont_turn_into_apps(m, monkeypatch, tmp_path, said):
    apps, _ = his_mac(monkeypatch, tmp_path)
    assert nox.find_app(said, apps) is None


def test_did_you_mean(m, monkeypatch, tmp_path):
    apps, ran = his_mac(monkeypatch, tmp_path)
    nox.missing_app("clod")
    assert "Did you mean Claude" in str(nox.PENDING.items) and not ran
    nox.answer_pending("yes")
    assert ran == [["open", apps["Claude"]]]
    assert nox.find_app("clod", apps) == "Claude"                 # and he remembers
    with pytest.raises(nox.NoxError):
        nox.missing_app("zebra")


def test_installing_and_tabs(m, monkeypatch, tmp_path):
    his_mac(monkeypatch, tmp_path)
    assert "Want to get it" in str(nox.handle("I said can you install Chrome?")) and nox.handle("install Discord") == "You already have Discord"
    assert nox.quick_parse("can you delete that tab?", {}) == [{"type": "shortcut", "target": "close tab"}]


def test_he_expects_your_own_names():
    hint = nox.hearing_hint("Jarvis", "Claude, Chimera", {"Chess": 3}, {"Blender": "/Applications/Blender.app", "Nox": "/Applications/Nox.app", "Safari": "/System/Applications/Safari.app"})
    assert "Open Claude, Chimera, Chess, Blender, YouTube, " in hint and "Hey Nox, open Claude." in hint and hint.count("Safari") == 1
    assert len(nox.hearing_hint("", "", {}, {f"App {i}": "/Applications/x" for i in range(99)})) < 400


@pytest.mark.parametrize("said", ["no i meant claude remember that cloth means claude", "cloth means Claude", "remember that cloth means claude", "when I say cloth, I mean Claude"])
def test_teaching_him_a_name(m, monkeypatch, tmp_path, said):
    apps, _ = his_mac(monkeypatch, tmp_path)
    assert "you mean Claude" in nox.handle(said) and nox.find_app("cloth", apps) == "Claude"


def test_no_i_meant_claude(m, monkeypatch, tmp_path):
    apps, ran = his_mac(monkeypatch, tmp_path)
    nox.add_history("voice", "open Klopp", "You don't have an app called Klopp", False)
    assert nox.handle("No, I meant Claude").startswith("Opened Claude") and ran == [["open", apps["Claude"]]]
    assert nox.find_app("klopp", apps) == "Claude"


def test_i_meant_isnt_always_a_name(m, monkeypatch, tmp_path):
    his_mac(monkeypatch, tmp_path)
    for said in ("this means war", "what does mitosis mean", "I meant to do that", "no i meant tomorrow"):
        assert nox.means_talk(said) is None


def test_turning_off_his_voice(m):
    assert "only write" in nox.handle("can you turn off your voice") and nox.load_settings()["speak"] == "screen"
    assert "talking again" in nox.handle("turn on your voice") and nox.load_settings()["speak"] == "mac"


def test_a_site_that_checks_out_just_opens(m, monkeypatch, tmp_path):
    ran = []
    monkeypatch.setattr(nox, "run", lambda c, **k: ran.append(c) or "")
    monkeypatch.setattr(nox.GUARD, "ask", lambda text: ("yes", "Mac"))
    for site in ("image-line.com", "gmail.com", "steampowered.com"):
        assert "Opened" in nox.open_site(site, "https://" + site, "", {}), site
    assert len(ran) == 3
    assert "looks risky" in str(nox.open_site("x", "https://roblox-free-robux.xyz", "", {})) and len(ran) == 3


def test_a_joke_in_a_longer_sentence_isnt_for_claude(m, monkeypatch, tmp_path):
    apps, _ = his_mac(monkeypatch, tmp_path)
    assert "Claude" not in nox.ask_claude("tell me a joke", apps)


def test_new_apps_are_never_an_alarm(monkeypatch):
    n = nox.Nox.__new__(nox.Nox)
    n.drop = None
    monkeypatch.setattr(nox.PANIC, "signs", lambda: [("start:image-line", "Something new starts by itself", False)])
    nox.save_settings({"watch": True})
    n.look_for_hacking()
    assert n.drop is None and not nox.DEFAULTS["watch"]


def test_a_mac_with_no_microphone_gets_told_and_he_waits():
    class Sound:
        class PortAudioError(Exception):
            pass
        looks = 0

        def query_devices(self, kind):
            self.looks += 1
            if self.looks < 4:
                raise self.PortAudioError("Error querying device -1")

        def _terminate(self): pass
        def _initialize(self): pass
    said = []
    nox.wait_for_mic(Sound(), lambda **k: said.append(k["problem"]), rest=lambda s: None)
    assert said == [nox.NO_MIC, ""]
    said.clear()
    ready = Sound()
    ready.looks = 9
    nox.wait_for_mic(ready, lambda **k: said.append(k), rest=lambda s: None)
    assert not said
