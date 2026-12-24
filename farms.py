"""Farms that work by themselves. Each one is a plan like in builds.py, with the animals and monsters it needs in .mobs: [(place, what, extra)].
tests/test_farms.py runs the water, the redstone and the falls with the game's own rules."""


class Farm(dict):
    mobs, note = (), ""

    def box(self, x1, y1, z1, x2, y2, z2, block):
        for x in range(x1, x2 + 1):
            for y in range(y1, y2 + 1):
                for z in range(z1, z2 + 1):
                    self[x, y, z] = block

    def shell(self, x1, y1, z1, x2, y2, z2, block):
        """Only the four sides."""
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self[x, y, z1] = self[x, y, z2] = block
            for z in range(z1, z2 + 1):
                self[x1, y, z] = self[x2, y, z] = block


def iron(size, look, near=2):
    """Three villagers see a zombie, get scared and call iron golems. Water carries the golems into lava, and hoppers take the iron down to the chest.
    A light sensor closes the window at night, because villagers only call golems if they've slept."""
    p, wall, post = Farm(), look["wall"], look["post"]
    c, f = near + 10, 13                                       # the middle, and the height of the platform. High up, so no golem lands on the ground
    v, h = f - 4, f - 5
    # the platform: 18 by 18, and a trench down the middle
    p.box(-9, f, c - 9, 10, f, c + 10, wall)
    p.box(0, f - 1, c - 9, 1, f - 1, c + 10, wall)
    p.box(0, f, c - 8, 1, f, c + 9, "air")
    p.shell(-9, f + 1, c - 9, 10, f + 3, c + 10, "glass")      # golems can't stand on glass, so they only come on the platform
    for z in range(c - 8, c + 10):
        p[-8, f + 1, z] = p[9, f + 1, z] = "water"
    for x in (0, 1):
        p[x, f, c - 8] = p[x, f, c + 9] = "water"
    # the hole in the middle: lava held up by signs, and hoppers under it
    p.shell(-1, h, c - 1, 2, f - 1, c + 2, wall)
    p.box(0, h + 1, c, 1, f, c + 1, "air")
    for z in (c, c + 1):
        p[0, h + 2, z], p[1, h + 2, z] = f"{look['wood']}_wall_sign[facing=right]", f"{look['wood']}_wall_sign[facing=left]"
        p[0, h + 3, z] = p[1, h + 3, z] = "lava"
        p[1, h, z] = "hopper[facing=left]"
    p[0, h, c + 1] = "hopper[facing=back]"
    for y in range(1, h + 1):
        p[0, y, c] = "hopper[facing=down]"
    p[0, 0, c] = "chest[facing=back]"
    for y in range(0, h):                                      # a pillar around the pipe, open in front
        p[-1, y, c + 1] = p[0, y, c + 1] = p[1, y, c + 1] = post
    # the villagers' room, right under the platform
    a, w = c + 4, c + 7                                        # its first row, and the wall with the window
    p.box(-2, v - 1, a - 1, 2, v + 3, w, wall)
    p.box(-1, v, a, 1, v + 2, w - 1, "air")
    for x in (-1, 0, 1):
        p[x, v, a + 1], p[x, v, a + 2] = "white_bed[part=foot,facing=fwd]", "white_bed[part=head,facing=fwd]"
        p[x, v - 1, w] = "sticky_piston[facing=up,extended=false]"
        p[x, v, w] = wall                                       # this block goes up at night and closes the window
        p[x, v + 1, w] = "air"
    p[0, v + 2, a] = "lantern[hanging=true]"
    p[-2, v + 1, a + 1] = p[2, v + 1, a + 1] = "glass"
    # redstone in the gap, another wall, and the zombie in its own cell
    p.box(-2, v - 1, w + 1, 2, v + 2, w + 4, wall)
    p.box(-1, v, w + 1, 1, v + 1, w + 1, "air")
    p.box(-1, v + 1, w + 2, 1, v + 1, w + 2, "air")
    p.box(0, v, w + 3, 0, v + 1, w + 3, "air")
    for x in (-1, 0, 1, 2):
        p[x, v, w + 1] = "redstone_wire"
    p.box(3, v - 1, w + 1, 3, v - 1, w + 5, wall)
    for z in range(w + 1, w + 4):
        p[3, v, z] = "redstone_wire"
    p[3, v, w + 4] = "repeater[facing=fwd,delay=1]"
    p[3, v, w + 5] = "daylight_detector[inverted=true]"
    for z in range(w + 1, w + 5):
        p[3, v + 1, z] = "glass"
    p.box(-2, v + 3, w + 4, 2, v + 3, w + 4, "oak_leaves[persistent=true]")      # nothing can stand here
    for x, z in ((-9, c - 9), (10, c - 9), (-9, c + 10), (10, c + 10)):
        p.box(x, 0, z, x, f - 1, z, post)
    stay = "{PersistenceRequired:1b}"
    p.mobs = [((x, v, a), "villager", stay) for x in (-1, 0, 1)] + [((0, v, w + 3), "zombie", stay)]
    p.pen = (-1, v, a, 1, v + 2, w + 3)
    p.note = "It starts after the villagers sleep for one night. It works in the day, and the iron lands in the chest at the bottom."
    return p


