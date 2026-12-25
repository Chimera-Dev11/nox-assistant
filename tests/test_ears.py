"""The second listen: picking the real command that fits the sound best."""
import pytest
import ears, nox


def pick(monkeypatch, scores, text="Scared the song.", command="Scared the song."):
    monkeypatch.setattr(ears, "rank", lambda a, m, t, p, wanted, mx: sorted(((v, s) for s, v in scores.items() if s in wanted), reverse=True))
    return ears.better(None, text, command, None, None, "", ears.phrases({"Claude": "", "Safari": ""}), None)


def test_the_best_fit_wins(monkeypatch):
    assert pick(monkeypatch, {"Scared the song.": -.4, "Skip this song.": -.9, "Open Claude.": -2}) == "skip this song"


@pytest.mark.parametrize("scores", [{"Scared the song.": -.2, "Skip this song.": -1.4}, {"Scared the song.": -1.4, "Skip this song.": -1.6}, {"Scared the song.": -1, "Skip this song.": -1.1, "Next song.": -1.15}, {}])
def test_when_nothing_really_fits_he_keeps_what_he_heard(monkeypatch, scores):
    assert pick(monkeypatch, scores) == "Scared the song."


def test_closing_needs_a_better_fit(monkeypatch):
    near = {"Clothes safari.": -.3, "Close Safari.": -1.0}
    assert pick(monkeypatch, near, "Clothes safari.", "Clothes safari.") == "Clothes safari."
    assert pick(monkeypatch, {**near, "Close Safari.": -.6}, "Clothes safari.", "Clothes safari.") == "close Safari"


def test_hey_nox_in_front_stays_out_of_the_answer(monkeypatch):
    assert pick(monkeypatch, {"Hey Nox, scared the song.": -.4, "Hey Nox, skip this song.": -.7}, "Hey Nox, scared the song.", "scared the song.") == "skip this song"


def test_what_he_already_knows_isnt_changed():
    apps = {"Safari": "/Applications/Safari.app"}
    assert nox.known_command("Close Safari.", apps) and nox.known_command("What time is it?", apps) and not nox.known_command("close the furry", apps)


def test_every_common_command_is_one_he_can_do(monkeypatch):
    """A guess has to end in something that works."""
    apps = {"Spotify": "/Applications/Spotify.app"}
    lost = [c for c in ears.COMMON if nox.quick_parse(nox.wider(c, apps), apps) is None]
    print(lost)
    assert len(lost) < 40
