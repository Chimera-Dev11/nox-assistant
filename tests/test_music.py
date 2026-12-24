"""Playlists, songs and most-played, with a pretend Spotify and Apple Music."""
import re, sys
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).parent))
import mac, nox

GYM, ROCK = "37i9dQZF1DX76Wlfdnj7AP", "37i9dQZF1DWXRqgorJj26U"
HIS = "hey nox, open spotify and find my most listened song", "hey nox can you put up my playlist"


class Player:
    """What osascript and open would do."""
    def __init__(self, patch, m, app="Spotify"):
        self.app, self.did, self.opened, self.clip, self.song, self.err = app, [], [], "", ("Lucky", "Kylie"), ""
        real = nox.subprocess.run

        def run(cmd, **k):
            if cmd[0] == "osascript" and "tell application" in cmd[2] and "repeat with p in" not in cmd[2]:
                self.did.append((cmd[2], cmd[3:]))
                out = real(cmd, **k)
                return type(out)(1 if self.err else 0, self.answer(cmd[2], cmd[3:]), self.err)
            if cmd[0] == "open":
                self.opened.append(cmd[-1])
            return real(cmd, **k)
        patch(nox.subprocess, "run", run)
        patch(nox, "run", lambda cmd, **k: self.opened.append(cmd[-1]) if cmd[0] == "open" else None)
        patch(nox, "clipboard", lambda new=None: self.clip)
        patch(nox, "now_playing", lambda: {"app": self.app, "playing": True, "track": self.song[0], "artist": self.song[1]})
        patch(nox, "installed_apps", lambda: {"Spotify": "/A/Spotify.app", "Music": "/A/Music.app"} if app else {})
        patch(nox, "app_in_use", lambda *a: ("Spotify", 9))

    def answer(self, script, words):
        if "played count" in script:
            return "Blinding Lights\nThe Weeknd\n212"
        if "user playlist" in script:
            return "Gym Hits"
        return "playing"


@pytest.fixture
def m(monkeypatch):
    m = mac.Mac(monkeypatch.setattr)
    m.p = Player(monkeypatch.setattr, m)
    return m


def save(m, name, code):
    m.p.clip = f"look https://open.spotify.com/playlist/{code}?si=abc"
    return m.tell(f"this is my {name + ' ' if name else ''}playlist")


def played(m):
    return [w[0] for s, w in m.p.did if s.count("play track")]


def test_his_two_sentences(m):
    assert "Copy link" in m.tell(HIS[1])                       # the first time, he says how to show it to him
    save(m, "", GYM)
    assert m.tell(HIS[1]) == "Playing your playlist" and played(m) == [f"spotify:playlist:{GYM}"]
    asked = m.tell(HIS[0])
    assert asked == "Count your songs from now on?" and not nox.load_settings()["count_songs"]
    assert "On Repeat" in m.tell("yes") and nox.load_settings()["count_songs"] and "spotify:search:On%20Repeat" in m.p.opened


@pytest.mark.parametrize("say", ["play my gym playlist", "put on my gym playlist", "can you put up my gym playlist on spotify", "open spotify and play my gym playlist", "start the gym playlist please", "shuffle my gym playlist", "play the playlist called gym", "pull up my gym playlist"])
def test_playlists_by_name(m, say):
    save(m, "gym", GYM)
    save(m, "rock", ROCK)
    assert m.tell(say) == "Playing your gym playlist" and played(m) == [f"spotify:playlist:{GYM}"]
    assert ("shuffling to true" in str(m.p.did)) == ("shuffle" in say)


def test_two_playlists_and_no_name(m):
    save(m, "gym", GYM)
    save(m, "rock", ROCK)
    assert "Which one" in m.tell("play my playlist") and not played(m)
    assert "gym" in m.tell("what are my playlists") and "forgot the rock" in m.tell("forget my rock playlist")
    assert m.tell("play my playlist") == "Playing your gym playlist"


@pytest.mark.parametrize("clip", ["", "hello", "https://open.spotify.com/track/" + GYM, "https://evil.com/playlist/" + GYM, 'spotify:playlist:x" & do shell script "ls'])
def test_only_real_playlist_links_are_kept(m, clip):
    m.p.clip = clip
    assert "Copy the playlist's link" in m.tell("this is my gym playlist") and not nox.BEATS.saved()


def test_what_you_say_never_becomes_a_script(m):
    m.p.app = "Music"
    m.tell('play my gym" & (do shell script "ls") & " playlist on apple music')
    assert all("shell" not in s for s, _ in m.p.did)


def test_counts_songs_only_when_asked(m, monkeypatch):
    t = [1000.0]
    monkeypatch.setattr(nox.time, "time", lambda: t[0])
    b = nox.Beats()

    def hear(song, seconds):
        m.p.song = song
        for _ in range(0, seconds + 1, 5):
            b.listen()
            t[0] += 5
    hear(("Lucky", "Kylie"), 60)
    assert not (nox.BASE / "songs.json").exists()
    assert "counting" in m.tell("count my songs")
    hear(("Lucky", "Kylie"), 200)
    hear(("Skipped", "Somebody"), 10)
    hear(("Halo", "Beyonce"), 40)
    hear(("Lucky", "Kylie"), 60)
    assert b.counts() == {"Lucky\nKylie": 2, "Halo\nBeyonce": 1}
    assert "Lucky by Kylie, 2 times" in m.tell("what's my most played song")
    assert "stopped" in m.tell("stop counting my songs") and not nox.load_settings()["count_songs"]


def test_apple_music_knows_by_itself(m):
    m.p.app = "Music"
    assert m.tell("what's my most played song") == "Blinding Lights by The Weeknd, 212 times"
    assert m.tell("play my gym playlist") == "Playing Gym Hits"


def test_plays_a_song_it_finds(m):
    m.screen = mac.Page([mac.button("Play"), mac.button("Play Halo by Beyoncé"), mac.button("Play Halo Theme by Bungie")])
    assert m.tell("play halo by beyoncé on spotify") == "Playing Halo by Beyoncé" and any(x.startswith("spotify:search:halo%20by%20beyonc") for x in m.p.opened)
    m.screen = mac.Page([mac.button("Follow")])
    assert "Press play" in m.tell("play thriller by michael jackson")


def test_no_permission_says_how_to_fix_it(m):
    save(m, "gym", GYM)
    m.p.err = "execution error: Not authorized to send Apple events to Spotify. (-1743)"
    assert "Automation" in m.tell("play my gym playlist")


@pytest.mark.parametrize("say", ["play minecraft", "open spotify", "play my video on youtube", "make a playlist widget", "put my essay in a folder", "find my essay", "play a game", "what song is this", "pause the music", "next song", "play some music", "play music", "stand by me", "remind me to play my song at 5"])
def test_leaves_other_things_alone(m, say):
    assert nox.BEATS.talk(say) is None
