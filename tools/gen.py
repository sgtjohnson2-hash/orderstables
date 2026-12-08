"""Generates the Order Stables add-on (depends on the official feverstonehorses 2.4.2; never edits its files).

python3 tools/gen.py   -> resources/assets/orderstables/...
"""
import json, os, shutil
from PIL import Image, ImageDraw

ROOT = os.path.join(os.path.dirname(__file__), "..", "resources")
A = os.path.join(ROOT, "assets", "orderstables")
D = "orderstables"
FS = "feverstonehorses"
HORSE = f"{FS}:entities/land/horse.json"
FOAL = f"{FS}:entities/land/foal.json"
DEP = [{"modid": FS}]


def w(rel, obj):
    p = os.path.join(A, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as f:
        json.dump(obj, f, indent=1)


# Body boxes measured from feverstonehorses 2.4.2 shapes (absolute model pixels) and the storage element
# each piece is parented to.  'mid' = MidUpperStorage (exists in both), 'face' = FaceStorage.
FIT = {
    "shire": dict(x0=-9.5, x1=24.5, top=31.3, skirt_bottom=19.5, z0=-0.2, z1=16.2, gap=(0.9, 16.9),
                  mid_from=(0.9, 31.1, 2.5), face_size=(0.5, 6.0, 2.5), face_vertical=True),
    "quarter": dict(x0=-5.5, x1=20.5, top=28.2, skirt_bottom=18.0, z0=2.0, z1=14.0, gap=(3.0, 13.0),
                    mid_from=(3.0, 28.0, 3.0), face_size=(5.0, 1.0, 3.0), face_vertical=False),
}


def box(name, frm, to, tex, uv=None, parent=None, rel_to=(0, 0, 0), rotz=0):
    f = [round(a - o, 4) for a, o in zip(frm, rel_to)]
    t = [round(a - o, 4) for a, o in zip(to, rel_to)]
    faces = {}
    for s in ["north", "east", "south", "west", "up", "down"]:
        faces[s] = {"texture": "#" + tex, "uv": (uv or {}).get(s, [0, 0, 4, 4])}
    e = {"name": name, "from": f, "to": t, "rotationOrigin": f, "faces": faces}
    if rotz:
        e["rotationZ"] = rotz
    if parent:
        e["stepParentName"] = parent
    return e


FULL = [0, 0, 16, 16]     # whole texture: field with the cross
PLAIN = [0, 0, 3, 3]      # a corner of the field: no cross


def caparison(breed, attached):
    f = FIT[breed]
    rel = f["mid_from"] if attached else ((f["x0"] + f["x1"]) / 2 - 8, f["skirt_bottom"], (f["z0"] + f["z1"]) / 2 - 8)
    par = "MidUpperStorage" if attached else None
    t, b, z0, z1, x0, x1 = f["top"], f["skirt_bottom"], f["z0"], f["z1"], f["x0"], f["x1"]
    g0, g1 = f["gap"]
    side = {"north": FULL, "south": FULL, "east": PLAIN, "west": PLAIN, "up": PLAIN, "down": PLAIN}
    plain = {s: PLAIN for s in ["north", "east", "south", "west", "up", "down"]}
    chest = {**plain, "west": FULL}
    els = [
        box("CaparisonSkirtR", (x0, b, z0), (x1, t + 0.4, z0 + 0.4), "cloth", side, par, rel),
        box("CaparisonSkirtL", (x0, b, z1 - 0.4), (x1, t + 0.4, z1), "cloth", side, par, rel),
        box("CaparisonTopFront", (x0, t, z0), (g0 + 0.5, t + 0.4, z1), "cloth", plain, par, rel),
        box("CaparisonTopRear", (g1 - 0.5, t, z0), (x1, t + 0.4, z1), "cloth", plain, par, rel),
        box("CaparisonChest", (x0 - 0.4, b, z0), (x0, t + 0.4, z1), "cloth", chest, par, rel),
        box("CaparisonHemR", (x0, b - 0.6, z0 - 0.05), (x1, b, z0 + 0.45), "trim", plain, par, rel),
        box("CaparisonHemL", (x0, b - 0.6, z1 - 0.45), (x1, b, z1 + 0.05), "trim", plain, par, rel),
    ]
    return {"textureWidth": 16, "textureHeight": 16, "textures": {}, "elements": els}


def chanfron(breed, attached):
    f = FIT[breed]
    sx, sy, sz = f["face_size"]
    par = "FaceStorage" if attached else None
    rel = (0, 0, 0)
    plain = {s: [0, 0, 4, 4] for s in ["north", "east", "south", "west", "up", "down"]}
    if f["face_vertical"]:   # storage is a thin plate standing in front of the face
        els = [box("ChanfronPlate", (-0.3, -0.6, -0.5), (0.2, sy + 0.6, sz + 0.5), "metal", plain, par, rel),
               box("ChanfronRidge", (-0.6, 0.5, sz / 2 - 0.3), (-0.3, sy, sz / 2 + 0.3), "metal", plain, par, rel),
               box("ChanfronSpike", (-1.6, sy - 1.8, sz / 2 - 0.4), (-0.3, sy - 1.0, sz / 2 + 0.4), "metal", plain, par, rel),
               box("ChanfronStrapL", (0.2, sy - 0.8, sz + 0.3), (4.0, sy - 0.3, sz + 0.6), "leather", plain, par, rel),
               box("ChanfronStrapR", (0.2, sy - 0.8, -0.6), (4.0, sy - 0.3, -0.3), "leather", plain, par, rel)]
    else:                    # storage lies along the top of the nose
        els = [box("ChanfronPlate", (-0.3, sy - 0.1, -0.4), (sx + 0.3, sy + 0.4, sz + 0.4), "metal", plain, par, rel),
               box("ChanfronRidge", (0.5, sy + 0.4, sz / 2 - 0.3), (sx, sy + 0.7, sz / 2 + 0.3), "metal", plain, par, rel),
               box("ChanfronSpike", (sx - 1.6, sy + 0.4, sz / 2 - 0.4), (sx - 0.8, sy + 1.8, sz / 2 + 0.4), "metal", plain, par, rel),
               box("ChanfronCheekL", (sx - 0.5, -1.5, sz + 0.4), (sx + 0.3, sy + 0.4, sz + 0.7), "leather", plain, par, rel),
               box("ChanfronCheekR", (sx - 0.5, -1.5, -0.7), (sx + 0.3, sy + 0.4, -0.4), "leather", plain, par, rel)]
    if not attached:
        xs = [e["from"][0] for e in els] + [e["to"][0] for e in els]
        ys = [e["from"][1] for e in els]
        zs = [e["from"][2] for e in els] + [e["to"][2] for e in els]
        o = ((min(xs) + max(xs)) / 2 - 8, min(ys), (min(zs) + max(zs)) / 2 - 8)
        for e in els:
            e["from"] = [round(a - b, 4) for a, b in zip(e["from"], o)]
            e["to"] = [round(a - b, 4) for a, b in zip(e["to"], o)]
            e["rotationOrigin"] = e["from"]
    return {"textureWidth": 16, "textureHeight": 16, "textures": {}, "elements": els}


def paint_cloth(path, field, cross=(150, 24, 28)):
    S = 64
    img = Image.new("RGBA", (S, S), field + (255,))
    d = ImageDraw.Draw(img)
    c, arm, inner = S // 2, 18, 4
    # cross pattee: arms flare outward from a narrow centre
    for ang in range(4):
        pts = [(c - inner, c), (c - 9, c - arm), (c + 9, c - arm), (c + inner, c)]
        rot = [(c + (x - c) * [1, 0, -1, 0][ang] - (y - c) * [0, 1, 0, -1][ang],
                c + (x - c) * [0, 1, 0, -1][ang] + (y - c) * [1, 0, -1, 0][ang]) for x, y in pts]
        d.polygon(rot, fill=cross + (255,))
    d.rectangle([c - inner, c - inner, c + inner, c + inner], fill=cross + (255,))
    px = img.load()
    import random
    r = random.Random(path)
    for y in range(S):
        for x in range(S):
            p = px[x, y]
            k = 1 + r.uniform(-0.04, 0.04) + (0.03 if (x + y) % 6 == 0 else 0)
            px[x, y] = tuple(max(0, min(255, int(ch * k))) for ch in p[:3]) + (255,)
    img.save(path)


def flat(path, col, rivets=False):
    import random
    r = random.Random(path)
    S = 32
    img = Image.new("RGBA", (S, S))
    px = img.load()
    for y in range(S):
        for x in range(S):
            k = 1 + r.uniform(-0.06, 0.06) - (0.12 if rivets and (x % 16 in (0, 15) or y % 16 in (0, 15)) else 0)
            if rivets and x % 16 == 3 and y % 16 == 3:
                k = 1.3
            px[x, y] = tuple(max(0, min(255, int(c * k))) for c in col) + (255,)
    img.save(path)


LIVERY = {"knight": ((222, 218, 206), (150, 24, 28)), "sergeant": ((34, 32, 32), (150, 24, 28))}


def items():
    tex = {"cloth": {"base": f"{D}:item/barding/caparison-{{livery}}"}, "trim": {"base": f"{D}:item/barding/trim-red"},
           "metal": {"base": f"{D}:item/barding/iron"}, "leather": {"base": "game:block/leather/plain"}}
    capa = {
        "code": "caparison",
        "variantgroups": [{"code": "livery", "states": list(LIVERY)}, {"code": "breed", "states": list(FIT)}],
        "attributes": {"attachableToEntity": {"categoryCode": "orderbarding-{breed}",
                                              "attachedShape": {"base": f"{D}:item/barding/caparison-{{breed}}"}},
                       "handbook": {"groupBy": ["caparison-*"]}},
        "shape": {"base": f"{D}:item/barding/caparison-{{breed}}-inventory"},
        "textures": tex,
        "maxStackSize": 1,
        "creativeinventory": {"general": ["*"], "items": ["*"]},
        "heldTpIdleAnimation": "holdbothhands",
        "guiTransform": {"rotation": {"x": -30, "y": -45, "z": -180}, "origin": {"x": 0.5, "y": 0.3, "z": 0.5}, "scale": 0.8},
        "groundTransform": {"origin": {"x": 0.5, "y": 0, "z": 0.5}, "scale": 1.5},
    }
    chan = {
        "code": "chanfron",
        "variantgroups": [{"code": "breed", "states": list(FIT)}],
        "attributes": {"attachableToEntity": {"categoryCode": "orderchanfron-{breed}",
                                              "attachedShape": {"base": f"{D}:item/barding/chanfron-{{breed}}"}}},
        "shape": {"base": f"{D}:item/barding/chanfron-{{breed}}-inventory"},
        "textures": tex,
        "maxStackSize": 1,
        "creativeinventory": {"general": ["*"], "items": ["*"]},
        "guiTransform": {"rotation": {"x": -30, "y": -45, "z": -180}, "origin": {"x": 0.5, "y": 0.3, "z": 0.5}, "scale": 3},
        "groundTransform": {"origin": {"x": 0.5, "y": 0, "z": 0.5}, "scale": 4},
    }
    return capa, chan


def recipes():
    W = {"type": "item", "code": "game:cloth-white", "quantity": 1}
    B = {"type": "item", "code": "game:cloth-black", "quantity": 1}
    R = {"type": "item", "code": "game:cloth-red", "quantity": 1}
    T = {"type": "item", "code": "game:flaxtwine", "quantity": 1}
    P = {"type": "item", "code": "game:metalplate-iron", "quantity": 1}
    L = {"type": "item", "code": "game:leather-normal-plain", "quantity": 1}
    out = []
    for liv, F in (("knight", W), ("sergeant", B)):
        out.append({"ingredientPattern": "FFF,FRF,FTF", "width": 3, "height": 3, "ingredients": {"F": F, "R": R, "T": T},
                    "output": {"type": "item", "code": f"{D}:caparison-{liv}-shire"}})
        out.append({"ingredientPattern": "FRF,FTF", "width": 3, "height": 2, "ingredients": {"F": F, "R": R, "T": T},
                    "output": {"type": "item", "code": f"{D}:caparison-{liv}-quarter"}})
    out.append({"ingredientPattern": "P,L", "width": 1, "height": 2, "ingredients": {"P": P, "L": L},
                "output": {"type": "item", "code": f"{D}:chanfron-shire"}})
    out.append({"ingredientPattern": "PL", "width": 2, "height": 1, "ingredients": {"P": P, "L": L},
                "output": {"type": "item", "code": f"{D}:chanfron-quarter"}})
    return out


def patches():
    ps = []
    # 1. Upstream fix made after the 2.4.2 release (Ahrondus/VS_Horse 231b7a6): tamed foals must not despawn.
    for side, idx in (("server", 3), ("client", 6)):
        ps.append({"op": "add", "path": f"/{side}/behaviors/{idx}/enabledByType", "value": {"*-wild-*": True, "*": False},
                   "file": FOAL, "dependsOn": DEP})
    # 2. Cavalry tags the Holy Order (and anyone else) can read instead of guessing from codes.
    ps.append({"op": "add", "path": "/attributes/cavalryMount", "value": True, "file": HORSE, "dependsOn": DEP})
    ps.append({"op": "add", "path": "/attributes/mountClassByType",
               "value": {"*-shire": "destrier", "*-percheron": "destrier", "*-quarter": "courser", "*-arabian": "courser",
                         "*-donkey": "pack"}, "file": HORSE, "dependsOn": DEP})
    # 3. Two extra wearable slots for Order barding, appended after the 13 existing slots so saved tack keeps its slot.
    ps.append({"op": "add", "path": "/behaviorConfigs/rideableaccessories/wearableSlots/13",
               "value": {"code": "barding-{type}", "forCategoryCodes": ["orderbarding-{type}"], "attachmentPointCode": "MidLowerAP"},
               "file": HORSE, "dependsOn": DEP})
    ps.append({"op": "add", "path": "/behaviorConfigs/rideableaccessories/wearableSlots/14",
               "value": {"code": "chanfron-{type}", "forCategoryCodes": ["orderchanfron-{type}"], "attachmentPointCode": "FaceAP"},
               "file": HORSE, "dependsOn": DEP})
    return ps


def lang():
    L = {}
    for liv in LIVERY:
        for br in FIT:
            L[f"item-caparison-{liv}-{br}"] = f"{liv.capitalize()}'s caparison ({br} horse)"
    for br in FIT:
        L[f"item-chanfron-{br}"] = f"Iron chanfron ({br} horse)"
    L["itemdesc-caparison-*"] = "Order livery for a warhorse. Worn over the body, under the saddle."
    L["itemdesc-chanfron-*"] = "An iron face plate for a warhorse. Cosmetic: it adds no armour."
    return L


def main():
    if os.path.isdir(A):
        shutil.rmtree(A)
    for br in FIT:
        w(f"shapes/item/barding/caparison-{br}.json", caparison(br, True))
        w(f"shapes/item/barding/caparison-{br}-inventory.json", caparison(br, False))
        w(f"shapes/item/barding/chanfron-{br}.json", chanfron(br, True))
        w(f"shapes/item/barding/chanfron-{br}-inventory.json", chanfron(br, False))
    tdir = os.path.join(A, "textures", "item", "barding")
    os.makedirs(tdir, exist_ok=True)
    for liv, (field, cross) in LIVERY.items():
        paint_cloth(os.path.join(tdir, f"caparison-{liv}.png"), field, cross)
    flat(os.path.join(tdir, "trim-red.png"), (150, 24, 28))
    flat(os.path.join(tdir, "iron.png"), (128, 130, 134), rivets=True)
    capa, chan = items()
    w("itemtypes/caparison.json", capa)
    w("itemtypes/chanfron.json", chan)
    w("recipes/grid/barding.json", recipes())
    w("patches/feverstonehorses.json", patches())
    w("lang/en.json", lang())
    print("ok")


main()
