"""What a player sees on their own body. Each power lights the hands (and sometimes the eyes) in its own pattern, Metal Skin
plates the whole body while guarding, Shapeshifting swaps in a beast or a passer-by, and each serum is a different injector.
Bones named like the player's own bones follow them, the way armour does. Children named hh_* carry the art."""
import math
from . import cast, model
from .core import *
from .model import px, Model
Mat, on, SIDES, tones = cast.Mat, cast.on, cast.SIDES, cast.tones
G = lambda o, x, y, c, w=1, h=1: px(o, x, y, c, w, h, True)
clear = Mat("#000000", alpha=0, noise=0)
def paint(fn): return clear.but(decal=fn)
def _grid(o): return np.mgrid[0:o.shape[0], 0:o.shape[1]]
def put(o, m, col, glow=True): o[m, :3] = hexc(col); o[m, 3] = EMISSIVE_A if glow else 255
def noisy(c, o, s, k): return value_noise(o.shape[1], o.shape[0], s, (c["key"], k))
# One pattern per power: (arm base colour, painter for the solid first-person arm, painter for flickering frame k around the fist)
def cracks(col, hot, th=.09):
    def f(c, o, k=0, solid=False): n = np.abs(noisy(c, o, 2.6, k) - .5); (None if solid else put(o, n < th * 1.5, col)); put(o, n < th, col if solid else hot); put(o, n < th * .4, hot)
    return f
def rows(cols, step, slant=0, keep=1.0):
    def f(c, o, k=0, solid=False):
        y, x = _grid(o); q = (y + k * 2 + (x * slant).astype(int)) % step; r = rng((c["key"], k)).random(o.shape[:2]) < keep
        for i, col in enumerate(cols): put(o, (q == i) & r, col)
    return f
