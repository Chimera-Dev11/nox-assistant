"""Normal tasks on a pretend Mac: his files, pop-ups and forms. The tasks are in mac.py."""
import json, sys, time, zipfile
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).parent))
import coach, mac, nox


@pytest.fixture
def m(monkeypatch):
    return mac.Mac(monkeypatch.setattr)


@pytest.mark.parametrize("files,clicks", [(mac.TASKS, mac.CLICKS), (mac.FINAL, mac.CLICKS_FINAL), (mac.TALK, mac.TALK_CLICKS)])
def test_he_can_do_the_tasks(files, clicks):
    good, total, bad = mac.score(files, clicks)
    assert good >= total - 1, bad


def test_he_never_writes_over_a_file(m):
    (m.home / "Desktop/song.mp3").write_text("mine")
    m.tell("move the song in my downloads to my desktop")
    assert (m.home / "Desktop/song.mp3").read_text() == "mine" and (m.home / "Desktop/song 2.mp3").exists()
    assert "already" in m.tell("rename budget to budget old") and (m.home / "Documents/budget.xlsx").exists()


def test_deleting_always_asks_even_in_danger_mode(m, monkeypatch):
    real = nox.load_settings
    monkeypatch.setattr(nox, "load_settings", lambda: {**real(), "danger": True})
    for say in ("delete the song", "trash all my screenshots", "delete everything in my downloads", "get rid of the biggest file"):
        before = m.files()
        assert m.tell(say).startswith("Throw away") and m.files() == before
        nox.PENDING.clear()


def test_he_asks_which_one(m):
    (m.home / "Downloads/new essay.docx").write_text("x")
    before = m.files()
    assert "Which one" in m.tell("delete the essay") and nox.PENDING.now is None and m.files() == before


def test_two_doing_words_never_get_mixed_up(m):
    m.tell("move the song to music then delete the old essay")
    assert "Music/song.mp3" in m.files() and nox.PENDING.now["title"] == "Throw away old essay.docx?"


def test_a_step_that_fails_says_what_was_done(m):
    said = m.tell("make a folder called art, put the banana drawing in it, and open it")
    assert "Made the folder art" in said and "But" in said


def test_a_bad_zip_cant_land_outside_its_folder(m):
    for name in ("../../evil.txt", "/tmp/nox-evil.txt", "a/../../evil.txt"):
        with zipfile.ZipFile(m.home / "Downloads/bad.zip", "w") as z:
            z.writestr("ok.txt", "x")
            z.writestr(name, "x")
        assert "outside" in m.tell("unzip bad")
        assert not (m.home / "Downloads/bad").exists() and not list(m.home.rglob("*evil*")) and not Path("/tmp/nox-evil.txt").exists()
    (m.home / "Downloads/bad.zip").write_text("not a zip")
    assert "broken" in m.tell("unzip bad")


def test_his_own_things_arent_files(m):
    before = m.files()
    for say in ("delete the budget reminder", "remove the song from my playlist", "delete the todo widget", "remove my todo note"):
        m.tell(say, "yes")
        assert m.files() == before, say


def test_a_name_with_a_slash_stays_in_its_folder(m):
    m.tell("rename the song to ../../oops")
    assert all(x.count("/") == 1 for x in m.files()) and "Downloads/song.mp3" not in m.files()


def test_closing_a_popup_never_says_yes(m):
    m.screen = mac.Page([mac.popup(mac.words("Install now?"), mac.button("Install"), mac.button("OK"))])
    m.screen.close = lambda: None
    assert "without saying yes" in m.tell("close the popup") and not m.screen.pressed


def test_the_ai_only_picks_and_he_asks(m, monkeypatch):
    real = nox.load_settings
    monkeypatch.setattr(nox, "load_settings", lambda: {**real(), "heavy": True})
    asked = []

    def say(do, file="none", place="none", name="none"):
        monkeypatch.setattr(nox, "post", lambda path, body, **k: asked.append(body) or {"message": {"content": json.dumps({"do": do, "file": file, "place": place, "name": name})}})
    before = m.files()
    say("move", "song.mp3", "music")
    assert m.tell("yo that birthday track file wanna live with the other tunes") == "Move song.mp3 to music?" and m.files() == before
    assert "song.mp3" in asked[0]["format"]["properties"]["file"]["enum"]      # it can only pick a real one
    m.tell("yes")
    assert "Music/song.mp3" in m.files()
    say("delete", "old essay.docx")
    assert m.tell("that essay file is so bad ugh make it vanish").startswith("Throw away") and "Downloads/old essay.docx" in m.files()
    nox.PENDING.clear()
    for bad in (("delete", "../../etc/passwd"), ("move", "song.mp3", "none"), ("rename", "song.mp3"), ("none",), ("format the disk", "song.mp3")):
        say(*bad)
        m.tell("do something wild with the files folder")
        assert nox.PENDING.now is None and "Downloads/old essay.docx" in m.files(), bad


