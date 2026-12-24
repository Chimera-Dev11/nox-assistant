"""A pretend Minecraft to practice in. It has hills, a lake and trees, it runs the commands Nox writes, and it checks a build the way a player would.
python3 tests/practice.py          scores every build
python3 tests/practice.py house    draws one to /tmp/house.png"""
import collections, json, math, random, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
import builds as B

REAL = json.loads((Path(__file__).parent / "blocks.json").read_text())
THIN = re.compile(r"air|water|.*_door|ladder|lantern|wheat|carrots|potatoes|beetroots|poppy|dandelion|cornflower|allium|azure_bluet|oxeye_daisy|.*_tulip|nether_portal|.*_fence_gate|.*_fence$|.*_pane|.*_trapdoor|.*_carpet|.*_leaves|campfire|soul_lantern")
WALK = re.compile(r"air|water|.*_door|ladder|wheat|carrots|potatoes|beetroots|poppy|dandelion|cornflower|allium|azure_bluet|oxeye_daisy|.*_tulip|nether_portal|.*_fence_gate|lava|.*_carpet")
GLOW = {"lantern": 15, "soul_lantern": 10, "campfire": 15, "sea_lantern": 15, "nether_portal": 11}
NEAR = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
name = lambda b: b.split("[")[0]


class World:
    def __init__(self, seed=1, flat=False):
        r = random.Random(seed)
        self.b, self.flat, self.seed, self.loaded = {}, flat, seed, None
        self.a = [r.uniform(0, 6) for _ in range(4)]
        if not flat:
            for _ in range(60):
                x, z = r.randint(-90, 160), r.randint(-90, 160)
                y = self.ground(x, z) + 1
                if y > 62:
                    for i in range(5):
                        self.b[x, y + i, z] = "oak_log"
                    for dx in range(-2, 3):
                        for dz in range(-2, 3):
                            self.b.setdefault((x + dx, y + 4, z + dz), "oak_leaves")

    def ground(self, x, z):
        if self.flat:
            return 63
        return round(66 + 6 * math.sin(x / 17 + self.a[0]) + 5 * math.cos(z / 23 + self.a[1]) + 2 * math.sin((x + z) / 9 + self.a[2]))

    def at(self, x, y, z):
        if (x, y, z) in self.b:
            return self.b[x, y, z]
        g = self.ground(x, z)
        return "stone" if y < g - 3 else "dirt" if y < g else "grass_block" if y == g else "water" if y <= 61 else "air"

    def top(self, x, z):
        """motion_blocking_no_leaves: the first free spot above everything solid or wet."""
        y = 200
        while y > -60 and (name(self.at(x, y, z)) in ("air",) or name(self.at(x, y, z)).endswith("_leaves") or name(self.at(x, y, z)) in ("dandelion", "poppy", "ladder", "wheat")):
            y -= 1
        return y + 1

    def check(self, block):
        """The real game has to know this block, in the oldest and the newest version."""
        n, props = name(block), re.findall(r"(\w+)=(\w+)", block)
        for version, known in REAL.items():
            assert n in known, f"{n} isn't a block in {version}"
            for k, v in props:
                assert v in known[n].get(k, []), f"{n} can't have {k}={v} in {version}"

    def run(self, line, base=(0, 0, 0)):
        w = line.split()
        if w[0] == "execute":
            i, pos = 1, base
            while w[i] != "run":
                if w[i:i + 2] == ["positioned", "over"]:
                    pos, i = (pos[0], self.top(pos[0], pos[2]), pos[2]), i + 3
                elif w[i] == "positioned":
                    pos, i = tuple(map(int, w[i + 1:i + 4])), i + 4
                elif w[i] in ("if", "unless") and w[i + 1] == "block":
                    spot = self.spot(w[i + 2:i + 5], pos)
                    if (name(self.at(*spot)) == w[i + 5].removeprefix("minecraft:")) != (w[i] == "if"):
                        return 0
                    i += 6
                else:
                    raise AssertionError(f"I don't know: {line}")
            return self.run(" ".join(w[i + 1:]), pos)
        if w[0] == "setblock":
            spot, block = self.spot(w[1:4], base), w[4].removeprefix("minecraft:")
            self.check(block)
            self.b[spot] = block
            return 1
        assert w[0] == "fill", line
        a, b, block = self.spot(w[1:4], base), self.spot(w[4:7], base), w[7].removeprefix("minecraft:")
        self.check(block)
        lo, hi = [min(p) for p in zip(a, b)], [max(p) for p in zip(a, b)]
        assert math.prod(h - l + 1 for l, h in zip(lo, hi)) <= 32768, "too many blocks for one command"
        only = w[9] if len(w) > 9 and w[8] == "replace" else None
        n = 0
        for x in range(lo[0], hi[0] + 1):
            for y in range(lo[1], hi[1] + 1):
                for z in range(lo[2], hi[2] + 1):
                    here = name(self.at(x, y, z))
                    if only and not (here.endswith("_log") if only == "#minecraft:logs" else here == only.removeprefix("minecraft:")):
                        continue
                    self.b[x, y, z] = block
                    n += 1
        return n

    @staticmethod
    def spot(words, base):
        return tuple(b + int(w[1:] or 0) if w.startswith("~") else int(w) for w, b in zip(words, base))


