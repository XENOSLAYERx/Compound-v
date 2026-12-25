"""Particle sheet (256x256, 32px cells) and effect definitions. No sprite is shared between two powers."""
import math
from .core import *
C = 32; COLS = 8
CELLS = {}
def cell(name, frames=1):
    def d(fn):
        CELLS[name] = (sum(f for _, f, _ in ORDER), frames); ORDER.append((name, frames, fn)); return fn
    return d
ORDER = []
yy, xx = np.mgrid[0:C, 0:C] + .5
cx, cy = xx - C / 2, yy - C / 2
rr, th = np.hypot(cx, cy) / (C / 2), np.arctan2(cy, cx)
def lay(mask, *stops):
    """Quantised colour bands from a 0..1 mask; reads as pixel art instead of a blurry blob."""
    o = np.zeros((C, C, 4)); m = np.clip(mask, 0, 1)
    for lo, col, a in stops:
        q = m > lo; o[q, :3] = hexc(col); o[q, 3] = a
    return o
def nz(cellsize, key): return value_noise(C, C, cellsize, ("p", key))

@cell("glow")
def _(f): return lay(1 - rr, (.04, "#ffffff", 26), (.22, "#ffffff", 60), (.42, "#ffffff", 120), (.62, "#ffffff", 200), (.78, "#ffffff", 255))
@cell("ember", 2)
def _(f): return lay((1 - np.maximum(np.abs(cx * .9 + cy * .4), np.abs(cy * .8 - cx * .3)) / (9 - f * 3)), (0, "#a8260c", 255), (.3, "#ff6a18", 255), (.6, "#ffc04a", 255), (.82, "#fff6d2", 255))
@cell("kcore")
def _(f): return lay(1 - np.abs(cy) / 9 + (nz(4, "kc") - .5) * .16, (0, "#ff7a1c", 220), (.25, "#ffb03a", 255), (.5, "#ffe08a", 255), (.72, "#fffbe8", 255))
@cell("kedge")
def _(f):
    w = 9 + 5 * np.sin(xx / C * 2 * np.pi * 2) * .5 + 4 * np.sin(xx / C * 2 * np.pi * 5 + 1) * .5
    return lay(1 - np.abs(np.abs(cy) - 7) / (w * .45), (0, "#8c1f0a", 170), (.35, "#e2480f", 220), (.7, "#ff9b2b", 255))
@cell("slag")
def _(f): return lay(1 - np.hypot(cx, np.where(cy > 0, cy * 1.1, cy * .55)) / 9, (0, "#5a1408", 255), (.25, "#d9430f", 255), (.5, "#ff9a2e", 255), (.76, "#fff0b8", 255))
@cell("smoke", 4)
def _(f): return lay(1 - rr * (1 + f * .05) + (nz(7 - f, ("s", f)) - .5) * (.9 + f * .22) - f * .08, (.18, "#2b2628", 150 - f * 22), (.36, "#4a4142", 190 - f * 26), (.6, "#76696a", 210 - f * 30))
@cell("steam", 4)
def _(f):
    s = np.abs(np.hypot(cx + 3 * np.sin(cy / 5 + f), cy * .8) / 13 - .55 - f * .06)
    return lay(1 - s * 3.6 + (nz(5, ("v", f)) - .5) * .7, (.25, "#cfe0e4", 110 - f * 18), (.5, "#eef7f8", 170 - f * 26), (.8, "#ffffff", 220 - f * 34))
@cell("scorch")
def _(f): return lay(1.05 - rr + (nz(5, "sc") - .5) * .8, (.2, "#1a1210", 150), (.42, "#120c0b", 225), (.78, "#5a1c0c", 240), (.92, "#d8561a", 255))
@cell("rail")
def _(f): return lay((1 - np.abs(cy) / 2.6) * np.clip(xx / 26, 0, 1), (.05, "#1b6fa8", 120), (.3, "#47d0ff", 200), (.6, "#d9fbff", 255))
@cell("lamp", 2)
def _(f):
    a, b = (("#0e6b3c", "#5dffa0"), ("#8a5a08", "#ffd24a"))[f]; o = lay(1 - rr * 1.25, (0, a, 90), (.2, a, 200), (.36, b, 255), (.7, "#ffffff", 255)); q = (np.abs(rr - .78) < .05); o[q, :3] = hexc(b); o[q, 3] = 170; return o
