"""Everything Nox can build in Minecraft. A build is a plan: {(right, up, forward): block}, seen from where you stand.
right and forward start at 0 at your feet, up 0 is the block your feet are in, and -1 is the ground.
Directions inside a plan are fwd, back, left and right, and turn into real ones once we know which way you look."""
import re
import farms
import homes

WOODS = ("oak", "spruce", "birch", "jungle", "acacia", "dark_oak", "mangrove", "cherry")
SIDES = ("fwd", "right", "back", "left")
COMPASS = ("south", "west", "north", "east")                   # clockwise from yaw 0
STEP = {"south": (0, 1), "west": (-1, 0), "north": (0, -1), "east": (1, 0)}
AIR = "air"


def wood_look(w):
    return {"wall": f"{w}_planks", "post": f"{w}_log", "roof": f"{w}_stairs", "slab": f"{w}_slab", "floor": f"{w}_planks", "door": f"{w}_door", "fence": f"{w}_fence", "gate": f"{w}_fence_gate", "wood": w}


def stone_look(wall, stairs, slab, post=None, wood="oak", fence=None):
    return {"wall": wall, "post": post or wall, "roof": stairs, "slab": slab, "floor": f"{wood}_planks", "door": f"{wood}_door", "fence": fence or f"{wood}_fence", "gate": f"{wood}_fence_gate", "wood": wood}


LOOKS = {**{w: wood_look(w) for w in WOODS},
         "stone": stone_look("stone_bricks", "stone_brick_stairs", "stone_brick_slab", "chiseled_stone_bricks", "spruce"), "cobblestone": stone_look("cobblestone", "cobblestone_stairs", "cobblestone_slab", "oak_log"),
         "brick": stone_look("bricks", "dark_oak_stairs", "dark_oak_slab", "stone_bricks", "dark_oak"), "sandstone": stone_look("smooth_sandstone", "sandstone_stairs", "sandstone_slab", "cut_sandstone", "acacia"),
         "quartz": stone_look("quartz_block", "quartz_stairs", "quartz_slab", "quartz_pillar", "birch"), "blackstone": stone_look("polished_blackstone_bricks", "polished_blackstone_brick_stairs", "polished_blackstone_brick_slab", "chiseled_polished_blackstone", "dark_oak"),
         "white": stone_look("white_concrete", "dark_oak_stairs", "dark_oak_slab", "stripped_oak_log", "dark_oak"), "red": stone_look("red_terracotta", "dark_oak_stairs", "dark_oak_slab", "stripped_dark_oak_log", "dark_oak"),
         "glass": stone_look("glass", "quartz_stairs", "quartz_slab", "quartz_pillar", "birch"), "diamond": stone_look("diamond_block", "quartz_stairs", "quartz_slab", "quartz_pillar", "birch"), "gold": stone_look("gold_block", "quartz_stairs", "quartz_slab", "quartz_pillar", "birch")}
LOOK_WORDS = {"dark_oak": r"dark ?oak", "oak": r"oak|wood(?:en)?", "spruce": r"spruce|log|cabin", "birch": r"birch", "jungle": r"jungle", "acacia": r"acacia", "mangrove": r"mangrove", "cherry": r"cherry|pink", "cobblestone": r"cobble(?:stone)?",
              "sandstone": r"sand(?:stone)?|desert", "blackstone": r"black(?:stone)?|dark|evil", "stone": r"stone|rock|medieval", "brick": r"bricks?", "quartz": r"quartz|fancy|marble|rich", "white": r"white|modern", "red": r"red", "glass": r"glass", "diamond": r"diamonds?", "gold": r"gold(?:en)?"}


class Plan(dict):
    """Blocks by place. Later ones win."""
    def box(self, x1, y1, z1, x2, y2, z2, block):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            for y in range(min(y1, y2), max(y1, y2) + 1):
                for z in range(min(z1, z2), max(z1, z2) + 1):
                    self[x, y, z] = block

    def walls(self, x1, y1, z1, x2, y2, z2, block):
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self[x, y, z1] = self[x, y, z2] = block
            for z in range(z1, z2 + 1):
                self[x1, y, z] = self[x2, y, z] = block

    def door(self, x, y, z, block, facing="fwd"):
        self[x, y, z] = f"{block}[half=lower,facing={facing}]"
        self[x, y + 1, z] = f"{block}[half=upper,facing={facing}]"

    def bed(self, x, y, z, color="red"):
        """Foot at z, head one further."""
        self[x, y, z] = f"{color}_bed[part=foot,facing=fwd]"
        self[x, y, z + 1] = f"{color}_bed[part=head,facing=fwd]"

    def light(self, x, y, z, hanging=False):
        self[x, y, z] = "lantern[hanging=true]" if hanging else "lantern[hanging=false]"


# ---- the builds. Each one gets how big (0 small, 1 normal, 2 big) and what it looks like
def gable(p, x1, x2, y, z1, z2, look):
    """A pointed roof, with the triangles at the front and back filled in."""
    a, b = x1 - 1, x2 + 1
    while a < b:
        for z in range(z1 - 1, z2 + 2):
            p[a, y, z] = f"{look['roof']}[half=bottom,facing=right]"
            p[b, y, z] = f"{look['roof']}[half=bottom,facing=left]"
        for x in range(a + 1, b):
            p[x, y, z1] = p[x, y, z2] = look["wall"]
        a, b, y = a + 1, b - 1, y + 1
    if a == b:
        for z in range(z1 - 1, z2 + 2):
            p[a, y, z] = f"{look['slab']}[type=bottom]"
            if z1 <= z <= z2:
                p[a, y - 1, z] = p.get((a, y - 1, z), look["wall"]) if z in (z1, z2) else p.get((a, y - 1, z), AIR)