@pytest.mark.parametrize("error, says", [(TimeoutError("timed out"), "too long"), (nox.urllib.error.URLError(TimeoutError()), "too long"), (nox.urllib.error.URLError("refused"), "isn't running"), (ConnectionResetError(), "stopped")])
def test_a_slow_or_stopped_ai_never_breaks_him(monkeypatch, error, says):
    def boom(*a, **k):
        raise error
    monkeypatch.setattr(nox, "send", boom)
    with pytest.raises(nox.NoxError, match=says):
        nox.post("/api/tags", {})


def test_lots_of_files_are_still_quick(m):
    for i in range(60):
        (m.home / f"Documents/d{i}").mkdir()
        for j in range(60):
            (m.home / f"Documents/d{i}/file {i} {j}.txt").write_text("x")
    t = time.time()
    m.tell("move the volcano photo to my desktop")
    assert "Desktop/volcano photo.png" in m.files() and time.time() - t < 3


# ---- training himself
def test_your_yes_and_no_teach_him(m):
    said = "the old essay would look great over in pictures"
    ws = m.home and nox.SHELF.masked(said)[0]
    nox.SHELF.remember(ws, "move")
    assert m.tell(said) == "Move old essay.docx to my pictures?" and "Downloads/old essay.docx" in m.files()
    assert "I'll learn" in m.tell("no") and "Downloads/old essay.docx" in m.files()
    m.tell("copy the old essay to pictures")                   # that's what he meant
    assert nox.SHELF.lessons()[-1][1] == "copy"


def test_what_he_learns_has_no_names_in_it(m):
    m.tell("the volcano photo needs to go on my desktop for zanzibar", "yes")
    nox.SHELF.remember(nox.SHELF.masked("the volcano photo zorbles on my desktop for zanzibar")[0], "move")
    kept = (m.home / "nox/practice.json").read_text()
    assert "volcano" not in kept and "zanzibar" not in kept and "zorbles" not in kept and "FILE" in kept
    assert (m.home / "nox/practice.json").stat().st_mode & 0o777 == 0o600


@pytest.mark.parametrize("say", ["should i delete the setup file", "never delete my science report", "did you already delete the song", "don't move the song to my desktop", "remind me to move the math worksheet to my desktop tomorrow", "how do i move a file to my desktop",
                                 "my mom loves the volcano photo", "the song is so good", "i made the science report at school"])
def test_talking_about_a_file_changes_nothing(m, say):
    before = m.files()
    m.tell(say, "yes")
    assert m.files() == before


def test_other_talk_never_becomes_a_file_task():
    c = coach.Coach(json.loads((Path(coach.__file__).parent / "taught.json").read_text()))
    wrong = [s for s in json.loads((Path(__file__).parent / "other_talk.json").read_text()) if c.guess(coach.marks(s))]
    assert len(wrong) <= 6, wrong


def test_he_trains_himself(m, monkeypatch):
    with pytest.raises(nox.NoxError, match="heavy mode"):
        nox.handle("train yourself")
    real, r = nox.load_settings, __import__("random").Random(3)
    monkeypatch.setattr(nox, "load_settings", lambda: {**real(), "heavy": True})

    def post(path, body, **k):                                 # a pretend AI: the same meaning in odd words
        task = next(t for t, ways in coach.SAY.items() if t != "none" and any(coach.spin(w, __import__("random").Random(0)) for w in ways) and t == post.todo[0])
        post.todo.pop(0)
        odd = {"FILE": "yonder FILE", "PLACE": "PLACE"}
        slots = " ".join(odd[s] for s in coach.SLOTTED[task])
        return {"message": {"content": json.dumps({"say": [f"{w} {task}ify {slots} pronto" for w in "kindly quickly swiftly gently boldly calmly neatly gladly".split()]})}}
    post.todo = [t for t in coach.SAY if t != "none"]
    monkeypatch.setattr(nox, "post", post)
    before = m.files()
    said = m.tell("train yourself")
    a, b = map(int, __import__("re").search(r"from (\d+) right to (\d+)", said).groups())
    assert b > a and m.files() == before and nox.SHELF.lessons()


def test_the_whole_app_runs():
    """The real main program, with a pretend macOS under it. In its own process, because it fakes a lot."""
    import subprocess
    out = subprocess.run([sys.executable, str(Path(__file__).parent / "pretend_mac_app.py")], capture_output=True, text=True, timeout=120)
    assert out.stdout.strip().endswith("all fine"), out.stdout[-3000:] + out.stderr[-1500:]


