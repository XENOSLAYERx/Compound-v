"""Effect toolkit: painted sprites at 64 px, one sheet per power, and a short way to write Bedrock particle files.
Sprites are drawn three times too large and shrunk, so edges are clean; solid matter is stepped into a few tones like block art."""
import math
from .core import *
C, SS = 64, 3
N_ = C * SS
_y, _x = np.mgrid[0:N_, 0:N_] + .5
X, Y = _x / N_ * 2 - 1, _y / N_ * 2 - 1                    # -1..1, y down
R, TH = np.hypot(X, Y), np.arctan2(Y, X)
SHEETS = {}                                                # sheet -> [(name, frames, fn)]
CELL = {}                                                  # sprite -> (sheet, first cell, frames)

def shrink(o):
    """Average colour weighted by alpha, so soft edges never go dark."""
    a = o[..., 3:4]; q = np.concatenate([o[..., :3] * a, a], 2).reshape(C, SS, C, SS, 4).mean((1, 3)); al = q[..., 3:4]
    return np.concatenate([np.where(al > .001, q[..., :3] / np.maximum(al, .001), 255), al], 2)
def blank(): return np.zeros((N_, N_, 4))
def noise(freq, key, stretch=(1, 1)):
    """Smooth noise 0..1 over the cell; freq is features across."""
    r = rng(("fx", key)); n = int(freq * max(stretch)) + 4; g = r.random((n, n)); u, v = (X + 1) / 2 * freq * stretch[0], (Y + 1) / 2 * freq * stretch[1]
    xi, yi = np.floor(u).astype(int), np.floor(v).astype(int); a, b = u - xi, v - yi; a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
    return (g[yi, xi] * (1 - a) + g[yi, xi + 1] * a) * (1 - b) + (g[yi + 1, xi] * (1 - a) + g[yi + 1, xi + 1] * a) * b
def fbm(freq, key, oct=3, stretch=(1, 1)): s = sum(noise(freq * 2 ** i, (key, i), stretch) * .5 ** i for i in range(oct)); return s / sum(.5 ** i for i in range(oct))
def smooth(a, b, v): t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def grad(m, stops):
    """Colour and alpha along 0..1. stops: (position, colour, alpha 0..1)."""
    m = np.clip(m, 0, 1); ps = [s[0] for s in stops]; cs = np.array([[*hexc(s[1]), s[2] * 255] for s in stops]); return np.stack([np.interp(m, ps, cs[:, i]) for i in range(4)], 2)
def steps(m, *bands):
    """Flat tones, dark to light: (threshold, colour, alpha 0..1). For solid matter."""
    o = blank()
    for lo, col, a in bands: q = m > lo; o[q, :3] = hexc(col); o[q, 3] = a * 255
    return o
def over(*ls):
    o = blank()
    for l in ls:
        a = l[..., 3:4] / 255; b = o[..., 3:4] / 255; al = a + b * (1 - a); o[..., :3] = np.where(al > 0, (l[..., :3] * a + o[..., :3] * b * (1 - a)) / np.maximum(al, 1e-4), l[..., :3]); o[..., 3:4] = al * 255
    return o
def poly(pts):
    """Distance inside a convex polygon (positive inside)."""
    m = np.full_like(X, 9.); ar = sum(ax * by - bx * ay for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1])); s = 1 if ar > 0 else -1
    for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]): m = np.minimum(m, s * ((bx - ax) * (Y - ay) - (by - ay) * (X - ax)) / math.hypot(bx - ax, by - ay))
    return m
