"""Turns the 25 Little Moon .glb models into one small file, moon3d.js, that the living moon in moon.js is made of.
Every model is taken apart: the face is turned back to look straight ahead, and split into eyes, brows, mouth and cheeks.
Usage: python3 tools/pack_moon.py "folder with the .glb files" """
import base64, glob, io, json, os, struct, sys, zlib
import numpy as np, trimesh, fast_simplification
from PIL import Image
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

FLIP = np.array([1, -1, 1.])                     # the models have y up, moon.js has y down
FEET, LIMB = "eed59a", "f6e5b0"
PARTS = {"eye": 1, "shine": 2, "brow": 3, "mouth": 4, "cheek": 5, "tear": 6, "glasses": 7}
NAMES = {"Standing": "idle", "Staring at you": "staring", "Saying hi": "hi", "In love": "love"}


def load(path):
    b = open(path, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20:20 + n])
    d = b[28 + n:]

    def acc(i):
        a = j["accessors"][i]
        v = j["bufferViews"][a["bufferView"]]
        kind = {5126: "<f4", 5125: "<u4", 5123: "<u2"}[a["componentType"]]
        k = {"SCALAR": 1, "VEC2": 2, "VEC3": 3}[a["type"]]
        return np.frombuffer(d, kind, a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)
    return j, acc, d


def pieces(P, F):
    """Separate solid pieces. Points at the same place count as one."""
    _, same = np.unique(np.round(P, 5), axis=0, return_inverse=True)
    same = same.ravel()
    G = same[F]
    n = same.max() + 1
    e = np.r_[G[:, :2], G[:, 1:]]
    _, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), directed=False)
    U = np.zeros((n, 3))
    U[same] = P
    for k in np.unique(lab[G[:, 0]]):
        f = G[lab[G[:, 0]] == k]
        ids, f = np.unique(f, return_inverse=True)
        yield U[ids], f.reshape(-1, 3)


def slim(V, F, keep, small=60):
    if len(F) > small:
        V2, F2 = fast_simplification.simplify(V.astype("f4"), F.astype("i4"), 1 - max(keep, small / len(F)))
        if len(F2) > 8:
            V, F = V2.astype(float), F2
    m = trimesh.graph.smooth_shade(trimesh.Trimesh(V, F, process=False), angle=.7)
    return np.array(m.vertices), np.array(m.vertex_normals), np.array(m.faces)


def rgb(c):
    return [int(c[i:i + 2], 16) for i in (0, 2, 4)]


def kind_of(c, x, y):
    if c in ("8fd0ff", "e4f5ff"):
        return "tear"
    if c in ("15132f", "7f86e0"):
        return "glasses"
    if abs(x) > .42 and .1 < y < .36 and rgb(c)[0] > 230:
        return "cheek"
    if abs(x) > .14 and y < -.115:
        return "brow"
    if abs(x) > .14 and y < .2:
        return "shine" if c in ("6a62b8", "fff", "ffffff", "bfe6ff") else "eye"
    return "mouth"


