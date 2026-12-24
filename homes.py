"""Nox designs houses himself. A house is a short description (style, colors, size, roof, extras), and this turns it into blocks.
Every house has the things that make one look good: a roof that sticks out, a frame in front of the walls, mixed blocks, a door set back, steps around the base, plants and lights.
Same coordinates as builds.py: {(right, up, forward): block}, up 0 is where your feet are."""
import re

FULL = {"stone_brick": "stone_bricks", "brick": "bricks", "deepslate_tile": "deepslate_tiles", "deepslate_brick": "deepslate_bricks", "red_nether_brick": "red_nether_bricks", "nether_brick": "nether_bricks", "mud_brick": "mud_bricks", "quartz": "quartz_block",
        "purpur": "purpur_block", "polished_blackstone_brick": "polished_blackstone_bricks", "prismarine_brick": "prismarine_bricks"}
WOOD = ("oak", "spruce", "birch", "jungle", "acacia", "dark_oak", "mangrove", "cherry", "bamboo", "crimson", "warped", "pale_oak")
stairs, slab = (lambda m: f"{m}_stairs"), (lambda m: f"{m}_slab")
full = lambda m: FULL.get(m, f"{m}_planks" if m in WOOD else m)
log = lambda w, stripped=False: ("stripped_" if stripped else "") + (f"{w}_stem" if w in ("crimson", "warped") else "bamboo_block" if w == "bamboo" else f"{w}_log")
DIRS = {"back": (0, -1), "fwd": (0, 1), "left": (-1, 0), "right": (1, 0)}
OPP = {"back": "fwd", "fwd": "back", "left": "right", "right": "left"}
AIR, STOREY = "air", 4


def pal(wall, wall2, frame, roof, trim, door, base="stone_brick", base2="cobblestone", floor="spruce_planks", accent=None, glass="glass_pane", color="white", leaf="oak_leaves", light="lantern"):
    return dict(wall=wall, wall2=wall2, frame=frame, roof=roof, trim=trim, door=door, base=base, base2=base2, floor=floor, accent=accent or frame, glass=glass, color=color, leaf=leaf, light=light)


STYLES = {
    "modern": {
        "white": pal("white_concrete", "white_concrete", "spruce", "smooth_stone", "gray_concrete", "dark_oak", floor="birch_planks", accent="spruce", glass="light_gray_stained_glass_pane", color="gray"),
        "warm": pal("smooth_quartz", "smooth_quartz", "oak", "smooth_stone", "brown_terracotta", "oak", floor="oak_planks", accent="oak", color="orange"),
        "dark": pal("gray_concrete", "gray_concrete", "dark_oak", "smooth_stone", "black_concrete", "dark_oak", floor="spruce_planks", accent="dark_oak", glass="gray_stained_glass_pane", color="red"),
        "black": pal("black_concrete", "black_concrete", "acacia", "smooth_stone", "white_concrete", "acacia", floor="dark_oak_planks", accent="acacia", glass="gray_stained_glass_pane", color="white"),
        "blue": pal("white_concrete", "white_concrete", "birch", "smooth_stone", "light_blue_concrete", "birch", floor="birch_planks", accent="birch", glass="light_blue_stained_glass_pane", color="light_blue"),
        "concrete": pal("light_gray_concrete", "light_gray_concrete", "mangrove", "smooth_stone", "gray_concrete", "mangrove", floor="oak_planks", accent="mangrove", color="green"),
        "sakura": pal("white_concrete", "white_concrete", "cherry", "smooth_stone", "pink_terracotta", "cherry", floor="cherry_planks", accent="cherry", color="pink", leaf="cherry_leaves")},
    "medieval": {
        "classic": pal("calcite", "white_concrete", "dark_oak", "spruce", "dark_oak", "spruce", color="red"),
        "oak": pal("birch_planks", "stripped_birch_log", "oak", "dark_oak", "spruce", "oak", color="green"),
        "slate": pal("calcite", "diorite", "spruce", "deepslate_tile", "spruce", "spruce", base="cobbled_deepslate", base2="deepslate_bricks", color="blue"),
        "brick": pal("bricks", "bricks", "dark_oak", "dark_oak", "spruce", "dark_oak", color="orange"),
        "stone": pal("stone_bricks", "stone", "spruce", "dark_oak", "spruce", "spruce", base2="mossy_cobblestone", color="red"),
        "red": pal("calcite", "white_concrete", "spruce", "mangrove", "dark_oak", "mangrove", color="red"),
        "moss": pal("stone_bricks", "mossy_stone_bricks", "oak", "waxed_oxidized_cut_copper", "spruce", "oak", base2="mossy_cobblestone", color="lime", leaf="azalea_leaves")},
    "japanese": {
        "classic": pal("calcite", "white_concrete", "dark_oak", "deepslate_tile", "dark_oak", "dark_oak", base="stone_brick", base2="stone", color="red", leaf="cherry_leaves"),
        "cherry": pal("calcite", "white_concrete", "cherry", "dark_oak", "cherry", "cherry", color="pink", leaf="cherry_leaves", floor="cherry_planks"),
        "red": pal("white_concrete", "calcite", "mangrove", "deepslate_tile", "mangrove", "mangrove", color="red", leaf="cherry_leaves", floor="mangrove_planks"),
        "green": pal("calcite", "white_concrete", "spruce", "waxed_oxidized_cut_copper", "spruce", "spruce", color="green"),
        "blue": pal("calcite", "white_concrete", "spruce", "dark_prismarine", "spruce", "spruce", color="cyan"),
        "night": pal("gray_terracotta", "black_terracotta", "dark_oak", "polished_blackstone_brick", "crimson", "crimson", base="blackstone", base2="polished_blackstone", color="red")},
    "cabin": {
        "spruce": pal("stripped_spruce_log", "stripped_spruce_log", "spruce", "dark_oak", "spruce", "spruce", base="cobblestone", base2="mossy_cobblestone", color="red", leaf="spruce_leaves"),
        "oak": pal("stripped_oak_log", "stripped_oak_log", "dark_oak", "spruce", "dark_oak", "oak", base="cobblestone", color="green"),
        "snow": pal("stripped_dark_oak_log", "stripped_dark_oak_log", "spruce", "deepslate_tile", "spruce", "dark_oak", base="cobbled_deepslate", base2="stone", color="blue", leaf="spruce_leaves"),
        "birch": pal("stripped_birch_log", "stripped_birch_log", "spruce", "spruce", "dark_oak", "birch", base="stone_brick", color="yellow", leaf="birch_leaves"),
        "acacia": pal("stripped_acacia_log", "stripped_acacia_log", "dark_oak", "dark_oak", "acacia", "acacia", base="cobblestone", color="orange", leaf="acacia_leaves")},
    "desert": {
        "sand": pal("smooth_sandstone", "sandstone", "acacia", "smooth_sandstone", "cut_sandstone", "acacia", floor="acacia_planks", accent="acacia", color="orange", leaf="acacia_leaves"),
        "red sand": pal("smooth_red_sandstone", "red_sandstone", "dark_oak", "smooth_red_sandstone", "cut_red_sandstone", "dark_oak", floor="jungle_planks", accent="dark_oak", color="cyan", leaf="acacia_leaves"),
        "clay": pal("terracotta", "terracotta", "spruce", "terracotta", "white_terracotta", "spruce", accent="spruce", color="yellow", leaf="jungle_leaves"),
        "white": pal("white_terracotta", "calcite", "oak", "white_terracotta", "light_blue_terracotta", "oak", floor="oak_planks", accent="oak", color="blue"),
        "mud": pal("mud_bricks", "packed_mud", "mangrove", "mud_bricks", "stripped_mangrove_wood", "mangrove", floor="mangrove_planks", accent="mangrove", color="lime", leaf="mangrove_leaves")},
    "beach": {
        "white": pal("birch_planks", "white_concrete", "birch", "dark_prismarine", "quartz", "birch", base="sandstone", base2="cut_sandstone", floor="birch_planks", color="light_blue", leaf="jungle_leaves"),
        "teal": pal("warped_planks", "warped_planks", "birch", "birch", "quartz", "birch", base="sandstone", base2="cut_sandstone", floor="birch_planks", color="cyan", leaf="jungle_leaves"),
        "pink": pal("cherry_planks", "cherry_planks", "birch", "birch", "quartz", "cherry", base="sandstone", base2="cut_sandstone", floor="birch_planks", color="pink", leaf="jungle_leaves"),
        "tropical": pal("bamboo_planks", "bamboo_mosaic", "jungle", "jungle", "bamboo", "jungle", base="sandstone", base2="cut_sandstone", floor="jungle_planks", color="lime", leaf="jungle_leaves")},
    "gothic": {
        "black": pal("deepslate_bricks", "cracked_deepslate_bricks", "dark_oak", "polished_blackstone_brick", "dark_oak", "dark_oak", base="blackstone", base2="polished_blackstone", floor="dark_oak_planks", glass="red_stained_glass_pane", color="red", leaf="dark_oak_leaves"),
        "purple": pal("deepslate_bricks", "deepslate_tiles", "dark_oak", "purpur", "dark_oak", "dark_oak", base="cobbled_deepslate", base2="deepslate_bricks", floor="dark_oak_planks", glass="purple_stained_glass_pane", color="purple", leaf="dark_oak_leaves"),
        "crimson": pal("polished_blackstone_bricks", "cracked_polished_blackstone_bricks", "crimson", "nether_brick", "crimson", "crimson", base="blackstone", base2="polished_blackstone", floor="crimson_planks", glass="orange_stained_glass_pane", color="red", leaf="dark_oak_leaves"),
        "ghost": pal("tuff_bricks", "polished_tuff", "dark_oak", "deepslate_tile", "dark_oak", "dark_oak", base="cobbled_deepslate", base2="tuff", floor="dark_oak_planks", glass="cyan_stained_glass_pane", color="cyan", leaf="dark_oak_leaves")}}
