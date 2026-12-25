"""City blocks: 32px tiles and small street-furniture models."""
from .model import *
from .cast import Mat, rows, rect, dots, on, SIDES, tones
from . import cityblocks as kit
T = 32
yy, xx = np.mgrid[0:T, 0:T]
TILES, DEFS, NAMES = {}, {}, {}
def shade(base, s, key, grain=.1, cell=4):
    s = s + (value_noise(T, T, cell, (key, "a")) - .5) * grain * 2 + (rng((key, "g")).random((T, T)) - .5) * grain; r = ramp(base, 9)
    o = np.zeros((T, T, 4)); o[..., :3] = r[np.clip(np.round(s * 8), 0, 8).astype(int)]; o[..., 3] = 255; return o
def tile(name): return lambda fn: TILES.__setitem__(name, fn(name))
def bricks(base, mortar, key, bw=16, bh=8, var=.13):
    row = yy // bh; off = (row % 2) * (bw // 2); col = (xx + off) // bw % (T // bw); r = rng((key, "br")).random((T // bh, T // bw))
    o = shade(base, .5 + (r[row, col] - .5) * var * 2 + np.where(yy % bh < 2, .12, 0) - np.where((yy % bh) // 2 == bh // 2 - 2, .1, 0), key, .06, 2); m = (yy % bh >= bh - 2) | ((xx + off) % bw >= bw - 2); o[m] = shade(mortar, np.full((T, T), .5), key + "m", .08)[m]; return o
@tile("halcyon_tile")
def _(k):
    d = np.abs((xx % 16) - 8) + np.abs((yy % 16) - 8); return shade("#3f8475", .5 + np.where(d == 8, -.24, 0) + np.where(d == 6, .15, 0) + np.where(d < 2, .18, 0), k, .05)
@tile("halcyon_brass")
def _(k): return shade("#b98a38", .5 + np.where(xx % 8 == 0, -.28, 0) + np.where(xx % 8 == 2, .25, 0) + np.where((yy < 2) | (yy > 29), -.2, 0), k, .05)
@tile("clinic_tile")
def _(k): e = np.minimum(xx % 16, yy % 16); return shade("#d8dcd2", .55 - (e == 0) * .22 + (e == 1) * .1, k, .035, 8)
@tile("lichen")
def _(k):
    n = value_noise(T, T, 6, k); o = shade("#3a3128", .4 + n * .1, k, .14, 3)
    for lo, c in ((.45, "#2f6f5c"), (.55, "#49b58a"), (.66, "#9ff0c8"), (.76, "#f4ffe9")): o[n > lo, :3] = hexc(c)
    return o
@tile("deli_shelf")
def _(k):
    o = shade("#4b3a2c", np.full((T, T), .4), k); r = rng(k); cols = ["#d8452e", "#e9b93a", "#3f8475", "#e8e2d2", "#27476b", "#d9691f", "#8fb35a"]
    for s in range(4):
        x = 1
        while x < 30:
            w = int(r.integers(2, 5)); h = int(r.integers(4, 7)); c = cols[int(r.integers(7))]; y0 = s * 8 + 7 - h; px(o, x, y0, c, w, h); px(o, x, y0, mix(hexc(c), [255, 255, 255], .4), 1, h); px(o, x, y0 + h // 2, "#f4efe0", w, 1); x += w + 1
        px(o, 0, s * 8 + 7, "#7a5a3c", 32, 1)
    return o
@tile("deli_fridge")
def _(k):
    o = shade("#9fd6e0", .6 - np.abs(xx - 16) / 60, k, .04); r = rng(k)
    for s in range(3):
        for x in range(3, 29, 4): c = ["#d8452e", "#5fae5a", "#f0a52e", "#f4f4ee", "#4a79c4"][int(r.integers(5))]; px(o, x, s * 9 + 5, c, 3, 6); px(o, x + 1, s * 9 + 3, mix(hexc(c), [0, 0, 0], .2), 1, 2)
        px(o, 0, s * 9 + 11, "#e6f4f6", 32, 1)
    for x in (0, 31): px(o, x, 0, "#cfd6d8", 1, 32)
    px(o, 0, 0, "#cfd6d8", 32, 2); px(o, 0, 30, "#8f979a", 32, 2); px(o, 28, 10, "#5c6468", 2, 12); return o
@tile("washer")
def _(k):
    o = shade("#dfe3e4", .55, k, .04); d = np.hypot(xx - 15.5, yy - 18.5); px(o, 0, 0, "#b7bec1", 32, 7); [px(o, x, 2, c, 3, 3) for x, c in ((3, "#d8452e"), (8, "#3f8475"), (24, "#3a3f44"))]
    o[d < 11, :3] = hexc("#8d979c"); o[d < 9, :3] = hexc("#23313c"); q = (d < 8) & (value_noise(T, T, 4, k) > .52); o[q, :3] = hexc("#5fa8c4"); o[(d < 8) & (np.hypot(xx - 12, yy - 14) < 2), :3] = 255; return o
@tile("boards")
def _(k): return shade("#a3794a", .5 + np.where(yy % 8 == 0, -.3, 0) + np.where((yy % 8 == 4) & (xx % 9 < 6), -.1, 0) + np.where((np.abs(xx - 4) < 1) & (yy % 8 == 4), -.35, 0), k, .12, 5)
@tile("yard_floor")
def _(k): e = np.minimum.reduce([xx, T - 1 - xx, yy, T - 1 - yy]); return shade("#4a5553", .5 - (e == 0) * .25 + ((xx - yy) % 16 == 0) * .1, k, .06)
@tile("yard_ring")
def _(k): e = np.minimum.reduce([xx, T - 1 - xx, yy, T - 1 - yy]); return shade("#b98a38", .5 - (e == 0) * .25, k, .08)
@tile("slag_hot")
def _(k):
    n = value_noise(T, T, 5, k); o = shade("#2b201d", .35 + n * .3, k, .1)
    for lo, c in ((.5, "#8c1f0a"), (.56, "#ff6a18"), (.64, "#ffc04a"), (.74, "#fff6d2")): o[n > lo, :3] = hexc(c)
    return o
@tile("slag_cool")
def _(k): n = value_noise(T, T, 5, "slag_hot"); o = shade("#2b201d", .35 + n * .3, k, .1); o[(n > .5) & (n < .56), :3] = hexc("#5a1c12"); return o

_SCALED = False
def pixel_scale():
    """Tiles are drawn at 32px, then brought to Minecraft's 16px. Signs, shelves and machines keep 32px so they stay readable."""
    for n in list(TILES):
        if TILES[n] is not None and not n.startswith("sign_") and n not in ("deli_shelf", "deli_fridge", "washer"): TILES[n] = TILES[n][1::2, 1::2]

def models():
    out = []; I, BR, W = Mat("#3a5a54", plate=True), Mat("#e0ac3e", plate=True), Mat("#dfe5e4", plate=True); G = lambda c: Mat(c, noise=.3)
    def M(n): m = Model("block." + n, 1, (2, 2, .5), square=True); m.bone("b", (0, 0, 0)); out.append((n, m)); return m
    m = M("lamp_post"); m.box("b", 0, 0, 0, 2, 16, 2, I)
    m = M("lamp_base"); m.box("b", 0, 0, 0, 8, 3, 8, I); m.box("b", 0, 3, 0, 4, 4, 4, I); m.box("b", 0, 7, 0, 2, 9, 2, I)
    m = M("lamp_head"); m.box("b", 0, 0, 0, 2, 5, 2, I); m.box("b", 0, 5, 0, 8, 1, 8, BR); m.box("b", 0, 6, 0, 6, 7, 6, G("#ffe9a8")); m.box("b", 0, 13, 0, 8, 1, 8, I); m.box("b", 0, 14, 0, 4, 2, 4, BR)
    m = M("newsbox"); B = Mat("#2f86c4", plate=True); m.box("b", 0, 0, 0, 2, 4, 2, I); m.box("b", 0, 4, 0, 10, 11, 8, B, faces={"north": B.but(decal=lambda c, o: (px(o, 1, 1, "#f4f8f8", 8, 5), px(o, 2, 2, "#33343c", 6, 1), px(o, 2, 4, "#a8a496", 3, 1), px(o, 6, 4, "#a8a496", 2, 1), px(o, 4, 8, "#c9c9cc", 2, 1)))}); m.box("b", 0, 15, 1, 10, 1, 6, B)
    m = M("cart"); C = Mat("#a8323a", plate=True); m.box("b", 0, 4, 0, 16, 9, 14, C, faces={"north": C.but(decal=lambda c, o: (px(o, 5, 2, "#f6efdf", 6, 5), px(o, 6, 3, "#a8323a", 3, 3), px(o, 9, 4, "#a8323a")))}); m.box("b", 0, 13, 0, 16, 1, 16, W); m.box("b", -4, 14, 2, 5, 7, 5, W); m.box("b", -4, 21, 2, 3, 1, 3, BR); m.box("b", 4, 14, 2, 4, 3, 6, Mat("#d89a44")); m.box("b", 2, 14, -4, 2, 3, 2, W); m.box("b", 5, 14, -4, 2, 3, 2, W)
    for x in (-6, 6): m.box("b", x, 0, 4, 2, 5, 5, Mat("#33343c")); m.box("b", x, 0, -6, 1, 4, 1, W)
    m = M("umbrella"); m.box("b", 0, 0, 0, 1, 10, 1, W); [m.box("b", 0, 9 + i * 2, 0, 28 - i * 8, 2, 28 - i * 8, Mat(c, plate=True)) for i, c in enumerate(("#a8323a", "#f6efdf", "#a8323a"))]
    m = M("centrifuge"); m.box("b", 0, 0, 0, 14, 8, 14, W, faces={"north": W.but(decal=lambda c, o: (px(o, 2, 2, "#1c2a26", 6, 4), px(o, 3, 3, "#9ff0c8", 3, 1), px(o, 3, 4, "#ffa62e", 2, 1), px(o, 10, 3, "#d8372c", 2, 2)))}); m.box("b", 0, 8, 0, 12, 1, 12, BR); m.box("b", 0, 9, 0, 2, 3, 2, W)
    for i, c in enumerate(("#ffa62e", "#ff4aac", "#2ee8d0", "#ff7a60")): a = i * math.pi / 2; m.box("b", round(math.sin(a)) * 4, 9, round(math.cos(a)) * 4, 2, 4, 2, G(c)); m.box("b", round(math.sin(a)) * 4, 13, round(math.cos(a)) * 4, 2, 1, 2, BR)
    m = M("rack"); WD = Mat("#8a5a34", plate=True); m.box("b", 0, 0, 7, 16, 16, 1, WD)
    for y in (1, 8):
        m.box("b", 0, y, 4, 16, 1, 5, BR); [(m.box("b", x, y + 1, 4, 2, 4, 2, G(("#ffa62e", "#ff7a60", "#ff4aac", "#ffe08a", "#2ee8d0")[(i + y) % 5])), m.box("b", x, y + 5, 4, 1, 1, 1, WD)) for i, x in enumerate((-6, -3, 0, 3, 6))]
    m = M("planter"); m.box("b", 0, 0, 0, 16, 6, 16, BR); m.box("b", 0, 6, 0, 14, 1, 14, Mat("#4a3a2c"))
    for i in range(9): x, z = (i % 3 - 1) * 4, (i // 3 - 1) * 4; h = 3 + (i * 7) % 5; m.box("b", x, 7, z, 1, h, 1, Mat("#2f8f7a")); m.box("b", x, 7 + h, z, 3, 2, 3, G(("#9ff0c8", "#4ac08f", "#f4ffe9")[i % 3]))
    m = M("bench"); m.box("b", 0, 0, 5, 16, 14, 4, I); m.box("b", 0, 12, 0, 16, 2, 16, W); [m.box("b", x, 0, -7, 2, 12, 2, I) for x in (-7, 7)]; LG = Mat("#2f7a6a", plate=True); m.box("b", 3, 14, 2, 8, 1, 10, LG, faces={"up": LG.but(decal=lambda c, o: (px(o, 1, 1, "#fbf6e8", 6, 8), [px(o, 2, y, "#a8a496", 4, 1) for y in (2, 4, 6)]))}); m.box("b", -5, 14, 3, 3, 5, 3, G("#ffa62e")); m.box("b", -5, 19, 3, 2, 1, 2, BR)
    return out

def defs():
    global _SCALED
    if not _SCALED: pixel_scale(); _SCALED = True
    DEFS.clear(); tt = {}
    def reg(n, comp, mats=None, name=None, sound="stone", light=0, geo="minecraft:geometry.full_block", hard=1.5, desc=None, perms=None, method="opaque"):
        c = {"minecraft:geometry": geo, "minecraft:material_instances": mats or {"*": {"texture": f"{NS}_{n}", "render_method": method}}, "minecraft:destructible_by_mining": {"seconds_to_destroy": hard}, "minecraft:destructible_by_explosion": {"explosion_resistance": 6}, **comp}
        if light: c["minecraft:light_emission"] = light
        d = {"identifier": f"{NS}:{n}", "menu_category": {"category": "construction"}, **(desc or {})}
        b = {"description": d, "components": c}
        if perms: b["permutations"] = perms
        DEFS[n] = ({"format_version": "1.21.80", "minecraft:block": b}, sound); NAMES[n] = name or n.replace("_", " ").title()
    for n, img in TILES.items():
        if img is None: continue
        save_png(RP / f"textures/{NS}/blocks/{n}.png", img); tt[f"{NS}_{n}"] = {"textures": f"textures/{NS}/blocks/{n}"}
    facing = {"traits": {"minecraft:placement_direction": {"enabled_states": ["minecraft:cardinal_direction"], "y_rotation_offset": 180}}}
    rots = [{"condition": f"query.block_state('minecraft:cardinal_direction') == '{d}'", "components": {"minecraft:transformation": {"rotation": [0, r, 0]}}} for d, r in (("north", 0), ("west", 90), ("south", 180), ("east", -90))]
    lights = dict(lichen=8, deli_fridge=6, halcyon_tile=0)
    for n in TILES:
        if TILES[n] is None or n in ("slag_hot", "slag_cool"): continue
        if n in ("deli_shelf", "deli_fridge", "washer") or n.startswith("sign_"):
            back = f"{NS}_" + {"deli_shelf": "boards", "deli_fridge": "clinic_tile", "washer": "clinic_tile"}.get(n, "halcyon_brass"); reg(n, {}, {"*": {"texture": back, "render_method": "opaque"}, "north": {"texture": f"{NS}_{n}", "render_method": "opaque"}}, desc=facing, perms=rots, light=lights.get(n, 5 if n.startswith("sign_") else 0))
        else: reg(n, {}, light=lights.get(n, 0), sound="wood" if n == "boards" else "stone")
    L = dict(lamp_head=15, signal=6, centrifuge=5, rack=5, planter=9, bench=4)
    # the city kit
    kit.tiles()
    for n, img in kit.T.items(): save_png(RP / f"textures/{NS}/blocks/{n}.png", img); tt[f"{NS}_{n}"] = {"textures": f"textures/{NS}/blocks/{n}"}; reg(n, {"minecraft:light_dampening": 0} if n == "glazing" else {}, light=kit.LIGHTS.get(n, 0), method="blend" if n == "glazing" else "opaque", sound="metal" if n in ("shutter", "shutter_tag", "steel", "grating") else "glass" if n[:3] in ("win", "cw_", "gla") else "wood" if n in ("shed", "tank", "door_b", "door_t") else "stone")
    for n, parts in kit.signs().items():
        for i, img in enumerate(parts): k = f"sg_{n}_{i}"; save_png(RP / f"textures/{NS}/blocks/{k}.png", img); tt[f"{NS}_{k}"] = {"textures": f"textures/{NS}/blocks/{k}"}; reg(k, {}, {"*": {"texture": f"{NS}_w_soot", "render_method": "opaque"}, "north": {"texture": f"{NS}_{k}", "render_method": "opaque"}}, desc=facing, perms=rots, light=7, name=f"{n.title()} Sign {i + 1}")
    for n, m, col, light in kit.models():
        geo, img = m.build(); write_json(RP / "models" / "blocks" / f"block_{n}.geo.json", {"format_version": "1.16.0", "minecraft:geometry": [geo]}); save_png(RP / f"textures/{NS}/blocks/{n}.png", img); tt[f"{NS}_{n}"] = {"textures": f"textures/{NS}/blocks/{n}"}
        box = {"origin": col[0], "size": col[1]} if col else False; sel = box or {"origin": [-6, 0, -6], "size": [12, 14, 12]}
        reg(n, {"minecraft:collision_box": box, "minecraft:selection_box": sel, "minecraft:light_dampening": 0, **({"minecraft:custom_components": ["hh:station"]} if n in ("table_foot", "table_head", "bench", "screens", "centrifuge") else {})}, geo=f"geometry.{NS}.block.{n}", light=light, desc=facing, perms=rots, sound="metal", method="alpha_test")
    for n, m in models():
        geo, img = m.build(); write_json(RP / "models" / "blocks" / f"block_{n}.geo.json", {"format_version": "1.16.0", "minecraft:geometry": [geo]}); save_png(RP / f"textures/{NS}/blocks/{n}.png", img); tt[f"{NS}_{n}"] = {"textures": f"textures/{NS}/blocks/{n}"}
        box = dict(lamp_post=[3, 16], lamp_base=[8, 16], lamp_head=[8, 16], signal=[6, 16], umbrella=None).get(n, [16, 14 if n in ("cart", "bench") else 16])
        col = {"minecraft:collision_box": {"origin": [-box[0] / 2, 0, -box[0] / 2], "size": [box[0], box[1], box[0]]} if box else False, "minecraft:light_dampening": 0}
        if n in ("bench", "centrifuge"): col["minecraft:custom_components"] = ["hh:station"]
        reg(n, col, geo=f"geometry.{NS}.block.{n}", light=L.get(n, 0), desc=facing, perms=rots, sound="metal", method="alpha_test")
    hot = {"minecraft:collision_box": False, "minecraft:selection_box": {"origin": [-7, 0, -7], "size": [14, 1, 14]}, "minecraft:light_dampening": 0, "minecraft:tick": None}; hot.pop("minecraft:tick")
    reg("slag", hot, {"*": {"texture": f"{NS}_slag_hot", "render_method": "opaque"}}, geo=f"geometry.{NS}.block.slag", light=9, hard=.4, name="Slag Crust", desc={"states": {f"{NS}:cool": [False, True]}},
        perms=[{"condition": f"query.block_state('{NS}:cool')", "components": {"minecraft:light_emission": 0, "minecraft:material_instances": {"*": {"texture": f"{NS}_slag_cool", "render_method": "opaque"}}}}])
    # slag model maps one tile across its top
    write_json(RP / "models" / "blocks" / "block_slag.geo.json", {"format_version": "1.16.0", "minecraft:geometry": [{"description": {"identifier": f"geometry.{NS}.block.slag", "texture_width": 32, "texture_height": 32}, "bones": [{"name": "b", "pivot": [0, 0, 0], "cubes": [{"origin": [-7, 0, -6], "size": [13, 1, 13], "uv": {f: {"uv": [2, 2], "uv_size": [26, 26 if f in ("up", "down") else 2]} for f in FACES}}, {"origin": [-3, 1, -4], "size": [7, .6, 6], "uv": {f: {"uv": [8, 6], "uv_size": [14, 12 if f in ("up", "down") else 1]} for f in FACES}}]}]}]})
    for n, (d, s) in DEFS.items(): write_json(BP / "blocks" / f"{n}.json", d)
    write_json(RP / "blocks.json", {"format_version": "1.21.40", **{f"{NS}:{n}": {"sound": s} for n, (d, s) in DEFS.items()}})
    write_json(RP / "textures" / "terrain_texture.json", {"resource_pack_name": "hothouse", "texture_name": "atlas.terrain", "padding": 8, "num_mip_levels": 4, "texture_data": tt})
    return len(DEFS)
