"""Every build in the practice world: all kinds, sizes and looks, and roads over hills, water and trees."""
import gzip, io, random
import nbtlib
import pytest
import builds as B
import practice as P


@pytest.mark.parametrize("kind", list(B.KINDS))
def test_every_build_is_right(kind):
    r = random.Random(kind)
    for want in P.every():
        if want["kind"] == kind:
            yaw = r.choice((0, 90, 180, -90, 44, 200))
            assert P.grade(want, yaw, at=(r.randint(-50, 50), 64, r.randint(-50, 50))) == [], (want, yaw)


@pytest.mark.parametrize("kind", sorted(B.LONG))
def test_as_long_as_you_say(kind):
    for n in (4, 13, 40):
        assert P.grade({"kind": kind, "size": 1, "look": "stone", "long": n}) == []


@pytest.mark.parametrize("seed", range(12))
def test_roads_can_be_walked(seed):
    """Over hills, through trees and over water, all the way, without a jump that's too high."""
    r, w = random.Random(seed), P.World(seed)
    at, to = (r.randint(-40, 0), r.randint(-40, 0)), (r.randint(40, 140), r.randint(-40, 140))
    parts = B.road(at, to)
    for box, cmds in parts:
        chunks = (box[2] // 16 - box[0] // 16 + 1) * (box[3] // 16 - box[1] // 16 + 1)
        assert chunks <= 256
        for c in cmds:
            w.run(c)
    n = max(abs(to[0] - at[0]), abs(to[1] - at[1]))
    line = [(round(at[0] + (to[0] - at[0]) * i / n), round(at[1] + (to[1] - at[1]) * i / n)) for i in range(n + 1)]
    tops = [w.top(x, z) for x, z in line]
    assert all(P.name(w.at(x, y - 1, z)) in ("dirt_path", "oak_planks") for (x, z), y in zip(line, tops))
    assert all(P.WALK.fullmatch(P.name(w.at(x, y + i, z))) for (x, z), y in zip(line, tops) for i in (0, 1))
    assert max(abs(a - b) for a, b in zip(tops, tops[1:])) <= 1
    assert sum(b.startswith("lantern") for b in w.b.values()) >= n // 30


def test_roads_say_no():
    for far in ((1, 1), (5000, 0)):
        with pytest.raises(ValueError):
            B.road((0, 0), far)


@pytest.mark.parametrize("words, want", [("a little house", ("house", 0, "oak", None)), ("a huge stone castle", ("castle", 2, "stone", None)), ("a lighthouse", ("lighthouse", 1, "white", None)), ("a spruce bridge 30 blocks long", ("bridge", 1, "spruce", 30)),
                                         ("me a tree house", ("treehouse", 1, "oak", None)), ("a cabin", ("house", 1, "spruce", None)), ("a big modern house", ("house", 2, "white", None)), ("an animal pen for my cows", ("animal pen", 1, "oak", None)), ("a cherry house", ("house", 1, "cherry", None)),
                                         ("a sandwich", None), ("a mansion", ("house", 2, "oak", None)), ("a swimming pool", ("pool", 1, "oak", None)), ("a house with a garden", ("house", 1, "oak", None))])
def test_understands_what_you_want(words, want):
    got = B.understand(words)
    assert (got and tuple(got[k] for k in ("kind", "size", "look", "long"))) == want


def test_plan_files_open():
    for want in P.every(("oak",)):
        blocks = B.turn(B.by_hand(B.plan(want), B.LOOKS["oak"]), (100, 70, -30), 90)
        corner, data = B.schematic(blocks)
        n = nbtlib.File.parse(io.BytesIO(gzip.decompress(data)))
        n = n.get("Schematic", n)
        assert int(n["Version"]) == 2
        w, h, l = int(n["Width"]), int(n["Height"]), int(n["Length"])
        names, raw, got, i = {int(v): k for k, v in n["Palette"].items()}, [int(b) & 255 for b in n["BlockData"]], [], 0
        while i < len(raw):                                    # read the way Baritone reads it
            v = shift = 0
            while True:
                v |= (raw[i] & 127) << shift
                i, shift = i + 1, shift + 7
                if not raw[i - 1] & 128:
                    break
            got.append(names[v])
        assert len(got) == w * h * l
        for (x, y, z), b in blocks.items():
            assert got[((y - corner[1]) * l + z - corner[2]) * w + x - corner[0]] == "minecraft:" + b


def test_by_hand_has_nothing_fancy():
    for want in P.every(("oak", "stone")):
        for b in B.by_hand(B.plan(want), B.LOOKS[want["look"]]).values():
            assert "[" not in b and not P.re.search(r"door|bed$|stairs|slab|lantern$|water", b.replace("sea_lantern", "")), b