SHAPES = 3                                                      # each style has three floor plans, and each can be flipped
EXTRAS = {"pool": r"pools?", "garden": r"gardens?|flowers?|plants?|trees?", "porch": r"porch|deck|patio|front steps", "chimney": r"chimneys?|fireplaces?", "terrace": r"terraces?|balcon(?:y|ies)|roof ?top", "tower": r"towers?|turrets?"}
FITS = {"modern": ("pool", "garden", "terrace"), "medieval": ("garden", "porch", "chimney", "tower"), "japanese": ("garden", "pool", "porch"), "cabin": ("garden", "porch", "chimney"), "desert": ("garden", "terrace", "pool"), "beach": ("pool", "garden", "porch"), "gothic": ("garden", "tower", "chimney", "porch")}


def mix(x, y, z, a, b, often=4):
    """Mostly a with some b, the same way every time."""
    return b if (x * 7 + y * 13 + z * 31 + (x * z) % 5 + (x * y) % 3) % often == 0 else a


class House(dict):
    """Blocks by place, plus where the inside is."""
    inside = (0, 1, 6)

    def box(self, x1, y1, z1, x2, y2, z2, block):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            for y in range(min(y1, y2), max(y1, y2) + 1):
                for z in range(min(z1, z2), max(z1, z2) + 1):
                    self[x, y, z] = block(x, y, z) if callable(block) else block

    def door(self, x, y, z, wood, facing="fwd"):
        self[x, y, z] = f"{wood}_door[half=lower,facing={facing}]"
        self[x, y + 1, z] = f"{wood}_door[half=upper,facing={facing}]"

    def moved(self, dx, dz):
        out = House({(x + dx, y, z + dz): b for (x, y, z), b in self.items()})
        out.inside = (self.inside[0] + dx, self.inside[1], self.inside[2] + dz)
        return out

    def flipped(self):
        swap = lambda b: re.sub(r"facing=(left|right)", lambda m: "facing=" + OPP[m[1]], b)
        out = House({(-x, y, z): swap(b) for (x, y, z), b in self.items()})
        out.inside = (-self.inside[0], *self.inside[1:])
        return out


