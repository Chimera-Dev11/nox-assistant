"""Studying while you're away."""
import http.server, json, random, threading, time
import pytest
import coach, mac, nox, study


@pytest.fixture
def m(monkeypatch):
    got = mac.Mac(monkeypatch.setattr)
    monkeypatch.setattr(nox, "STUDY", nox.Study())
    return got


def fake_ai(good=True):
    """Makes up sentences from the lists, and labels them right (or always wrong)."""
    r, answers = random.Random(5), {}

    def ask(text, shape, warm):
        if "say" in shape["properties"]:
            k = "none" if "NOT asking" in text else next(k for k, (_, means, _) in study.WANTS.items() if means.split(" the app")[0] in text and (k not in ("mute", "unmute") or means in text))
            app = next((a for a in study.APPS if a in text), "")
            out = [study.spin(r.choice(study.WANTS[k][2] if k in study.WANTS else study.NOTHING), r).replace("APP", app) + r.choice(["", " now", " for me", " real quick"]) for _ in range(8)]
            answers.update({s: k for s in out})
            return {"say": out}
        rows = [l.split(". ", 1) for l in text.split("\n") if l[:1].isdigit()]
        plainly = lambda s: next((k for a, k in answers.items() if [w for w in coach.marks(a) if w not in low] == [w for w in coach.marks(s) if w not in low]), "none")
        low = {a.lower() for a in study.APPS}
        return {"list": [{"n": int(n), "wants": plainly(s) if good else "shot"} for n, s in rows]}
    return ask


def test_every_plain_way_works():
    for k, (say, *_) in study.WANTS.items():
        assert nox.STUDY.known(say) == k or nox.quick_parse(say.replace("APP", "Spotify"), {"spotify": "Spotify"}), say


def test_he_gets_better_and_stays_careful(m, monkeypatch):
    s = nox.STUDY
    monkeypatch.setattr(s, "ask", fake_ai())
    d, r = s.load(), random.Random(3)
    s.away = lambda *a: True
    for _ in range(40):
        s.step(d, r)
    assert s.brain and d["score"][0] > d["first"][0], d["note"]
    assert study.careful(s.brain) == 0
    n = {k: sum(b == k for _, b in d["kept"]) for k in [*study.WANTS, "none"]}
    assert min(n.values()) > 5 and n["none"] * 5 > len(d["kept"]), n                       # nothing gets skipped
    again = nox.Study()                                         # it's still there the next day
    assert all(study.guess(again.coach(), coach.marks(x)) == study.guess(s.brain, coach.marks(x)) for x, _ in d["kept"])


def test_sentences_the_ai_cant_agree_on_are_thrown_away(m, monkeypatch):
    s = nox.STUDY
    monkeypatch.setattr(s, "ask", fake_ai(False))
    d = s.load()
    for _ in range(6):
        s.step(d, random.Random(1))
    assert all(k == "shot" for _, k in d["kept"])


@pytest.mark.parametrize("bad", [{}, None, [], {"say": None}, {"say": [1, None, "x" * 500]}, {"list": "no"}])
def test_a_broken_answer_changes_nothing(m, monkeypatch, bad):
    s = nox.STUDY
    monkeypatch.setattr(s, "ask", lambda *a: bad)
    d = s.load()
    s.step(d, random.Random(1))
    assert d["kept"] == []


def test_worse_is_thrown_away(m, monkeypatch):
    s = nox.STUDY
    d = {**s.load(), "kept": [(x, "none") for x in ("the moon is nice", "leo ate my lunch", "dinner was good", "my shoes are red") for _ in range(6)]}
    s.away = lambda *a: False
    with pytest.raises(nox.Back):                               # you came back while he was learning
        s.test(d)
    s.away = lambda *a: True
    assert s.test(d) is False and s.brain is None and not (nox.BASE / "study_brain.json").exists()


def test_what_he_learned_is_used(m, monkeypatch):
    s, ran = nox.STUDY, []
    s.brain, s.loaded = next(c for i in range(9) if study.careful(c := study.learn([], i)) == 0), True
    apps = {"spotify": "Spotify"}
    assert s.guess("gimme Spotify", apps) [:2] == ("open", "open Spotify")
    assert s.guess("i'm finished with spotify", apps) [:2] == ("close", "close Spotify")
    assert s.guess("don't open spotify", apps) is None and s.guess("delete my homework", apps) is None
    monkeypatch.setattr(nox, "handle", lambda t, early=(): ran.append(t) or t)
    s.act("open", "open Spotify", True)
    assert ran == ["open Spotify"]
    for one in (("close", "close Spotify", True), ("louder", "louder", False)):      # closing waits for a yes, and so does anything he isn't sure of
        nox.PENDING.clear()
        s.act(*one)
        assert ran == ["open Spotify"] and nox.PENDING.items


def test_he_hangs_up_when_youre_back(monkeypatch):
    gone = threading.Event()

    class Slow(http.server.BaseHTTPRequestHandler):
        def do_POST(self):
            self.rfile.read(int(self.headers["Content-Length"]))
            self.connection.settimeout(10)
            if self.connection.recv(1) == b"":
                gone.set()

        def log_message(self, *a):
            pass
    srv = http.server.HTTPServer(("127.0.0.1", 0), Slow)
    threading.Thread(target=srv.handle_request, daemon=True).start()
    monkeypatch.setattr(nox, "OLLAMA", f"http://127.0.0.1:{srv.server_port}")
    s, t = nox.Study(), time.time()
    s.away = lambda *a: time.time() < t + .5
    with pytest.raises(nox.Back):
        s.ask("hi", {}, 0)
    assert time.time() - t < 2 and gone.wait(3)