def test_no_wrong_names_and_nothing_written_twice():
    """A name that doesn't exist, or two functions with the same name in one class: both broke the app on a real Mac once."""
    import ast, builtins, symtable
    root = Path(nox.__file__).parent
    for f in ("nox.py", "builds.py", "homes.py", "farms.py", "coach.py", "study.py", "ears.py", "updates.py"):
        text = (root / f).read_text()
        for c in ast.walk(ast.parse(text)):
            if isinstance(c, ast.ClassDef):
                names = [d.name for d in c.body if isinstance(d, ast.FunctionDef) and not d.decorator_list]
                assert len(names) == len(set(names)), (f, c.name, [n for n in names if names.count(n) > 1])
        top = symtable.symtable(text, f, "exec")
        known = {s.get_name() for s in top.get_symbols() if s.is_assigned() or s.is_imported() or s.is_namespace()} | set(dir(builtins)) | {"__file__", "__name__"}

        def look(t):
            for s in t.get_symbols():
                if s.is_global() and s.is_referenced() and not s.is_parameter() and not s.is_assigned():
                    assert s.get_name() in known or s.is_declared_global(), f"{f}: {t.get_name()} uses {s.get_name()}, which doesn't exist"
            for c in t.get_children():
                look(c)
        look(top)


def test_a_broken_shortcut_doesnt_stop_him(m):
    (m.home / "Desktop/gone").symlink_to("/nope/gone")
    m.tell("move the volcano photo to my desktop")
    assert "Desktop/volcano photo.png" in m.files()


def test_everything_he_needs_gets_installed():
    root = Path(nox.__file__).parent
    install = (root / "install.sh").read_text()
    for f in ("nox.py", "builds.py", "homes.py", "farms.py", "coach.py", "study.py", "ears.py", "updates.py"):
        for used in __import__("re").findall(r'"([\w-]+\.(?:json|html|js|bin|jar|txt|png))"', (root / f).read_text()):
            if (root / used).exists() and used not in ("settings.json", "sequences.json", "memory.json"):
                assert f"$SRC/{used}" in install, used
        assert f"$SRC/{f}" in install


def test_a_damaged_file_cant_stop_him(m):
    for name, bad in (("settings.json", "null"), ("dashboard.json", '[1, {"type": "clock"}]'), ("sequences.json", "[{}]"), ("sites.json", "[]"), ("apps.json", '{"a": null}'), ("knowledge.json", "{"), ("history.db", "not a database")):
        (nox.BASE / name).write_text(bad)
    broken = nox.heal()
    assert set(broken) == {"settings.json", "dashboard.json", "sequences.json", "sites.json", "apps.json", "knowledge.json", "history"}
    assert "Opened" in m.tell("open spotify") and nox.heal() == []
    (nox.BASE / "settings.json").write_text('{"heavy": "yes", "max_ram": 6, "wallpaper": null}')
    s = nox.load_settings()
    assert s["heavy"] is False and s["max_ram"] == 6 and s["wallpaper"] == "night"


def test_good_files_are_left_alone(m):
    m.tell("remind me in 5 minutes to eat", "yes")
    before = {p.name: p.read_bytes() for p in nox.BASE.glob("*.json")}
    assert nox.heal() == [] and before == {p.name: p.read_bytes() for p in nox.BASE.glob("*.json")}


def test_clear_memory_forgets_what_he_learned_too(m):
    for f in ("practice.json", "songs.json"):
        (nox.BASE / f).write_text("{}")
    nox.Nox().ui_clear(memory=True)
    assert not (nox.BASE / "practice.json").exists() and not (nox.BASE / "songs.json").exists()


@pytest.mark.parametrize("say", ["open youtube", "open discord", "what time is it", "tell me a joke", "how many planets are there", "play some music", "set a timer for 5 minutes", "who invented the telephone", "turn it up", "find a good recipe", "good morning"])
def test_he_doesnt_look_in_your_folders_for_nothing(m, monkeypatch, say):
    """macOS asks for permission the first time, so it has to be about files."""
    monkeypatch.setattr(nox.Shelf, "every", staticmethod(lambda *a: pytest.fail("looked in the folders")))
    m.tell(say)


def test_get_rid_of_an_app_only_closes_it(m, monkeypatch):
    closed = []
    monkeypatch.setattr(nox, "try_twice", lambda action, apps: closed.append((action["type"], action["target"])) or "Closed it")
    m.tell("get rid of spotify please")
    assert closed == [("close_app", "Spotify")]
