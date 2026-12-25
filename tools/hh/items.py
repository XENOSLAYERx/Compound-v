"""Item icons, HUD glyph page, power-menu art, item definitions."""
from .core import *
from .model import px
N = 32
yy, xx = np.mgrid[0:N, 0:N] + .5
class Icon:
    def __init__(s): s.o = np.zeros((N, N, 4))
    def fill(s, m, base, light=.5, key="i"):
        r = ramp(base, 7); v = .5 + (16 - xx + 16 - yy) / 64 * light * 2 + (value_noise(N, N, 3, (key, base)) - .5) * .14; q = np.clip(np.round(v * 6), 0, 6).astype(int); s.o[m, :3] = r[q][m]; s.o[m, 3] = 255; return s
    def flat(s, m, c): s.o[m, :3] = hexc(c); s.o[m, 3] = 255; return s
    def line(s, col="#1b1520"):
        a = s.o[..., 3] > 0; b = np.zeros_like(a)
        p = np.pad(a, 1)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)): b |= np.roll(p, (dy, dx), (0, 1))[1:-1, 1:-1]
        m = b & ~a; s.o[m, :3] = hexc(col); s.o[m, 3] = 255; return s
def rot(deg, cx=16, cy=16): a = np.radians(deg); return (xx - cx) * np.cos(a) + (yy - cy) * np.sin(a), -(xx - cx) * np.sin(a) + (yy - cy) * np.cos(a)
def box(u, v, x0, y0, x1, y1): return (u >= x0) & (u < x1) & (v >= y0) & (v < y1)
R = lambda cx, cy: np.hypot(xx - cx, yy - cy)
def icons():
    O = {}
    u, v = rot(35); i = Icon(); i.fill(box(u, v, -4.5, -9, 4.5, 10) | ((np.hypot(u, v - 10) < 4.5)), "#ff9d2e"); i.flat((np.hypot(u * 1.5, v - 3) < 3.2), "#fff0c0"); i.fill(box(u, v, -5.5, -11, 5.5, -7), "#b98a38"); i.fill(box(u, v, -2.5, -15, 2.5, -11), "#d6a549"); i.fill(box(u, v, -5.5, 7, 5.5, 9), "#b98a38"); i.flat(box(u, v, -3.2, -5, -2, 5), "#ffe0a0"); O["perennial"] = i.line()
    i = Icon(); w = np.sin(yy * .8) * 2; j = box(xx, yy, 7, 10, 25, 29); i.fill(j & (xx + w < 16), "#d42c86"); i.fill(j & (xx + w >= 16), "#1fae9d"); i.flat(j & (np.abs(xx + w - 16) < .8), "#2a1030"); i.flat(box(xx, yy, 9, 12, 10.6, 26), "#ffd0ea"); i.fill(box(xx, yy, 9, 5, 23, 10), "#6d7077")
    for yv in (12, 19, 26): i.flat(box(xx, yy, 6, yv, 26, yv + 1.2), "#3a3d44")
    for xv in (11, 20): i.flat(box(xx, yy, xv, 9, xv + 1.2, 30), "#3a3d44")
    O["wildtype"] = i.line()
    u, v = rot(-28); i = Icon(); i.fill(box(u, v, -4.5, -6, 4.5, 11) | (np.hypot(u, v - 10) < 4.5), "#d4ebe6"); i.fill((np.hypot((u - 1) * 1.5, v - 6) < 3.4) | (np.hypot((u + 1) * 1.6, v + 0) < 3), "#ff7f66"); i.flat(np.hypot((u - 1) * 2.4, v - 6) < 1.6, "#ffe9d6"); i.fill(box(u, v, -5.8, -12, 5.8, -6), "#efe6d0"); i.flat(box(u, v, -5.8, -8, 5.8, -7), "#b5342a"); i.flat(box(u, v, -3.4, -4, -2.4, 6), "#ffffff"); O["daylily"] = i.line()
    i = Icon(); hexm = np.maximum(np.abs(xx - 16) * .9 + np.abs(yy - 16) * .5, np.abs(yy - 16)) < 12; i.fill(hexm, "#d8c9b4"); n = np.abs(value_noise(N, N, 5, "kiln") - .5) < .07; i.flat(hexm & n, "#ff6a18"); f = np.hypot((xx - 16) * 1.3, np.where(yy > 18, (yy - 18) * 1.3, (yy - 18) * .75)); i.flat(f < 8, "#c23a0c").flat(f < 6, "#ff8a22").flat(f < 3.6, "#ffd86a").flat(f < 1.8, "#fffbe8"); O["kiln"] = i.line()
    i = Icon(); r = R(18, 16); i.fill((r < 11.5) & (r > 8), "#e9e4d4"); i.fill(r < 8, "#1f2b38"); i.flat((r < 4.6), "#5dffa0").flat(r < 2.4, "#ffffff")
    for yv, x0 in ((9, 2), (15, 0), (21, 3)): i.flat(box(xx, yy, x0, yv, 11, yv + 2.2), "#47d0ff")
    O["express"] = i.line()
    i = Icon(); r = R(15, 19); i.fill((r < 9) & (r > 5) & ((yy > 19) | (xx > 18)), "#9fb0b8"); i.fill(box(xx, yy, 20, 6, 24, 20), "#9fb0b8"); r2 = R(22, 5); i.fill((r2 < 4.5) & (r2 > 1.8), "#d6a549"); s = np.abs((xx * .5 + yy) - 14 - 3 * np.sin(xx * .5)) < 2; i.fill(s & (xx < 24) & (xx > 2), "#ffb64a"); i.flat(s & ((xx + yy * 2) % 4 < 1.2) & (xx < 24) & (xx > 2), "#a2561a"); O["mooring"] = i.line()
    i = Icon(); z = 7 * np.sin(xx / 32 * 2 * np.pi * 2.5); i.fill(R(6, 16) < 4.5, "#b5642f").fill(R(26, 16) < 4.5, "#b5642f"); d = np.abs(yy - 16 - z * ((xx > 7) & (xx < 25))); i.flat((d < 2.6) & (xx > 5) & (xx < 27), "#4a4fe8").flat((d < 1.3) & (xx > 5) & (xx < 27), "#ffffff"); i.flat(R(6, 16) < 1.6, "#ffe08a").flat(R(26, 16) < 1.6, "#ffe08a"); O["circuit"] = i.line()
    i = Icon(); i.fill(box(xx, yy, 13, 2, 19, 9), "#8b9296"); i.fill((np.abs(xx - 16) < 5 + (yy - 8) * .32) & (yy > 8) & (yy < 22), "#5a5b63"); i.flat(box(xx, yy, 11, 11, 13, 20), "#b9bcc6"); i.fill(box(xx, yy, 2, 24, 30, 29), "#b9a27a")
    for x0, k in ((16, 0), (9, -.8), (23, .8)): i.flat((np.abs(xx - x0 - (yy - 24) * k) < 1) & (yy > 23) & (yy < 30), "#1b1520")
    O["piledriver"] = i.line()
    i = Icon(); i.fill(box(xx, yy, 6, 3, 26, 29), "#efe6d0", .2); [i.flat(box(xx, yy, 9, y0, 23 - (y0 % 3), y0 + 1), "#8d8a80") for y0 in (7, 10, 13, 16)]; r = R(20, 23); i.fill(r < 5.5, "#3f8475"); i.flat(box(xx, yy, 18, 20, 19.2, 26) | box(xx, yy, 21, 20, 22.2, 26) | box(xx, yy, 18, 22.5, 22, 23.6), "#ffd98a"); O["permit"] = i.line()
    i = Icon(); i.fill(box(xx, yy, 6, 3, 26, 29), "#24544a"); i.fill(box(xx, yy, 24, 4, 27, 28), "#efe6d0"); i.fill(box(xx, yy, 6, 3, 9, 29), "#b98a38"); i.fill(R(17, 14) < 5, "#d6a549"); i.flat(R(17, 14) < 2, "#9ff0c8"); O["casebook"] = i.line()
    i = Icon(); i.fill(box(xx, yy, 3, 10, 29, 28), "#2f8f7a"); i.fill(box(xx, yy, 3, 10, 29, 13), "#d6a549"); i.fill(box(xx, yy, 11, 5, 21, 10) & ~box(xx, yy, 13, 7, 19, 10), "#b98a38"); [i.flat(box(xx, yy, a, 10, a + 2, 28), "#b98a38") for a in (6, 24)]; i.fill(box(xx, yy, 13, 15, 19, 26), "#ff9d2e"); i.flat(box(xx, yy, 14, 17, 15.4, 24), "#fff0c0"); i.fill(box(xx, yy, 14.4, 12.5, 17.6, 15), "#e8ecf0"); O["labkit"] = i.line()
    return {k: v.o for k, v in O.items()}