def main(folder):
    blob, info = bytearray(), {"faces": {}, "props": {}}

    def put(a, kind):
        while len(blob) % 4:
            blob.append(0)
        at = len(blob)
        blob.extend(np.ascontiguousarray(a).astype(kind).tobytes())
        return at

    def mesh(rows):
        """rows: (part number, V, N, F, color). One buffer: position 3 x int16, part, color 3 x uint8, normal 3 x int8."""
        rows = sorted(rows, key=lambda r: r[0])
        V, N = np.vstack([r[1] for r in rows]), np.vstack([r[2] for r in rows])
        extra = np.vstack([np.tile([r[0]] + rgb(r[4]), (len(r[1]), 1)) for r in rows])
        faces, spans, o, at = [], {}, 0, 0
        for p, v, _, f, _ in rows:
            faces.append(f + o)
            o += len(v)
            a = spans.get(p, (at, 0))
            spans[p] = (a[0], a[1] + f.size)
            at += f.size
        assert len(V) < 65536 and abs(V).max() < 2
        return {"n": len(V), "p": put(np.round(V * 16000), "<i2"), "c": put(extra, "u1"), "m": put(np.round(N * 127), "i1"), "i": put(np.vstack(faces), "<u2"), "s": spans}

    props = {}
    for path in sorted(glob.glob(os.path.join(folder, "*.glb"))):
        title = os.path.basename(path)[3:-4]
        name = NAMES.get(title, title.lower())
        j, acc, d = load(path)
        turned = np.array(j["nodes"][0].get("matrix", np.eye(4).ravel())).reshape(4, 4).T[:3, :3]
        if name == "idle":                                           # the ball is the same in all of them
            p = j["meshes"][0]["primitives"][0]
            V, UV, F = acc(p["attributes"]["POSITION"]) * FLIP, acc(p["attributes"]["TEXCOORD_0"]), acc(p["indices"]).reshape(-1, 3)
            N = acc(p["attributes"]["NORMAL"]) * FLIP
            info["body"] = {"n": len(V), "p": put(np.round(V * 16000), "<i2"), "m": put(np.round(N * 127), "i1"), "u": put(np.round(UV * 65535), "<u2"), "i": put(F, "<u2"), "k": int(F.size)}
            v = j["bufferViews"][j["images"][0]["bufferView"]]
            im = Image.open(io.BytesIO(d[v.get("byteOffset", 0):][:v["byteLength"]])).convert("RGB").resize((1024, 512), Image.LANCZOS)
            out = io.BytesIO()
            im.save(out, "JPEG", quality=88)
            info["skin"] = "data:image/jpeg;base64," + base64.b64encode(out.getvalue()).decode()
        rows, seen = [], {}
        for p in j["meshes"][1]["primitives"]:
            c = j["materials"][p["material"]]["name"].split()[-1]
            c = "ffffff" if c == "fff" else c
            if c == FEET:
                continue
            P, F = acc(p["attributes"]["POSITION"]).astype(float), acc(p["indices"]).reshape(-1, 3)
            for V, f in pieces(P, F):
                f = f[:, ::-1]                                        # y is turned over, so the outside stays outside
                Q = (V @ turned) * FLIP                               # looking straight ahead again
                r = np.linalg.norm(Q, axis=1)
                mid = Q.mean(0)
                if r.min() > .88 and r.max() < 1.16 and mid[2] > .3 and c not in (LIMB, "9bd6ff"):
                    k = kind_of(c, mid[0], mid[1])
                    v, n, g = slim(Q, f, .3)
                    rows.append((PARTS[k], v, n, g, c))
                    seen[k] = seen.get(k, 0) + 1
                else:
                    props.setdefault(name, []).append((c, V * FLIP, f))
        info["faces"][name] = mesh(rows)
        print(f"{name:11}", seen, "points", info["faces"][name]["n"], "| loose:", [(c, len(f), np.round(v.mean(0), 2).tolist(), np.round(np.ptp(v, axis=0), 2).tolist()) for c, v, f in props.get(name, []) if c != LIMB or len(f) < 700][:9])

    def prop(key, name, test, size=None):
        """One loose thing, moved to the middle and made 1 big."""
        got = [(c, V, f) for c, V, f in props[name] if test(c, V)]
        assert got, (key, name)
        A = np.vstack([V for _, V, _ in got])
        mid = (A.min(0) + A.max(0)) / 2 if size != "stay" else np.zeros(3)
        big = np.ptp(A[:, :2], axis=0).max() if size != "stay" else 1
        rows = []
        for c, V, f in got:
            v, n, g = slim((V - mid) / big, f, .35 if size != "stay" else .6)
            rows.append((0, v, n, g, c))
        info["props"][key] = mesh(rows)

    wide = lambda V, a: np.ptp(V[:, a])                                   # noqa: E731
    biggest = lambda name, color: max(wide(V, 1) for c, V, _ in props[name] if c == color)     # noqa: E731
    prop("heart", "love", lambda c, V: c == "ee4f72")
    prop("star", "amazed", lambda c, V: c == "ffd84d" and wide(V, 1) == biggest("amazed", "ffd84d"))
    prop("bang", "surprised", lambda c, V: c == "ffd84d")
    prop("what", "confused", lambda c, V: c == "ffd84d")
    prop("zed", "asleep", lambda c, V: c == LIMB and wide(V, 2) < .13 and V[:, 1].mean() < -1.1 and V[:, 0].mean() > 1.3)
    prop("drop", "crying", lambda c, V: c == "9bd6ff" and V[:, 0].mean() > 0)
    prop("post", "leaning", lambda c, V: c in ("3a3f7d", "4c5299"), "stay")
    prop("ring", "dizzy", lambda c, V: c == "8f95d8", "stay")
    prop("shake", "scared", lambda c, V: c == "8f95d8", "stay")
    prop("wall", "peeking", lambda c, V: c in ("3a3f7d", "4c5299"), "stay")
    prop("hello", "hi", lambda c, V: c == LIMB and np.linalg.norm(V.mean(0)[:2]) > 1.45, "stay")
    raw = zlib.compress(bytes(blob), 9)
    skin = info.pop("skin")
    text = ("// Made by tools/pack_moon.py from the Little Moon 3D models. Don't edit by hand\n"
            "const MOON_PARTS=" + json.dumps(info, separators=(",", ":")) + ";\nconst MOON_SKIN=\"" + skin + "\";\nconst MOON_DATA=\"" + base64.b64encode(raw).decode() + "\";\n")
    out = os.path.join(os.path.dirname(__file__), "..", "moon3d.js")
    open(out, "w").write(text)
    print("points", len(blob), "->", len(raw), "packed. File:", os.path.getsize(out))


main(sys.argv[1])