def hall(size, look, near=2):
    p, r, deep, tall = Plan(), 3 + size, 6 + 2 * size, 3 + (size > 0)
    z1, z2 = near, near + deep
    p.box(-r, 0, z1, r, tall + r + 3, z2, AIR)
    p.box(-r, -1, z1, r, -1, z2, look["floor"])
    p.walls(-r, 0, z1, r, tall - 1, z2, look["wall"])
    for x in (-r, r):
        for z in (z1, z2):
            p.box(x, 0, z, x, tall - 1, z, look["post"])
    gable(p, -r, r, tall, z1, z2, look)
    for z in range(z1 + 2, z2 - 1, 3):
        for x in (-r, r):
            p.box(x, 1, z, x, 1 + (size > 1), z, "glass")
    for x in (-r + 2, r - 2):
        p[x, 1, z1] = p[x, 1, z2] = "glass"
    p.box(-1, -1, z1 - 1, 1, -1, z1 - 1, look["floor"])
    p.box(-1, 0, z1 - 1, 1, 2, z1 - 1, AIR)
    p.door(0, 0, z1, look["door"])
    p.light(1, 0, z1 - 1)
    p.bed(-r + 1, 0, z2 - 2)
    p[r - 1, 0, z2 - 1] = "chest[facing=back]"
    p[r - 2, 0, z2 - 1] = "crafting_table"
    p[r - 1, 0, z2 - 2] = "furnace[facing=left]"
    p[r - 1, 0, z2 - 3] = "bookshelf"
    for z in range(z1 + 2, z2, 4):
        p.box(-r, tall, z, r, tall, z, look["post"] if not look["post"].endswith("_log") else look["post"] + "[axis=side]")
        for x in (-r + 2, r - 2):
            p.light(x, tall - 1, z, True)
    p.light(0, tall - 1, z1 + 2, True)
    return p


def tower(size, look, near=2, top=None):
    p, r, tall = Plan(), 3 + size, 10 + 6 * size
    cz = near + r
    p.box(-r - 1, 0, near - 1, r + 1, tall + 3, cz + r + 1, AIR)
    p.box(-r, -1, near, r, -1, cz + r, look["wall"])
    p.walls(-r, 0, near, r, tall, cz + r, look["wall"])
    for y in range(4, tall, 5):
        p[0, y, near] = p[-r, y, cz] = p[r, y, cz] = "glass"
    p.box(-r - 1, tall, near - 1, r + 1, tall, cz + r + 1, look["wall"])
    for i, (x, z) in enumerate(ring(-r - 1, near - 1, r + 1, cz + r + 1)):
        p[x, tall + 1, z] = look["wall"] if i % 2 == 0 else AIR
    p.door(0, 0, near, look["door"])
    for y in range(0, tall + 1):
        p[0, y, cz + r - 1] = "ladder[facing=back]"
    p.light(-r + 1, 0, near + 1)
    for y in range(6, tall - 1, 6):
        p[r - 1, y, cz] = look["wall"]
        p.light(r - 1, y + 1, cz)
    p.light(-r, tall + 1, near)
    p.light(r, tall + 1, near)
    if top:
        top(p, r, tall, cz)
    return p


def ring(x1, z1, x2, z2):
    """The squares around the edge, in order."""
    return ([(x, z1) for x in range(x1, x2)] + [(x2, z) for z in range(z1, z2)] + [(x, z2) for x in range(x2, x1, -1)] + [(x1, z) for z in range(z2, z1, -1)])


def lighthouse(size, look):
    def top(p, r, tall, cz):
        p.box(-1, tall + 1, cz - 1, 1, tall + 3, cz + 1, "glass")
        p[0, tall + 1, cz] = p[0, tall + 2, cz] = p[0, tall + 3, cz] = "sea_lantern"
        p.box(-1, tall + 4, cz - 1, 1, tall + 4, cz + 1, "red_concrete")
        for (x, y, z), b in list(p.items()):                    # red and white stripes
            if b == look["wall"] and 0 <= y < tall:
                p[x, y, z] = "red_concrete" if y // 3 % 2 else "white_concrete"
        p[0, tall, cz + r - 1] = "ladder[facing=back]"
    return tower(size, look, top=top)


def castle(size, look):
    p, r, tall = Plan(), 8 + 3 * size, 5 + size
    z1, z2 = 3, 3 + 2 * r
    p.box(-r - 1, 0, z1 - 1, r + 1, tall + 6, z2 + 1, AIR)
    p.box(-r, -1, z1, r, -1, z2, "cobblestone")
    p.walls(-r, 0, z1, r, tall, z2, look["wall"])
    p.walls(-r + 1, tall - 1, z1 + 1, r - 1, tall - 1, z2 - 1, look["wall"])                  # a path along the top to walk on
    for i, (x, z) in enumerate(ring(-r, z1, r, z2)):
        p[x, tall + 1, z] = look["wall"] if i % 2 == 0 else AIR
    for x in (-r, r):
        for z in (z1, z2):
            p.box(x - 1, 0, z - 1, x + 1, tall + 3, z + 1, look["wall"])
            for i, (a, b) in enumerate(ring(x - 1, z - 1, x + 1, z + 1)):
                p[a, tall + 4, b] = look["wall"] if i % 2 == 0 else AIR
            p.light(x, tall + 4, z)
    p.box(-1, 0, z1, 1, 2, z1, AIR)                              # the way in
    p.box(-1, 3, z1, 1, 3, z1, look["post"])
    p.box(-1, -1, z1 - 1, 1, -1, z1 - 1, "cobblestone")
    for y in range(0, tall):
        p[-r + 1, y, z1 + 4] = "ladder[facing=right]"
    keep = hall(size, look, near=z1 + r - 2)                   # a hall in the middle
    for k, b in keep.items():
        if k[2] <= z2 - 2:
            p[k] = b
    for x in range(-r + 3, r - 1, 5):
        p.light(x, 0, z1 + 2)
        p.light(x, 0, z2 - 2)
    for z in range(z1 + 3, z2 - 2, 4):
        p.light(-r + 2, 0, z)
        p.light(r - 2, 0, z)
    return p