BARS = ["#ff8a22", "#47d0ff", "#ffb64a", "#8f9dff", "#d9c08a", "#ff7f66"]    # five powers, then Daylily timer
def glyphs(ic):
    """Private-use page U+E300. Rows: 0 icons, 1-6 bar cells in five fill steps, 7 pips and marks."""
    g = np.zeros((512, 512, 4)); C = 32
    def put(i, img): r, c = divmod(i, 16); g[r * C:(r + 1) * C, c * C:(c + 1) * C] = img
    for i, n in enumerate(("kiln", "express", "mooring", "circuit", "piledriver", "perennial", "wildtype", "daylily", "permit", "casebook")): put(i, ic[n])
    for b, col in enumerate(BARS):
        for f in range(5):
            o = np.zeros((C, C, 4)); px(o, 0, 9, "#14161b", 16, 15); px(o, 0, 11, "#3b4048", 16, 11); w = f * 4
            if f: rm = ramp(col, 5); px(o, 0, 11, rm[2], w, 11); px(o, 0, 11, rm[4], w, 3); px(o, 0, 19, rm[1], w, 3)
            put(16 * (b + 1) + f, o)
        for k, x0 in ((5, 12), (6, 0)): o = np.zeros((C, C, 4)); px(o, x0, 9, "#d6a549", 4, 15); px(o, x0, 9, "#ffe0a0", 4, 3); put(16 * (b + 1) + k, o if k == 6 else np.roll(o, -12, 1))
    def pip(i, col, full):
        o = np.zeros((C, C, 4)); cx, cy = np.mgrid[0:C, 0:C][1] - 9.5, np.mgrid[0:C, 0:C][0] - 16.5; d = np.abs(cx) + np.abs(cy); o[d < 9] = [*hexc("#14161b"), 255]; o[d < 7] = [*hexc(col if full else "#3b4048"), 255]
        if full: o[d < 3] = [255, 255, 255, 255]
        put(i, o)
    pip(112, "#9db4ff", True); pip(113, "#9db4ff", False); pip(114, "#ffd98a", True); pip(115, "#ffd98a", False); pip(116, "#ff5a3a", True); pip(117, "#5dffa0", True)
    save_png(RP / "font" / "glyph_E3.png", g)
