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


@pytest.mark.parametrize("words, want", [("a huge stone castle", ("castle", 2, "stone", None)), ("a lighthouse", ("lighthouse", 1, "white", None)), ("a spruce bridge 30 blocks long", ("bridge", 1, "spruce", 30)),
                                         ("me a tree house", ("treehouse", 1, "oak", None)), ("an animal pen for my cows", ("animal pen", 1, "oak", None)), 
                                         ("a sandwich", None), ("a swimming pool", ("pool", 1, "oak", None))])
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


# ---- houses
H = B.homes


@pytest.mark.parametrize("words, style, colors, size, has", [
    ("a house", "modern", None, 1, ()), ("a little house", "modern", None, 0, ()), ("a cool modern house with a pool", "modern", None, 1, ("pool",)), ("a big japanese house with a garden", "japanese", None, 2, ("garden",)), ("a small log cabin with a chimney", "cabin", None, 0, ("chimney",)),
    ("a haunted mansion", "gothic", None, 2, ()), ("a cherry house", "japanese", "cherry", 1, ()), ("a big spruce house", "cabin", "spruce", 2, ()), ("a brick house", "medieval", "brick", 1, ()), ("a white modern villa", "modern", "white", 2, ()), ("a medieval house with a tower", "medieval", None, 1, ("tower",)),
    ("a beach house", "beach", None, 1, ()), ("a desert house with a rooftop", "desert", None, 1, ("terrace",)), ("a pink house", None, "sakura", 1, ()), ("a fancy black house", "modern", "black", 1, ())])
def test_finds_the_house_you_mean(words, style, colors, size, has):
    want = B.understand(words)
    spec = want["spec"]
    assert want["kind"] == "house" and spec["size"] == size and set(has) <= set(spec["extras"])
    assert (not style or spec["style"] == style) and (not colors or spec["colors"] == colors), spec


def test_the_parts_you_ask_for():
    s = H.match("a modern house with a black roof and a cherry door and blue windows")
    assert (s["roof"], s["door"], s["glass"], s["style"]) == ("polished_blackstone_brick", "cherry", "blue", "modern") and s["colors"] != "black"
    p = set(H.design(s).values())
    assert "polished_blackstone_bricks" in p and any(b.startswith("cherry_door") for b in p) and "blue_stained_glass_pane" in p
    assert H.match("a two story cabin")["floors"] == 2 and "garden" not in H.match("a medieval house with no garden")["extras"]


START = {"style": "modern", "colors": "white", "size": 1, "shape": 0, "flip": False, "extras": ("pool",)}


@pytest.mark.parametrize("words, new", [("make the roof red", {"roof": "red_nether_brick"}), ("change the walls to stone", {"wall": "stone_bricks"}), ("make the door cherry", {"door": "cherry"}), ("can you make the windows blue", {"glass": "blue"}), ("add a garden", {"extras": ("pool", "garden")}),
                                        ("remove the pool", {"extras": ()}), ("take away the pool", {"extras": ()}), ("make it bigger", {"size": 2}), ("make it smaller", {"size": 0}), ("make it black", {"colors": "black"}), ("make it shorter", {"floors": 1}), ("flip it", {"flip": True}),
                                        ("make it japanese", {"style": "japanese", "colors": "classic"}), ("different colors", {"colors": "warm"}), ("i want a dark roof", {"roof": "deepslate_tile"}), ("make the roof out of copper", {"roof": "waxed_cut_copper"})])
def test_changes_only_what_you_said(words, new):
    got = H.change(START, words)
    assert {k: v for k, v in got.items() if START.get(k) != v} == new or "style" in new and got["style"] == "japanese"


def test_another_one_is_different_and_other_talk_isnt_about_the_house():
    a = H.change(START, "i don't like it")
    b = H.change(a, "another one")
    assert START != a != b and a["style"] == b["style"] == "modern" and (a["colors"], a["shape"]) != (b["colors"], b["shape"])
    for words in ("what time is it", "open spotify", "add milk to my list", "make a timer", "turn the volume up", "no", "add bread"):
        assert H.change(START, words) is None, words