def barn(size, look):
    red = {**look, "wall": "red_terracotta", "post": "stripped_oak_log", "floor": "coarse_dirt", "roof": "dark_oak_stairs", "slab": "dark_oak_slab"} if look["wall"] == "oak_planks" else look
    p, r, deep = Plan(), 5 + size, 10 + 2 * size
    z1, z2 = 2, 2 + deep
    p.box(-r, 0, z1, r, 5 + r + 2, z2, AIR)
    p.box(-r, -1, z1, r, -1, z2, red["floor"])
    p.walls(-r, 0, z1, r, 4, z2, red["wall"])
    for x in (-r, r):
        for z in (z1, z2):
            p.box(x, 0, z, x, 4, z, red["post"])
    gable(p, -r, r, 5, z1, z2, red)
    p.box(-1, 0, z1, 1, 2, z1, AIR)
    for x in (-1, 0, 1):
        p[x, 0, z1] = f"{look['gate']}[facing=fwd]"
    for z in range(z1 + 3, z2 - 1, 3):                           # stalls
        for x in range(2, r):
            p[x, 0, z] = p[-x, 0, z] = look["fence"]
    for z in range(z1 + 2, z2, 3):
        p.light(0, 0, z) if z % 2 else None
        p.box(-r, 5, z, r, 5, z, red["post"] + ("[axis=side]" if red["post"].endswith("_log") else ""))
        p.light(-2, 4, z, True)
        p.light(2, 4, z, True)
    for z in (z2 - 1,):
        for x in (r - 1, r - 2, -r + 1, -r + 2):
            p[x, 0, z] = "hay_block"
        p[r - 1, 1, z] = p[-r + 1, 1, z] = "hay_block"
    return p