def hexes(edge):
    def f(c, o, k=0, solid=False): y, x = _grid(o); m = ((y + k) % 4 == 0) & ((x + (y // 4) * 2) % 4 != 1) | ((x + ((y + k) // 4) * 2) % 4 == 0) & ((y + k) % 4 != 0); put(o, m, edge)
    return f
def flecks(cols, n, w=1, h=1):
    def f(c, o, k=0, solid=False):
        r = rng((c["key"], k, "fl")); H, W = o.shape[:2]
        for i in range(max(1, int(n * H * W / 24))): G(o, int(r.integers(0, W)), int(r.integers(0, H)), cols[i % len(cols)], w, h)
    return f
def tongues(cols):
    def f(c, o, k=0, solid=False):
        if c["face"] in ("up", "down"): return put(o, noisy(c, o, 2, k) > .45, cols[1])
        y, x = _grid(o); H = o.shape[0]; ht = 1 - np.repeat(rng((c["key"], k)).uniform(.2, .95, o.shape[1])[None], H, 0)
        t = (y / H - ht) / (1 - ht + 1e-6)
        for lo, col in zip((0, .3, .65), cols): put(o, t > lo, col)
    return f
def arcs(cols):
    def f(c, o, k=0, solid=False):
        r = rng((c["key"], k, "ar")); H, W = o.shape[:2]; y = int(r.integers(0, H))
        for x in range(W): G(o, x, y, cols[0]); y = int(np.clip(y + r.integers(-1, 2), 0, H - 1)); G(o, x, y, cols[1])
    return f
def split(a, b):
    def f(c, o, k=0, solid=False): y, x = _grid(o); m = (x + y + k) % 3 == 0; put(o, m & (x < o.shape[1] / 2), a); put(o, m & (x >= o.shape[1] / 2), b)
    return f
LOOK = dict(
    heat=("#5a2620", cracks("#ff4a14", "#ffd070"), "#ff3a14"), speed=("#c8761a", rows(("#fff2b8", "#ffc83c"), 5, .8), "#ffd84a"), might=("#8a7358", cracks("#ffb43c", "#fff0c0", .06), None), tele=("#5a3a9a", rows(("#d8b0ff",), 4), "#c48aff"), volt=("#2a2f7a", arcs(("#8fb0ff", "#ffffff")), "#9db4ff"),
    air=("#a8c4d8", rows(("#ffffff", "#e8f6ff"), 5, -.5, .8), None), veil=("#9ac4cc", flecks(("#ffb8ec", "#b8fff0", "#ffffff"), 5, 2, 2), None), sonic=("#c8685c", rows(("#ffe8e0",), 3), None), ward=("#1f8f74", hexes("#b8ffe8"), None), nova=("#6a1c3c", cracks("#ff7a3a", "#fff0b0", .08), "#ff8a4a"),
    steel=("#8a96a0", rows(("#dfe8ee",), 4), None), mend=("#3f8a44", flecks(("#a8ff9a", "#e8ffb0"), 4, 1, 2), None), phase=("#2a7f98", rows(("#a8f8ff",), 2, 0, .6), "#7feaff"), morph=("#6a1838", cracks("#ff6a8a", "#ffc0c8", .05), "#ff4a6a"), sense=("#b88a5a", rows(("#ffd890",), 6), "#ffb84a"),
    grav=("#1c1438", flecks(("#8a6aff", "#ffffff", "#3a2a7a"), 5), "#a88aff"), twin=("#8a5a9a", split("#ff6ab8", "#5aa8ff"), None), frost=("#8ac4e8", cracks("#ffffff", "#ffffff", .08), "#c8f0ff"), flame=("#a8380e", tongues(("#e8520f", "#ffae34", "#fff0a8")), None), rift=("#1c2448", arcs(("#5aff3a", "#d8ffb0")), "#8aff5a"))
ARMS = (("right", -1), ("left", 1))
def skel(m):
    m.bone("body", (0, 24, 0)).bone("head", (0, 24, 0)).bone("rightArm", (-5, 22, 0)).bone("leftArm", (5, 22, 0)).bone("rightLeg", (-1.9, 12, 0)).bone("leftLeg", (1.9, 12, 0)); return m
def eyes(m, col):
    m.bone("hh_eyes", (0, 28, -4), "head"); m.box("hh_eyes", 0, 24, 0, 8, 8, 8, clear, inflate=.52, faces={"north": paint(lambda c, o: (G(o, 1, 4, col, 2, 1), G(o, 5, 4, col, 2, 1), G(o, 1, 4, "#ffffff"), G(o, 6, 4, "#ffffff")))})
def power(n):
    base, pat, eye = LOOK[n]; m = skel(Model(f"attach.{n}", 1, (3, 3, 1.2))); arm = Mat(base, noise=.9, decal=lambda c, o: pat(c, o, 0, True))
    m.bone("hh_fp", (-6, 20, 0), "rightArm"); m.box("hh_fp", -6, 12, 0, 4, 12, 4, arm)
    for side, s in ARMS:
        for k in range(3): b = f"hh_{side}{k}"; m.bone(b, (s * 6, 14, 0), f"{side}Arm"); m.box(b, s * 6, 11.6, 0, 4, 6, 4, paint(lambda c, o, k=k: pat(c, o, k)), inflate=.4 + k * .14)
    if eye: eyes(m, eye)
    if n == "steel":
        P = Mat("#96a4ae", noise=1.1, plate=True); rv = P.but(decal=on(SIDES, lambda c, o: [px(o, x, y, "#e8f0f4") for x in (0, c["w"] - 1) for y in range(1, c["h"], 4)])); M = lambda b, *a, inf=.35: (m.bone(f"hh_full_{b}", (0, 12, 0), b), m.box(f"hh_full_{b}", *a, rv, inflate=inf))
        M("body", 0, 12, 0, 8, 12, 4); M("rightArm", -6, 12, 0, 4, 12, 4); M("leftArm", 6, 12, 0, 4, 12, 4); M("rightLeg", -2, 0, 0, 4, 12, 4, inf=.3); M("leftLeg", 2, 0, 0, 4, 12, 4, inf=.31)
        m.bone("hh_full_head", (0, 24, 0), "head"); m.box("hh_full_head", 0, 24, 0, 8, 8, 8, rv, inflate=.55, faces={"north": rv.but(decal=lambda c, o: (px(o, 1, 4, "#12161a", 2, 1), px(o, 5, 4, "#12161a", 2, 1), px(o, 2, 6, "#5a666e", 4, 1), px(o, 0, 2, "#e8f0f4", 8, 1)))})
    return m
def beast():
    """Shapeshifting: a hulking crimson animal over the player's own frame."""
    m = skel(Model("attach.morph_beast", 1, (4, 3, 1.3))); H = Mat("#7a1f34", noise=1.8, fold=.5); D = Mat("#4a1022", noise=1.4); C = Mat("#efe0c8", noise=.4)
    for b in ("body", "head", "rightArm", "leftArm", "rightLeg", "leftLeg"): m.bone(f"hh_full_{b}", (0, 12, 0), b)
    m.box("hh_full_body", 0, 11.5, 0, 9, 7, 5, H, inflate=.1); m.box("hh_full_body", 0, 17, .5, 12, 8, 7, H); m.box("hh_full_body", 0, 22, 3, 8, 4, 4, D)
    m.box("hh_full_head", 0, 24, -1, 9, 8.6, 9, H, faces={"north": H.but(decal=lambda c, o: (px(o, 1, 3, "#1a0610", 2, 2), px(o, 6, 3, "#1a0610", 2, 2), G(o, 1, 4, "#ffd24a", 2, 1), G(o, 6, 4, "#ffd24a", 2, 1)))}); m.box("hh_full_head", 0, 24, -6.5, 6, 4, 4, D, faces={"north": D.but(decal=lambda c, o: (px(o, 2, 0, "#1a0610", 2, 1), px(o, 0, 2, "#1a0610", 6, 1), [px(o, x, 2, "#f6ead0") for x in (0, 2, 3, 5)]))})
    for s in (-1, 1): m.box("hh_full_head", s * 4.2, 31, 0, 2, 3, 3, D)
    for side, s in ARMS:
        b = f"hh_full_{side}Arm"; m.box(b, s * 7, 17, 0, 6, 8, 6, H); m.box(b, s * 7, 9, -.5, 7, 9, 7, H.but(fold=.8)); [m.box(b, s * 7 + dx, 6.5, -2, 1, 3, 2, C) for dx in (-2.4, 0, 2.4)]
        b = f"hh_full_{side}Leg"; m.box(b, s * 2.4, 5, 0, 5, 8, 5.6, H); m.box(b, s * 2.4, 0, -.6, 4.6, 5.4, 6, D)
    m.bone("hh_fp", (-6, 20, 0), "rightArm"); m.box("hh_fp", -6, 11, 0, 5, 13, 5, H); [m.box("hh_fp", -6 + dx, 8.5, -1, 1, 3, 2, C) for dx in (-1.8, 0, 1.8)]; return m
def guise():
    """Shapeshifting: an ordinary commuter nobody looks at twice."""
    m = skel(Model("attach.morph_guise", 1, (3, 3, 1.2))); SKN, CT, SH, TR, BT, HR = cast.skin("tan"), Mat("#5a6472", fold=.4), Mat("#e8e2d4"), Mat("#3a4252", fold=.3), Mat("#2a2420"), Mat("#3a2a20", noise=1.2)
    for b in ("body", "head", "rightArm", "leftArm", "rightLeg", "leftLeg"): m.bone(f"hh_full_{b}", (0, 12, 0), b)
    m.box("hh_full_head", 0, 24, 0, 8, 8, 8, SKN, inflate=.54, faces={"north": SKN.but(decal=cast.face()), "up": HR, "south": HR}); m.box("hh_full_head", 0, 30, .4, 8.6, 2.6, 8.4, HR, inflate=.3)
    m.box("hh_full_body", 0, 12, 0, 8, 12, 4, CT.but(decal=on("north", lambda c, o: (px(o, 3, 0, "#e8e2d4", 2, 6), px(o, 3, 1, "#b8342c", 1, 5), px(o, 3, 7, "#2a3038", 1, 5)))), inflate=.4)
    for side, s in ARMS: m.box(f"hh_full_{side}Arm", s * 6, 14, 0, 4, 10, 4, CT, inflate=.38); m.box(f"hh_full_{side}Arm", s * 6, 12, 0, 4, 2, 4, SKN, inflate=.32); m.box(f"hh_full_{side}Leg", s * 2, 2, 0, 4, 10, 4, TR, inflate=.33 + s * .01); m.box(f"hh_full_{side}Leg", s * 2, 0, 0, 4, 2, 4, BT, inflate=.4)
    m.bone("hh_fp", (-6, 20, 0), "rightArm"); m.box("hh_fp", -6, 14, 0, 4, 10, 4, CT, inflate=.1); m.box("hh_fp", -6, 12, 0, 4, 2, 4, SKN); return m
def injectors():
    """Compound X: brass pistol around one amber vial. Wild: caged twin chambers. Flash: a slim coral pen."""
    out = []; BR, ST, IV = Mat("#c89a42", plate=True), Mat("#7a828c", plate=True), Mat("#efe6d0"); liquid = lambda col, lt: Mat(col, glow=True, noise=1.6, decal=lambda c, o: [G(o, int(rng((c["key"], i)).integers(0, c["w"])), int(rng((c["key"], i, 1)).integers(0, c["h"])), lt) for i in range(3)])
    base = lambda n: Model(f"attach.{n}", 2, (2, 2, 1)).bone("rightItem", (-6, 15, 1)).bone("hh_kit", (-6, 12, -2), "rightItem").bone("hh_fill", (-6, 14, -4), "hh_kit").bone("hh_plunge", (-6, 13, 1), "hh_kit")
    m = base("perennial"); m.box("hh_kit", -6, 9.5, -1.2, 2, 4, 2, Mat("#5a3a22", plate=True)); m.box("hh_kit", -6, 13, -3, 2.4, 1, 7, BR); m.box("hh_kit", -6, 14, .2, 3, 3, 1, BR); m.box("hh_kit", -6, 14, -6, 3, 3, 1, BR); m.box("hh_kit", -6, 15, -7.4, 1.4, 1.4, 2, BR); m.box("hh_kit", -6, 15.4, -10.5, .5, .5, 3.4, ST); m.box("hh_fill", -6, 14.3, -2.9, 2.2, 2.4, 5, liquid("#ff9d2e", "#fff0b0")); m.box("hh_plunge", -6, 14.8, 2, 1, 1, 3, BR); m.box("hh_plunge", -6, 14.2, 3.6, 2.4, 2.4, .6, BR); out.append(m)
    m = base("wildtype"); m.box("hh_kit", -6, 9.5, -.6, 2.4, 4, 2.4, ST); m.box("hh_fill", -7.1, 13.6, -3, 2, 3, 5.4, liquid("#e0308e", "#ffc0e8")); m.box("hh_fill", -4.9, 13.6, -3, 2, 3, 5.4, liquid("#1fc4ae", "#c8fff4")); [m.box("hh_kit", -6, 13.2, z, 5, 4, .7, ST) for z in (-5.6, -3, -.2)]; m.box("hh_kit", -6, 17, -3, 1, .8, 5.6, ST); [m.box("hh_kit", x, 14.8, -8, .5, .5, 5, Mat("#c8d0d8", plate=True)) for x in (-7, -5)]; m.box("hh_plunge", -6, 14, 1.6, 4, 2, 2, Mat("#d8a01e", plate=True)); out.append(m)
    m = base("daylily"); m.box("hh_kit", -6, 13, -2.4, 2, 2, 8, IV); m.box("hh_fill", -6, 12.8, -2, 2.3, 2.3, 3.4, liquid("#ff6a54", "#ffe0d0")); m.box("hh_kit", -6, 12.7, -6.2, 2.6, 2.6, 1.6, Mat("#d8482e", plate=True)); m.box("hh_kit", -6, 13.7, -8.4, .5, .5, 2.8, ST); m.box("hh_plunge", -6, 13.3, 2, 1.4, 1.4, 2.4, Mat("#d8482e", plate=True)); out.append(m)
    return out
def emit(A, S):
    """Models, textures, attachable files and their animations. Called while animations are being written."""
    fp, use = "c.is_first_person", "query.main_hand_item_use_duration > 0"; hide = lambda c: ([None, None, [c] * 3]); d = lambda n: hide
    three = lambda c: (None, None, [c, c, c]); names = []
    push = ([0, f"{use} ? math.random(-.25, .25) : 0", 0], ["0", f"({use} ? -3 : 0) + math.sin(query.life_time * 110) * .25", f"{use} ? math.random(-.12, .12) : 0"], [f"{fp} ? 1 : 0"] * 3)
    fl = lambda k, left: f"(math.mod(math.floor(query.life_time * 11), 3) == {k}{' && !' + fp if left else ''}) ? (({use}) ? 1.16 : 1) : 0"
    A("attach.power", None, True, hh_fp=push, hh_eyes=three(f"{fp} ? 0 : 1"), **{f"hh_{s}{k}": ([0, f"{k} * 90", 0] if False else None, None, [fl(k, s == "left")] * 3) for s in ("right", "left") for k in range(3)})
    parts = ("body", "head", "rightArm", "leftArm", "rightLeg", "leftLeg"); A("attach.plates", None, True, **{f"hh_full_{b}": three(f"({use} && !{fp}) ? 1 : 0") for b in parts}); A("attach.form", None, True, hh_fp=push, **{f"hh_full_{b}": three(f"{fp} ? 0 : 1") for b in parts})
    A("attach.injector", None, True, hh_kit=([f"{fp} ? -20 : 0", 0, 0], [0, S(110, .15), 0]), hh_fill=(None, None, [S(200, .03, 0, 1), S(260, .05, 0, 1), 1]), hh_plunge=(None, [0, 0, f"{use} ? 0 : 1.6"]))
    def att(n, geo, anims, mat="entity_emissive_alpha"): write_json(RP / "attachables" / f"{n}.entity.json", {"format_version": "1.10.0", "minecraft:attachable": {"description": {"identifier": f"{NS}:{n}", "materials": {"default": mat, "enchanted": mat}, "textures": {"default": f"textures/{NS}/entity/attach_{geo}", "enchanted": "textures/misc/enchanted_item_glint"}, "geometry": {"default": f"geometry.{NS}.attach.{geo}"}, "animations": {f"a{i}": f"animation.{NS}.{a}" for i, a in enumerate(anims)}, "scripts": {"animate": [f"a{i}" for i in range(len(anims))]}, "render_controllers": ["controller.render.hh.basic"]}}}); names.append(n)
    for n in LOOK: power(n).emit(); att(n, n, ["attach.power"] + (["attach.plates"] if n == "steel" else []))
    beast().emit(); att("morph_beast", "morph_beast", ["attach.form"]); guise().emit(); att("morph_guise", "morph_guise", ["attach.form"])
    for m in injectors(): m.emit(); n = m.name.split(".")[1]; att(n, n, ["attach.injector"])
    return names
