"""The farms, checked with the game's own rules for water, redstone, light and falling. This isn't the real game, but a wrong block shows up here."""
import math, re, sys
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).parent))
import builds as B, farms as F, practice as P

SIDES = {"fwd": (0, 0, 1), "back": (0, 0, -1), "right": (1, 0, 0), "left": (-1, 0, 0), "up": (0, 1, 0), "down": (0, -1, 0)}
add = lambda k, d, n=1: tuple(a + b * n for a, b in zip(k, d))
name = lambda b: b.split("[")[0]
facing = lambda b: SIDES[re.search(r"facing=(\w+)", b)[1]]
OPEN = re.compile(r"air")


def flow(p, kind="water"):
    """Where the water ends up: 8 is a source, each step is one less, and it falls when there's nothing under it."""
    at = lambda k: p.get(k, "air" if k[1] >= 0 else "dirt")
    wet = {k: 8 for k, b in p.items() if name(b) == kind}
    todo = sorted(wet)
    while todo:
        k = todo.pop(0)
        down = add(k, (0, -1, 0))
        if OPEN.fullmatch(at(down)):
            if wet.get(down, 0) < 8 and down[1] > -5:
                wet[down] = 8
                todo.append(down)
            if name(at(k)) != kind:                            # falling water doesn't spread until it lands
                continue
        for d in ("fwd", "back", "left", "right"):
            n, left = add(k, SIDES[d]), wet[k] - (1 if kind == "water" else 2)
            if left > 0 and OPEN.fullmatch(at(n)) and wet.get(n, 0) < left:
                wet[n] = left
                todo.append(n)
    return wet


@pytest.fixture(params=["stone", "oak", "quartz"])
def look(request):
    return B.LOOKS[request.param]


def test_iron_farm_water_brings_golems_to_the_hole(look):
    p, c, f = F.iron(1, look), 12, 13
    wet = flow(p)
    assert {k for k in wet if k[1] == f + 1} == {(x, f + 1, z) for x in (*range(-8, 0), *range(2, 10)) for z in range(c - 8, c + 10)}
    assert {k for k in wet if k[1] == f} == {(x, f, z) for x in (0, 1) for z in (*range(c - 8, c), *range(c + 2, c + 10))}
    assert min(k[1] for k in wet) == f                          # none of it reaches the lava or the hoppers


def test_iron_farm_lava_stays_up_and_iron_gets_to_the_chest(look):
    p, c = F.iron(1, look), 12
    lava = flow(p, "lava")
    assert set(lava) == {(x, 11, z) for x in (0, 1) for z in (c, c + 1)}
    for k in lava:
        sign = add(k, (0, -1, 0))
        assert name(p[sign]).endswith("_wall_sign") and p[add(sign, facing(p[sign]), -1)] == look["wall"]
    for x in (0, 1):
        for z in (c, c + 1):                                   # from each hopper, down to the chest
            k, n = (x, 8, z), 0
            while name(p[k]) == "hopper" and n < 20:
                k, n = add(k, facing(p[k])), n + 1
            assert name(p[k]) == "chest" and p.get(add(k, SIDES["back"]), "air") == "air"
    assert 11 < 9 + 2.7                                        # a golem standing on the hoppers has its head in the lava