def defs():
    ic = icons(); glyphs(ic); tex = {}
    for k, v in ic.items():
        save_png(RP / f"textures/{NS}/items/{k}.png", v); tex[f"{NS}_{k}"] = {"textures": f"textures/{NS}/items/{k}"}; save_png(RP / f"textures/{NS}/ui/{k}.png", np.kron(v, np.ones((4, 4, 1))))
    write_json(RP / "textures" / "item_texture.json", {"resource_pack_name": "hothouse", "texture_name": "atlas.items", "texture_data": tex})
    def item(n, comp, cat="equipment"): write_json(BP / "items" / f"{n}.json", {"format_version": "1.21.80", "minecraft:item": {"description": {"identifier": f"{NS}:{n}", "menu_category": {"category": "none" if n in ("kiln", "express", "mooring", "circuit", "piledriver") else cat}}, "components": {"minecraft:icon": f"{NS}_{n}", "minecraft:display_name": {"value": f"item.{NS}:{n}.name"}, **comp}}})
    for n in ("perennial", "wildtype", "daylily"): item(n, {"minecraft:max_stack_size": 4, "minecraft:use_modifiers": {"use_duration": 1.6, "movement_modifier": .4}, "minecraft:use_animation": "none", "minecraft:glint": False, "minecraft:hand_equipped": True, "minecraft:cooldown": {"category": "hh_sap", "duration": 1.0}, "minecraft:tags": {"tags": ["hh:sap"]}})
    for n in ("kiln", "express", "mooring", "circuit", "piledriver"): item(n, {"minecraft:max_stack_size": 1, "minecraft:use_modifiers": {"use_duration": 3600, "movement_modifier": 1.0 if n == "express" else .75}, "minecraft:use_animation": "none", "minecraft:hand_equipped": True, "minecraft:tags": {"tags": ["hh:power"]}, "minecraft:can_destroy_in_creative": False})
    for n in ("permit", "casebook", "labkit"): item(n, {"minecraft:max_stack_size": 1, "minecraft:tags": {"tags": ["hh:tool"]}})
    return len(ic)