def farm(size, look, near=2):
    p, r = Plan(), 4 + 2 * size
    z1, z2 = near, near + 2 * r
    p.box(-r - 1, 0, z1 - 1, r + 1, 2, z2 + 1, AIR)
    crops = ("wheat[age=7]", "carrots[age=7]", "potatoes[age=7]", "beetroots[age=3]")
    for x in range(-r, r + 1):
        for z in range(z1, z2 + 1):
            p[x, -2, z] = "dirt"
            if x % 6 == 0:
                p[x, -1, z] = "water"
            else:
                p[x, -1, z] = "farmland[moisture=7]"
                p[x, 0, z] = crops[(z - z1) // 2 % 4]
    for x, z in ring(-r - 1, z1 - 1, r + 1, z2 + 1):
        p[x, -1, z] = look["post"]
        p[x, 0, z] = look["fence"]
    for x in (-r - 1, r + 1):
        for z in (z1 - 1, z2 + 1):
            p.light(x, 1, z)
    p[1, 0, z1 - 1] = f"{look['gate']}[facing=fwd]"
    return p


def pen(size, look):
    p, r = Plan(), 4 + 2 * size
    z1, z2 = 2, 2 + 2 * r
    p.box(-r, 0, z1, r, 2, z2, AIR)
    p.box(-r, -1, z1, r, -1, z2, "grass_block")
    for x, z in ring(-r, z1, r, z2):
        p[x, 0, z] = look["fence"]
    p[0, 0, z1] = f"{look['gate']}[facing=fwd]"
    for x in (-r, r):
        for z in (z1, z2):
            p.light(x, 1, z)
    p[r - 1, 0, z2 - 1] = "hay_block"
    p[-r + 1, 0, z2 - 1] = "water_cauldron[level=3]"
    return p


def pool(size, look):
    p, r, deep = Plan(), 3 + size, 7 + 3 * size
    z1, z2 = 3, 3 + deep
    p.box(-r - 1, 0, z1 - 1, r + 1, 2, z2 + 1, AIR)
    p.box(-r - 1, -4, z1 - 1, r + 1, -1, z2 + 1, "quartz_block")
    p.box(-r, -3, z1, r, -1, z2, "water")
    for x in (-r + 1, r - 1):
        for z in (z1 + 1, z2 - 1):
            p[x, -4, z] = "sea_lantern"
    for z in range(z1 + 1, z2, 3):
        p[r + 1, 0, z] = "oak_stairs[facing=right,half=bottom]"
    return p


def fountain(size, look):
    p, r = Plan(), 3 + size
    cz = 3 + r
    p.box(-r, 0, 3, r, 5, cz + r, AIR)
    p.box(-r, -1, 3, r, -1, cz + r, look["wall"])
    for x, z in ring(-r, 3, r, cz + r):
        p[x, 0, z] = look["wall"]
    for x in range(-r + 1, r):
        for z in range(4, cz + r):
            p[x, 0, z] = "water"
    p.box(0, 0, cz, 0, 3, cz, look["wall"])
    p[0, 4, cz] = "water"
    for x in (-r, r):
        for z in (3, cz + r):
            p.light(x, 1, z)
    return p


def garden(size, look):
    p, r = Plan(), 4 + 2 * size
    z1, z2 = 2, 2 + 2 * r
    flowers = ("poppy", "dandelion", "cornflower", "allium", "azure_bluet", "oxeye_daisy", "pink_tulip", "orange_tulip")
    p.box(-r, 0, z1, r, 2, z2, AIR)
    for x in range(-r, r + 1):
        for z in range(z1, z2 + 1):
            path = x == 0 or z == z1 + r
            p[x, -1, z] = "gravel" if path else "grass_block"
            if not path and (x + z) % 2 == 0:
                p[x, 0, z] = flowers[(abs(x) * 3 + z) % len(flowers)]
    for x, z in ring(-r, z1, r, z2):
        if x != 0:
            p[x, -1, z] = "grass_block"
            p[x, 0, z] = f"{look['wood']}_leaves[persistent=true]"
    for x in (-1, 1):
        for z in (z1 + r - 1, z1 + r + 1):
            p.light(x, 0, z)
    return p


def bridge(size, look, long=None):
    p, n = Plan(), max(4, min(200, long or 14 + 10 * size))
    for z in range(1, n + 1):
        p.box(-1, 0, z, 1, 2, z, AIR)
        p.box(-2, -1, z, 2, -1, z, look["floor"])
        p[-2, 0, z] = p[2, 0, z] = look["fence"]
        if z % 6 == 1 or z == n:
            p.light(-2, 1, z)
            p.light(2, 1, z)
    return p


def wall(size, look, long=None):
    p, n, tall = Plan(), max(4, min(200, long or 16 + 10 * size)), 3 + size
    a = -(n // 2)
    p.box(a, 0, 3, a + n - 1, tall, 3, look["wall"])
    for i in range(n):
        p[a + i, tall + 1, 3] = look["wall"] if i % 2 == 0 else AIR
    p.box(0, 0, 3, 0, 1, 3, AIR)
    p.door(0, 0, 3, look["door"])
    for i in range(2, n, 8):
        p[a + i, 0, 2] = look["wall"]
        p.light(a + i, 1, 2)
    return p


def pyramid(size, look):
    p, r = Plan(), 7 + 4 * size
    cz = 3 + r
    p.box(-r, -1, 3, r, -1, cz + r, "smooth_sandstone")
    for y in range(r + 1):
        for x, z in ring(-r + y, 3 + y, r - y, cz + r - y) if y < r else [(0, cz)]:
            p[x, y, z] = "sandstone" if y < r else "gold_block"
        if y < r:                                                # two thick, so the steps hold each other
            p.box(-r + y + 1, y, 4 + y, r - y - 1, y, cz + r - y - 1, "sandstone")
        if y < r - 2:
            p.box(-r + y + 2, y, 5 + y, r - y - 2, y, cz + r - y - 2, AIR)
    p.box(0, 0, 3, 0, 2, 5, AIR)
    for x, z in ((-r + 3, 6), (r - 3, 6), (-r + 3, cz + r - 3), (r - 3, cz + r - 3), (0, cz + 3), (3, cz), (-3, cz)):
        p.light(x, 0, z)
    p[0, 0, cz] = "chest[facing=back]"
    return p


def greenhouse(size, look):
    glass = {**look, "wall": "glass", "roof": "quartz_stairs", "slab": "quartz_slab", "post": "quartz_block"}
    p, r, deep = Plan(), 3 + size, 8 + 2 * size
    z1, z2 = 2, 2 + deep
    p.box(-r, 0, z1, r, 5, z2, AIR)
    p.box(-r, -1, z1, r, -1, z2, "quartz_block")
    p.walls(-r, 0, z1, r, 3, z2, "glass")
    p.box(-r, 4, z1, r, 4, z2, "glass")
    for x in (-r, r):
        for z in (z1, z2):
            p.box(x, 0, z, x, 4, z, glass["post"])
    for z in range(z1 + 2, z2):
        for x in range(1, r):
            for s in (-1, 1):
                p[s * x, -2, z] = "dirt"
                p[s * x, -1, z] = "farmland[moisture=7]" if x < r - 1 or r == 2 else "water"
                if x < r - 1 or r == 2:
                    p[s * x, 0, z] = ("wheat[age=7]", "carrots[age=7]", "potatoes[age=7]")[z % 3]
    p.door(0, 0, z1, look["door"])
    p.box(0, -1, z1 - 1, 0, -1, z1 - 1, "quartz_block")
    for z in range(z1 + 2, z2, 3):
        p.light(0, 3, z, True)
    return p


def treehouse(size, look):
    p, tall, r = Plan(), 7 + 2 * size, 3 + size
    cz = 4 + r
    log = f"{look['wood']}_log" if look["wood"] in WOODS else "oak_log"
    p.box(-r - 2, 0, 2, r + 2, tall + 7, cz + r + 2, AIR)
    p.box(-1, -1, cz - 1, 1, tall - 1, cz + 1, log)
    for y in range(0, tall + 1):
        p[0, y, cz - 2] = "ladder[facing=back]"
    p.box(-r - 1, tall, cz - r - 1, r + 1, tall, cz + r + 1, look["floor"])
    p[0, tall, cz - 2] = "ladder[facing=back]"
    p[0, tall, cz - 1] = look["floor"]
    for x, z in ring(-r - 1, cz - r - 1, r + 1, cz + r + 1):
        p[x, tall + 1, z] = look["fence"]
    p.walls(-r + 1, tall + 1, cz - 1, r - 1, tall + 3, cz + r, look["wall"])
    leaves = f"{look['wood'] if look['wood'] in WOODS else 'oak'}_leaves[persistent=true]"
    p.box(-r, tall + 4, cz - 2, r, tall + 4, cz + r + 1, leaves)
    p.box(-r + 1, tall + 5, cz - 1, r - 1, tall + 5, cz + r, leaves)
    p.box(-1, tall + 6, cz, 1, tall + 6, cz + 1, leaves)
    p.door(0, tall + 1, cz - 1, look["door"])
    p[-r + 1, tall + 2, cz + 1] = p[r - 1, tall + 2, cz + 1] = "glass"
    p.bed(-r + 2, tall + 1, cz + r - 2)
    p[r - 2, tall + 1, cz + r - 1] = "chest[facing=back]"
    p.light(0, tall + 3, cz + 1, True)
    p.light(-r - 1, tall + 2, cz - r - 1)
    p.light(r + 1, tall + 2, cz - r - 1)
    return p


def well(size, look):
    p = Plan()
    p.box(-2, 0, 2, 2, 5, 6, AIR)
    p.box(-1, -6, 3, 1, -1, 5, "cobblestone")
    p.box(0, -5, 4, 0, -1, 4, "water")
    for x, z in ring(-1, 3, 1, 5):
        p[x, 0, z] = "cobblestone"
    p[0, 0, 4] = "water"
    for x in (-1, 1):
        for z in (3, 5):
            p.box(x, 1, z, x, 2, z, look["fence"])
    p.box(-1, 3, 3, 1, 3, 5, f"{look['slab']}[type=bottom]")
    p[0, 3, 4] = look["wall"]
    p.light(0, 2, 4, True)
    return p


def stairs_up(size, look, long=None):
    p, n = Plan(), max(4, min(60, long or 10 + 6 * size))
    for i in range(n):
        z = i + 2
        p.box(-1, i + 1, z, 1, i + 3, z, AIR)
        p.box(-1, i - 1, z, 1, i - 1, z, look["wall"])
        for x in (-1, 0, 1):
            p[x, i, z] = f"{look['roof']}[facing=fwd,half=bottom]"
        if i % 5 == 2:
            for x in (-2, 2):
                p.box(x, i - 1, z, x, i, z, look["wall"])
                p.light(x, i + 1, z)
    p.box(-1, n - 1, n + 2, 1, n - 1, n + 4, look["wall"])
    return p


def mine_down(size, look, long=None):
    p, n = Plan(), max(4, min(60, long or 16 + 8 * size))
    for i in range(n):
        z = i + 2
        p.box(-1, -i - 1, z, 1, -i + 2, z, AIR)
        p.box(-1, -i - 2, z, 1, -i - 2, z, "cobblestone")
        for x in (-1, 0, 1):
            p[x, -i - 1, z] = "cobblestone_stairs[facing=back,half=bottom]"
        p.box(-2, -i - 1, z, -2, -i + 1, z, "cobblestone") if i else None
        p.box(2, -i - 1, z, 2, -i + 1, z, "cobblestone") if i else None
        if i % 5 == 3:
            p[2, -i + 1, z] = "sea_lantern"
    return p


def portal(size, look):
    p, w, h = Plan(), 1 + size, 4 + size
    p.box(-w, 0, 3, w + 1, h, 3, "obsidian")
    p.box(-w + 1, 1, 3, w, h - 1, 3, "nether_portal[axis=side]")
    p.box(-w, 0, 2, w + 1, h, 2, AIR)
    p.box(-w - 1, -1, 2, w + 2, -1, 4, "blackstone")
    for x in (-w - 1, w + 2):
        p.light(x, 0, 2)
    return p


def shop(size, look):
    p, r = Plan(), 2 + size
    p.box(-r, 0, 2, r, 4, 5, AIR)
    p.box(-r, -1, 2, r, -1, 5, look["floor"])
    for x in (-r, r):
        for z in (2, 5):
            p.box(x, 0, z, x, 2, z, look["fence"])
    for x in range(-r + 1, r):
        p[x, 0, 3] = "barrel[facing=up]"
    for x in range(-r, r + 1):
        p.box(x, 3, 2, x, 3, 5, "red_wool" if x % 2 else "white_wool")
    p.light(0, 2, 4, True)
    p[0, 0, 5] = "chest[facing=back]"
    return p


def statue(size, look):
    """You, or somebody like you, in blocks."""
    p, s = Plan(), 1 + size
    def part(x1, y1, z1, x2, y2, z2, block):
        p.box(x1 * s, y1 * s, 3 + z1 * s, (x2 + 1) * s - 1, (y2 + 1) * s - 1, 3 + (z2 + 1) * s - 1, block)
    part(-1, 0, 0, 0, 2, 1, "blue_concrete")
    part(-1, 3, 0, 0, 5, 1, "cyan_concrete")
    part(-2, 3, 0, -2, 5, 1, "brown_terracotta")
    part(1, 3, 0, 1, 5, 1, "brown_terracotta")
    part(-1, 6, 0, 0, 7, 1, "brown_terracotta")
    part(-1, 8, 0, 0, 8, 1, "brown_wool")
    z = 3
    p[-s, 7 * s, z] = p[s - 1, 7 * s, z] = "white_concrete"
    p.box(-2 * s - 1, -1, z - 1, 2 * s, -1, z + 2 * s, look["wall"])
    p.light(-2 * s - 1, 0, z - 1)
    p.light(2 * s, 0, z - 1)
    return p


def arena(size, look):
    p, r = Plan(), 8 + 3 * size
    z1, z2 = 2, 2 + 2 * r
    p.box(-r, 0, z1, r, 5, z2, AIR)
    p.box(-r, -1, z1, r, -1, z2, "smooth_stone")
    p.walls(-r, 0, z1, r, 3, z2, look["wall"])
    for i, (x, z) in enumerate(ring(-r, z1, r, z2)):
        if i % 4 == 0:
            p.light(x, 4, z)
    p.box(-1, 0, z1, 1, 2, z1, AIR)
    for x in (-r + 3, r - 3):
        for z in (z1 + 3, z2 - 3):
            p.box(x, 0, z, x, 1, z, look["wall"])
            p.light(x, 2, z)
    return p


KINDS = {"house": (None, r"houses?|homes?|cabins?|cottages?|huts?|shelters?|mansions?|bases?"), "castle": (castle, r"castles?|forts?|fortress(?:es)?|palaces?"), "lighthouse": (lighthouse, r"light ?houses?"), "treehouse": (treehouse, r"tree ?(?:houses?|forts?)"),
         "greenhouse": (greenhouse, r"green ?houses?"), "tower": (tower, r"towers?|watch ?towers?"), "barn": (barn, r"barns?|stables?"), **farms.KINDS, "crop farm": (farm, r"farms?|crops|crop field|fields?"), "animal pen": (pen, r"(?:animal |cow |pig |sheep |chicken |horse )?(?:pens?|corrals?|fences?)"),
         "pool": (pool, r"(?:swimming )?pools?"), "fountain": (fountain, r"fountains?"), "garden": (garden, r"(?:flower )?gardens?|parks?"), "bridge": (bridge, r"bridges?"), "wall": (wall, r"walls?"), "pyramid": (pyramid, r"pyramids?|temples?"),
         "well": (well, r"wells?"), "staircase": (stairs_up, r"stair ?(?:cases?|ways?|s)"), "mine": (mine_down, r"mine ?shafts?|mines?|mine entrances?"), "nether portal": (portal, r"(?:nether )?portals?"), "shop": (shop, r"shops?|stores?|market stalls?|stands?"),
         "statue": (statue, r"statues?|sculptures?"), "arena": (arena, r"arenas?|pvp arenas?|coliseums?|colosseums?|stadiums?")}
LONG = {"bridge", "wall", "staircase", "mine"}
ROAD = re.compile(r"\b(?:road(?:way)?s?|paths?|pathways?|streets?|trails?|walkways?|highways?)\b", re.I)


def understand(words):
    """'a little spruce house' -> {"kind", "size", "look", "long"}, or None."""
    t = " " + re.sub(r"[^a-z0-9' -]", " ", words.lower()) + " "
    kind = next((k for k in ("lighthouse", "treehouse", "greenhouse", *farms.KINDS) if re.search(rf"\b(?:{KINDS[k][1]})\b", t)), None)
    if not kind and re.search(r"\b(?:villas?|pagodas?|dojos?|lodges?|cribs?|apartments?|cottages?|mansions?)\b", t):
        kind = "house"
    kind = kind or min(((m.start(), k) for k, (_, w) in KINDS.items() if (m := re.search(rf"\b(?:{w})\b", t))), default=(0, None))[1]
    if not kind:
        return None
    size = 2 if re.search(r"\b(?:big|huge|giant|large|massive|mansion|palace|really tall)\b", t) else 0 if re.search(r"\b(?:little|small|tiny|mini|hut|simple|quick)\b", t) else 1
    rest = re.sub(rf"\b(?:{KINDS[kind][1]})\b", " ", t, count=1)
    look = next((k for k, w in LOOK_WORDS.items() if re.search(rf"\b(?:{w})\b", rest)), None) or next((k for k, w in LOOK_WORDS.items() if kind == "house" and k == "spruce" and re.search(r"\bcabin", t)), None)
    look = look or {"castle": "stone", "tower": "stone", "wall": "stone", "fountain": "stone", "pyramid": "sandstone", "arena": "stone", "iron farm": "stone", "XP farm": "stone", "sugar cane farm": "stone", "bamboo farm": "stone", "lighthouse": "white", "mine": "cobblestone", "staircase": "stone"}.get(kind, "oak")
    if kind == "house":
        spec = homes.match(t)
        return {"kind": kind, "size": spec["size"], "look": "oak", "long": None, "spec": spec}
    m = re.search(r"\b(\d{1,3})\s*(?:blocks?|long|steps?|high|tall|wide|deep)\b", t)
    return {"kind": kind, "size": size, "look": look, "long": int(m[1]) if m and kind in LONG else None}


def plan(want):
    if want["kind"] == "house":
        return homes.design(want.get("spec") or homes.match("a house"))
    make, look = KINDS[want["kind"]][0], LOOKS[want["look"]]
    return make(want["size"], look, long=want["long"]) if want["kind"] in LONG else make(want["size"], look)


def summons(p, at, yaw):
    """(commands that bring the animals and monsters a farm needs, commands that take them away again)"""
    def real(spot):
        return next(iter(turn({spot: AIR}, at, yaw)))
    if not getattr(p, "mobs", ()):
        return [], []
    a, b = real(p.pen[:3]), real(p.pen[3:])
    lo, size = [min(i) for i in zip(a, b)], [abs(i - j) for i, j in zip(a, b)]
    box = ",".join(f"{n}={v}" for n, v in zip(("x", "y", "z", "dx", "dy", "dz"), (*lo, *size)))
    x = [(real(s), what, extra) for s, what, extra in p.mobs]
    return [f"summon minecraft:{what} {s[0] + .5} {s[1]} {s[2] + .5} {extra}" for s, what, extra in x], [f"kill @e[type=minecraft:{what},{box}]" for what in dict.fromkeys(w for _, w, _ in x)]


# ---- from a plan to the real world
def side(yaw):
    """Which way you look, as a number of quarter turns from south."""
    return round(float(yaw) / 90) % 4


def turn(p, at, yaw):
    """{real place: real block} for somebody standing at (x, y, z) and looking that way."""
    s = side(yaw)
    fwd, right = STEP[COMPASS[s]], STEP[COMPASS[(s + 1) % 4]]

    def real(block):
        block = re.sub(r"facing=(fwd|right|back|left)", lambda m: "facing=" + COMPASS[(s + SIDES.index(m[1])) % 4], block)
        return re.sub(r"axis=(side|along)", lambda m: "axis=" + ("x" if (m[1] == "side") == (s % 2 == 0) else "z"), block)
    return {(at[0] + right[0] * x + fwd[0] * z, at[1] + y, at[2] + right[1] * x + fwd[1] * z): real(b) for (x, y, z), b in p.items()}


# These fall off or change if what holds them isn't there yet, so they go last
LATE = re.compile(r"(?:.*_door|.*_bed|ladder|lantern|wheat|carrots|potatoes|beetroots|poppy|dandelion|cornflower|allium|azure_bluet|oxeye_daisy|.*_tulip|nether_portal|water|lava|.*_wall_sign|.*_trapdoor|.*_carpet|.*_leaves|campfire|soul_lantern|redstone_wire|repeater|daylight_detector|sugar_cane|bamboo_sapling)\b")


def commands(blocks):
    """The plan as Minecraft commands, joined into as few boxes as we can. Air first, then what stands by itself, then the rest."""
    out = []
    for wave in range(3):
        left = {k: b for k, b in blocks.items() if (0 if b == AIR else 2 if LATE.match(b) else 1) == wave}
        for x, y, z in sorted(left, key=lambda k: (k[1], k[2], k[0])):
            if (x, y, z) not in left:
                continue
            b, x2, z2, y2 = left[x, y, z], x, z, y
            if not re.search(r"_door|_bed", b):
                while left.get((x2 + 1, y, z)) == b and x2 - x < 60:
                    x2 += 1
                while z2 - z < 60 and all(left.get((i, y, z2 + 1)) == b for i in range(x, x2 + 1)):
                    z2 += 1
                while y2 - y < 8 and all(left.get((i, y2 + 1, j)) == b for i in range(x, x2 + 1) for j in range(z, z2 + 1)):
                    y2 += 1
            for i in range(x, x2 + 1):
                for j in range(z, z2 + 1):
                    for k in range(y, y2 + 1):
                        del left[i, k, j]
            out.append(f"setblock {x} {y} {z} minecraft:{b}" if (x, y, z) == (x2, y2, z2) else f"fill {x} {y} {z} {x2} {y2} {z2} minecraft:{b}")
    return out


def undo_commands(blocks):
    """Takes away what it built, but only blocks that are still the ones it put there."""
    out = []
    for c in commands({k: b for k, b in blocks.items() if b != AIR}):
        spot, block = c.rsplit(" minecraft:", 1)
        nums = spot.split()[1:]
        nums = nums if len(nums) == 6 else nums * 2
        out.append(f"fill {' '.join(nums)} minecraft:air replace minecraft:{block.split('[')[0]}")
    return out[::-1]


def road(at, to, lamp="oak_fence"):
    """Commands for a road that follows the ground: up hills, through trees, and as a wooden bridge over water. In pieces, because far away land isn't loaded yet.
    [(chunks to load, commands), ...]"""
    (x, z), (x2, z2) = at, to
    n = max(abs(x2 - x), abs(z2 - z))
    if n < 3:
        raise ValueError("You're already there")
    if n > 2000:
        raise ValueError("That's too far. I can do up to 2,000 blocks")
    parts, along_x = [], abs(x2 - x) >= abs(z2 - z)
    a1, a2 = ("~ {} ~-1", "~ {} ~1") if along_x else ("~-1 {} ~", "~1 {} ~")      # one strip across the road for each step, so a step never copies the last one's height
    strip = lambda low, high: f"fill {a1.format(low)} {a2.format(high)}"
    for start in range(0, n + 1, 64):
        pts = [(round(x + (x2 - x) * i / n), round(z + (z2 - z) * i / n)) for i in range(start, min(start + 64, n + 1))]
        cmds = []
        top = "positioned over motion_blocking_no_leaves"
        for a, b in pts:
            cmds.append(f"execute positioned {a} 0 {b} {top} run fill ~-1 ~-14 ~-1 ~1 ~3 ~1 minecraft:air replace #minecraft:logs")
        for i, (a, b) in enumerate(pts):
            here = f"execute positioned {a} 0 {b} {top}"
            cmds += [f"{here} run {strip('~', '~3')} minecraft:air", f"{here} if block ~ ~-1 ~ minecraft:water run {strip('~-1', '~-1')} minecraft:oak_planks",
                     f"{here} unless block ~ ~-1 ~ minecraft:oak_planks run {strip('~-1', '~-1')} minecraft:dirt_path"]
        for i, (a, b) in enumerate(pts):
            if (start + i) % 12 == 6:
                c, d = (a, b + 2) if along_x else (a + 2, b)
                here = f"execute positioned {c} 0 {d} {top}"
                cmds += [f"{here} unless block ~ ~-1 ~ minecraft:water run setblock ~ ~ ~ minecraft:{lamp}", f"{here} if block ~ ~-1 ~ minecraft:{lamp} run setblock ~ ~ ~ minecraft:lantern[hanging=false]"]
        xs, zs = [a for a, _ in pts], [b for _, b in pts]
        parts.append(((min(xs) - 3, min(zs) - 3, max(xs) + 3, max(zs) + 3), cmds))
    return parts


# ---- by hand, in survival: Baritone builds it from a plan file with the blocks you carry
HAND = [(r".*_stairs|.*_slab", None), (r".*_door|.*_bed|ladder|lantern|water|wheat|carrots|potatoes|beetroots|nether_portal|.*_fence_gate|water_cauldron|.*_trapdoor|.*_carpet|.*_tulip|poppy|dandelion|cornflower|allium|azure_bluet|oxeye_daisy|campfire|soul_lantern|smoker|.*_leaves", AIR)]


def by_hand(p, look):
    """The same build with only plain blocks that can be put down one by one."""
    out = Plan()
    for k, b in p.items():
        name = b.split("[")[0]
        if re.fullmatch(HAND[1][0], name):
            b = AIR
        elif re.fullmatch(HAND[0][0], name):
            b = homes.full(re.sub(r"_(?:stairs|slab)$", "", name))
        elif name.endswith("_pane"):
            b = name.removesuffix("_pane")
        elif name in ("farmland", "grass_block"):
            b = "dirt"
        out[k] = b.split("[")[0]
    return out


def shopping(blocks):
    """[(how many, block)], the most first."""
    need = {}
    for b in blocks.values():
        name = b.split("[")[0]
        if name != AIR:
            need[name] = need.get(name, 0) + 1
    return sorted(((n, b) for b, n in need.items()), reverse=True)


def schematic(blocks):
    """(corner, bytes of a Sponge version 2 .schem). Spots the plan doesn't mention become air too, so use it for closed shapes."""
    import gzip, io, struct
    lo = tuple(min(k[i] for k in blocks) for i in range(3))
    size = tuple(max(k[i] for k in blocks) - lo[i] + 1 for i in range(3))
    names = ["minecraft:air"]
    seen, data = {"minecraft:air": 0}, bytearray()
    for y in range(size[1]):
        for z in range(size[2]):
            for x in range(size[0]):
                b = "minecraft:" + blocks.get((lo[0] + x, lo[1] + y, lo[2] + z), AIR)
                if b not in seen:
                    seen[b] = len(names)
                    names.append(b)
                n = seen[b]
                while n > 127:
                    data.append(n & 127 | 128)
                    n >>= 7
                data.append(n)
    out = io.BytesIO()
    word = lambda s: struct.pack(">H", len(s)) + s.encode()
    tag = lambda kind, name, body: bytes([kind]) + word(name) + body
    body = (tag(3, "Version", struct.pack(">i", 2)) + tag(3, "DataVersion", struct.pack(">i", 4325)) + b"".join(tag(2, n, struct.pack(">h", v)) for n, v in zip(("Width", "Height", "Length"), size))
            + tag(3, "PaletteMax", struct.pack(">i", len(names))) + tag(10, "Palette", b"".join(tag(3, n, struct.pack(">i", i)) for n, i in seen.items()) + b"\0") + tag(7, "BlockData", struct.pack(">i", len(data)) + bytes(data)))
    with gzip.GzipFile(fileobj=out, mode="wb", mtime=0) as f:
        f.write(tag(10, "Schematic", body + b"\0"))
    return lo, out.getvalue()


BLOCK = re.compile(r"minecraft:([a-z0-9_]{1,60})(\[[a-z0-9_]+=[a-z0-9_]+(?:,[a-z0-9_]+=[a-z0-9_]+)*\])?")
NO_BLOCK = re.compile(r".*command_block|structure_block|jigsaw|barrier|bedrock|end_portal.*|end_gateway|light|structure_void|test_block|test_instance_block|tnt|.*spawner")


def open_schematic(path):
    """{(x, y, z): block} from a .schem or .litematic somebody downloaded, with its lowest corner at 0 0 0. Only plain block names get through."""
    import nbtlib
    if path.stat().st_size > 20_000_000:
        raise ValueError("That schematic is too big for me")
    try:
        n = nbtlib.load(path)
    except Exception:
        raise ValueError("I can't read that schematic")
    n = n.get("Schematic", n)
    out = {}

    def keep(spot, words):
        m = BLOCK.fullmatch(str(words))
        if m and m[1] != "air" and not NO_BLOCK.fullmatch(m[1]):
            out[spot] = m[1] + (m[2] or "")
        if len(out) > 150_000:
            raise ValueError("That one has more than 150,000 blocks. That's too many for me")
    try:
        if "Regions" in n:                                     # Litematica: every block is a few bits in a long row of 64-bit numbers
            for r in n["Regions"].values():
                size = [int(r["Size"][k]) for k in "xyz"]
                at = [int(r["Position"][k]) + (s + 1 if s < 0 else 0) for k, s in zip("xyz", size)]
                w, h, d = map(abs, size)
                names = []
                for b in r["BlockStatePalette"]:
                    more = ",".join(f"{k}={v}" for k, v in b.get("Properties", {}).items())
                    names.append(str(b["Name"]) + (f"[{more}]" if more else ""))
                bits, row = max(2, (len(names) - 1).bit_length()), [int(v) & (1 << 64) - 1 for v in r["BlockStates"]]
                if w * h * d > 8_000_000:
                    raise ValueError("That one is too big for me")
                for i in range(w * h * d):
                    a, s = divmod(i * bits, 64)
                    v = row[a] >> s | (row[a + 1] << 64 - s if s + bits > 64 else 0)
                    v &= (1 << bits) - 1
                    if v:
                        keep((at[0] + i % w, at[1] + i // (w * d), at[2] + i // w % d), names[v])
        else:                                                  # Sponge, version 2 or 3
            box = n.get("Blocks", n)
            names = {int(v): str(k) for k, v in box["Palette"].items()}
            raw, w, d = [int(x) & 255 for x in box["Data" if "Data" in box else "BlockData"]], int(n["Width"]), int(n["Length"])
            i = k = 0
            while i < len(raw):
                v = shift = 0
                while True:
                    v |= (raw[i] & 127) << shift
                    i, shift = i + 1, shift + 7
                    if not raw[i - 1] & 128:
                        break
                keep((k % w, k // (w * d), k // w % d), names[v])
                k += 1
    except (KeyError, IndexError, TypeError):
        raise ValueError("I can't read that schematic")
    if not out:
        raise ValueError("That schematic is empty")
    lo = [min(k[i] for k in out) for i in range(3)]
    return {(x - lo[0], y - lo[1], z - lo[2]): b for (x, y, z), b in out.items()}