def reach(world, start, box, step=1):
    """Everywhere a player can walk, climb or drop to from here."""
    free = lambda x, y, z: WALK.fullmatch(name(world.at(x, y, z)))
    stand = lambda x, y, z: free(x, y, z) and free(x, y + 1, z) and (not free(x, y - 1, z) or name(world.at(x, y, z)) in ("ladder", "water") or name(world.at(x, y - 1, z)) in ("ladder", "water"))
    seen, todo = {start}, collections.deque([start])
    while todo:
        x, y, z = todo.popleft()
        spots = [(x + dx, y + dy, z + dz) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)) for dy in (1, 0, -1, -2, -3)]
        if name(world.at(x, y, z)) in ("ladder", "water"):
            spots.append((x, y + 1, z))
        if name(world.at(x, y - 1, z)) in ("ladder", "water"):
            spots.append((x, y - 1, z))
        for s in spots:
            if s not in seen and all(lo - 4 <= v <= hi + 4 for v, (lo, hi) in zip(s, box)) and stand(*s) and (s[1] <= y or free(x, y + 2, z) or (s[0], s[2]) == (x, z)):
                seen.add(s)
                todo.append(s)
    return seen


def grade(want, yaw=0, world=None, at=None):
    """[what's wrong with it], after building it with the real commands."""
    world = world or World(flat=True)
    at = at or (0, 64, 0)
    p = B.plan(want)
    blocks, bad = B.turn(p, at, yaw), []
    for c in B.commands(blocks):
        try:
            world.run(c)
        except AssertionError as e:
            bad.append(str(e))
    wrong = {k: b for k, b in blocks.items() if world.at(*k) != b}
    if wrong:
        bad.append(f"{len(wrong)} blocks came out different: {next(iter(wrong.items()))}")
    box = [(min(k[i] for k in blocks), max(k[i] for k in blocks)) for i in range(3)]
    walk = reach(world, at, box)
    kind = want["kind"]
    near = lambda k: any((k[0] + dx, k[1] + dy, k[2] + dz) in walk for dx in (-1, 0, 1) for dy in (-1, 0, 1, -2) for dz in (-1, 0, 1))
    for k, b in blocks.items():                                # you can get to the things you use
        if re.match(r"chest|.*_bed\[part=foot|crafting_table|furnace", b) and not near(k) and kind != "iron farm":
            bad.append(f"can't get to the {name(b)}")
    if kind == "nether portal" and not any(name(world.at(*k)) == "nether_portal" for k in walk):
        bad.append("can't get in")
    if kind in ("tower", "lighthouse", "castle", "treehouse"):
        up = max(y for _, y, _ in walk) - at[1]
        if up < {"tower": 10, "lighthouse": 10, "castle": 5, "treehouse": 7}[kind]:
            bad.append(f"can't climb it, only {up} up")
    for k, b in blocks.items():                                # things that need something to hold them
        n, (x, y, z) = name(b), k
        under, over = name(world.at(x, y - 1, z)), name(world.at(x, y + 1, z))
        if n in ("lantern", "soul_lantern"):
            hold = over if "hanging=true" in b else under
            if WALK.fullmatch(hold) or hold == "lantern":
                bad.append(f"a lantern has nothing to hold it ({hold})")
        if n == "ladder":
            d = {"south": (0, -1), "north": (0, 1), "east": (-1, 0), "west": (1, 0)}[re.search(r"facing=(\w+)", b)[1]]
            if THIN.fullmatch(name(world.at(x + d[0], y, z + d[1]))):
                bad.append("a ladder has no wall behind it")
        if n in ("wheat", "carrots", "potatoes", "beetroots") and under != "farmland":
            bad.append(f"{n} isn't on farmland")
        if re.fullmatch(r"poppy|dandelion|cornflower|allium|azure_bluet|oxeye_daisy|.*_tulip", n) and under not in ("grass_block", "dirt"):
            bad.append("a flower isn't on grass")
        if n.endswith("_door") and "half=lower" in b and WALK.fullmatch(under):
            bad.append("a door is in the air")
        if n == "farmland" and over not in ("wheat", "carrots", "potatoes", "beetroots", "air", "lantern"):
            bad.append("something is on top of the farmland")
        if n == "farmland" and not any(name(world.at(x + dx, y, z + dz)) == "water" for dx in range(-4, 5) for dz in range(-4, 5)):
            bad.append("farmland is too far from water")
        if n == "water" and kind != "mine" and "farm" not in kind or n == "water" and kind == "crop farm":
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if name(world.at(x + dx, y, z + dz)) == "air" and not (kind == "fountain" and y > at[1]):
                    bad.append("the water leaks out")
    solid = {k for k, b in blocks.items() if b != "air"}         # nothing floats
    held, todo = set(), [k for k in solid if k[1] <= at[1]]
    while todo:
        k = todo.pop()
        if k in held:
            continue
        held.add(k)
        todo += [n for n in ((k[0] + a, k[1] + b, k[2] + c) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1) if abs(a) + abs(b) + abs(c) < 3) if n in solid and n not in held]      # roof steps touch by their edges
    if solid - held:
        bad.append(f"{len(solid - held)} blocks float in the air, like {blocks[min(solid - held)]}")
    if kind in ("house", "greenhouse"):                  # closed: no way out but the door
        inside = next(iter(B.turn({getattr(p, "inside", (0, 1, 5)): "air"}, at, yaw)))
        seen, todo = {inside}, [inside]
        while todo:
            k = todo.pop()
            if any(not lo - 1 <= v <= hi + 1 for v, (lo, hi) in zip(k, box)):
                bad.append("there's a hole in it")
                break
            for d in NEAR:
                n = tuple(a + b for a, b in zip(k, d))
                if n not in seen and name(world.at(*n)) in ("air", "lantern", "soul_lantern", "ladder", "wheat", "carrots", "potatoes") or n not in seen and name(world.at(*n)).endswith("_carpet") or n not in seen and name(world.at(*n)).endswith("_fence"):
                    seen.add(n)
                    todo.append(n)
        light = {k: GLOW[name(b)] for k, b in blocks.items() if name(b) in GLOW}      # monsters only come where it's fully dark
        q = collections.deque(light)
        while q:
            k = q.popleft()
            for d in NEAR:
                n = tuple(a + b for a, b in zip(k, d))
                if light[k] > 1 and light.get(n, 0) < light[k] - 1 and THIN.fullmatch(name(world.at(*n))):
                    light[n] = light[k] - 1
                    q.append(n)
        dark = [k for k in seen if k[1] == at[1] and not light.get(k)] if "there's a hole in it" not in bad else []
        if dark:
            bad.append(f"{len(dark)} dark spots inside")
            want["dark"] = [tuple(a - b for a, b in zip(k, at)) for k in dark[:6]]
    for c in B.undo_commands(blocks):
        world.run(c)
    if any(world.at(*k) == b for k, b in blocks.items() if b != "air" and not b.startswith("water")):
        bad.append("taking it away left some of it")
    return list(dict.fromkeys(bad))