def test_a_session_saves_and_stops_after_an_hour(m, monkeypatch):
    s, now, steps = nox.STUDY, [1e9], []
    monkeypatch.setattr(nox.time, "time", lambda: now[0])
    monkeypatch.setattr(s, "wonder", lambda *a: None)
    monkeypatch.setattr(s, "step", lambda d, r: (steps.append(1), now.__setitem__(0, now[0] + 600)))
    s.away = lambda *a: True
    s.session()
    assert len(steps) == 6 and s.load()["used"] == 3600 and s.now == ""
    s.session()
    assert len(steps) == 6                                      # today's hour is gone


def test_what_you_may_have_meant_waits_for_your_yes(m, monkeypatch):
    s = nox.STUDY
    nox.add_history("voice", "throw spotify on", "I didn't get that", ok=False)
    monkeypatch.setattr(s, "ask", lambda *a: {"wants": "open", "app": "Spotify"})
    d = s.load()
    s.wonder(d, {"spotify": "Spotify"})
    s.save(d)
    n = nox.Nox.__new__(nox.Nox)
    row = [x for x in n.ui_stats()["missed"] if x[0] == "throw spotify on"]
    assert row and row[0][2] == "open Spotify"
    n.ui_not_that("throw spotify on")
    assert [x for x in n.ui_stats()["missed"] if x[0] == "throw spotify on"][0][2] == ""
    d = s.load()
    d["asks"]["throw spotify on"] = "open Spotify"
    s.save(d)
    nox.remove_history()                                        # clearing History clears it here too
    assert "spotify on" not in (nox.BASE / "study.json").read_text()


def test_when_he_practices(m, monkeypatch):
    n = nox.Nox.__new__(nox.Nox)
    n.jobs, n.doing, n.state, n.dozing, idle, quiet = set(), "", "on", None, [900], [True]
    monkeypatch.setattr(n, "idle", lambda: idle[0], raising=False)
    monkeypatch.setattr(nox, "nobody_here", lambda: quiet[0])
    monkeypatch.setattr(nox, "autopilot_running", lambda: False)
    monkeypatch.setattr(nox, "brains_here", lambda: {nox.brain()})
    monkeypatch.setattr(nox.STATS, "last", lambda: 0, raising=False)
    assert n.away(True) and n.away()
    for change, back in ((lambda: idle.__setitem__(0, 599), lambda: idle.__setitem__(0, 900)), (lambda: quiet.__setitem__(0, False), lambda: quiet.__setitem__(0, True)),
                         (lambda: setattr(n, "state", "armed"), lambda: setattr(n, "state", "on")), (lambda: setattr(n, "doing", "hi"), lambda: setattr(n, "doing", "")),
                         (lambda: nox.save_settings({"study": False}), lambda: nox.save_settings({"study": True})), (lambda: monkeypatch.setattr(nox, "brains_here", set), lambda: monkeypatch.setattr(nox, "brains_here", lambda: {nox.brain()}))):
        change()
        assert not n.away(True)
        back()
        assert n.away(True)
    idle[0] = 1                                                 # you moved the mouse
    assert not n.away()


def test_asking_him_about_it(m):
    s = nox.STUDY
    assert "10 minutes" in s.talk("what did you learn while I was away?")
    assert s.talk("stop training while I'm away") and not nox.load_settings()["study"]
    assert "not practicing" in s.talk("did you practice today")
    assert s.talk("train yourself when I'm not talking to you") and nox.load_settings()["study"]
    assert s.talk("did you practice piano") is None


@pytest.mark.parametrize("junk", ["", "[]", '{"kept":[1,["a"],["a","nope"]],"score":"x","asks":[],"turn":"b","used":null}'])
def test_a_damaged_file(m, junk):
    (nox.BASE / "study.json").write_text(junk)
    (nox.BASE / "study_brain.json").write_text(junk)
    s = nox.Study()
    assert s.load()["kept"] == [] and s.report()["score"] is None and s.guess("gimme spotify", {"spotify": "Spotify"}) is None


def test_an_ai_that_says_nothing_gets_left_alone(m, monkeypatch):
    s, asked = nox.STUDY, []
    monkeypatch.setattr(s, "ask", lambda *a: asked.append(1) or {})
    s.away = lambda *a: True
    assert s.session() is False and len(asked) == 10


def test_from_your_words_to_the_real_thing(m, monkeypatch):
    s, ran = nox.STUDY, []
    s.brain, s.loaded = next(c for i in range(9) if study.careful(c := study.learn([], i)) == 0), True
    monkeypatch.setattr(nox, "installed_apps", lambda: {"spotify": "Spotify"})
    monkeypatch.setattr(nox, "run_actions" if hasattr(nox, "run_actions") else "do", lambda a, *k, **w: ran.append(a) or "ok")
    monkeypatch.setattr(nox, "ask_model", lambda *a, **k: pytest.fail("he asked the AI"))
    say = next(x for x in ("i need spotify running", "let's hop on spotify", "let me see spotify", "fire up spotify", "have spotify going") if not nox.quick_parse(x, {"spotify": "Spotify"}) and s.guess(x, {"spotify": "Spotify"}) and s.known(x.replace("spotify", "APP")) is None)
    nox.handle(say)
    assert ran == [{"type": "open_app", "target": "spotify", "wait": True}]