# ================================================================ houses with a pointed roof
def pitched(m, vols, slope=1, over=1, hip=False, front=1, shutters=True, porch=False, chimney=False, logs=False, big_window=False, lifted=False):
    """vols: [(x1, x2, z1, z2, storeys, which way the ridge runs: "z" to you, "x" across)]. The first one is the main part. The last one that's closest to you gets the door."""
    p = House()
    cells = {(x, z) for x1, x2, z1, z2, *_ in vols for x in range(x1, x2 + 1) for z in range(z1, z2 + 1)}
    deep, ring_, left = {}, 0, set(cells)
    while left:                                                 # how far each spot is from the outside: 0 is the frame, 1 the wall, 2 and more the rooms
        edge = {c for c in left if any((c[0] + a, c[1] + b) not in left for a in (-1, 0, 1) for b in (-1, 0, 1))}
        deep.update(dict.fromkeys(edge, ring_))
        left, ring_ = left - edge, ring_ + 1
    # ---- the roof: how high it is over every spot, and what's there
    top = {}
    for x1, x2, z1, z2, storeys, ridge in vols:
        r = storeys * STOREY
        for x in range(x1 - over, x2 + over + 1):
            for z in range(z1 - over, z2 + over + 1):
                dx, dz = min(x - x1 + over, x2 + over - x), min(z - z1 + over, z2 + over - z)
                if hip:
                    d, across = (dx, True) if dx <= dz else (dz, False)
                    d2 = min(d, 99)
                else:
                    d2, across = (dx, True) if ridge == "z" else (dz, False)
                    if (dz if ridge == "z" else dx) < over - (front if ridge == "z" and z < z1 else 1):
                        continue
                h = r + slope * (d2 - over) + hip                # a Japanese roof starts one higher, or it hides the front
                a, b, mid = (x, x2 + x1, None) if across else (z, z2 + z1, None)
                face = ("right" if 2 * a < b else "left" if 2 * a > b else "") if across else ("fwd" if 2 * a < b else "back" if 2 * a > b else "")
                rake = not hip and (z in (z1 - 1, z2 + 1) if ridge == "z" else x in (x1 - 1, x2 + 1))
                if h > top.get((x, z), (-99,))[0]:
                    top[x, z] = (h, face, rake or d2 == 0, d2, hip and dx == dz)
    # front overhang is longer when asked
    if front > 1 and not hip:
        x1, x2, z1, z2, storeys, ridge = vols[0]
        for x in range(x1 - over, x2 + over + 1):
            for k in range(2, front + 1):
                if (x, z1 - 1) in top:
                    h, face, edge, d2, c = top[x, z1 - 1]
                    top[x, z1 - k] = (h, face, k == front or d2 == 0, d2, c)
            if (x, z1 - 1) in top and top[x, z1 - 1][3]:
                h, face, _, d2, c = top[x, z1 - 1]
                top[x, z1 - 1] = (h, face, False, d2, c)
    for (x, z), (h, face, edge, d2, corner) in top.items():
        mat = m["trim"] if edge else m["roof"]
        p[x, h, z] = f"{stairs(mat)}[half=bottom,facing={face}]" if face else f"{slab(mat)}[type=bottom]"
        if slope > 1 and (d2 or (x, z) in cells):
            p[x, h - 1, z] = full(mat)
        if edge and face and d2 and (x, z) not in cells and not hip and slope == 1:
            p[x, h - 1, z] = f"{stairs(mat)}[half=top,facing={OPP[face]}]"
        if hip and not d2 and (x, z) not in cells:              # the edge of a Japanese roof turns up at the corners
            if corner:
                p[x, h + 1, z] = f"{slab(mat)}[type=bottom]"
                p[x, h, z] = full(mat)
    high = lambda c: top[c][0]
    wall = lambda x, y, z: mix(x, y, z, full(m["base"]), full(m["base2"]), 3) if y == 0 else mix(x, y, z, m["wall"], m["wall2"])
    turned = lambda c: "side" if any((c[0] + a, c[1]) in cells and deep[c[0] + a, c[1]] == 1 for a in (-1, 1)) else "along"
    for c, d in deep.items():
        x, z = c
        p[x, -1, z] = m["floor"] if d else full(m["base"])
        for y in range(0, high(c) - (slope > 1)):
            p[x, y, z] = AIR
        if d == 1:
            for y in range(0, high(c) - (slope > 1)):
                b = wall(x, y, z)
                p[x, y, z] = f"{b}[axis={turned(c)}]" if "_log" in b else b
        for a, b in DIRS.values():                              # where a low roof meets a high part, close the gap
            n = (x + a, z + b)
            if n in top and high(n) < high(c) - slope:
                gap = range(high(n) + 1, high(c) - (slope > 1))
                for i, y in enumerate(gap):
                    b_ = mix(x, y, z, m["wall"], m["wall2"])
                    p[x, y, z] = m["glass"] if len(gap) >= 2 and i == len(gap) // 2 and (x + z) % 3 else f"{b_}[axis={'side' if b else 'along'}]" if "_log" in b_ else b_
    # ---- the frame in front of the walls, bay by bay
    lines = {}
    for (x, z), d in deep.items():
        for name, (a, b) in DIRS.items():
            if not d and (x + a, z + b) not in cells:
                lines.setdefault((name, z if b else x), []).append(x if b else z)
    runs = []
    for (name, at), spots in lines.items():
        spots.sort()
        start = spots[0]
        for i, s in enumerate(spots):
            if i + 1 == len(spots) or spots[i + 1] != s + 1:
                runs.append((name, at, start, s))
                start = spots[i + 1] if i + 1 < len(spots) else None
    place = lambda name, at, s, out=0: (s, at + DIRS[name][1] * out) if DIRS[name][1] else (at + DIRS[name][0] * out, s)
    entry = min((r for r in runs if r[0] == "back" and r[3] - r[2] >= 4), key=lambda r: (r[1], abs(r[2] + r[3])))
    frame, windows, doorway = log(m["frame"]), [], None
    tall = lambda c: next((s * STOREY for x1, x2, z1, z2, s, _ in sorted(vols, key=lambda v: -v[4]) if x1 <= c[0] <= x2 and z1 <= c[1] <= z2), STOREY)
    for run in runs:
        name, at, s1, s2 = run
        n = max(1, round((s2 - s1) / 5.4))
        if run == entry and n % 2 == 0:
            n += 1 if (s2 - s1) / (n + 1) >= 3.5 else -1
        posts = [round(s1 + i * (s2 - s1) / n) for i in range(n + 1)]
        for s in range(s1, s2 + 1):
            c = place(name, at, s)
            h = min(tall(c), high(c))
            for y in range(STOREY - 1, h, STOREY):
                p[c[0], y, c[1]] = f"{frame}[axis={'side' if DIRS[name][1] else 'along'}]"
            if s in posts:
                for y in range(0, h):
                    p[c[0], y, c[1]] = f"{frame}[axis=y]"
            else:
                p[c[0], 0, c[1]] = f"{stairs(m['base'])}[half=bottom,facing={OPP[name]}]"
        for a, b in zip(posts, posts[1:]):
            mid = (a + b) // 2
            if b - a < 3:
                continue
            if run == entry and a <= (s1 + s2) / 2 <= b and doorway is None:
                doorway = (name, at, mid, a, b)
            c = place(name, at, mid)
            for y in range(0, min(tall(c), high(place(name, at, mid, -1)) - 2), STOREY):
                if doorway == (name, at, mid, a, b) and y == 0:
                    continue
                wide = [mid] + ([mid + 1] if (b - a) % 2 else [mid - 1, mid + 1] if b - a >= 6 else [])
                wide.sort()
                if deep.get(place(name, at, mid, -1)) != 1:
                    continue
                for s in wide:
                    i, o = place(name, at, s, -1), place(name, at, s)
                    if deep.get(i) != 1:
                        continue
                    p[i[0], y + 1, i[1]] = p[i[0], y + 2, i[1]] = m["glass"]
                    windows.append(i)
                    p[o[0], y, o[1]] = f"{m['leaf']}[persistent=true]" if not y else f"{m['trim'] if m['trim'] in WOOD else m['frame']}_trapdoor[facing={name},half=top,open=false]"
                if shutters:
                    for s in (wide[0] - 1, wide[-1] + 1) if not (m["wall"] == m["wall2"] and "_log" in m["wall"]) else ():
                        o = place(name, at, s)
                        if s not in posts:
                            for k in (1, 2):
                                p[o[0], y + k, o[1]] = f"{m['trim'] if m['trim'] in WOOD else m['frame']}_trapdoor[facing={name},half=bottom,open=true]"
        # the triangle under the roof gets a window and a beam up the middle
        mid, c = (s1 + s2) // 2, place(name, at, (s1 + s2) // 2)
        i = place(name, at, mid, -1)
        room = high(i) - tall(c)
        if deep.get(i) == 1 and room >= 4 and not hip:
            t = tall(c)
            reach = 1 if big_window or room >= 6 else 0
            for s in range(mid - reach, mid + reach + 1 + ((s2 - s1) % 2 if reach or True else 0)):
                j = place(name, at, s, -1)
                for y in range(t + 1, min(t + (4 if big_window else 3), high(j) - 1)):
                    if deep.get(j) == 1:
                        p[j[0], y, j[1]] = m["glass"]
                        windows.append(j)
    # ---- the door, set back in the wall
    name, at, mid, a, b = doorway or ("back", entry[1], (entry[2] + entry[3]) // 2, entry[2], entry[3])
    for s in range(a + 1, b):
        c = place(name, at, s)
        p.box(c[0], 0, c[1], c[0], 2, c[1], AIR)
    dx, dz = mid, at + 1
    for x in range(a + 1, b):
        if x != mid and abs(x - mid) > 1:
            p[x, 0, at] = f"{m['leaf']}[persistent=true]"
    p.box(mid, 0, dz, mid, 1, dz, AIR)
    p.door(mid, 0, dz, m["door"])
    p[mid, 2, dz] = full(m["trim"]) if m["trim"] != m["wall"] else frame
    p[mid, 2, at] = f"{m['light']}[hanging=true]"
    if porch:
        for z in range(at - 3, at):
            for x in range(a, b + 1):
                p[x, 3, z] = f"{slab(m['trim'])}[type=bottom]" if z == at - 3 or x in (a, b) else f"{slab(m['roof'])}[type=bottom]"
                p[x, -1, z] = m["floor"]
        for x in (a, b):
            for y in range(0, 3):
                p[x, y, at - 3] = f"{m['frame']}_fence"
            for z in (at - 2, at - 1):
                p[x, 0, z] = f"{m['frame']}_fence"
    # ---- inside
    rooms = {c for c, d in deep.items() if d >= 2}
    back = max(z for _, z in rooms)
    storeys = max(v[4] for v in vols)
    corner = min((c for c in rooms if deep[c] == 2 and c[1] == max(z for x, z in rooms if x == c[0]) and tall(c) == storeys * STOREY), key=lambda c: (c[0], -c[1]))
    for s in range(1, storeys + 1):
        y = s * STOREY - 1
        for c in rooms:
            if s < storeys and tall(c) > y + 1:
                p[c[0], y, c[1]] = m["floor"]
        rows = sorted({z for _, z in rooms})
        for z in rows[1::4] or rows[:1]:                        # beams, with a lamp under each
            line = sorted(x for x, z2 in rooms if z2 == z and tall((x, z)) > y - 1 and high((x, z)) > y + 1)
            for x in line:
                if tall((x, z)) == (y + 1) or s < storeys:
                    p[x, y, z] = p.get((x, y, z)) if s < storeys and p.get((x, y, z), AIR) != AIR else f"{frame}[axis=side]"
            for x in line[1::4] or line[:1]:
                if p.get((x, y, z), AIR) != AIR:
                    p[x, y - 1, z] = f"{m['light']}[hanging=true]"
        for z in rows[1::4] or rows[:1]:                        # lower parts of the house get their own lamps
            low = sorted(x for x, z2 in rooms if z2 == z and tall((x, z)) == STOREY and s == 1 and storeys > 1)
            for x in low:
                p[x, 3, z] = f"{frame}[axis=side]"
            for x in low[1::4] or low[:1]:
                p[x, 2, z] = f"{m['light']}[hanging=true]"
    if storeys > 1:
        for y in range(0, (storeys - 1) * STOREY):
            p[corner[0], y, corner[1]] = "ladder[facing=back]"
        behind = (corner[0], corner[1] + 1)
        for y in range(0, storeys * STOREY):
            if p.get((behind[0], y, behind[1])) == m["glass"]:
                p[behind[0], y, behind[1]] = wall(behind[0], y, behind[1])
    furnish(p, m, rooms, (mid, dz), corner if storeys > 1 else None, storeys, lambda c: tall(c))
    if chimney:
        x1, x2, z1, z2, *_ = vols[0]
        z = z1 + (z2 - z1) // 2 + 1
        out = 1
        if (x2 + 1, z) in cells or (x2 + 1, z + 1) in cells:    # the other side, if a tower or a room is there
            x2, out = x1, -1
        peak = max(high((x2, z)), high((x2 - out, z)), 0) + 4
        for y in range(0, peak):
            for q in (0, 1):
                p[x2 + (out if y < 3 else 0), y, z + q] = mix(x2, y, z + q, full(m["base"]), full(m["base2"]), 3)
                p[x2, y, z + q] = mix(x2, y, z + q, full(m["base"]), full(m["base2"]), 3)
        p[x2, peak, z] = p[x2, peak, z + 1] = "campfire[lit=true]"
    p.inside = (mid, 1, dz + 1)
    return p, (mid, at - (3 if porch else 0))


def furnish(p, m, rooms, door, ladder, storeys, tall):
    """Things along the walls. Nothing goes in front of the door or the ladder."""
    edge = sorted((c for c in rooms if any((c[0] + a, c[1] + b) not in rooms for a, b in DIRS.values())), key=lambda c: (-c[1], c[0]))
    keep = {(door[0] + a, door[1] + b) for a in (-1, 0, 1) for b in (1, 2)} | ({(ladder[0] + a, ladder[1] + b) for a in (0, 1) for b in (0, -1)} if ladder else set())
    face = lambda c: next(k for k in ("back", "right", "left", "fwd") if (c[0] + DIRS[k][0], c[1] + DIRS[k][1]) in rooms)
    free = [c for c in edge if c not in keep]
    y0 = (storeys - 1) * STOREY if storeys > 1 else 0
    # the bed upstairs, or in the back of a one-floor house
    for c in reversed(free) if y0 == 0 else free:
        n = (c[0], c[1] - 1)
        if n in rooms and n not in keep and tall(c) == storeys * STOREY and (c[0], c[1] + 1) not in rooms and (c[0], c[1] - 2) in rooms:
            p[n[0], y0, n[1]], p[c[0], y0, c[1]] = f"{m['color']}_bed[part=foot,facing=fwd]", f"{m['color']}_bed[part=head,facing=fwd]"
            if y0 == 0:
                free = [f for f in free if f not in (c, n)]
            side_ = next(((c[0] + a, c[1]) for a in (1, -1) if (c[0] + a, c[1]) in rooms and (c[0] + a, c[1]) not in keep), None)
            if side_:
                p[side_[0], y0, side_[1]] = "barrel[facing=up]"
                p[side_[0], y0 + 1, side_[1]] = f"{m['light']}[hanging=false]"
                free = [f for f in free if f != side_ or y0]
            break
    for c, b in zip(free, ("chest[facing={}]", "crafting_table", "furnace[facing={}]", "smoker[facing={}]", "barrel[facing=up]", "bookshelf", "bookshelf")):
        p[c[0], 0, c[1]] = b.format(face(c))
        if b == "bookshelf":
            p[c[0], 1, c[1]] = "bookshelf"
    inner = sorted(c for c in rooms if all((c[0] + a, c[1] + b) in rooms for a in (-1, 0, 1) for b in (-1, 0, 1)) and c not in keep)
    if len(inner) >= 4:                                         # a rug, and a table with a plant
        for c in inner:
            if (c[0], 0, c[1]) not in p or p[c[0], 0, c[1]] == AIR:
                p[c[0], 0, c[1]] = f"{m['color']}_carpet"
        t = inner[len(inner) // 2]
        p[t[0], 0, t[1]] = f"{m['frame']}_fence"
        p[t[0], 1, t[1]] = f"{m['color']}_carpet"


# ================================================================ houses with a flat roof
def flat(m, a, back, storeys, shape=0, desert=False, terrace=True):
    """Boxes that sit on each other a little out of line, with big windows. a is how wide half of the ground floor is."""
    p, z1, z2 = House(), 0, back
    wall = lambda x, y, z: mix(x, y, z, m["wall"], m["wall2"], 5 if desert else 4)
    wood = f"stripped_{m['accent']}_wood" if m["accent"] not in ("crimson", "warped", "bamboo") else full(m["accent"])
    planks, trim, glass = f"{m['accent']}_planks", m["trim"], m["glass"]

    def box(x1, x2, za, zb, y, h, over, name):
        """A room from y up h, its floor at y-1 and its roof at y+h."""
        p.box(x1, y, za, x2, y + h - 1, zb, AIR)
        p.box(x1, y - 1, za, x2, y - 1, zb, m["floor"])
        for yy in range(y, y + h):
            for x in range(x1, x2 + 1):
                p[x, yy, za], p[x, yy, zb] = wall(x, yy, za), wall(x, yy, zb)
            for z in range(za, zb + 1):
                p[x1, yy, z], p[x2, yy, z] = wall(x1, yy, z), wall(x2, yy, z)
        for x in range(x1 - over, x2 + over + 1):
            for z in range(za - over, zb + over + 1):
                rim = x in (x1 - over, x2 + over) or z in (za - over, zb + over)
                p[x, y + h, z] = trim if rim else m["roof"]
        for x in range(x1 + 2, x2 - 1, 4):
            for z in range(za + 2, zb - 1, 4):
                p[x, y + h, z] = "sea_lantern"

    def window(x1, x2, z, y1, y2, frame=True):
        for x in range(x1, x2 + 1):
            for y in range(y1, y2 + 1):
                p[x, y, z] = glass
        if frame:
            for x in range(x1 - 1, x2 + 2):
                p[x, y2 + 1, z] = trim if p.get((x, y2 + 1, z)) else p.get((x, y2 + 1, z), trim)

    door = -a + 3
    box(-a, a, z1, z2, 0, 4, 0 if desert else 1, "ground")
    # ground floor front: wood by the door, then glass from floor to ceiling
    p.box(-a, 0, z1, door + 1, 3, z1, wall if desert else (lambda x, y, z: wood if x % 2 else planks))
    if desert:
        for x in range(door + 3, a - 1, 3):
            p.box(x, 1, z1, x, 2, z1, glass)
            p[x, 3, z1 - 1] = f"{m['accent']}_trapdoor[facing=back,half=top,open=false]"
            p[x, 0, z1 - 1] = f"{m['leaf']}[persistent=true]"
    else:
        for x in range(door + 3, a):
            for y in range(0, 4):
                p[x, y, z1] = trim if (x - door - 3) % 4 == 3 else glass
        p.box(door + 2, 0, z1, door + 2, 3, z1, trim)
    for z in range(z1 + 3, z2 - 1, 4):
        for x in (-a, a):
            p[x, 1, z] = p[x, 2, z] = p[x, 1, z + 1] = p[x, 2, z + 1] = glass
    for x in range(-a + 3, a - 1, 4):
        p[x, 2, z2] = p[x + 1, 2, z2] = glass
    p.box(door, 0, z1, door, 1, z1, AIR)
    p.door(door, 0, z1, m["door"])
    up = None
    if storeys > 1:                                             # the top floor hangs over the front, and leaves room for a terrace
        u1, u2 = (-a + 3, a + 2) if shape != 1 else (-a - 2, a - 4)
        za, zb = z1 - 2 if not desert else z1, z2 - 3
        stair = (-a + 3 if shape != 1 else -a + 2, zb - 1)
        box(u1, u2, za, zb, 5, 4, 0 if desert else 1, "upper")
        for x in range(u1, u2 + 1):                             # what you see from under it
            for z in range(za, zb + 1):
                if (x, 4, z) in p and not (abs(x) < a and z1 < z < z2):
                    p[x, 4, z] = trim if x in (u1, u2) or z in (za, zb) else planks
        n = u2 - u1
        if desert:
            for x in range(u1 + 2, u2 - 1, 3):
                p.box(x, 6, za, x, 7, za, glass)
        else:
            p.box(u1, 5, za, u1 + 2, 8, za, lambda x, y, z: wood if x % 2 else planks)
            for x in range(u1 + 4, u2):
                for y in range(5, 9):
                    p[x, y, za] = trim if (x - u1 - 4) % 4 == 3 or y == 5 and shape == 2 else glass
            side_x = u2 if shape != 1 else u1
            for z in range(za + 1, min(za + 4, zb)):
                for y in range(5, 9):
                    p[side_x, y, z] = glass
        for z in range(za + 2, zb - 1, 3):
            p[u1 if shape != 1 else u2, 6, z] = p[u1 if shape != 1 else u2, 7, z] = glass
        if not desert:                                          # posts under the part that hangs over
            for x in ((u2,) if shape != 1 else (u1,)):
                p.box(x, 0, za, x, 3, za, f"stripped_{m['accent']}_log[axis=y]" if m["accent"] not in ("crimson", "warped", "bamboo") else planks)
        # steps up along the back wall
        for i in range(5):
            x, z = stair[0] + i, stair[1]
            for y in range(0, i):
                p[x, y, z] = planks
            p[x, i, z] = f"{stairs(m['accent'])}[half=bottom,facing=right]"
            for y in range(i + 1, 5):
                p[x, y, z] = AIR
            if i < 4:
                p[x, 4, z] = AIR if i else p.get((x, 4, z)) if (x, 4, z) in p and i == 0 else AIR
        up = (u1, u2, za, zb)
        for x in (stair[0] + 6, stair[0] - 1):                  # a lamp behind the steps
            if p.get((x, 3, stair[1])) == AIR and p.get((x, 4, stair[1]), AIR) != AIR:
                p[x, 3, stair[1]] = f"{m['light']}[hanging=true]"
        # the terrace behind and beside it
        if terrace:
            dz = zb
            dx = (u1 + u2) // 2 + 1
            p.door(dx, 5, dz, m["door"], "back")
            rim = [(x, z) for x in range(-a - 1, a + 2) for z in range(z1 - 1, z2 + 2) if (x in (-a - 1, a + 1) or z in (z1 - 1, z2 + 1)) and not (u1 - 1 <= x <= u2 + 1 and za - 1 <= z <= zb + 1)]
            for x, z in rim:
                if p.get((x, 4, z)) and (x, 5, z) not in p:
                    p[x, 5, z] = glass if not desert else m["trim"] if (x + z) % 2 else f"{slab('smooth_sandstone')}[type=bottom]"
            for x in (-a + 1, -a + 2, a - 1):
                if (x, 5, z2) not in p:
                    p[x, 5, z2] = f"{m['leaf']}[persistent=true]"
    if desert:                                                  # beams that stick out, and a rim that goes up and down
        tops = [(-a, a, z1, z2, 4)] + ([(*up, 9)] if up else [])
        for x1, x2, za, zb, y in tops:
            for x in range(x1 + 1, x2, 3):
                if (x, y - 1, za - 1) not in p:
                    p[x, y - 1, za - 1] = f"stripped_{m['accent']}_log[axis=along]"
            for x in range(x1, x2 + 1):
                for z in range(za, zb + 1):
                    if (x in (x1, x2) or z in (za, zb)) and (x, y + 1, z) not in p:
                        p[x, y + 1, z] = trim if x in (x1, x2) and z in (za, zb) or (x + z) % 2 == 0 else AIR
    # ---- inside
    free = [(x, z2 - 1) for x in range(a - 1, -a, -1)] if storeys == 1 or zb_far(up, z2) else []
    for (x, z), b in zip([c for c in free if not (up and c[1] == up[3] - 1)], ("smoker[facing=back]", "crafting_table", "furnace[facing=back]", "barrel[facing=up]", "chest[facing=back]", "bookshelf")):
        p[x, 0, z] = b
        if b in ("barrel[facing=up]", "bookshelf"):
            p[x, 1, z] = f"{m['light']}[hanging=false]"
    p.box(a - 3, 0, z1 + 2, a - 2, 0, z1 + 4, f"{m['color']}_carpet")
    p[a - 1, 0, z1 + 2] = p[a - 1, 0, z1 + 3] = f"{stairs(m['accent'])}[half=bottom,facing=right]"
    yb, bx, bz = (5, up[1] - 1, up[2] + 2) if up else (0, -a + 1, z2 - 2)
    p[bx, yb, bz], p[bx, yb, bz + 1] = f"{m['color']}_bed[part=foot,facing=fwd]", f"{m['color']}_bed[part=head,facing=fwd]"
    if up:
        p[bx - 1, yb, bz + 1] = "barrel[facing=up]"
        p[bx - 1, yb + 1, bz + 1] = "lantern[hanging=false]"
        p.box(up[0] + 4, 5, up[2] + 1, up[0] + 5, 5, up[2] + 2, f"{m['color']}_carpet")
    p.inside = (door, 1, z1 + 1)
    return p, (door, z1 - (2 if up and not desert else 0))


def zb_far(up, z2):
    return bool(up) and up[3] < z2


# ================================================================ around the house
def outside(p, m, spec, front):
    """A path to the door, bushes, lamps, and the extras."""
    xs, zs = [k[0] for k in p], [k[2] for k in p if k[1] >= 0]
    x1, x2, z1, z2 = min(xs), max(xs), min(zs), max(zs)
    stone = {"modern": ("smooth_stone", "smooth_stone"), "desert": ("cut_sandstone", "smooth_sandstone"), "beach": ("smooth_sandstone", "sandstone")}.get(spec["style"], ("stone_bricks" if spec["style"] == "japanese" else "dirt_path", "gravel" if spec["style"] != "gothic" else "cobbled_deepslate"))
    start = min(z1, front[1]) - 3
    for z in range(start, front[1] + 1):
        for x in (-1, 0, 1):
            if p.get((x, -1, z)) in (None, AIR):
                p[x, -1, z] = mix(x, 0, z, *stone, 4)
    leaf = f"{m['leaf']}[persistent=true]"
    for x in (-2, 2):                                          # lamps beside the path
        if (x, 0, start) not in p:
            post = f"{m['frame']}_fence" if spec["style"] not in ("modern", "desert") else full(m["trim"])
            p[x, 0, start] = post
            p[x, 1, start] = f"{'soul_lantern' if spec['colors'] == 'ghost' else m['light']}[hanging=false]"
    flowers = {"japanese": ("pink_tulip", "azure_bluet"), "desert": ("orange_tulip", "dandelion"), "gothic": ("allium", "poppy"), "beach": ("oxeye_daisy", "cornflower")}.get(spec["style"], ("poppy", "oxeye_daisy"))
    grass = lambda x, z: (x, 0, z) not in p and (x, -1, z) not in p and (x, 1, z) not in p
    if "garden" in spec["extras"]:
        for x in range(x1, x2 + 1):
            for z in range(start + 1, z1 + 4):
                n = (x * 5 + z * 11 + x * z) % 9
                if grass(x, z) and abs(x) > 2 and n < 4:
                    p[x, 0, z] = leaf if n == 0 else flowers[n % 2]
                    p[x, -1, z] = "grass_block"
        for tx, tz in ((x1 - 3, z1 + 3),) + (((x2 + 3, z2 - 2),) if spec["size"] else ()):
            tree(p, tx, tz, m, 4 + spec["size"])
    if "pool" in spec["extras"]:
        px, pz, w, d = x2 + 2, z1 + 1, 3 + spec["size"], 5 + spec["size"]
        for x in range(px, px + w + 2):
            for z in range(pz, pz + d + 2):
                rim = x in (px, px + w + 1) or z in (pz, pz + d + 1)
                for y in range(0, 3):
                    p.setdefault((x, y, z), AIR)
                p[x, -1, z] = (stone[0] if stone[0] != "dirt_path" else "stone_bricks") if rim else "water"
                p[x, -2, z] = "prismarine_bricks" if not rim else full(m["base"])
        p[px + w // 2 + 1, -2, pz + d // 2 + 1] = "sea_lantern"
        for z in (pz + 1, pz + 3):
            if (px - 1, 0, z) not in p:
                p[px - 1, 0, z] = f"{stairs(m['accent'])}[half=bottom,facing=left]"
                p[px - 1, -1, z] = stone[0] if stone[0] != "dirt_path" else "stone_bricks"
    return p


def tree(p, x, z, m, tall):
    kind = m["leaf"].replace("_leaves", "").replace("flowering_", "")
    trunk = log(kind if kind in WOOD else "oak")
    for y in range(tall - 2, tall + 2):
        r = 2 if y < tall else 1
        for a in range(-r, r + 1):
            for b in range(-r, r + 1):
                if abs(a) + abs(b) < 2 * r or (a + b + y) % 2 and r == 2:
                    p.setdefault((x + a, y, z + b), f"{m['leaf']}[persistent=true]")
    for y in range(0, tall):
        p[x, y, z] = f"{trunk}[axis=y]"
    p[x, -1, z] = "dirt"


# ================================================================ from a description to a house
def design(spec, near=2):
    m = dict(STYLES[spec["style"]][spec["colors"]])
    if spec.get("roof"):
        m["roof"] = spec["roof"] if spec["style"] not in ("modern", "desert") else ROOF_FLAT.get(spec["roof"], full(spec["roof"]))
        if spec["style"] in ("modern", "desert"):
            m["trim"] = m["roof"]
    if spec.get("wall"):
        m["wall"] = m["wall2"] = spec["wall"]
    if spec.get("wood"):
        w = spec["wood"]
        m.update(frame=w, door=w, accent=w, floor=f"{w}_planks")
        if m["trim"] in WOOD:
            m["trim"] = w
        if spec["style"] == "cabin":
            m["wall"] = m["wall2"] = log(w, True)
    if spec.get("glass"):
        m["glass"] = f"{spec['glass']}_stained_glass_pane"
    if spec.get("door"):
        m["door"] = spec["door"]
    s, style, shape, x = spec["size"], spec["style"], spec["shape"], spec["extras"]
    n = max(1, min(3, (spec.get("floors") or (1, 2, 2)[s])))
    if style in ("modern", "desert"):
        one = n == 1                                            # one floor: the shapes are wide, deep or square
        p, front = flat(m, (5, 6, 8)[s] + (one and shape == 1), (8, 9, 11)[s] + 2 * (one and shape == 2), min(n, 2), shape, style == "desert", "terrace" in x)
    else:
        w, d = (4, 5, 6)[s], (8, 10, 12)[s]
        kw = dict(porch="porch" in x, chimney="chimney" in x)
        if style == "medieval":
            vols = {0: [(-w, w, 3, 3 + d, n, "z")], 1: [(-w - 1, w + 1, 4, 4 + d - 2, n, "x"), (-3, 3, 0, 8, n, "z")], 2: [(-w - 2, w + 2, 3, 3 + d - 2, n, "x"), (-w - 2, -w + 4, -1, 7, max(1, n - 1), "z")]}[shape]
            if "tower" in x:
                vols.append((w + 1, w + 7, 3 + d - 7, 3 + d - 1, n + 1, "z"))
            p, front = pitched(m, vols, **kw)
        elif style == "gothic":
            vols = {0: [(-w, w, 3, 3 + d, n, "z")], 1: [(-w - 1, w + 1, 4, 4 + d - 2, n, "x"), (-3, 3, 0, 8, n, "z")], 2: [(-w, w, 3, 3 + d, n, "z"), (w - 1, w + 5, 3 + d - 7, 3 + d - 1, n + 1, "z")]}[shape]
            if "tower" in x and shape != 2:
                vols.append((w + 1, w + 7, 3 + d - 7, 3 + d - 1, n + 1, "z"))
            p, front = pitched(m, vols, slope=2, **kw)
        elif style == "japanese":
            w += 2
            low = (-w, w, 2, 2 + d, 1, "x")
            vols = {0: [low], 1: [low, (-w - 4, -w + 3, 5, 2 + d - 1, 1, "x")], 2: [low, (-3, 3, -1, 7, 1, "z")]}[shape]
            for i in range(1, min(n, 2 + (s == 2))):
                vols.append((-w + 1 + 2 * i, w - 1 - 2 * i, 3 + i, 1 + d - i, 1 + i, "x"))
            p, front = pitched(m, vols, over=2, hip=True, shutters=False, **kw)
        elif style == "cabin":
            vols = {0: [(-w, w, 3, 3 + d, n, "z")], 1: [(-w, w, 3, 3 + d, n, "z"), (w - 2, w + 5, 7, 3 + d, 1, "x")], 2: [(-w - 2, w + 2, 3, 3 + d - 1, n, "x")]}[shape]
            p, front = pitched(m, vols, slope=2 if shape == 0 and n == 1 else 1, front=3 if shape == 0 else 1, big_window=True, **kw)
        else:
            vols = {0: [(-w, w, 3, 3 + d, n, "z")], 1: [(-w - 2, w + 2, 3, 3 + d - 2, n, "x")], 2: [(-w - 1, w + 1, 4, 4 + d - 2, n, "x"), (-3, 3, 0, 8, n, "z")]}[shape]
            p, front = pitched(m, vols, big_window=True, front=2 if shape == 0 else 1, **kw)
    if spec.get("flip"):
        p, front = p.flipped(), (-front[0], front[1])
    p = p.moved(-front[0], 0)
    p = outside(p, m, spec, (0, front[1]))
    low = min(k[2] for k in p)
    return p.moved(0, near - low)


ROOF_FLAT = {"quartz": "smooth_quartz"}


# ================================================================ over a thousand houses, and finding yours
def catalog():
    """Every house he has ready, always in the same order."""
    out = []
    for style, colors in STYLES.items():
        for c in colors:
            for size in (0, 1, 2):
                for shape in range(SHAPES):
                    for flip in (False, True):
                        for x in ((), FITS[style][:2], FITS[style]):
                            if "terrace" in x and not size:     # one floor has no terrace
                                x = ("garden",)
                            out.append({"style": style, "colors": c, "size": size, "shape": shape, "flip": flip, "extras": x})
    return out


STYLE_WORDS = {"japanese": r"japanese|japan|asian|pagoda|samurai|ninja|dojo|sakura|anime|zen", "medieval": r"medieval|cottages?|fantasy|fairy ?tale|village|villager|old|classic|cozy|tudor|knights?|rustic|normal|survival", "cabin": r"cabins?|wooden|log|lodge|forest|woods|mountain|snow(?:y)?|winter|camping|a.frame",
               "desert": r"desert|sand(?:y)?|sandstone|egypt(?:ian)?|adobe|mexican|arab(?:ic|ian)?|clay|mud", "beach": r"beach|ocean|sea|island|tropical|surf|hawaii(?:an)?|bamboo|lake", "gothic": r"gothic|haunted|spooky|scary|vampire|dark fantasy|witch(?:'s)?|evil|creepy|halloween|nether|dracula",
               "modern": r"modern|rich|luxury|luxurious|mansions?|villa|fancy|minimalist|glass house|future|futuristic|cool|nice|sleek|clean|contemporary|concrete|millionaire|los angeles|malibu"}
COLOR_WORDS = {"black": r"black", "dark": r"dark|gray|grey", "white": r"white", "red": r"red|crimson", "blue": r"blue", "green": r"green", "purple": r"purple", "sakura": r"pink|sakura", "cherry": r"pink|cherry|sakura", "pink": r"pink", "teal": r"teal|turquoise|cyan", "warm": r"warm|beige|tan|brown", "brick": r"bricks?",
               "stone": r"stone", "slate": r"slate|gray|grey|dark|blue", "moss": r"moss(?:y)?|green|overgrown", "oak": r"oak", "spruce": r"spruce|dark|brown", "birch": r"birch|light", "acacia": r"acacia|orange", "snow": r"snow(?:y)?|winter|white", "red sand": r"red", "mud": r"mud", "clay": r"clay|orange|terracotta", "crimson": r"crimson|red|nether",
               "night": r"night|black|dark", "ghost": r"ghost|haunted|gray|grey", "tropical": r"tropical|bamboo|jungle", "concrete": r"concrete|gray|grey", "classic": r"classic|normal"}
# what you can call a color, for each part
ROOFS = {"black": "polished_blackstone_brick", "gray": "deepslate_tile", "grey": "deepslate_tile", "dark": "deepslate_tile", "red": "red_nether_brick", "orange": "acacia", "yellow": "bamboo", "green": "waxed_oxidized_cut_copper", "copper": "waxed_cut_copper", "blue": "dark_prismarine", "teal": "warped", "cyan": "warped",
         "purple": "purpur", "pink": "cherry", "white": "quartz", "brown": "dark_oak", "stone": "stone_brick", "brick": "brick", "sandstone": "sandstone", "slate": "deepslate_tile", "quartz": "quartz", **{w: w for w in WOOD}}
DYES = ("light blue", "light gray", "white", "orange", "magenta", "yellow", "lime", "pink", "gray", "cyan", "purple", "blue", "brown", "green", "red", "black")
PART = {"roof": r"roof(?:s|ing)?|top", "wall": r"walls?|outside|paint", "wood": r"wood|frame|beams?|logs?|planks?", "door": r"(?:front )?doors?", "glass": r"windows?|glass"}
NUMBER = {"one": 1, "two": 2, "three": 3, "1": 1, "2": 2, "3": 3, "single": 1, "double": 2}
SHADE = r"(?:(?:light|dark|pale|smooth|polished) )?[a-z]+(?: (?:oak|bricks?|copper))?"


def paint(part, color, style="modern"):
    """What block that color means for that part, or None."""
    color = re.sub(r"^(?:a |the |bright |really |more |very )+", "", color.strip().lower()).replace("grey", "gray")
    wood = next((w for w in WOOD if w == color.replace(" ", "_").replace("_wood", "")), None)
    dye = color.replace(" ", "_") if color in DYES else None
    if part == "roof":
        return ROOFS.get(color.replace(" ", "_")) or ROOFS.get(color.rstrip("s"))
    if part == "wall":
        blocks = {"stone": "stone_bricks", "brick": "bricks", "bricks": "bricks", "quartz": "smooth_quartz", "sandstone": "smooth_sandstone", "cobblestone": "cobblestone", "deepslate": "deepslate_bricks", "log": "stripped_oak_log", "logs": "stripped_oak_log", "mud": "mud_bricks", "gold": "gold_block", "diamond": "diamond_block", "copper": "waxed_cut_copper", "emerald": "emerald_block"}
        return blocks.get(color) or (f"{wood}_planks" if wood else f"{dye}_{'concrete' if style in ('modern', 'beach') else 'terracotta'}" if dye else None)
    if part in ("wood", "door"):
        return wood or {"black": "dark_oak", "dark": "dark_oak", "brown": "spruce", "red": "mangrove", "pink": "cherry", "orange": "acacia", "white": "birch", "light": "birch", "yellow": "bamboo", "blue": "warped", "teal": "warped", "cyan": "warped"}.get(color)
    return dye


def details(t, style="modern"):
    """{"roof": ..., "size": ...}: everything you said about the house besides its style."""
    out = {}
    for part, w in PART.items():
        for m in (re.search(rf"\b({SHADE}) (?:{w})\b", t), re.search(rf"\b(?:{w}) (?:to |should be |be |is |are |in |of |out of |made of |made out of |more )*({SHADE})\b", t)):
            words = m[1].split() if m else []
            hit = next((b for i in range(len(words)) if (b := paint(part, " ".join(words[i:]), style))), None) or next((b for i in range(len(words), 0, -1) if (b := paint(part, " ".join(words[:i]), style))), None)
            if hit:
                out[part] = hit
                break
    if m := re.search(r"\b(one|two|three|1|2|3|single|double)[ -]?(?:stor(?:y|ies|ey|eys)|floors?|levels?)\b", t):
        out["floors"] = NUMBER[m[1]]
    return out


def match(words, seed=0, avoid=None):
    """The house that fits those words best. seed picks another one that fits just as well."""
    t = " " + re.sub(r"[^a-z0-9' -]", " ", words.lower()) + " "
    size = 2 if re.search(r"\b(?:big|huge|giant|large|massive|mansions?|villa|enormous)\b", t) else 0 if re.search(r"\b(?:little|small|tiny|mini|hut|simple|starter)\b", t) else 1
    hits = {s: len(re.findall(rf"\b(?:{w})\b", t)) for s, w in STYLE_WORDS.items()}
    style = max(hits, key=lambda s: hits[s]) if any(hits.values()) else None
    extra = details(t, style or "modern")
    wants = [x for x, w in EXTRAS.items() if re.search(rf"\b(?:{w})\b", t) and not re.search(rf"\b(?:no|without|not a) (?:a )?(?:{w})\b", t)]
    plain = re.sub(rf"\b{SHADE} (?:{'|'.join(PART.values())})\b", " ", t)      # "with a black roof" isn't a black house
    best, top = [], -1
    for i, h in enumerate(catalog()):
        if h["size"] != size or style and h["style"] != style:
            continue
        score = 3 * bool(re.search(rf"\b(?:{COLOR_WORDS.get(h['colors'], 'xx')}|{h['colors']})\b", plain)) + sum(x in h["extras"] for x in wants) - .4 * sum(x not in wants for x in h["extras"] if x in ("pool", "tower"))
        score += .2 * ("garden" in h["extras"]) + (.5 if not style and h["style"] == "modern" else 0)
        if h == avoid:
            continue
        if score > top + 1e-9:
            best, top = [h], score
        elif abs(score - top) < 1e-9:
            best.append(h)
    pick = dict(best[seed % len(best)])
    pick["extras"] = tuple(dict.fromkeys([*pick["extras"], *(x for x in wants if x in FITS[pick["style"]])]))
    pick["extras"] = tuple(x for x in pick["extras"] if not re.search(rf"\b(?:no|without) (?:a |any )?(?:{EXTRAS[x]})\b", t))
    return {**pick, **extra}


ANOTHER = re.compile(r"\b(?:another(?: one)?|a different one|something (?:else|different)|next(?: one)?|i don'?t like (?:it|that|this)|(?:a )?different (?:house|design|shape)|surprise me|try again)\b")


def change(spec, words):
    """The same house with what you asked for changed. None if those words don't change a house."""
    t = " " + re.sub(r"[^a-z0-9' -]", " ", words.lower()) + " "
    new, big = dict(spec), re.search(r"\b(?:bigger|larger|wider|big|huge)\b", t)
    if m := re.search(rf"\b(?:more |make it |make the house |in )*(?:({'|'.join(STYLE_WORDS)}))\b", t):
        new.update(style=m[1], colors=next(iter(STYLES[m[1]])), extras=tuple(x for x in spec["extras"] if x in FITS[m[1]]) or FITS[m[1]][:1])
        for k in PART:
            new.pop(k, None)
    found = details(t, new["style"])
    new.update(found)
    taller, shorter = re.search(r"\b(?:taller|higher|another floor|one more floor|add (?:a|another) floor|more floors)\b", t), re.search(r"\b(?:shorter|lower|less floors|remove (?:a|the top) floor)\b", t)
    now = spec.get("floors") or (1, 2, 2)[spec["size"]]
    if taller or shorter:
        new["floors"] = max(1, min(2 if new["style"] in ("modern", "desert") else 3, now + (1 if taller else -1)))
        if new["floors"] == now and taller and spec["size"] < 2:
            new["size"] = spec["size"] + 1
    elif big or re.search(r"\b(?:smaller|tinier|small|tiny|less big)\b", t):
        new["size"] = max(0, min(2, spec["size"] + (1 if big else -1)))
    for x, w in EXTRAS.items():
        if re.search(rf"\b(?:{w})\b", t):
            off = re.search(rf"\b(?:no|without|remove|delete|take (?:away|off|out)|get rid of|lose|don'?t want)\b.*\b(?:{w})\b", t)
            new["extras"] = tuple(y for y in new["extras"] if y != x) if off else tuple(dict.fromkeys([*new["extras"], *([x] if x in FITS[new["style"]] else [])]))
    if re.search(r"\b(?:flip|mirror|other side|turn it around)\b", t):
        new["flip"] = not spec.get("flip")
    if re.search(r"\b(?:different|other|new|change the|another) (?:colou?rs?|palette)\b", t):
        names = list(STYLES[new["style"]])
        new["colors"] = names[(names.index(new["colors"]) + 1) % len(names)]
        for k in PART:
            new.pop(k, None)
    elif new == spec and (m := re.search(r"\bmake (?:it|the house|everything) (?:more |all |look )?([a-z ]+?)(?: colou?r(?:ed)?)?\s*$", t.strip())):
        name = next((c for c in STYLES[new["style"]] if re.fullmatch(COLOR_WORDS.get(c, c), m[1].strip()) or c == m[1].strip()), None)
        if name:
            new["colors"] = name
        elif b := paint("wall", m[1], new["style"]):
            new["wall"] = b
    if new == spec and ANOTHER.search(t):
        spots = [h for h in catalog() if h["style"] == spec["style"] and h["size"] == spec["size"] and (h["colors"], h["shape"]) != (spec["colors"], spec["shape"])]
        new = dict(spots[(sum(map(ord, spec["colors"])) + spec["shape"] * 17 + 7 * bool(spec.get("flip"))) % len(spots)])
    return new if new != spec else None


def name(spec):
    """'a big modern house with a pool and a red roof'"""
    size = ("small ", "", "big ")[spec["size"]]
    has = [f"a {x}" for x in spec["extras"]]
    for part in ("roof", "wall", "door", "glass", "wood"):
        if spec.get(part):
            block = spec[part].replace("waxed_", "").replace("_", " ")
            has.append({"roof": f"a {block} roof", "wall": f"{block.removesuffix('s') if block.endswith('bricks') else block} walls", "door": f"a {block} door", "glass": f"{block} windows", "wood": f"{block} wood"}[part])
    colors = "" if spec["colors"] == "classic" else spec["colors"] + " "
    kind = {"cabin": "cabin", "gothic": "gothic house", "beach": "beach house", "desert": "desert house", "japanese": "Japanese house"}.get(spec["style"], f"{spec['style']} house")
    kind = f"{colors}{kind}"
    return (f"{size}{kind}" + (" with " + (", ".join(has[:-1]) + " and " + has[-1] if len(has) > 1 else has[0]) if has else "")).strip()
