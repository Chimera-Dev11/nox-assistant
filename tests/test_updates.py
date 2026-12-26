"""Nox updating himself. The swap on a real Mac is in dmg_check.sh."""
import hashlib, io, json, types, urllib.error
import pytest
import nox, updates

SHA = hashlib.sha256(b"new nox").hexdigest()


def release(tag="v0.63.0", **more):
    return {"tag_name": tag, "draft": False, "prerelease": False, "assets": [{"name": "Nox.dmg", "size": 7, "digest": "sha256:" + SHA, "browser_download_url": updates.FROM + tag + "/Nox.dmg"}], **more}


@pytest.fixture
def up(tmp_path):
    u = updates.Updates("0.62.0", tmp_path / "update", lambda: None, nox.NoxError)
    u.answer = lambda url: io.BytesIO(json.dumps(release()).encode() if "api." in url else b"new nox")
    u.get = lambda url, seconds=20: u.answer(url)
    return u


def test_only_a_newer_one_counts():
    assert updates.pick(release(), "0.62.0")["version"] == "0.63.0"
    assert updates.pick(release("v0.100.0"), "0.62.0") and updates.pick(release("v1.0.0"), "0.62.0")
    for r in (release("v0.62.0"), release("v0.9.0"), release("newest"), release(draft=True), release(prerelease=True), {}):
        assert updates.pick(r, "0.62.0") is None


def test_it_has_to_come_from_his_own_page_with_its_sum():
    for key, bad in (("browser_download_url", "https://example.com/Nox.dmg"), ("digest", None), ("name", "Other.dmg")):
        r = release()
        r["assets"][0][key] = bad
        assert updates.pick(r, "0.62.0") is None


def test_a_wrong_download_is_thrown_away(up):
    up.look()
    up.answer = lambda url: io.BytesIO(b"bad nox")
    up.run(up.found)
    assert "deleted it" in up.problem and not up.step and not up.folder.exists()


def test_a_good_one_is_swapped_and_he_closes(up, monkeypatch):
    did = []
    up.close = lambda: did.append("closed")
    monkeypatch.setattr(up, "unpack", lambda new: "app")
    monkeypatch.setattr(up, "swap", lambda app: did.append("swapped"))
    up.look()
    up.run(up.found)
    assert did == ["swapped", "closed"] and up.percent == 100


def test_stop_leaves_nothing(up):
    up.look()
    up.cancel = True
    up.run(up.found)
    assert not up.step and not up.problem and not up.folder.exists()


def test_nothing_out_yet_and_no_internet(up):
    def gone(url): raise urllib.error.HTTPError(url, 404, "", {}, None)
    def off(url): raise OSError
    up.answer = gone
    assert up.look()["new"] is None
    with pytest.raises(nox.NoxError):
        up.start()
    up.answer = off
    with pytest.raises(nox.NoxError):
        up.look()


def test_your_own_model_version_isnt_replaced(tmp_path):
    with pytest.raises(nox.NoxError):
        updates.Updates("0.62.0-own", tmp_path / "u", None, nox.NoxError).look()


def test_he_says_when_the_last_one_didnt_open(tmp_path):
    (tmp_path / "u").mkdir()
    (tmp_path / "u/problem").write_text("went back\n")
    u = updates.Updates("0.62.0", tmp_path / "u", None, nox.NoxError)
    assert u.state()["problem"] == "went back" and not u.folder.exists()


@pytest.mark.parametrize("said", ["update yourself", "Update Nox.", "check for updates", "is there a new version?", "can you update yourself please"])
def test_asking_out_loud_asks_first(up, monkeypatch, said):
    monkeypatch.setattr(nox, "UPDATES", up)
    monkeypatch.setattr(up, "start", lambda: pytest.fail("he has to ask first"))
    assert "Want me to update" in nox.update_talk(said)
    nox.PENDING.clear()


@pytest.mark.parametrize("said", ["update my essay", "update discord", "don't update yourself", "should I update my mac", "update the calendar"])
def test_other_updates_arent_his(said):
    assert nox.update_talk(said) is None