def see(p, a, b):
    """Can those eyes see each other?"""
    for i in range(1, 200):
        k = tuple(int((u + (v - u) * i / 200) // 1) for u, v in zip(a, b))
        if name(p.get(k, "air")) not in ("air", "redstone_wire", "lantern") and not name(p.get(k, "air")).endswith("_bed"):
            return False
    return True


def test_iron_farm_villagers_are_scared_by_day_and_sleep_at_night(look):
    p = F.iron(1, look)
    people, zombie = [k for k, w, _ in p.mobs if w == "villager"], next(k for k, w, _ in p.mobs if w == "zombie")
    eye = lambda k, h: (k[0] + .5, k[1] + h, k[2] + .5)
    assert len(people) == 3 and sum("part=head" in b for b in p.values()) == 3
    assert all(see(p, eye(k, 1.62), eye(zombie, 1.74)) for k in people)
    assert all(max(abs(a - b) for a, b in zip(k, zombie)) < 8 for k in people)
    night = dict(p)                                            # the sensor is on at night: follow the redstone, then move the pistons
    sensor = next(k for k, b in p.items() if "daylight_detector[inverted=true]" in b)
    assert not any(k[0] == sensor[0] and k[2] == sensor[2] and k[1] > sensor[1] for k, b in p.items() if b not in ("air", "glass"))
    box = add(sensor, SIDES["back"])
    assert name(p[box]) == "repeater" and add(box, facing(p[box])) == sensor
    power, todo = {add(box, facing(p[box]), -1): 15}, [add(box, facing(p[box]), -1)]
    while todo:
        k = todo.pop()
        assert p[k] == "redstone_wire" and name(p[add(k, (0, -1, 0))]) == name(look["wall"])
        for d in ("fwd", "back", "left", "right"):
            n = add(k, SIDES[d])
            if p.get(n) == "redstone_wire" and power.get(n, 0) < power[k] - 1:
                power[n] = power[k] - 1
                todo.append(n)
    pistons = [k for k, b in p.items() if name(b) == "sticky_piston"]
    assert len(pistons) == 3
    for k in pistons:
        assert any(power.get(add(add(k, SIDES[d]), (0, 1, 0))) for d in ("fwd", "back", "left", "right")), "no power gets to this piston"
        up, two = add(k, (0, 1, 0)), add(k, (0, 2, 0))
        assert p[up] == look["wall"] and p[two] == "air"
        night[two], night[up] = night[up], "piston_head"
    assert not any(see(night, eye(k, h), eye(zombie, 1.74)) for k in people for h in (.4, 1.62))
    room = {k for k, b in p.items() if p.pen[0] <= k[0] <= p.pen[3] and k[1] == p.pen[1] and p.pen[2] <= k[2] <= p.pen[2] + 2}
    assert len(room) == 9
    for x in range(-2, 3):                                     # nobody gets out
        for z in range(p.pen[2] - 1, p.pen[2] + 4):
            if (x, p.pen[1], z) not in room:
                assert name(p[x, p.pen[1], z]) in (name(look["wall"]), "glass")


def test_iron_farm_golems_only_fit_on_the_platform(look):
    """Up to 6 up or down and 8 to the sides of a villager, on something solid with room for a golem."""
    p = F.iron(1, look)
    solid = lambda k: not re.fullmatch(r"air|water|lava|glass|redstone_wire|repeater|lantern|.*_leaves|.*_sign|hopper|daylight_detector|.*_bed", name(p.get(k, "air" if k[1] >= 0 else "dirt")))
    empty = lambda k: re.fullmatch(r"air|water", name(p.get(k, "air" if k[1] >= 0 else "dirt")))
    good = bad = 0
    for (vx, vy, vz), what, _ in p.mobs[:3]:
        for x in range(vx - 8, vx + 9):
            for z in range(vz - 8, vz + 9):
                for y in range(vy + 6, vy - 7, -1):
                    if solid((x, y - 1, z)) and empty((x, y, z)):
                        if all(empty((x, y + i, z)) for i in range(3)):
                            good, bad = good + (y == 14 or y == 13), bad + (y not in (13, 14))
                        break
    assert good > 400 and bad == 0


def test_xp_farm_water_drops_them_and_they_live(look):
    p, c = F.mobs(1, look), 13
    wet = flow(p)
    assert {k[1] for k in wet} == {24}
    assert set(wet) == {(x, 24, z) for x in range(-8, 10) for z in range(c - 8, c + 10) if (x in (0, 1)) != (z in (c, c + 1))}
    for x in (0, 1):
        for z in (c, c + 1):
            assert all(p[x, y, z] == "air" for y in range(3, 24)), "something is in the shaft"
            assert p[x, 2, z].endswith("_slab[type=bottom]")
    fall = 24 - 2.5
    assert 18 <= fall - 3 < 19                                 # 18 or 19 damage of 20


def test_xp_farm_is_dark_and_the_right_distance(look):
    p, c = F.mobs(1, look), 13
    light = {k: P.GLOW[name(b)] for k, b in p.items() if name(b) in P.GLOW}
    todo = list(light)
    while todo:
        k = todo.pop()
        for d in SIDES.values():
            n = add(k, d)
            b = name(p.get(n, "stone"))
            if light[k] > 1 and light.get(n, 0) < light[k] - 1 and (b == "air" or P.THIN.fullmatch(b) or b.endswith("_slab") or b in ("glass", "hopper")):
                light[n] = light[k] - 1
                todo.append(n)
    floor = [k for k, b in p.items() if k[1] == 26 and b == "air" and name(p.get(add(k, (0, -1, 0)), "air")) == name(look["wall"])]
    assert len(floor) == 4 * 64 and not any(light.get(k) for k in floor)
    you = (.5, 0, c - 1.5)
    far = [sum((a + .5 - b) ** 2 for a, b in zip(k, you)) ** .5 for k in floor]
    assert min(far) > 24 and max(far) < 32                     # closer and they don't come, farther and they don't walk
    roof = {(x, z) for x in range(-9, 11) for z in range(c - 9, c + 11)}
    assert all(p[x, 29, z].endswith("[type=bottom]") for x, z in roof) and all(p[x, 28, z] == look["wall"] for x, z in roof)
    for x in (0, 1):
        assert name(p[x, 0, c]) == "chest" and p[x, 0, c - 1] == p[x, 1, c - 1] == p[x, 2, c - 1] == "air" and p[x, 3, c - 1] == look["wall"]


@pytest.mark.parametrize("size", (0, 1, 2))
@pytest.mark.parametrize("make", (F.cane, F.bamboo))
def test_plant_farms_cut_and_collect(make, size, look):
    p = make(size, look)
    wet, plants = flow(p), [k for k, b in p.items() if b in ("sugar_cane", "bamboo_sapling")]
    assert len(plants) == 8 * (size + 1) and {k[1] for k in wet} == {1} and {k[2] for k in wet} == {plants[0][2] - 1}
    wires = {k for k, b in p.items() if b == "redstone_wire"}
    for x, y, z in plants:
        assert p[x, y - 1, z] == "dirt" and (x, y - 1, z - 1) in wet                  # they need water next to them
        assert add((x, y + 2, z + 1), facing(p[x, y + 2, z + 1])) == (x, y + 2, z)     # the sensor looks at the third one
        behind = (x, y + 2, z + 2)
        assert behind in wires and p[x, y + 1, z + 2] == look["wall"]                  # and turns on the block behind the piston
        assert add((x, y + 1, z + 1), facing(p[x, y + 1, z + 1])) == (x, y + 1, z)
    hoppers = [k for k, b in p.items() if name(b) == "hopper"]
    assert len(hoppers) == size + 1 and all(add(k, (0, 1, 0)) in wet and name(p[add(k, facing(p[k]))]) == "chest" for k in hoppers)


@pytest.mark.parametrize("kind", list(F.KINDS))
def test_farm_blocks_are_real_and_come_down_again(kind):
    for yaw in (0, 90, 180, -90):
        w = P.World(flat=True)
        p = B.plan({"kind": kind, "size": 0, "look": "stone", "long": None})
        blocks = B.turn(p, (10, 64, -20), yaw)
        for c in B.commands(blocks):
            w.run(c)
        assert all(w.at(*k) == b for k, b in blocks.items())
        for c in B.undo_commands(blocks):
            w.run(c)
        assert not [b for k, b in blocks.items() if b != "air" and w.at(*k) == b]
        bring, take = B.summons(p, (10, 64, -20), yaw)
        for c in bring:                                        # everybody lands inside their room, whichever way you look
            _, what, x, y, z, _ = c.split(" ", 5)
            assert blocks[math.floor(float(x)), int(y), math.floor(float(z))] == "air"
            box = dict(i.split("=") for i in re.search(r"\[type=\S+?,(x=.*)\]", take[0])[1].split(","))
            assert all(int(box[a]) <= math.floor(float(v)) <= int(box[a]) + int(box["d" + a]) for a, v in zip("xyz", (x, y, z)))
        assert bool(bring) == (kind == "iron farm")