@cell("wake")
def _(f):
    d = np.abs(np.abs(cy) - (C - xx) * .42); return lay((1 - d / 3.4) * np.clip(xx / 14, 0, 1), (.1, "#8fd8ea", 110), (.45, "#d8f6ff", 200), (.75, "#ffffff", 240))
@cell("grit", 2)
def _(f): return lay(1 - rr * 1.15 + (nz(4 + f, ("g", f)) - .5) * 1.3, (.35, "#8d8677", 170), (.55, "#b9b09b", 220), (.8, "#ddd5bf", 240))
@cell("rope")
def _(f): return lay(np.where(np.abs(cy) < 4.5, .5 + .5 * np.sin((xx + cy * 1.6) / C * 2 * np.pi * 4), 0) * (1 - np.abs(cy) / 9), (.04, "#a2561a", 255), (.3, "#ffb64a", 255), (.62, "#fff0c0", 255))
@cell("knot")
def _(f): return lay(1 - np.abs(rr - (.5 + .2 * np.cos(th * 3))) * 6, (.05, "#a2561a", 255), (.4, "#ffb64a", 255), (.75, "#fff0c0", 255))
@cell("tide")
def _(f): return lay(1 - np.abs(rr - .74 - .07 * np.sin(th * 7)) * 9, (.05, "#1f7f86", 130), (.4, "#5fe0d6", 210), (.75, "#e0fffb", 255))
@cell("bubble")
def _(f): return lay(1 - np.abs(rr - .5) * 7, (.1, "#2a98a0", 180), (.6, "#c8fffa", 255)) + lay(1 - np.hypot(cx + 3, cy + 3) / 3, (.2, "#ffffff", 255))
def jag(key, amp, branch):
    r = rng(("jag", key)); pts = np.concatenate([[0], np.cumsum(r.uniform(-1, 1, 7))]); pts -= np.linspace(pts[0], pts[-1], 8); pts *= amp
    line = np.interp(xx[0], np.linspace(0, C, 8), pts); d = np.abs(cy - line[None, :])
    if branch:
        k = r.integers(8, 18); q = np.abs(cy - (line[k] + (xx - k) * r.choice([-1, 1]) * .8)); d = np.minimum(d, np.where((xx > k) & (xx < k + 9), q + .7, 99))
    return d
@cell("arc", 4)
def _(f): return lay(1 - jag(f, 3.4, f % 2) / 3.4, (0, "#3a3fd8", 90), (.36, "#7f9dff", 220), (.68, "#ffffff", 255))
@cell("node")
def _(f): return lay(np.maximum(1 - (np.abs(cx) * np.abs(cy)) / 7 - rr * .55, 0), (.25, "#4a4fe8", 170), (.45, "#9db4ff", 235), (.62, "#ffffff", 255))
@cell("filament", 2)
def _(f): return lay(1 - np.abs(cy - 5 * np.sin(xx / C * 2 * np.pi * (3 + f))) / 2.4, (0, "#ff8a1e", 200), (.4, "#ffe08a", 255), (.75, "#ffffff", 255))
@cell("thump")
def _(f): return lay(1 - rr / (.55 + .4 * np.abs(np.cos(th * 4 + .4)) ** 3), (0, "#c7a56a", 220), (.25, "#ffe6ae", 255), (.55, "#ffffff", 255))
@cell("chip", 3)
def _(f):
    a = (.3, 1.1, 2.0)[f]; u, v = cx * np.cos(a) + cy * np.sin(a), -cx * np.sin(a) + cy * np.cos(a); m = np.maximum(np.abs(u) / (8 - f), np.abs(v) / (5 + f)); o = lay(1 - m, (0, "#2f3036", 255), (.18, "#5a5b63", 255)); q = (m < .82) & (v < -1); o[q, :3] = hexc("#8b8c94"); return o
@cell("quake")
def _(f): return lay(1 - np.abs(rr - .8 + (nz(3, "q") - .5) * .22) * 8, (.1, "#6e5f49", 200), (.45, "#b9a27a", 235), (.8, "#f4e4bd", 255))
@cell("crack")
def _(f):
    d = np.full((C, C), 9.)
    for k in range(7):
        a = k * 2 * np.pi / 7 + .3 * math.sin(k * 5); w = .28 * np.sin(rr * 9 + k * 2); d = np.minimum(d, np.abs(np.angle(np.exp(1j * (th - a - w)))) * rr * 16)
    return lay((1.4 - d) * (rr < .97) * (1.1 - rr * .5), (.1, "#17161a", 170), (.5, "#0c0b0e", 245))