def mobs(size, look, near=2):
    """Monsters come in a dark room up high. They think open trapdoors are floor, fall in the water, and drop to where you stand with almost no health left."""
    p, wall, post = Farm(), look["wall"], look["post"]
    c = near + 11
    floor, ceil = 23, 28                                        # they fall 21 and a half blocks: 1 or 2 health left, never dead
    p.box(-9, floor, c - 9, 10, ceil, c + 10, wall)
    p.box(-8, 26, c - 8, 9, 27, c + 9, "air")
    p.box(-9, ceil + 1, c - 9, 10, ceil + 1, c + 10, f"{look['slab']}[type=bottom]")      # nothing comes on top of slabs
    p.box(0, 24, c - 8, 1, 25, c + 9, "air")
    p.box(-8, 24, c, 9, 25, c + 1, "air")
    door = f"{look['wood']}_trapdoor"
    for i in (*range(-8, 0), *range(2, 10)):
        p[0, 25, c + i], p[1, 25, c + i] = f"{door}[facing=right,half=top,open=true]", f"{door}[facing=left,half=top,open=true]"
        p[i, 25, c], p[i, 25, c + 1] = f"{door}[facing=fwd,half=top,open=true]", f"{door}[facing=back,half=top,open=true]"
    for k in (0, 1):
        p[k, 24, c - 8] = p[k, 24, c + 9] = p[-8, 24, c + k] = p[9, 24, c + k] = "water"
    # the shaft
    p.shell(-1, 0, c - 1, 2, floor - 1, c + 2, wall)
    p.box(0, 0, c + 1, 1, 0, c + 1, wall)
    p.box(0, 3, c, 1, floor, c + 1, "air")
    for x in (0, 1):
        p[x, 2, c] = p[x, 2, c + 1] = f"{look['slab']}[type=bottom]"
        p[x, 1, c + 1], p[x, 1, c] = "hopper[facing=back]", "hopper[facing=down]"
        p[x, 0, c] = "chest[facing=back]"
        for y in (0, 1, 2):
            p[x, y, c - 1] = "air"                              # you hit their feet through the gap
    for x, z in ((-1, c - 1), (2, c - 1), (-1, c + 2), (2, c + 2)):
        p.box(x, 0, z, x, floor - 1, z, post)
    # your room
    z1, z2 = c - 7, c - 2
    p.box(-3, -1, z1, 4, -1, c - 1, look["floor"])
    p.shell(-3, 0, z1, 4, 3, z2 + 1, wall)
    p.box(-2, 0, z1 + 1, 3, 3, z2, "air")
    for x in (0, 1):
        for y in (0, 1, 2):
            p[x, y, c - 1] = "air"
    p.box(-3, 4, z1, 4, 4, c - 1, wall)
    p.box(-3, 5, z1, 4, 5, c - 2, f"{look['slab']}[type=bottom]")
    for x in (-3, 4):
        p.box(x, 0, z1, x, 3, z1, post)
        p[x, 1, z1 + 2] = p[x, 2, z1 + 2] = p[x, 1, z1 + 3] = p[x, 2, z1 + 3] = "glass"
    p[0, 0, z1], p[0, 1, z1] = f"{look['door']}[half=lower,facing=fwd]", f"{look['door']}[half=upper,facing=fwd]"
    for x in (-2, 3):
        p[x, 3, z1 + 1] = p[x, 3, z2] = "lantern[hanging=true]"
    p[3, 0, z2] = "barrel[facing=up]"
    p.note = "Stand inside at the bottom and hit their feet. It doesn't work on Peaceful, and it's faster if there are no dark caves close by."
    return p


def row(size, look, plant, near=2):
    """Each plant has a sensor. When one is three high, the pistons break them all and water takes them to a chest."""
    p, wall, n = Farm(), look["wall"], 8 * (size + 1)
    z, x1 = near + 1, -4 * (size + 1)
    x2 = x1 + n - 1
    p.box(x1 - 1, 0, z, x2 + 1, 0, z + 4, wall)
    p.box(x1 - 1, 1, z, x2 + 1, 5, z + 2, "glass")
    p.box(x1, 1, z + 1, x2, 4, z + 2, "air")
    p.box(x1 - 1, 1, z + 3, x2 + 1, 5, z + 3, wall)
    p.box(x1 - 1, 1, z + 4, x2 + 1, 3, z + 4, wall)
    for x in range(x1, x2 + 1):
        p[x, 1, z + 2], p[x, 2, z + 2] = "dirt", plant
        p[x, 3, z + 3] = "piston[facing=back,extended=false]"
        p[x, 4, z + 3] = "observer[facing=back]"
        p[x, 4, z + 4] = "redstone_wire"
        k = (x - x1) % 8
        if k == 0:
            p[x, 1, z + 1] = "water"
        if k == 7:
            p[x, 0, z + 1] = "hopper[facing=back]"
            p[x, 0, z] = "chest[facing=back]"
    for x in (x1 - 1, x2 + 1):
        for y in range(0, 6):
            p[x, y, z] = look["post"]
    p.note = "It cuts itself when the plants are tall. The chests are in front, at the bottom."
    return p


def cane(size, look, near=2):
    return row(size, look, "sugar_cane", near)


def bamboo(size, look, near=2):
    return row(size, look, "bamboo_sapling", near)


KINDS = {"iron farm": (iron, r"iron ?(?:golem )?farms?|golem farms?"), "XP farm": (mobs, r"(?:x\.?p\.?|exp|experience|mob|monster|zombie|skeleton|creeper|gunpowder|bone|string)s? ?(?:farms?|grinders?|spawners?|towers?)|mob grinders?"),
         "sugar cane farm": (cane, r"(?:sugar ?canes?|paper) farms?"), "bamboo farm": (bamboo, r"bamboo farms?")}