def every(looks=None):
    for kind in B.KINDS:
        for size in (0, 1, 2):
            for look in looks or B.LOOKS:
                if kind != "house":
                    yield {"kind": kind, "size": size, "look": look, "long": None}
    if looks is None or "oak" in looks:
        yield from ({"kind": "house", "size": h["size"], "look": "oak", "long": None, "spec": h} for h in B.homes.catalog()[:: 1 if looks == "all" else 23])


COLORS = {"glass": (190, 225, 235), "water": (60, 110, 230), "lantern": (255, 200, 90), "sea_lantern": (220, 245, 240), "grass_block": (105, 160, 70), "dirt_path": (165, 135, 80), "gravel": (135, 130, 128), "farmland": (100, 65, 40), "ladder": (150, 115, 65),
          "wheat": (215, 185, 80), "carrots": (240, 140, 40), "potatoes": (190, 170, 80), "beetroots": (170, 50, 60), "obsidian": (30, 20, 45), "nether_portal": (140, 50, 220), "hay_block": (210, 175, 50), "chest": (160, 110, 45), "dirt": (130, 95, 65), "stone": (125, 125, 125)}
WORDS = [("quartz", (236, 230, 222)), ("white", (232, 232, 232)), ("red_", (165, 50, 45)), ("blackstone", (50, 45, 55)), ("dark_oak", (75, 50, 30)), ("spruce", (115, 85, 50)), ("birch", (200, 180, 125)), ("jungle", (160, 115, 80)), ("acacia", (170, 90, 50)),
         ("mangrove", (120, 50, 45)), ("cherry", (230, 170, 175)), ("cobblestone", (115, 115, 115)), ("stone_brick", (125, 125, 128)), ("smooth_stone", (160, 160, 160)), ("brick", (150, 85, 70)), ("sandstone", (220, 205, 155)), ("diamond", (95, 230, 215)), ("gold", (250, 215, 65)),
         ("leaves", (65, 120, 45)), ("log", (110, 85, 50)), ("cyan", (30, 130, 140)), ("blue", (50, 60, 150)), ("brown", (110, 75, 50)), ("oak", (170, 135, 80)), ("poppy", (220, 50, 40)), ("dandelion", (250, 215, 60)), ("tulip", (240, 150, 170)), ("corn", (80, 110, 220)), ("allium", (180, 110, 220)), ("daisy", (235, 235, 235)), ("bluet", (225, 235, 225))]