@cell("column")
def _(f): return lay((1 - np.abs(cy) / (5 + 4 * np.sin(xx / C * np.pi))) * np.sin(xx / C * np.pi), (.12, "#cfc4a8", 70), (.4, "#f2ead6", 130), (.75, "#ffffff", 190))
@cell("seed")
def _(f): return lay(1 - np.hypot(cx * 1.7, cy) / 10, (0, "#8a4a0c", 255), (.22, "#e08a1c", 255), (.5, "#ffc75a", 255), (.78, "#fff3cc", 255))
@cell("resin")
def _(f): return lay(1 - np.hypot(cx, np.where(cy > 0, cy, cy * .5)) / 9, (0, "#a85a10", 200), (.25, "#ff9d2e", 235), (.6, "#ffd98a", 255)) 
@cell("shard", 2)
def _(f): return lay(1 - (np.abs(cx) / 5 + np.abs(cy) / 13), *(((0, "#5a1246", 255), (.2, "#ff3fa4", 255), (.55, "#ffc4e4", 255)), ((0, "#0c4a48", 255), (.2, "#28e0c8", 255), (.55, "#d4fff8", 255)))[f])
@cell("petal", 3)
def _(f):
    m = 1 - np.hypot(cx * (1.7 + f * .25) + np.sin(cy / 6) * (2 + f * 2), cy * .95) / 12; a, b, c = (("#b8432f", "#ff7f66", "#ffd9c8"), ("#c2523a", "#ff9a7d", "#ffe9d6"), ("#4e3420", "#8a6038", "#b98a54"))[f]; o = lay(m, (0, a, 255), (.18, b, 255), (.72, c, 255)); q = (np.abs(cx) < .8) & (m > .1); o[q, :3] = hexc(a); return o
@cell("pulse")
def _(f): return lay(1 - np.abs(rr - .82) * 12, (.1, "#ffffff", 110), (.55, "#ffffff", 235))
@cell("spore")
def _(f): return lay(1 - rr * 1.6, (0, "#2f8f86", 70), (.3, "#9ff0c8", 190), (.65, "#f4ffe9", 255))
@cell("cross")
def _(f): return lay(np.where((np.abs(cx) < 4) & (np.abs(cy) < 11) | (np.abs(cy) < 4) & (np.abs(cx) < 11), 1 - rr * .5, 0), (.2, "#2f9c6a", 255), (.62, "#a6ffd0", 255))
@cell("bang")
def _(f): return lay(np.where((np.abs(cx) < 3.4 - cy * .06) & (cy > -13) & (cy < 4) | (np.hypot(cx, cy - 10) < 3.4), 1., 0), (.5, "#ffcf3a", 255))
@cell("beacon")
def _(f): return lay(1 - rr + .5 * (np.abs(cy) < 1.6) * (1 - rr), (.06, "#ffffff", 40), (.3, "#ffffff", 110), (.6, "#ffffff", 220), (.85, "#ffffff", 255))
@cell("shutter")
def _(f): return lay(1 - rr * (.8 + .35 * np.cos(th * 6)), (.05, "#ffffff", 80), (.35, "#fffbe8", 200), (.7, "#ffffff", 255))
@cell("bill", 2)
def _(f): return lay(np.where((np.abs(cx + f * cy * .3) < 11) & (np.abs(cy) < 6), .5 + .4 * (np.hypot(cx, cy) < 3), 0), (.2, "#5f8a5a", 255), (.6, "#c9e2ae", 255))

@cell("star")
def _(f): return lay(1.12 - rr / (.36 + .5 * np.abs(np.cos((th + np.pi / 2) * 2.5)) ** 1.6), (0, "#b8741c", 255), (.16, "#ffd23f", 255), (.5, "#fff6c4", 255))
def sheet():
    img = np.zeros((C * COLS, C * COLS, 4)); i = 0
    for n, fr, fn in ORDER:
        for f in range(fr):
            r, c = divmod(i, COLS); img[r * C:(r + 1) * C, c * C:(c + 1) * C] = np.clip(fn(f), 0, 255); i += 1
    assert i <= COLS * COLS, i
    save_png(RP / f"textures/{NS}/particle/sheet.png", img); return i