def rock(key, pal, n=6):
    """A tumbling broken block: three lit faces with 8-pixel grain, like the blocks it came from."""
    r = rng(("rock", key)); t = r.uniform(.15, 1.3); q = r.uniform(.45, .75); k = r.uniform(.55, .72); w, h = r.uniform(.8, 1.05), r.uniform(.65, 1.05); ax = lambda a, l: (math.cos(a) * l * k, math.sin(a) * l * k * q)
    U, V = ax(t, w), ax(t + math.pi / 2, w); Hh = (0, -h * k); c = (-(U[0] + V[0]) / 2, -(U[1] + V[1] + Hh[1]) / 2 ); at = lambda u, v, y: (c[0] + U[0] * u + V[0] * v, c[1] + U[1] * u + V[1] * v + Hh[1] * y); o = blank(); g = np.kron(r.random((16, 16)), np.ones((N_ // 16, N_ // 16))); pc = np.array([hexc(x) for x in pal])
    for pts, lv in (([at(0, 0, 1), at(1, 0, 1), at(1, 1, 1), at(0, 1, 1)], 3), ([at(0, 1, 0), at(1, 1, 0), at(1, 1, 1), at(0, 1, 1)], 2), ([at(1, 0, 0), at(1, 1, 0), at(1, 1, 1), at(1, 0, 1)], 1)):
        d = poly(pts); m = d > 0; o[m, :3] = pc[np.clip(lv + (g > .78).astype(int) - (g < .2), 0, 4)][m]; o[m, 3] = 255; e = m & (d < .035); o[e, :3] = pc[min(lv + 1, 4)]
    return o
def pix(o, n=32):
    """Snaps a drawing to an n-pixel grid with hard edges, the way Minecraft's own smoke and fire are drawn."""
    k = N_ // n; q = o.reshape(n, k, n, k, 4); a = q[..., 3].mean((1, 3)); w = q[..., 3:4]; c = (q[..., :3] * w).sum((1, 3)) / np.maximum(w.sum((1, 3)), 1); hard = np.where(a > 104, np.minimum(255, np.round(a / 32) * 32 + 24), np.where(a > 58, a * .55, 0)); return np.kron(np.concatenate([c, hard[..., None]], 2), np.ones((k, k, 1)))
def puff(f, n, key, stops, r0=.42, r1=.9, erode=.75, light=1.0, body=.92, px_=32):
    """One frame of billowing smoke, dust or steam: round lobes lit from above that swell, drift apart and melt away."""
    t = f / max(n - 1, 1); r = rng(("puff", key)); rad = r0 + (r1 - r0) * t ** .55; h = np.zeros_like(X); k = 9
    for i in range(k):
        a = i * 2.399 + r.uniform(-.3, .3); d = (.0 if i == 0 else r.uniform(.34, .62)) * rad; q = (.56 if i == 0 else r.uniform(.28, .44)) * rad * (1 - smooth(r.uniform(.3, .6), 1.12, np.array(t)) * (.9 if i else .75)); cx, cy = math.cos(a) * d * (1 + t * .25), math.sin(a) * d * (1 + t * .2) - t * .06; z = q * q - (X - cx) ** 2 - (Y - cy) ** 2; h = np.maximum(h, np.sqrt(np.maximum(z, 0)) + (z > 0) * (.02 + .1 * rad * (cy < 0)))
    m = h > 0; gy, gx = np.gradient(h); up = np.clip(.62 + (gy * 1.25 + gx * .45) * N_ / 9 * light, 0, 1); up = up * .8 + .2 * np.clip(.5 - Y / (2 * rad), 0, 1); pc = np.array([hexc(c) for c in stops], float); v = np.clip(up * (len(stops) - 1), 0, len(stops) - 1.001); i0 = np.floor(v * 2) / 2; lo = np.floor(i0).astype(int); fr = (i0 - lo)[..., None]; o = blank(); o[..., :3] = pc[lo] * (1 - fr) + pc[np.minimum(lo + 1, len(stops) - 1)] * fr; o[..., 3] = m * 255 * body * (1 - smooth(.45, 1.05, np.array(t)) * .7); return pix(o, px_)
def bolt(key, amp=.42, width=.05, forks=2, x0=-1.0, x1=1.0):
    """Distance field to a jagged line across the cell plus forks."""
    r = rng(("bolt", key)); k = 9; px = np.linspace(x0, x1, k); py = r.uniform(-1, 1, k) * amp; py[0] = py[-1] = 0; d = np.full_like(X, 9.)
    def seg(ax, ay, bx, by, w):
        nonlocal d
        vx, vy = bx - ax, by - ay; t = np.clip(((X - ax) * vx + (Y - ay) * vy) / (vx * vx + vy * vy), 0, 1); d = np.minimum(d, np.hypot(X - ax - vx * t, Y - ay - vy * t) / w)
    for i in range(k - 1): seg(px[i], py[i], px[i + 1], py[i + 1], width)
    for _ in range(forks):
        i = int(r.integers(1, k - 3)); a, b, s = px[i], py[i], r.choice([-1, 1])
        for j in range(3): c, e = a + r.uniform(.08, .2), b + s * r.uniform(.08, .24); seg(a, b, c, e, width * (.65 - j * .15)); a, b = c, e
    return d
def flat_ring(r, w, key=None, rough=0): q = R + ((fbm(4, key) - .5) * rough if key else 0); return 1 - np.abs(q - r) / w

def sprite(sheet, name, frames=1):
    def deco(fn): SHEETS.setdefault(sheet, []).append((name, frames, fn)); return fn
    return deco
ROWS, SIZE = {}, {}
def layout():
    """Places every sprite so its frames share one row of eight cells, longest first."""
    for sheet, items in SHEETS.items():
        used = []
        for name, fr, _ in sorted(items, key=lambda i: -i[1]):
            r = next((k for k, u in enumerate(used) if u + fr <= 8), None)
            if r is None: used.append(0); r = len(used) - 1
            CELL[name] = (sheet, r * 8 + used[r], fr); used[r] += fr
        n = 1
        while n < len(used): n *= 2
        ROWS[sheet] = n
def paint():
    """Writes one PNG per sheet: eight cells wide, as tall as needed (power of two)."""
    layout()
    for sheet, items in SHEETS.items():
        img = np.zeros((ROWS[sheet] * C, 8 * C, 4))
        for name, fr, fn in items:
            for f in range(fr): r, c = divmod(CELL[name][1] + f, 8); img[r * C:(r + 1) * C, c * C:(c + 1) * C] = np.clip(shrink(fn(f)), 0, 255)
        img[img[..., 3] < 3] = 0; save_png(RP / f"textures/{NS}/particle/{sheet}.png", img); SIZE[sheet] = (8 * C, ROWS[sheet] * C)
    return len(SHEETS)
def rows(sheet): return ROWS[sheet]

# ---- particle files ----------------------------------------------------------------------------------------------------
FX = {}
AGE = "(variable.particle_age / variable.particle_lifetime)"
P1, P2, P3, P4 = (f"variable.particle_random_{i}" for i in range(1, 5))
D = ["variable.dx", "variable.dy", "variable.dz"]
def rand(a, b): return f"math.random({a}, {b})"
def lerp(a, b, ease=None):
    t = {None: AGE, "out": f"(1 - math.pow(1 - {AGE}, 3))", "in": f"math.pow({AGE}, 2)", "sqrt": f"math.sqrt({AGE})"}[ease]; return f"math.lerp({a}, {b}, {t})"
def sphere(r, d="outwards", surf=False, off=(0, 0, 0)): return {"minecraft:emitter_shape_sphere": {"radius": r, "direction": d, "surface_only": surf, "offset": list(off)}}
def disc(r, d="outwards", surf=False, off=(0, 0, 0)): return {"minecraft:emitter_shape_disc": {"radius": r, "plane_normal": "y", "direction": d, "surface_only": surf, "offset": list(off)}}
def box(half, d="outwards", off=(0, 0, 0)): return {"minecraft:emitter_shape_box": {"half_dimensions": list(half), "direction": d, "offset": list(off)}}
def custom(off, d): return {"minecraft:emitter_shape_custom": {"offset": list(off), "direction": list(d)}}
def cone(spread, back=1, off=(0, 0, 0)): return {"minecraft:emitter_shape_point": {"offset": list(off), "direction": [f"variable.d{a} * {back} + math.random(-{spread}, {spread})" for a in "xyz"]}}
def along(jit=0, k="variable.particle_random_1"): return [f"variable.d{a} * variable.len * {k}" + (f" + math.random(-{jit}, {jit})" if jit else "") for a in "xyz"]
def ring_at(r, y=0, n=None): a = f"{P1} * 360"; return [f"math.cos({a}) * {r}", y, f"math.sin({a}) * {r}"], [f"math.cos({a})", 0, f"math.sin({a})"], [f"-math.sin({a})", 0, f"math.cos({a})"]
def fade(col, a=1, hold=.5, end=None): c = [round(v / 255, 3) for v in hexc(col)]; e = [round(v / 255, 3) for v in hexc(end)] if end else c; return {0: [*c, a], hold: [*c, a], 1: [*e, 0]}
def ramp_t(*s): return {t: [*[round(v / 255, 3) for v in hexc(c)], a] for t, c, a in s}
def P(name, spr, n=1, life=.5, size=.2, em="once", rate=20, active=.3, shape=None, speed=0, acc=None, drag=0, rot=0, spin=0, face="lookat_xyz", dirv=None, tint=None, add=False, flip=False, pick=False, frame=0, collide=None, light=False, die=None, local=False, tile=1):
    """spr: sprite. flip: play its frames over the particle's life. pick: a random frame. rate/active: steady emitter. die: effect fired when a particle ends."""
    sheet, first, frames = CELL[spr]; add = add == "yes" or (add and sheet == "base")    # coloured art keeps its colour on bright streets; only plain light adds
    W, H = 8 * C, rows(sheet) * C; first += frame; uv = [first % 8 * C, first // 8 * C]
    if flip: frames = CELL[spr][2] - frame
    n_ = f"math.ceil(({n}) * variable.q)" if isinstance(n, str) or n > 1 else 1; c = {"minecraft:emitter_initialization": {"creation_expression": "variable.q = variable.q ?? 1;"}}
    if em == "once": c["minecraft:emitter_lifetime_once"] = {"active_time": .05}; c["minecraft:emitter_rate_instant"] = {"num_particles": n_}
    else: c["minecraft:emitter_lifetime_once"] = {"active_time": active}; c["minecraft:emitter_rate_steady"] = {"spawn_rate": f"{rate} * variable.q", "max_particles": n}
    if local: c["minecraft:emitter_local_space"] = {"position": True, "rotation": True}
    c.update(shape or {"minecraft:emitter_shape_point": {}}); c["minecraft:particle_lifetime_expression"] = {"max_lifetime": life}; c["minecraft:particle_initial_speed"] = speed
    if rot or spin: c["minecraft:particle_initial_spin"] = {"rotation": rot, "rotation_rate": spin}
    if acc or drag: c["minecraft:particle_motion_dynamic"] = {"linear_acceleration": acc or [0, 0, 0], "linear_drag_coefficient": drag}
    if collide is not None: c["minecraft:particle_motion_collision"] = dict(collision_radius=.06, coefficient_of_restitution=collide, collision_drag=4)
    b = {"size": size if isinstance(size, list) else [size, size], "facing_camera_mode": face}
    if dirv: b["direction"] = {"mode": "custom", "custom_direction": dirv}
    elif face in ("lookat_direction", "direction_z"): b["direction"] = {"mode": "derive_from_velocity", "min_speed_threshold": .01}
    u = {"texture_width": W, "texture_height": H}
    if flip and frames > 1: u["flipbook"] = {"base_UV": uv, "size_UV": [C, C], "step_UV": [C, 0], "frames_per_second": 8, "max_frame": frames, "stretch_to_lifetime": True, "loop": False}
    elif pick and frames > 1:
        assert first // 8 == (first + frames - 1) // 8, spr; u["uv"] = [f"{uv[0]} + math.floor({P4} * {frames - .01}) * {C}", uv[1]]; u["uv_size"] = [C, C]
    else: u["uv"] = uv; u["uv_size"] = [C, C]
    b["uv"] = u; c["minecraft:particle_appearance_billboard"] = b
    if tint: c["minecraft:particle_appearance_tinting"] = {"color": {"interpolant": AGE, "gradient": {f"{k:.2f}": v for k, v in tint.items()}} if isinstance(tint, dict) else tint}
    if light: c["minecraft:particle_appearance_lighting"] = {}
    out = {"description": {"identifier": f"{NS}:{name}", "basic_render_parameters": {"material": "particles_add" if add else "particles_blend", "texture": f"textures/{NS}/particle/{sheet}"}}, "components": c}
    if die: c["minecraft:particle_lifetime_events"] = {"expiration_event": "end"}; out["events"] = {"end": {"particle_effect": {"effect": f"{NS}:{die}", "type": "emitter"}}}
    FX[f"{NS}:{name}"] = {"format_version": "1.10.0", "particle_effect": out}