def draw(blocks, path, scale=7, flip=True):
    """A picture of it from the corner, like a map in a game."""
    from PIL import Image, ImageDraw
    show = {k: b for k, b in blocks.items() if b != "air"}
    color = lambda n: COLORS.get(n) or next((c for w, c in WORDS if w in n), (150, 140, 130))
    s = scale
    put = lambda x, y, z: ((x - z) * s, (x + z) * s / 2 - y * s)
    sx = -1 if flip else 1
    pts = [put(sx * x, y, sx * z) for x, y, z in show]
    w0, h0 = min(p[0] for p in pts) - 2 * s, min(p[1] for p in pts) - 3 * s
    im = Image.new("RGB", (int(max(p[0] for p in pts) - w0 + 3 * s), int(max(p[1] for p in pts) - h0 + 3 * s)), (24, 28, 44))
    d = ImageDraw.Draw(im)
    for (x, y, z), b in sorted(show.items(), key=lambda i: (sx * i[0][0] + sx * i[0][2], i[0][1])):
        n = name(b)
        X, Y = put(sx * x, y, sx * z)
        X, Y, c = X - w0, Y - h0, color(n)
        small = s * .35 if re.fullmatch(r"lantern|ladder|.*_fence|.*_door|wheat|carrots|potatoes|beetroots|poppy|dandelion|.*_tulip|cornflower|allium|azure_bluet|oxeye_daisy", n) else 0
        tall = s * (.5 if "_slab" in n else .75 if "_stairs" in n else 1)
        X2, t = s - small, Y + s - tall
        shade = lambda k: tuple(int(v * k) for v in c)
        d.polygon([(X - X2, t), (X, t - X2 / 2), (X + X2, t), (X, t + X2 / 2)], fill=c)
        d.polygon([(X - X2, t), (X, t + X2 / 2), (X, t + X2 / 2 + tall), (X - X2, t + tall)], fill=shade(.75))
        d.polygon([(X + X2, t), (X, t + X2 / 2), (X, t + X2 / 2 + tall), (X + X2, t + tall)], fill=shade(.58))
    im.save(path)
    return im


if __name__ == "__main__":
    if len(sys.argv) > 1:
        w = B.understand(" ".join(sys.argv[1:]))
        draw(B.plan(w), f"/tmp/{w['kind'].replace(' ', '-')}.png")
        print(w, grade(w))
    else:
        total = good = 0
        fails = collections.OrderedDict()
        for w in every(("oak", "stone", "quartz")):
            bad = grade(w)
            total += 1
            good += not bad
            if bad:
                fails.setdefault(w["kind"], []).append((w["size"], w["look"], bad))
        print(f"{good} of {total} are right")
        for k, v in fails.items():
            print(k, len(v), v[0])