FX = {}
def uv(name, f=0):
    i = CELLS[name][0] + f; return [i % COLS * C, i // COLS * C]
def P(name, spr, n=1, life=.5, size=.2, em="once", rate=20, active=.3, shape=None, speed=0, acc=None, drag=0, rot=0, spin=0, face="lookat_xyz", dirv=None, tint=None, add=False, flip=0, pick=0, collide=None, light=False, lifex=None):
    """spr: sprite cell. pick: choose a random variant. flip: play frames over the particle's life."""
    n_ = f"math.ceil({n} * variable.q)" if n > 1 else 1
    c = {"minecraft:emitter_initialization": {"creation_expression": "variable.q = variable.q ?? 1;"}}
    if em == "once": c["minecraft:emitter_lifetime_once"] = {"active_time": .05}; c["minecraft:emitter_rate_instant"] = {"num_particles": n_}
    else: c["minecraft:emitter_lifetime_once"] = {"active_time": active}; c["minecraft:emitter_rate_steady"] = {"spawn_rate": f"{rate} * variable.q", "max_particles": n}
    c.update(shape or {"minecraft:emitter_shape_point": {}})
    c["minecraft:particle_lifetime_expression"] = {"max_lifetime": life}
    c["minecraft:particle_initial_speed"] = speed
    if rot or spin: c["minecraft:particle_initial_spin"] = {"rotation": rot, "rotation_rate": spin}
    if acc or drag: c["minecraft:particle_motion_dynamic"] = {"linear_acceleration": acc or [0, 0, 0], "linear_drag_coefficient": drag}
    if collide: c["minecraft:particle_motion_collision"] = dict(collision_radius=.06, coefficient_of_restitution=collide, collision_drag=4)
    b = {"size": size if isinstance(size, list) else [size, size], "facing_camera_mode": face}
    if dirv: b["direction"] = {"mode": "custom_direction", "custom_direction": dirv}
    elif face == "lookat_direction": b["direction"] = {"mode": "derive_from_velocity", "min_speed_threshold": .01}
    u = {"texture_width": C * COLS, "texture_height": C * COLS}
    if flip: u["flipbook"] = {"base_UV": uv(spr), "size_UV": [C, C], "step_UV": [C, 0], "frames_per_second": 8, "max_frame": flip, "stretch_to_lifetime": True, "loop": False}
    elif pick: x, y = uv(spr); u["uv"] = [f"{x} + math.floor(variable.particle_random_4 * {pick - .01}) * {C}", y]; u["uv_size"] = [C, C]
    else: u["uv"] = uv(spr); u["uv_size"] = [C, C]
    b["uv"] = u; c["minecraft:particle_appearance_billboard"] = b
    if tint: c["minecraft:particle_appearance_tinting"] = {"color": {"interpolant": "variable.particle_age / variable.particle_lifetime", "gradient": {f"{k:.2f}": v for k, v in tint.items()}} if isinstance(tint, dict) else tint}
    if light: c["minecraft:particle_appearance_lighting"] = {}
    FX[f"{NS}:{name}"] = {"format_version": "1.10.0", "particle_effect": {"description": {"identifier": f"{NS}:{name}", "basic_render_parameters": {"material": "particles_add" if add else "particles_blend", "texture": f"textures/{NS}/particle/sheet"}}, "components": c}}
age = "(variable.particle_age / variable.particle_lifetime)"
R = lambda i: f"variable.particle_random_{i}"
def sphere(r, d="outwards", surf=False, off=(0, 0, 0)): return {"minecraft:emitter_shape_sphere": {"radius": r, "direction": d, "surface_only": surf, "offset": list(off)}}
def disc(r, d="outwards", surf=False, off=(0, 0, 0)): return {"minecraft:emitter_shape_disc": {"radius": r, "plane_normal": "y", "direction": d, "surface_only": surf, "offset": list(off)}}
def custom(off, d): return {"minecraft:emitter_shape_custom": {"offset": list(off), "direction": d}}
def cone(spread, back=1): return {"minecraft:emitter_shape_point": {"direction": [f"variable.d{a} * {back} + math.random(-{spread}, {spread})" for a in "xyz"]}}
D = ["variable.dx", "variable.dy", "variable.dz"]
fade = lambda *rgb, a=1, hold=.5: {0: [*rgb, a], hold: [*rgb, a], 1: [*rgb, 0]}

def define():
    FX.clear()
    # ===== saps =====
    helix = lambda ph, r, h: custom([f"math.cos(variable.emitter_age * 720 + {ph}) * {r}", f"variable.emitter_age * {h}", f"math.sin(variable.emitter_age * 720 + {ph}) * {r}"], [0, 1, 0])
    P("perennial_swirl", "seed", 46, "math.random(.6, 1)", f".11 * (1 - {age} * .7)", "steady", 30, 1.5, helix(0, ".8 - variable.emitter_age * .3", 1.35), .25, rot=f"{R(1)} * 360", spin=140, tint=fade(1, 1, 1))
    P("perennial_burst", "resin", 26, "math.random(.7, 1.2)", f"math.lerp(.16, .06, {age})", shape=sphere(.3), speed="math.random(2.4, 4.6)", acc=[0, -8, 0], drag=.6, collide=.25)
    P("perennial_halo", "pulse", 1, .7, f"math.lerp(.3, 2.6, math.sqrt({age}))", face="emitter_transform_xz", tint={0: [1, .8, .36, 1], .6: [1, .6, .16, .7], 1: [1, .5, .1, 0]}, add=True)
    P("wildtype_magenta", "shard", 40, .7, f".14 * (1 - {age})", "steady", 26, 1.5, helix(0, .7, 1.35), .1, rot=f"{R(1)} * 360", spin="math.random(-400, 400)")
    P("wildtype_teal", "shard", 40, .7, f".14 * (1 - {age})", "steady", 26, 1.5, helix(180, .7, 1.35), .1, rot=f"{R(1)} * 360", spin="math.random(-400, 400)"); FX[f"{NS}:wildtype_teal"]["particle_effect"]["components"]["minecraft:particle_appearance_billboard"]["uv"]["uv"] = uv("shard", 1)
    P("wildtype_burst", "shard", 30, "math.random(.4, .9)", [f".09 * (1 - {age} * .5)", f".24 * (1 - {age} * .5)"], shape=sphere(.2), speed="math.random(3, 8)", drag=2.4, rot=f"{R(1)} * 360", spin="math.random(-600, 600)", pick=2)
    P("daylily_swirl", "petal", 30, "math.random(1, 1.7)", .15, "steady", 18, 1.5, custom(["math.cos(variable.emitter_age * 400 + variable.particle_random_1 * 70) * .9", "1.9 - variable.emitter_age * .4", "math.sin(variable.emitter_age * 400 + variable.particle_random_1 * 70) * .9"], ["math.random(-1, 1)", -.4, "math.random(-1, 1)"]), .5, acc=["math.sin(variable.particle_age * 260) * 1.6", -.35, "math.cos(variable.particle_age * 230) * 1.6"], rot=f"{R(2)} * 360", spin="math.random(-120, 120)", pick=2, tint=fade(1, 1, 1, hold=.75))
    P("daylily_burst", "petal", 24, "math.random(1, 1.8)", .17, shape=sphere(.3), speed="math.random(2, 3.6)", acc=["math.sin(variable.particle_age * 260) * 2", -1.6, "math.cos(variable.particle_age * 230) * 2"], drag=1.8, rot=f"{R(2)} * 360", spin="math.random(-240, 240)", pick=2, tint=fade(1, 1, 1, hold=.75))
    P("daylily_wilt", "petal", 26, "math.random(1.2, 2)", f"math.lerp(.17, .1, {age})", "steady", 22, 1.1, sphere(.6, [0, -1, 0], off=(0, 1.4, 0)), .2, acc=["math.sin(variable.particle_age * 200)", -1.3, "math.cos(variable.particle_age * 200)"], rot=f"{R(2)} * 360", spin=60, tint=fade(.9, .8, .7, hold=.7)); FX[f"{NS}:daylily_wilt"]["particle_effect"]["components"]["minecraft:particle_appearance_billboard"]["uv"]["uv"] = uv("petal", 2)
    P("heartbeat", "pulse", 1, .55, f"math.lerp(.2, 1.25, math.sqrt({age}))", tint={0: ["variable.r", "variable.g", "variable.b", .9], 1: ["variable.r", "variable.g", "variable.b", 0]}, add=True)
    P("inject_pop", "glow", 1, .22, f"math.lerp(.5, .05, {age})", tint=["variable.r", "variable.g", "variable.b", 1], add=True)
    # ===== Kiln =====
    P("kiln_gather", "ember", 10, .42, f"math.lerp(.03, .1, {age})", shape=sphere(1.3, "inwards", True), speed=3, pick=2, rot=f"{R(1)} * 360")
    P("kiln_palm", "glow", 1, .14, ".12 + variable.heat * .34", tint=[1, ".35 + variable.heat * .4", ".08 + variable.heat * .25", 1], add=True)
    P("kiln_core", "kcore", 1, .11, ["variable.len * .5", ".15 + math.random(0, .035)"], face="lookat_direction", dirv=D, add=False)
    P("kiln_edge", "kedge", 1, .13, ["variable.len * .5", ".32 + math.random(0, .08)"], face="lookat_direction", dirv=D, add=True, tint=[1, 1, 1, .85])
    P("kiln_sparks", "ember", 9, "math.random(.25, .6)", f".075 * (1 - {age})", shape=cone(.75, -1), speed="math.random(4, 9)", acc=[0, -16, 0], collide=.4, pick=2)
    P("kiln_drip", "slag", 3, "math.random(.7, 1.1)", [.07, .11], shape=cone(.5, -.3), speed="math.random(.6, 1.6)", acc=[0, -11, 0], collide=.02)
    P("kiln_smoke", "smoke", 3, "math.random(1, 1.7)", f"math.lerp(.2, .75, {age})", shape=sphere(.15), speed=.5, acc=[0, 1.6, 0], drag=.7, rot=f"{R(1)} * 360", spin=30, flip=4)
    P("kiln_scorch", "scorch", 1, 7, ".75 + variable.particle_random_1 * .3", face="direction_z", dirv=D, tint={0: [1, 1, 1, 1], .1: [.7, .6, .6, 1], .8: [.6, .6, .6, .9], 1: [.6, .6, .6, 0]})
    P("kiln_vent", "steam", 26, "math.random(.6, 1.1)", f"math.lerp(.12, .62, {age})", "steady", 34, .7, cone(.24), "math.random(3, 5)", acc=[0, 1.4, 0], drag=2.6, rot=f"{R(1)} * 360", flip=4)
    # ===== Express =====
    P("express_set", "grit", 12, .4, f"math.lerp(.08, .24, {age})", shape=disc(.5, "outwards", True, (0, .1, 0)), speed=1.4, drag=3, pick=2, tint=fade(1, 1, 1, hold=.4))
    P("express_rail", "rail", 14, "math.random(.22, .42)", [f"math.lerp(1.1, .3, {age})", .05], shape=custom(["math.random(-.6, .6)", "math.random(.1, 1.8)", "math.random(-.6, .6)"], D), speed="math.random(3, 7)", drag=3, face="lookat_direction", dirv=D, add=True)
    P("express_wake", "wake", 1, .26, [f"math.lerp(1.5, 2.3, {age})", f"math.lerp(.8, 1.4, {age})"], face="lookat_direction", dirv=D, tint=fade(1, 1, 1, a=.8, hold=.2), add=True)
    P("express_lamp", "lamp", 1, .75, f".22 * (1 - {age} * .4)", tint=fade(1, 1, 1, hold=.35)); FX[f"{NS}:express_lamp"]["particle_effect"]["components"]["minecraft:particle_appearance_billboard"]["uv"]["uv"] = [f"{uv('lamp')[0]} + math.floor(variable.hot) * {C}", uv("lamp")[1]]
    P("express_step", "grit", 3, .45, f"math.lerp(.07, .26, {age})", shape=cone(.5, -.6), speed=1.6, acc=[0, .8, 0], drag=2.4, pick=2, tint=fade(1, 1, 1, a=.8, hold=.3))
    P("express_hit", "wake", 5, .3, [f"math.lerp(.2, .6, {age})", f"math.lerp(.12, .3, {age})"], shape=sphere(.5, surf=True), speed=6, drag=5, face="lookat_direction", tint=fade(1, 1, 1, hold=.4), add=True)
    P("express_brake", "rail", 18, "math.random(.2, .5)", [.16, .03], "steady", 60, .3, cone(.45), "math.random(4, 8)", acc=[0, -12, 0], face="lookat_direction", collide=.5, tint=[1, .75, .4, 1], add=True)
    # ===== Mooring =====
    P("mooring_rope", "rope", 1, .1, ["variable.len * .5", .12], face="lookat_direction", dirv=D)
    P("mooring_knot", "knot", 1, .1, .17, rot="variable.spin")
    P("mooring_catch", "tide", 3, "math.random(.3, .55)", f"math.lerp(.2, 1.3, math.sqrt({age}))", tint=fade(1, 1, 1, hold=.3), rot=f"{R(1)} * 360", add=True)
    P("mooring_hold", "bubble", 3, "math.random(.6, 1)", f".08 * (1 - {age} * .6)", shape=custom(["math.cos(variable.particle_random_1 * 360) * variable.rad", "math.random(-.6, .6)", "math.sin(variable.particle_random_1 * 360) * variable.rad"], [0, 1, 0]), speed=.8, acc=["math.sin(variable.particle_age * 500) * 3", .4, "math.cos(variable.particle_age * 500) * 3"])
    P("mooring_release", "knot", 9, "math.random(.3, .6)", f".16 * (1 - {age})", shape=cone(.5), speed="math.random(4, 7)", drag=2.5, rot=f"{R(1)} * 360", spin=700)
    P("mooring_tow", "bubble", 3, .55, f"math.lerp(.16, .03, {age})", shape=sphere(.4), speed=.4, tint=fade(1, 1, 1))
    P("mooring_splash", "tide", 2, .5, f"math.lerp(.3, 2.3, math.sqrt({age}))", face="emitter_transform_xz", tint=fade(1, 1, 1, hold=.25), rot=f"{R(1)} * 360", add=True)
    P("mooring_spray", "bubble", 18, "math.random(.5, .9)", f".12 * (1 - {age})", shape=disc(.4, ["math.random(-1, 1)", "math.random(1, 2.2)", "math.random(-1, 1)"]), speed="math.random(2, 4)", acc=[0, -9, 0], collide=.2)
    # ===== Circuit =====
    P("circuit_node", "node", 1, .12, ".3 + math.random(0, .1)", rot="math.random(0, 90)", add=True)
    P("circuit_arc", "arc", 1, .1, ["variable.len * .5", "variable.w"], face="lookat_direction", dirv=D, pick=4, add=True)
    P("circuit_finger", "filament", 3, .12, [.16, .07], shape=sphere(.18), rot=f"{R(1)} * 360", pick=2, add=True)
    P("circuit_flash", "node", 1, .18, f"math.lerp(1.5, .3, {age})", rot="math.random(0, 90)", tint=[.8, .85, 1, .8], add=True)
    P("circuit_sparks", "filament", 12, "math.random(.2, .5)", [f".13 * (1 - {age})", .04], shape=sphere(.2), speed="math.random(3, 7)", acc=[0, -10, 0], face="lookat_direction", collide=.5, pick=2, add=True)
    P("circuit_creep", "arc", 5, .22, ["math.random(.3, .7)", .12], shape=disc(1.1, off=(0, .06, 0)), face="emitter_transform_xz", rot=f"{R(1)} * 360", pick=4, add=True)
    P("circuit_ozone", "steam", 3, "math.random(.6, 1)", f"math.lerp(.12, .4, {age})", shape=sphere(.25), speed=.3, acc=[0, .9, 0], flip=4, tint=[.72, .76, 1, .7])
    # ===== Piledriver =====
    P("pile_jab", "thump", 1, .16, f"math.lerp(.25, .62, {age})", rot="math.random(0, 90)", tint=fade(1, 1, 1, hold=.6))
    P("pile_hook", "thump", 2, .24, f"math.lerp(.5, 1.5, math.sqrt({age}))", rot="math.random(0, 90)", tint=fade(1, .95, .8, hold=.5))
    P("pile_press", "grit", 5, .35, f"math.lerp(.2, .05, {age})", shape=disc(1.6, "inwards", True, (0, .1, 0)), speed=3.4, pick=2)
    P("pile_column", "column", 7, "math.random(.3, .5)", ["math.random(.9, 1.6)", .09], shape=disc(.7, [0, 1, 0]), speed="math.random(2, 6)", face="lookat_direction", tint=fade(1, 1, 1, a=.8, hold=.3))
    P("pile_ring", "quake", 1, .5, f"math.lerp(.4, variable.rad, math.sqrt({age}))", face="emitter_transform_xz", tint=fade(1, 1, 1, hold=.35))
    P("pile_chips", "chip", 24, "math.random(.8, 1.4)", "math.random(.1, .24)", shape=disc("variable.rad * .5", [f"math.cos({R(1)} * 360) * .7", "math.random(1.2, 2.6)", f"math.sin({R(1)} * 360) * .7"]), speed="math.random(3, 5.4)", acc=[0, -15, 0], rot=f"{R(2)} * 360", spin="math.random(-500, 500)", collide=.3, pick=3, light=True)
    P("pile_crack", "crack", 1, 6, "variable.rad * .72", face="emitter_transform_xz", tint=fade(1, 1, 1, hold=.75))
    P("pile_dust", "grit", 20, "math.random(.7, 1.3)", f"math.lerp(.25, .85, {age})", shape=disc(1, "outwards", True, (0, .2, 0)), speed="variable.rad * 1.5", drag=2.8, rot=f"{R(1)} * 360", pick=2, tint=fade(1, 1, 1, a=.75, hold=.25))
    # ===== city =====
    P("lab_spore", "spore", 8, "math.random(2, 3.6)", f".05 * math.sin({age} * 180)", "steady", 5, 1.6, {"minecraft:emitter_shape_box": {"half_dimensions": [1.6, .8, 1.6], "direction": [0, 1, 0]}}, .12, acc=["math.sin(variable.particle_age * 90) * .1", 0, 0], add=True)
    P("cart_steam", "steam", 3, "math.random(1, 1.6)", f"math.lerp(.08, .32, {age})", shape=sphere(.08), speed=.2, acc=[0, .55, 0], drag=.4, flip=4, tint=[1, 1, 1, .6])
    P("beacon", "beacon", 1, .28, f"variable.size * math.sin({age} * 180)", tint=["variable.r", "variable.g", "variable.b", 1], add=True)
    P("daze", "star", 5, 1.2, f".15 * (1 - {age} * .3)", shape=custom(["math.cos(variable.particle_random_1 * 72 + variable.emitter_random_1 * 360) * .45", 0, "math.sin(variable.particle_random_1 * 360) * .45"], ["-math.sin(variable.particle_random_1 * 360)", .1, "math.cos(variable.particle_random_1 * 360)"]), speed=.7, spin=160, tint=fade(1, 1, 1, hold=.7))
    P("knock", "star", 9, "math.random(.4, .8)", f".22 * (1 - {age} * .6)", shape=sphere(.25), speed="math.random(3, 6)", drag=3, acc=[0, -4, 0], rot=f"{R(1)} * 360", spin=300)
    P("exhaust", "smoke", 1, "math.random(.5, .9)", f"math.lerp(.08, .3, {age})", shape=cone(.2), speed=.6, acc=[0, .5, 0], drag=1, flip=4, tint=[.85, .85, .9, .55])
    P("skid", "smoke", 4, "math.random(.4, .8)", f"math.lerp(.15, .6, {age})", shape=sphere(.3), speed=.6, acc=[0, .4, 0], drag=2, flip=4, tint=[1, 1, 1, .7])
    P("treat", "cross", 3, "math.random(.7, 1.1)", f".13 * (1 - {age} * .5)", shape=sphere(.5), speed=.1, acc=[0, .9, 0], tint=fade(1, 1, 1, hold=.7))
    P("alarm", "bang", 1, .8, f".2 + .12 * math.exp(-{age} * 9)", speed=.5, shape={"minecraft:emitter_shape_point": {"direction": [0, 1, 0]}}, tint=fade(1, 1, 1, hold=.7))
    P("shutter", "shutter", 1, .12, f"math.lerp(.7, .15, {age})", add=True)
    P("loot", "bill", 8, "math.random(.9, 1.5)", [.13, .08], shape=sphere(.2, [f"math.random(-1, 1)", "math.random(1, 2)", "math.random(-1, 1)"]), speed="math.random(1.5, 2.6)", acc=["math.sin(variable.particle_age * 300) * 2", -4, 0], drag=.8, rot=f"{R(1)} * 360", spin=160, collide=.05, pick=2)
def emit():
    n = sheet(); define()
    for k, v in FX.items(): write_json(RP / "particles" / f"{k.split(':')[1]}.particle.json", v)
    return n, len(FX)