def test_over_a_thousand_different_houses():
    r, seen = random.Random(5), set()
    houses = H.catalog()
    assert len(houses) > 1000
    for h in r.sample(houses, 150):
        seen.add(hash(frozenset(H.design(h).items())))
    assert len(seen) >= 140


def test_every_change_still_makes_a_good_house():
    r = random.Random(8)
    asks = ["make the roof red", "make the walls brick", "make the wood cherry", "add a pool", "add a tower", "add a chimney", "make it taller", "make it bigger", "make it gothic", "make it a beach house", "flip it", "make the roof copper", "add a porch", "make it smaller", "make the windows purple", "no garden", "make it three floors"]
    for _ in range(60):
        h = r.choice(H.catalog())
        for ask in r.sample(asks, 4):
            h = H.change(h, ask) or h
        assert P.grade({"kind": "house", "size": h["size"], "look": "oak", "long": None, "spec": h}, r.choice((0, 90, 180, -90))) == [], h


# ---- somebody else's schematic
def test_opens_schematics(tmp_path):
    want = {k: b for k, b in B.turn(H.design(H.match("a small modern house")), (0, 0, 0), 90).items() if b != "air"}
    lo = [min(k[i] for k in want) for i in range(3)]
    f = tmp_path / "a.schem"
    f.write_bytes(B.schematic(want)[1])
    assert B.open_schematic(f) == {tuple(a - b for a, b in zip(k, lo)): v for k, v in want.items()}


@pytest.mark.parametrize("many", (2, 5, 40))
def test_opens_litematica(tmp_path, many):
    names = ["minecraft:air", "minecraft:oak_stairs", *(f"minecraft:b{i}" for i in range(many - 2))][:many]
    r, w, h, d = random.Random(many), 5, 4, 7
    bits, cells = max(2, (many - 1).bit_length()), [r.randrange(many) for _ in range(w * h * d)]
    big = sum(v << i * bits for i, v in enumerate(cells))
    row = [(big >> 64 * i) & (1 << 64) - 1 for i in range(-(-len(cells) * bits // 64))]
    t = nbtlib
    entry = lambda n: t.Compound({"Name": t.String(n), **({"Properties": t.Compound({"facing": t.String("north"), "half": t.String("top")})} if "stairs" in n else {})})
    xyz = lambda *v: t.Compound({k: t.Int(i) for k, i in zip("xyz", v)})
    f = t.File({"Regions": t.Compound({"a": t.Compound({"Position": xyz(3, 0, 9), "Size": xyz(w, h, -d), "BlockStatePalette": t.List[t.Compound]([entry(n) for n in names]), "BlockStates": t.LongArray([v - (1 << 64) if v >> 63 else v for v in row])})})}, gzipped=True)
    f.save(tmp_path / "a.litematic")
    got = B.open_schematic(tmp_path / "a.litematic")
    assert len(got) == sum(v > 0 for v in cells) and set(got.values()) <= {"oak_stairs[facing=north,half=top]", *(f"b{i}" for i in range(many))}


def test_a_schematic_cant_sneak_in_a_command(tmp_path):
    bad = {(0, 0, 0): "stone\nop somebody", (1, 0, 0): "command_block", (2, 0, 0): "stone run kill @a", (3, 0, 0): "oak_planks", (4, 0, 0): "tnt", (5, 0, 0): "chest[facing=north]{Items:[]}"}
    f = tmp_path / "bad.schem"
    f.write_bytes(B.schematic(bad)[1])
    assert set(B.open_schematic(f).values()) == {"oak_planks"}
    f.write_bytes(b"nope")
    with pytest.raises(ValueError):
        B.open_schematic(f)
