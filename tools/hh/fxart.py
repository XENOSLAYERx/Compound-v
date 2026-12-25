"""Every sprite the effects use. One sheet per power, each with its own shapes and palette; only plain light glows are shared."""
from .fxkit import *

# ===== shared light =====
@sprite("base", "glow")
def _(f): return grad(1 - R, [(0, "#ffffff", 0), (.25, "#ffffff", .06), (.55, "#ffffff", .28), (.8, "#ffffff", .72), (1, "#ffffff", 1)])
@sprite("base", "hot")
def _(f): return grad(np.exp(-(R * 3.4) ** 2) + .35 * np.exp(-(R * 1.7) ** 2) * (R < 1), [(0, "#ffffff", 0), (.1, "#ffffff", .12), (.5, "#ffffff", .8), (.8, "#ffffff", 1), (1, "#ffffff", 1)])
@sprite("base", "glint")
def _(f): m = np.maximum(np.exp(-np.abs(Y) * 26) * (1 - np.abs(X)), np.exp(-np.abs(X) * 26) * (1 - np.abs(Y))) + np.exp(-(R * 6) ** 2); return grad(m, [(0, "#ffffff", 0), (.12, "#ffffff", .15), (.6, "#ffffff", .9), (1, "#ffffff", 1)])
@sprite("base", "streak")
def _(f): m = np.clip(1 - np.abs(Y) * 9 / np.maximum(1 - X * X, .02), 0, 1) * (1 - X * X); return grad(m, [(0, "#ffffff", 0), (.2, "#ffffff", .3), (.7, "#ffffff", 1), (1, "#ffffff", 1)])
@sprite("base", "tail")
def _(f): u = (X + 1) / 2; m = np.clip(1 - np.abs(Y) * 7 / np.maximum(u, .02), 0, 1) * u; return grad(m, [(0, "#ffffff", 0), (.2, "#ffffff", .25), (.7, "#ffffff", 1), (1, "#ffffff", 1)])
@sprite("base", "ring")
def _(f): return grad(flat_ring(.86, .11), [(0, "#ffffff", 0), (.4, "#ffffff", .45), (1, "#ffffff", 1)])
@sprite("base", "softring")
def _(f): m = np.where(R < .84, smooth(.2, .84, R) ** 3, 1 - smooth(.84, .96, R)); return grad(m, [(0, "#ffffff", 0), (.4, "#ffffff", .2), (1, "#ffffff", .95)])
@sprite("base", "anam")
def _(f): return grad(np.exp(-np.abs(Y) * 40) * np.exp(-np.abs(X) * 2.2) * (1 - np.abs(X)) + np.exp(-(R * 7) ** 2), [(0, "#ffffff", 0), (.1, "#ffffff", .2), (.6, "#ffffff", 1), (1, "#ffffff", 1)])

# ===== heat vision: molten gold in blood red =====
@sprite("heat", "h_core", 2)
def _(f): return grad(1 - np.abs(Y + (noise(6, ("hc", f), (1, .4)) - .5) * .1) * 1.7, [(0, "#ff3a10", 0), (.1, "#ff3a10", .9), (.34, "#ff7a1c", 1), (.55, "#ffc24a", 1), (.78, "#fff3c2", 1), (1, "#ffffff", 1)])
@sprite("heat", "h_edge", 4)
def _(f):
    lick = fbm(4, ("he", f), 3, (1.8, .7)); w = .3 + .75 * lick * (.6 + .4 * np.sin(X * 9 + f * 1.6)); return grad((1 - np.abs(Y) / w) * 1.15, [(0, "#6a0606", 0), (.06, "#8a0808", .8), (.35, "#c4100a", .95), (.7, "#f0320f", 1), (1, "#ff7a20", 1)])
@sprite("heat", "h_drop", 2)
def _(f): d = np.hypot(X * 1.5, np.where(Y > .15, (Y - .15) * 1.5, (Y - .15) * .85)); return steps(1 - d * (1.15 + f * .25), (0, "#5a0f08", 1), (.16, "#d9320c", 1), (.36, "#ff8a22", 1), (.58, "#ffd76a", 1), (.78, "#fffbe0", 1))
@sprite("heat", "h_fire", 8)
def _(f):
    t = f / 7; yy = (1 - Y) / 2; n = fbm(3.4, ("fire", f), 3, (1, .8)); w = (.86 - .5 * yy) * (1.1 - t * .35) * smooth(0, .12, yy + .03); top = .98 - t * .5; m = (1 - np.abs(X + .16 * np.sin(yy * 6 + f)) / np.maximum(w, .02)) * .9 + .16 - n * yy * .95 - smooth(top - .5, top, yy) * .8 - t * .25 * n; return pix(steps(m, (.04, "#9a1408", .95), (.17, "#d8280c", 1), (.34, "#ff6414", 1), (.52, "#ffae34", 1), (.72, "#fff0a8", 1)))
@sprite("heat", "h_smoke", 8)
def _(f): return puff(f, 8, "hsm", [["#7a2a18", "#b8431c", "#e87a2c", "#ffb45a"], ["#4a2420", "#7a3222", "#a84a28", "#d07038"], ["#33262a", "#4a3436", "#6a463e", "#8a5c4a"]][f] if f < 3 else ["#332c32", "#4a4248", "#665d63", "#857b80"], .34, .92)
@sprite("heat", "h_splash", 6)
def _(f):
    t = f / 5; k = 9; a = TH + .5; spike = np.abs(np.cos(a * k / 2 + np.sin(a * 3) * .7)) ** 3; rr = (.35 + .6 * t ** .5) * (.45 + .55 * spike); inner = t * .85 * rr; m = np.minimum(1 - R / np.maximum(rr, .01), (R - inner) / .2 + (t < .1)); m = m * (1 - t * .3) - fbm(6, ("hp", f)) * t * .22
    return grad(m, [(0, "#d0200c", 0), (.05, "#ff3d14", .9), (.25, "#ff9a2c", 1), (.5, "#ffe48a", 1), (.8, "#ffffff", 1)])
@sprite("heat", "h_scar", 4)
def _(f):
    n = fbm(5, "scar", 3); m = 1 - R * 1.05 + (n - .5) * .55; hot = np.clip(m * 1.25 - f * .3 - (n - .5) * .4, 0, 1); o = steps(m, (.12, "#1c1212", .55), (.26, "#140c0c", .85), (.42, "#0d0808", .95)); return over(o, grad(hot, [(0, "#7a1408", 0), (.3, "#7a1408", .0), (.42, "#c0260c", .9), (.62, "#ff6a1a", 1), (.82, "#ffd070", 1)])) if f < 3 else o
@sprite("heat", "h_iris")
def _(f): sp = np.abs(np.cos(TH * 4)) ** 24 * (1 - R) + np.abs(np.cos(TH * 2)) ** 60 * (1 - R) * 1.2; return grad(sp + np.exp(-(R * 3.6) ** 2), [(0, "#ff2010", 0), (.08, "#ff2a10", .5), (.35, "#ff7a26", .95), (.7, "#ffe49a", 1), (1, "#ffffff", 1)])

# ===== super speed: white-gold slipstream =====
@sprite("speed", "s_cone", 6)
def _(f):
    t = f / 5; r0 = .34 + .56 * t; n = fbm(7, ("sc", f), 3); m = np.where(R < r0, smooth(r0 * .3, r0, R) ** 2.2, 1 - smooth(r0, r0 + .06, R)) * (1 - t * .5) - n * (.25 + t * .5); return grad(m, [(0, "#ffe9b0", 0), (.06, "#fff2cf", .35), (.35, "#ffffff", .75), (1, "#ffffff", .95)])
@sprite("speed", "s_line", 2)
def _(f): u = (X + 1) / 2; m = np.clip(1 - np.abs(Y) * (9 if f else 16) / np.maximum(u ** .6, .05), 0, 1) * u ** .7; return grad(m, [(0, "#ffb52a", 0), (.15, "#ffc23a", .5), (.5, "#ffe996", 1), (.85, "#ffffff", 1)])
@sprite("speed", "s_dust", 8)
def _(f): return puff(f, 8, "s_dust", ["#a5967c", "#c2b59c", "#dcd1ba", "#f4ecdc"], .3, .92, body=.8)
@sprite("speed", "s_slash", 4)
def _(f): t = f / 3; a = np.hypot(X, Y + .18) - .86; b = np.hypot(X, Y + .42 - t * .1) - (.98 - t * .06); m = np.minimum(-a, b) * 5.5 * (1 - np.abs(X) ** 3) - smooth(-1.1, 1.2, X + t * 1.6 - .8) * t * .8; return grad(m, [(0, "#ff8a12", 0), (.08, "#ff9d1c", .95), (.35, "#ffd04a", 1), (.7, "#fff3b8", 1), (1, "#ffffff", 1)])
@sprite("speed", "s_spark", 2)
def _(f): return steps(1 - (np.abs(X) * (1.4 + f) + np.abs(Y) * (3.2 - f * .8)), (0, "#ff9018", 1), (.35, "#ffd860", 1), (.68, "#ffffff", 1))
@sprite("speed", "s_swirl")
def _(f): sp = np.sin(TH * 3 + R * 9); m = (sp - .35) * (1 - smooth(.7, 1, R)) * smooth(.15, .4, R); return grad(m, [(0, "#fff2cf", 0), (.15, "#fff2cf", .35), (.6, "#ffffff", .8)])

# ===== super strength: broken street =====
STONE = ["#38352f", "#575249", "#7a7468", "#a09a8b", "#cbc5b4"]
@sprite("might", "m_rock", 6)
def _(f): return rock(("mr", f), STONE, 5 + f % 3)
@sprite("might", "m_pow", 4)
def _(f):
    t = f / 3; r = rng("mpow"); k = 9; ph = (TH / (2 * np.pi) * k) % 1; idx = np.floor((TH / (2 * np.pi) + .5) * k).astype(int) % k; ln = np.array([r.uniform(.72, 1) for _ in range(k)])[idx]; rr = (.5 + .46 * t) * (.38 + (ln - .38) * (1 - np.abs(ph - .5) * 2)); hole = smooth(.2, 1, np.array(t)) * .86; m = np.where(R > rr * hole, (rr - R) / .55, -1); return pix(steps(m, (0, "#5a1c0a", 1), (.07, "#f0641a", 1), (.17, "#ffc24a", 1), (.3, "#fff6d8", 1)))
@sprite("might", "m_wave", 6)
def _(f):
    t = f / 5; n = fbm(7, "mw", 2); r0 = .5 + .42 * t ** .6; m = 1 - np.abs(R + (n - .5) * .12 - r0) / (.3 * (1 - t * .55)) - t * n * .9; return grad(m, [(0, "#8f7f63", 0), (.1, "#a8987a", .5), (.4, "#dccfae", .85), (.75, "#fffaf0", 1)])
@sprite("might", "m_dust", 8)
def _(f): return puff(f, 8, "m_dust", ["#7a6e5a", "#988b74", "#b8ab92", "#d8ccb4"], .4, .95, body=.88)
@sprite("might", "m_crack")
def _(f):
    d = np.full_like(X, 9.); r = rng("mcr2"); pts = [(math.cos(a) * q, math.sin(a) * q) for k in range(9) for a, q in [(k * .698 + r.uniform(-.2, .2), r.uniform(.24, .4))]]; out = [(math.cos(a) * q, math.sin(a) * q) for k in range(9) for a, q in [(k * .698 + r.uniform(-.25, .25), r.uniform(.62, .96))]]
    def seg(a, b, w0, w1):
        nonlocal d
        vx, vy = b[0] - a[0], b[1] - a[1]; t = np.clip(((X - a[0]) * vx + (Y - a[1]) * vy) / (vx * vx + vy * vy + 1e-9), 0, 1); d = np.minimum(d, np.hypot(X - a[0] - vx * t, Y - a[1] - vy * t) / (w0 + (w1 - w0) * t))
    for k in range(9): seg((0, 0), pts[k], .075, .055); seg(pts[k], out[k], .055, .012); (k % 2 or seg(pts[k], pts[(k + 1) % 9], .035, .03)); (k % 3 == 1 and seg(pts[k], out[(k + 1) % 9], .035, .01))
    return over(pix(steps(2.1 - d, (.2, "#a8a49c", .5))), pix(steps(1 - d, (0, "#3a3734", .95), (.35, "#1c1a1a", 1)), 64))
@sprite("might", "m_speed")
def _(f): sp = np.abs(np.sin(TH * 13 + np.sin(TH * 5) * 1.6)) ** 34; inn = .5 + .22 * np.sin(TH * 7 + 1) ** 2; m = sp * smooth(inn, inn + .1, R) * (1 - smooth(.8, .98, R)); return grad(m, [(0, "#fff0c8", 0), (.2, "#ffe09a", .6), (.7, "#ffffff", .95)])

# ===== telekinesis: violet pressure =====
@sprite("tele", "t_ripple", 6)
def _(f): t = f / 5; m = sum((1 - np.abs(R - (.25 + .65 * t) * k) / .06) * a for k, a in ((1, 1), (.72, .6), (.46, .35)) for _ in (0,) ) if False else np.maximum.reduce([np.clip(1 - np.abs(R - (.28 + .64 * t) * k) / (.09 - t * .03), 0, 1) * a for k, a in ((1, 1), (.74, .7), (.5, .45))]) * (1 - t * .55); return grad(m, [(0, "#6a2ce0", 0), (.12, "#7a3cf0", .4), (.45, "#c07aff", .85), (.8, "#f6e4ff", 1)])
@sprite("tele", "t_arc", 4)
def _(f): t = f / 3; m = (1 - np.abs(np.hypot(X + .55, Y) - (1.1 + t * .25)) / .16) * (1 - np.abs(Y) ** 2) * (X > -.2) * (1 - t * .4); return grad(m, [(0, "#7a2cf0", 0), (.12, "#8e48ff", .5), (.45, "#cf98ff", .9), (.8, "#ffffff", 1)])
@sprite("tele", "t_mote", 2)
def _(f): d = np.abs(X) * (1.5 + f * .8) + np.abs(Y) * 1.1; return over(grad(1 - R, [(0, "#8a3cff", 0), (.4, "#8a3cff", .25), (1, "#b070ff", .5)]), steps(1 - d * 1.5, (0, "#7a34e8", 1), (.3, "#c98aff", 1), (.62, "#ffffff", 1)))
@sprite("tele", "t_grip", 4)
def _(f): sp = np.sin(TH * 5 + f * np.pi / 2 + R * 6); m = (1 - np.abs(R - .72 - sp * .08) / .16); return grad(m, [(0, "#6a24d8", 0), (.15, "#8a40ff", .55), (.5, "#d09aff", .9), (.85, "#ffffff", 1)])
@sprite("tele", "t_rock", 4)
def _(f): return rock(("tr", f), ["#2a1f3a", "#4a3a66", "#6e5a92", "#9a86c2", "#d2c2f2"], 5 + f % 2)
@sprite("tele", "t_thread")
def _(f): m = np.maximum.reduce([np.clip(1 - np.abs(Y - .42 * np.sin(X * np.pi * (1.5 + k * .5) + k * 2.1)) / .09, 0, 1) for k in range(3)]); return grad(m, [(0, "#7a2cf0", 0), (.2, "#8e48ff", .45), (.6, "#d8acff", .9), (1, "#ffffff", 1)])

# ===== lightning: hard blue-white =====
VOLT = [(0, "#2430d8", 0), (.10, "#3a4cf0", .22), (.32, "#5a7cff", .55), (.62, "#a8c8ff", .95), (.82, "#ffffff", 1)]
def zap(d): return over(grad(np.exp(-d * .42), [(0, "#2a38e0", 0), (.12, "#3344ea", .1), (.5, "#5878ff", .4), (1, "#86a6ff", .6)]), steps(1.35 - d, (.0, "#7ea2ff", .9), (.32, "#d6e6ff", 1), (.62, "#ffffff", 1)))
@sprite("volt", "v_bolt", 8)
def _(f): return zap(bolt(("vb", f), .34, .05, 2))
@sprite("volt", "v_star", 4)
def _(f):
    d = np.full_like(X, 9.); r = rng(("vs", f))
    for k in range(7):
        a = k * 2 * np.pi / 7 + r.uniform(-.3, .3); px = py = 0.
        for j in range(4): a += r.uniform(-.7, .7); nx, ny = px + math.cos(a) * r.uniform(.16, .27), py + math.sin(a) * r.uniform(.16, .27); vx, vy = nx - px, ny - py; t = np.clip(((X - px) * vx + (Y - py) * vy) / (vx * vx + vy * vy), 0, 1); d = np.minimum(d, np.hypot(X - px - vx * t, Y - py - vy * t) / (.055 * (1 - j * .16))); px, py = nx, ny
    return over(zap(d) * np.where(R < .97, 1, 0)[..., None], grad(np.exp(-(R * 5) ** 2), [(0, "#a8c8ff", 0), (.4, "#ffffff", .9), (1, "#ffffff", 1)]))
@sprite("volt", "v_ball", 4)
def _(f):
    n = fbm(5, ("vba", f), 3); web = np.exp(-np.abs(n - .5) * 34); m = (R < .8) * (.18 + web * .9) + np.exp(-np.abs(R - .78) * 22) * .8 + np.exp(-(R * 3.4) ** 2); return grad(m * (R < .97), VOLT)
@sprite("volt", "v_spark", 2)
def _(f): return steps(1 - (np.abs(X) * 1.05 + np.abs(Y) * (5 - f * 2)), (0, "#4a66ff", .8), (.3, "#cfe0ff", 1), (.6, "#ffffff", 1))
@sprite("volt", "v_burn")
def _(f):
    d = np.full_like(X, 9.)
    for k in range(3): d = np.minimum(d, np.minimum(bolt(("vbn", k), .5, .045, 3), 9)) if k == 0 else np.minimum(d, bolt(("vbn", k), .5, .045, 3).T if k == 1 else bolt(("vbn", k), .7, .04, 3)[::-1])
    return over(steps((1 - R) * 1.4 - fbm(6, "vbs") * .6, (.1, "#121018", .5), (.4, "#0a0910", .75)), steps((1.2 - d) * (R < .92), (0, "#0a0910", .9), (.5, "#2c3a8a", 1)))
@sprite("volt", "v_pillar", 4)
def _(f): d = bolt(("vp", f), .5, .09, 3); return over(grad(np.exp(-np.abs(Y) * 2.6), [(0, "#3040e0", 0), (.3, "#3a50f0", .15), (1, "#a0bcff", .7)]), zap(d))

# ===== flight: cold clean air =====
@sprite("air", "a_vapour", 8)
def _(f): return puff(f, 8, "a_vapour", ["#c4daea", "#dcebf5", "#f0f8fc", "#ffffff"], .34, .92, body=.72)
@sprite("air", "a_ribbon")
def _(f): u = (X + 1) / 2; m = np.clip(1 - np.abs(Y - .1 * np.sin(u * 7)) * 5, 0, 1) * np.sin(u * np.pi) ** .6; return grad(m, [(0, "#c8e6fa", 0), (.3, "#dff2ff", .35), (.8, "#ffffff", .85), (1, "#ffffff", .95)])
@sprite("air", "a_boom", 6)
def _(f):
    t = f / 5; r0 = .3 + .62 * t ** .7; n = fbm(9, "ab", 2); shell = np.where(R < r0, smooth(r0 * .35, r0, R) ** 2, 1 - smooth(r0, r0 + .08, R)); m = shell * (1 - t * .6) - n * t * .45; return grad(m, [(0, "#cfe8f8", 0), (.12, "#d8eefc", .25), (.55, "#f2fbff", .8), (1, "#ffffff", 1)])
@sprite("air", "a_wisp", 3)
def _(f): q = np.hypot(X * .8, Y + .9 + f * .06); m = np.clip(1 - np.abs(q - 1) / (.05 + .05 * (1 - X * X)), 0, 1) * (1 - X * X); return grad(m, [(0, "#ffffff", 0), (.3, "#ffffff", .4), (1, "#ffffff", .9)])

# ===== invisibility: glass and light bending =====
IRID = ["#7dffd8", "#8fd0ff", "#c9a2ff", "#ff9ed2", "#ffe9a0"]
@sprite("veil", "g_tile", 4)
def _(f):
    a = np.maximum(np.abs(X), np.abs(Y)); q = np.clip(((X + Y) * .5 + .5 + f * .23) % 1 * 4.99, 0, 4).astype(int); o = blank(); pc = np.array([hexc(c) for c in IRID]); m = a < .82; o[m, :3] = pc[q][m]; o[..., 3] = np.where(m, 70 + 90 * (np.abs(X - Y) < .16), 0); e = m & (a > .68); o[e, :3] = 255; o[e, 3] = 235; return o
@sprite("veil", "g_glitch", 4)
def _(f):
    r = rng(("gg", f)); o = blank()
    for _ in range(6): y, h, x, w = r.uniform(-.9, .8), r.uniform(.04, .16), r.uniform(-.9, .1), r.uniform(.4, 1.2); q = (Y > y) & (Y < y + h) & (X > x) & (X < x + w); o[q, :3] = hexc(IRID[int(r.integers(5))]); o[q, 3] = 215
    return o
@sprite("veil", "g_lens")
def _(f): m = np.exp(-np.abs(R - .82) * 20) * (.55 + .45 * np.sin(TH * 2 + .8)); q = np.clip(((TH / np.pi + 1) * 2.5) % 5, 0, 4.99).astype(int); o = grad(m, [(0, "#ffffff", 0), (.2, "#ffffff", .3), (1, "#ffffff", 1)]); pc = np.array([hexc(c) for c in IRID]); o[..., :3] = o[..., :3] * .35 + pc[q] * .65; return o
@sprite("veil", "g_shard", 4)
def _(f):
    r = rng(("gs", f)); a = r.uniform(0, 6.28); pts = [(math.cos(a + k * 2.1 + r.uniform(-.3, .3)) * r.uniform(.5, .95), math.sin(a + k * 2.1 + r.uniform(-.3, .3)) * r.uniform(.5, .95)) for k in range(3)]; m = np.full_like(X, 9.)
    s = np.sign((pts[1][0] - pts[0][0]) * (pts[2][1] - pts[0][1]) - (pts[1][1] - pts[0][1]) * (pts[2][0] - pts[0][0]))
    for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]): m = np.minimum(m, s * ((bx - ax) * (Y - ay) - (by - ay) * (X - ax)) / math.hypot(bx - ax, by - ay))
    o = blank(); q = m > 0; o[q, :3] = hexc(IRID[f]); o[q, 3] = 120; e = q & (m < .08); o[e, :3] = 255; o[e, 3] = 245; return o

# ===== sonic scream: coral pressure waves =====
@sprite("sonic", "w_wave", 6)
def _(f):
    t = f / 5; wob = .035 * np.sin(TH * 26) + .05 * np.sin(TH * 7 + t * 3); r0 = .46 + .42 * t; m = np.maximum(np.clip(1 - np.abs(R - r0 - wob) / (.12 - t * .05), 0, 1), .6 * np.clip(1 - np.abs(R - r0 * .78 - wob) / .06, 0, 1)) * (1 - t * .45); return grad(m, [(0, "#ff5a4a", 0), (.12, "#ff6a5a", .4), (.45, "#ffb8a4", .85), (.8, "#ffffff", 1)])
@sprite("sonic", "w_bar", 2)
def _(f): m = np.clip(1 - np.abs(Y - .55 * np.sin(X * np.pi * (5 + f * 3)) * (1 - X * X)) / .14, 0, 1) * (1 - X ** 4); return grad(m, [(0, "#ff5a4a", 0), (.2, "#ff7a66", .5), (.6, "#ffd2c4", .95), (1, "#ffffff", 1)])
@sprite("sonic", "w_grit", 8)
def _(f): return puff(f, 8, "w_grit", ["#9a857a", "#b8a398", "#d4c3b8", "#eee2da"], .3, .9, body=.75)
@sprite("sonic", "w_glass", 6)
def _(f):
    r = rng(("wg", f)); a = f * 1.1; u, v = X * math.cos(a) + Y * math.sin(a), -X * math.sin(a) + Y * math.cos(a); m = 1 - np.maximum(np.abs(u) / r.uniform(.3, .55) + np.abs(v) * .35, np.abs(v) / r.uniform(.6, .9)); return steps(m, (0, "#8fb8c4", .7), (.18, "#d6f0f6", .75), (.6, "#ffffff", .95))
@sprite("sonic", "w_ping")
def _(f): k = np.clip(1 - np.abs(np.maximum(np.abs(X), np.abs(Y)) - .78) / .1, 0, 1) * ((np.abs(X) > .4) & (np.abs(Y) > .4)); return grad(np.maximum(k, np.exp(-(R * 5) ** 2)), [(0, "#ff5a4a", 0), (.3, "#ff7060", .8), (1, "#fff0ea", 1)])

# ===== force field: mint hexagons =====
def hexd(x, y): x, y = np.abs(x), np.abs(y); return np.maximum(x * .866 + y * .5, y)
MINT = [(0, "#0fae88", 0), (.15, "#1fd0a0", .35), (.5, "#7dffd6", .85), (.85, "#ffffff", 1)]
@sprite("ward", "f_hex", 4)
def _(f): d = hexd(X, Y); e = np.exp(-np.abs(d - .76) * (22 - f * 3)); fill = (d < .76) * (.36 - f * .09) * (.6 + .5 * noise(5, "fh")); return grad(e * (1 - f * .12) + fill, MINT)
@sprite("ward", "f_net")
def _(f):
    s = .36; best = np.full_like(X, 9.)
    for i in range(-4, 5):
        for j in range(-4, 5): best = np.minimum(best, hexd(X - (i * s * 1.732 + (j % 2) * s * .866) * 1.0, Y - j * s * 1.5 * .999))
    m = np.exp(-np.abs(best - s * .92) * 40) * (1 - smooth(.7, 1, R)); return grad(m + (1 - smooth(.5, 1, R)) * .1, MINT)
@sprite("ward", "f_shard", 6)
def _(f): r = rng(("fs", f)); a = f * 1.05; u, v = X * math.cos(a) + Y * math.sin(a), -X * math.sin(a) + Y * math.cos(a); m = np.minimum(v + .55, .75 - v - np.abs(u) * r.uniform(1.3, 2)); return np.where((m > 0)[..., None], grad(np.where(m < .13, 1., .42), MINT), 0)
@sprite("ward", "f_flash", 4)
def _(f): t = f / 3; d = hexd(X, Y); r0 = .4 + .5 * t; m = np.clip(1 - np.abs(d - r0) / (.22 * (1 - t * .6)), 0, 1) + (f == 0) * np.exp(-(R * 2.4) ** 2); return grad(m, MINT)

# ===== nova: a star held in two hands =====
NOVA = [(0, "#8a10a8", 0), (.12, "#b81c9c", .4), (.34, "#ff4a6a", .85), (.58, "#ffab3c", 1), (.8, "#fff2b0", 1), (1, "#ffffff", 1)]
@sprite("nova", "n_sun", 8)
def _(f):
    a = TH + R * 3.2 - f * np.pi / 4 / 2; u, v = R * np.cos(a), R * np.sin(a); r = rng("nsun"); w = sum(np.sin(u * r.uniform(5, 11) + r.uniform(0, 6) + f * .4) * np.cos(v * r.uniform(5, 11) + r.uniform(0, 6)) for _ in range(5)) / 5; m = 1.12 - R * 1.25 + w * .24; return grad(np.where(R < .97, m, 0), NOVA)
@sprite("nova", "n_ray", 2)
def _(f): sp = np.abs(np.cos(TH * (6 + f * 2) + np.sin(TH * 5) * .8)) ** 9 * np.clip(1 - R, 0, 1) ** .8; return grad(sp + np.exp(-(R * 4) ** 2), NOVA)
@sprite("nova", "n_front", 6)
def _(f): t = f / 5; n = fbm(8, "nf", 3); r0 = .3 + .62 * t ** .8; m = np.where(R < r0, smooth(r0 * .5, r0, R) ** 1.6, 1 - smooth(r0, r0 + .06, R)) * (1.05 - t * .5) - n * (.25 + t * .45) * (R < r0); return grad(m, NOVA)
@sprite("nova", "n_ember", 2)
def _(f): return steps(1 - R * (1.5 + f * .7), (0, "#b81c9c", .9), (.25, "#ff5a5a", 1), (.5, "#ffc24a", 1), (.75, "#ffffff", 1))
@sprite("nova", "n_smoke", 8)
def _(f): return puff(f, 8, "n_smoke", ["#3c1c30", "#5c2c42", "#8a4250", "#c46a54", "#ffb06a"], .44, .95, body=.85)

# ===== steel skin: plates and hard light =====
STEEL_ = ["#1e2832", "#42525f", "#7489" + "98", "#b4c4ce", "#f2f8fb"]
@sprite("steel", "k_plate", 4)
def _(f): r = rng(("kp", f)); a = f * .4; c, s_ = math.cos(a), math.sin(a); u, v = X * c + Y * s_, -X * s_ + Y * c; d = np.maximum(np.abs(u) / .72, np.abs(v) / (.5 + .1 * (f % 2))) + (np.abs(u) + np.abs(v)) * .18; m = d < 1; sheen = np.clip(((u + v) * 1.3 + 1.2) * 1.7, 0, 4).astype(int); o = blank(); pc = np.array([hexc(q) for q in STEEL_]); o[m, :3] = pc[sheen][m]; o[m, 3] = 255; e = m & (d > .86); o[e, :3] = pc[np.where(u + v < 0, 4, 0)][e]; [o.__setitem__(np.hypot(np.abs(u) - .5, np.abs(v) - .28) < .07, [*pc[0], 255]) for _ in (0,)]; return o
@sprite("steel", "k_clang", 4)
def _(f): t = f / 3; sp = np.abs(np.cos(TH * 2)) ** 30 + .7 * np.abs(np.sin(TH * 2)) ** 40; m = sp * np.clip(1 - R / (.6 + t * .4), 0, 1) ** .5 * (R > t * .5) + (f == 0) * np.exp(-(R * 3) ** 2) + np.clip(1 - np.abs(R - .3 - t * .55) / .06, 0, 1) * (1 - t * .5); return grad(m, [(0, "#5a90b8", 0), (.15, "#9cc8e4", .5), (.5, "#e8f6ff", .95), (1, "#ffffff", 1)])
@sprite("steel", "k_spark", 2)
def _(f): return steps(1 - (np.abs(X) + np.abs(Y) * (7 - f * 3)), (0, "#ff8a2a", 1), (.3, "#ffe0a0", 1), (.6, "#ffffff", 1))
@sprite("steel", "k_sheen")
def _(f): d = np.abs(X + Y * .5); return grad(np.exp(-d * 9) * (np.abs(Y) < .95) * (1 - np.abs(Y) ** 4), [(0, "#cfe8f6", 0), (.2, "#e4f4fc", .3), (1, "#ffffff", .95)])

# ===== regeneration: living green-gold =====
def hexcell(cx, cy, r): return 1 - np.hypot(X - cx, Y - cy) / r
@sprite("mend", "r_cell", 4)
def _(f): sq = 1 + .12 * math.sin(f * 1.6); d = np.hypot(X * sq, Y / sq); return over(grad(np.clip(1 - d / .86, 0, 1), [(0, "#1f9a4a", 0), (.03, "#2fbf5c", .75), (.35, "#6af08a", .5), (1, "#c8ffd0", .6)]), steps(1 - np.abs(d - .8) / .08, (0, "#d8ffb0", 1)), steps(1 - np.hypot(X + .15, Y - .1) / .3, (0, "#e8b52a", 1), (.45, "#fff0a0", 1)))
@sprite("mend", "r_helix", 4)
def _(f):
    p = X * 5 + f * np.pi / 2; a, b = .5 * np.sin(p), -.5 * np.sin(p); m = np.maximum(np.clip(1 - np.abs(Y - a) / .12, 0, 1), np.clip(1 - np.abs(Y - b) / .12, 0, 1)); rung = (np.abs(np.sin(X * 14 + f)) > .93) & (np.abs(Y) < np.abs(a)); return over(steps(rung * 1., (.5, "#e8d05a", .9)), grad(m, [(0, "#2fbf5c", 0), (.3, "#4ae07a", .85), (.7, "#d8ffd8", 1)]))
@sprite("mend", "r_leaf", 2)
def _(f): w = .4 * np.sin(np.clip((Y + .9) / 1.8, 0, 1) * np.pi); m = 1 - np.abs(X - .1 * np.sin(Y * 2 + f)) / np.maximum(w, .02); return over(steps(m * (np.abs(Y) < .9), (0, "#1f7a3a", 1), (.2, "#46c85a", 1), (.6, "#b0f08a", 1)), steps((np.abs(X) < .04) * (m > .1) * 1., (.5, "#e8ffc0", 1)))
@sprite("mend", "r_bloom", 6)
def _(f): t = f / 5; k = 6; pet = np.abs(np.cos(TH * k / 2)) ** .7; rr = (.25 + .65 * t) * (.35 + .65 * pet); m = np.minimum(1 - R / np.maximum(rr, .02), (R - t * .7 * rr) / .2 + (f < 2)) * (1 - t * .25); return grad(m, [(0, "#2fbf5c", 0), (.08, "#4ae07a", .7), (.4, "#c8ff9a", .95), (.8, "#ffffd8", 1)])
@sprite("mend", "r_pulse")
def _(f): b = np.interp(X, [-1, -.5, -.38, -.26, -.1, .06, .2, .34, .44, 1], [0, 0, -.18, 0, .12, -.82, .55, 0, 0, 0]); d = np.abs(Y - b) / (1 + 5 * (np.abs(X) < .35)); return grad(np.clip(1 - d / .07, 0, 1), [(0, "#46e07a", 0), (.3, "#46e07a", .7), (1, "#f0fff0", 1)])

# ===== phasing: a body between two frames =====
@sprite("phase", "i_wall", 6)
def _(f): t = f / 5; a = np.maximum(np.abs(X), np.abs(Y)); g = np.kron(rng("iw").random((16, 16)), np.ones((N_ // 16, N_ // 16))); m = np.clip(1 - np.abs(a - (.2 + t * .75)) / (.22 * (1 - t * .4)), 0, 1); return grad(m * (g > .25 + t * .3), [(0, "#24c8e8", 0), (.2, "#38b8ff", .5), (.6, "#a8f0ff", .9), (1, "#ffffff", 1)])
@sprite("phase", "i_ghost", 4)
def _(f): q = (np.abs(X) < .2) & (Y < -.52) & (Y > -.95) | (np.abs(X) < .34) & (Y > -.5) & (Y < .22) | (np.abs(np.abs(X) - .1) < .085) & (Y >= .22) & (Y < .95); sl = np.sin(Y * 60 + f * 2) > -.2; d = np.roll(q, (f - 1) * 7, 1); o = blank(); o[d & sl] = [*hexc("#4ad8ff"), 120]; o[q & sl] = [*hexc("#d4f8ff"), 200]; return o
@sprite("phase", "i_bit", 4)
def _(f): s_ = (.8, .55, .65, .35)[f]; m = np.maximum(np.abs(X), np.abs(Y)) < s_; o = steps(m * 1., (.5, ("#38b8ff", "#8af0ff", "#2a6af0", "#ffffff")[f], .85)); return o
@sprite("phase", "i_scan")
def _(f): return grad((np.sin(Y * 40) > .2) * (1 - np.abs(X) ** 6) * (1 - np.abs(Y) ** 2), [(0, "#38b8ff", 0), (.4, "#4ac8ff", .3), (1, "#c8f6ff", .8)])

# ===== shapeshifting: living ink =====
@sprite("morph", "x_blob", 8)
def _(f):
    t = f / 7; r0 = .4 + .45 * math.sin(min(t * 1.4, 1) * math.pi / 2); w = r0 * (1 + .22 * np.sin(TH * 3 + f * 1.1) + .16 * np.sin(TH * 5 - f * .9)) * (1 - smooth(.6, 1.05, np.full_like(X, t)) * .7); m = 1 - R / w; o = steps(m, (0, "#1c0f16", 1), (.1, "#4a1830", 1), (.36, "#8a2a4a", 1)); return over(o, steps((m > .3) * (1 - np.hypot(X + .22 * r0, Y + .3 * r0) / (.2 * r0 + .02)), (.0, "#ff9ab0", 1), (.5, "#ffffff", 1)))
@sprite("morph", "x_tendril", 4)
def _(f): u = (X + 1) / 2; c = .5 * np.sin(u * 5 + f * 1.5) * u; m = 1 - np.abs(Y - c) / np.maximum(.3 * (1 - u) + .03, .02); return steps(m, (0, "#1c0f16", 1), (.25, "#6a2038", 1), (.62, "#c84a6a", 1), (.86, "#ffb0c0", 1))
@sprite("morph", "x_drip", 2)
def _(f): d = np.hypot(X * 1.7, np.where(Y > .2, (Y - .2) * 1.5, (Y - .2) * .75)); return steps(1 - d * (1.1 + f * .2), (0, "#1c0f16", 1), (.25, "#7a2640", 1), (.6, "#e87a92", 1))
@sprite("morph", "x_mask", 4)
def _(f): f0 = R * 1.05 + .1 * np.cos(TH * 2); m = f0 < .82; ey = (np.hypot(np.abs(X) - .32, (Y + .12) * (1.6 + f * .3)) < .19); mo = (np.abs(Y - .4 - .14 * math.cos(f * 1.6) * (1 - (X * 2.2) ** 2)) < .07) & (np.abs(X) < .4); o = steps(m * (1 - f0 * .5), (.1, "#c84a6a", .95), (.7, "#ff9ab0", .95)); o[(ey | mo) & m] = [*hexc("#1c0f16"), 255]; return o

# ===== super senses: hunter's amber eye =====
@sprite("sense", "e_eye", 4)
def _(f): op = (.15, .5, .85, 1)[f]; lid = .62 * op * (1 - X ** 2); m = np.abs(Y) < lid; o = blank(); o[m] = [*hexc("#fff2c8"), 235]; i = m & (R < .5); o[i] = [*hexc("#ff9a1a"), 255]; o[i & (np.sin(TH * 14) > .3) & (R > .2)] = [*hexc("#ffd05a"), 255]; o[m & (np.abs(X) < .09) & (np.abs(Y) < .44)] = [*hexc("#1a0e04"), 255]; e = (np.abs(np.abs(Y) - lid) < .055) & (np.abs(X) < .97); o[e] = [*hexc("#4a2408"), 255]; return o
@sprite("sense", "e_wave", 6)
def _(f): t = f / 5; r0 = .3 + .62 * t; dash = np.sin(TH * 20 + f) > -.3; m = np.clip(1 - np.abs(R - r0) / .05, 0, 1) * dash + .5 * np.clip(1 - np.abs(R - r0 * .82) / .03, 0, 1); return grad(m * (1 - t * .3), [(0, "#ff9a1a", 0), (.2, "#ffa52e", .6), (.7, "#ffe6a0", 1), (1, "#ffffff", 1)])
@sprite("sense", "e_mark", 4)
def _(f): r0 = .92 - f * .1; m = np.clip(1 - np.abs(R - r0 * .85) / .06, 0, 1) * (np.abs(np.sin(TH * 2 + f * .3)) > .42) + ((np.abs(X) < .05) | (np.abs(Y) < .05)) * (R > .55) * (R < .98); return grad(m, [(0, "#ff5a1a", 0), (.3, "#ff8a2a", .9), (1, "#fff0c0", 1)])
@sprite("sense", "e_heart", 2)
def _(f): k = 1 + f * .16; x, y = X * 1.25 * k, (-Y + .1) * 1.25 * k; h = (x * x + y * y - .5) ** 3 - x * x * y ** 3; return over(steps((h < .02) * 1., (.5, "#5a1408", 1)), steps((h < -.012) * 1., (.5, "#ff5a2a", 1)), steps(1 - np.hypot(X + .28, Y + .3) / .17, (0, "#ffd0b0", 1)))
@sprite("sense", "e_track")
def _(f): m = (np.hypot(X * 1.3, (Y + .3) * .95) < .5) | (np.hypot(X * 1.5, (Y - .62) * 1.5) < .36); return over(grad(1 - R, [(0, "#ff9a1a", 0), (1, "#ff9a1a", .4)]), steps(m * 1., (.5, "#ffc04a", .9)))

# ===== gravity: black sun =====
@sprite("grav", "b_hole", 8)
def _(f):
    a = TH + 1.6 / (R + .25) - f * np.pi / 8; arm = .5 + .5 * np.sin(a * 2); disk = np.exp(-np.abs(R - .56) * 6.5) * (.4 + .8 * arm) * (R > .3); o = grad(np.where(R < .97, disk, 0), [(0, "#140a3a", 0), (.12, "#2a1470", .55), (.4, "#4a3af0", .85), (.7, "#ff8a5a", 1), (1, "#fff0d8", 1)]); c = R < .33; o[c] = [4, 2, 10, 255]; e = np.abs(R - .34) < .035; o[e] = [*hexc("#ffe8c8"), 255]; return o
@sprite("grav", "b_pull", 2)
def _(f): u = (X + 1) / 2; m = np.clip(1 - np.abs(Y - .3 * (u - 1) ** 2) * (10 - f * 4) / np.maximum(u, .05), 0, 1) * u; return grad(m, [(0, "#2a1470", 0), (.2, "#4a3af0", .6), (.6, "#ff9a6a", .95), (1, "#ffffff", 1)])
@sprite("grav", "b_well", 6)
def _(f): t = 1 - f / 5; m = np.maximum.reduce([np.clip(1 - np.abs(R - (k * .3 + t * .3) % .92) / .05, 0, 1) * smooth(0, .5, (k * .3 + t * .3) % .92) for k in range(4)]); return grad(m * (R < .96), [(0, "#2a1470", 0), (.25, "#3a28c8", .6), (.7, "#8a7aff", .95), (1, "#ffe8d8", 1)])
@sprite("grav", "b_rock", 6)
def _(f): return rock(("br", f), ["#0c0a18", "#1c1834", "#342c5a", "#5a4e8c", "#ff9a6a"])
@sprite("grav", "b_dark", 8)
def _(f): return puff(f, 8, "b_dark", ["#0a0618", "#160e34", "#2a1c5a", "#48329a"], .4, .95, body=.9)

# ===== duplication: one becomes many =====
@sprite("twin", "j_split", 6)
def _(f): t = f / 5; o = blank(); s_ = lambda dx: (np.abs(X - dx) < .17) & (Y < -.5) & (Y > -.92) | (np.abs(X - dx) < .27) & (Y > -.48) & (Y < .2) | (np.abs(np.abs(X - dx) - .08) < .07) & (Y >= .2) & (Y < .92); a = int(255 * (1 - t * .45)); o[s_(-t * .6)] = [*hexc("#ff7ab8"), a]; o[s_(t * .6)] = [*hexc("#5ad0ff"), a]; o[s_(0) & (f < 4)] = [255, 255, 255, a]; return o
@sprite("twin", "j_card", 4)
def _(f): w = (.62, .4, .14, .4)[f]; m = (np.abs(X) < w) & (np.abs(Y) < .84); c = "#ff7ab8" if f < 2 else "#5ad0ff"; o = steps(m * 1., (.5, "#ffffff", 1)); o[(np.abs(X) < w * .8) & (np.abs(Y) < .74)] = [*hexc(c), 235]; return o
@sprite("twin", "j_pop", 6)
def _(f): t = f / 5; n = np.clip(np.cos(TH * 9), 0, 1); r0 = .3 + .62 * t; m = np.clip(1 - np.hypot((R - r0) * 5, (1 - n) * 1.6), 0, 1); o = grad(m, [(0, "#ffffff", 0), (.3, "#ffffff", .9), (1, "#ffffff", 1)]); o[..., :3] = np.where((np.floor((TH / np.pi + 1) * 4.5) % 2 == 0)[..., None], hexc("#ff7ab8") * .7 + 76, hexc("#5ad0ff") * .7 + 76); return o
@sprite("twin", "j_link")
def _(f): m = np.clip(1 - np.abs(Y) / .1, 0, 1) * (np.sin(X * 24) > -.2); o = grad(m, [(0, "#ffffff", 0), (.4, "#ffffff", .8), (1, "#ffffff", 1)]); o[..., :3] = o[..., :3] * .3 + np.where((X < 0)[..., None], hexc("#ff7ab8"), hexc("#5ad0ff")) * .7; return o

# ===== ice: hard blue facets =====
ICE = ["#1c4a86", "#3f86c8", "#7cc4ee", "#c4eefc", "#ffffff"]
@sprite("frost", "z_shard", 6)
def _(f):
    r = rng(("zs", f)); w = r.uniform(.22, .4); tip = r.uniform(-.15, .15); o = blank(); pc = np.array([hexc(c) for c in ICE])
    for pts, lv in (([(tip, -.95), (w, .1), (w * .6, .92), (0, .92), (0, .1)], 1), ([(tip, -.95), (0, .1), (0, .92), (-w * .6, .92), (-w, .1)], 3)): m = poly(pts) > 0; o[m, :3] = pc[lv + ((Y * 3 + X) % 1 > .82)][m] if lv < 4 else 255; o[m, 3] = 240
    return o
@sprite("frost", "z_flake", 4)
def _(f): a = (TH + np.pi / 6 * 0) % (np.pi / 3) - np.pi / 6; u, v = R * np.cos(a), np.abs(R * np.sin(a)); m = (v < .05) & (u < .9); [m.__ior__((np.abs(v - (u - k) * .8) < .05) & (u > k) & (u < k + .2 + f * .02)) for k in (.3, .52 + f * .04)]; return over(grad((1 - R) * .5, [(0, "#7cc4ee", 0), (1, "#7cc4ee", .4)]), steps(m * 1., (.5, "#e8f8ff", 1)))
@sprite("frost", "z_mist", 8)
def _(f): return puff(f, 8, "z_mist", ["#a4cfe8", "#c4e3f4", "#e0f3fb", "#ffffff"], .36, .95, body=.7)
@sprite("frost", "z_burst", 6)
def _(f): t = f / 5; k = 7; sp = np.maximum(0, np.cos(TH * k)) ** 5; rr = (.3 + .65 * t ** .5) * (.3 + .7 * sp); m = np.minimum(1 - R / np.maximum(rr, .02), (R - t * .8 * rr) / .15 + (f < 1)); return steps(m, (0, "#3f86c8", .9), (.1, "#7cc4ee", .95), (.3, "#dff6ff", 1), (.6, "#ffffff", 1))
@sprite("frost", "z_rime")
def _(f): n = np.minimum(np.abs(np.sin(TH * 5 + fbm(3, "zr") * 5)), np.abs(np.sin(TH * 8 + 1))); m = (1 - R) * 1.3 + (n < .12) * .5 - fbm(7, "zr2") * .5; return steps(m * (R < .98), (.12, "#8fd0f0", .45), (.32, "#c4eefc", .7), (.62, "#ffffff", .85))

# ===== fire: rolling orange and soot =====
@sprite("flame", "q_tongue", 8)
def _(f):
    yy = (1 - Y) / 2; n = fbm(3.2, ("qt", f), 3, (1, .8)); w = .8 * np.sin(np.clip(yy * .95 + .2, 0, 1) * np.pi) ** .7 * (1 - yy * .2); m = (1 - np.abs(X + .26 * np.sin(yy * 5 + f * .8) * yy + (n - .5) * .35) / np.maximum(w, .02)) * .95 - n * yy * .85; return pix(steps(m, (.03, "#a8240a", 1), (.17, "#e8520f", 1), (.36, "#ff9a22", 1), (.58, "#ffe06a", 1), (.8, "#fffbe0", 1)))
@sprite("flame", "q_ball", 8)
def _(f):
    t = f / 7; hot = [["#ff7a1a", "#ffa52e", "#ffd45a", "#fff0a0", "#ffffff"], ["#e2480f", "#ff7a1a", "#ffa52e", "#ffd45a", "#fff6c0"], ["#b8300c", "#e2480f", "#ff7a1a", "#ffb23a", "#ffe07a"], ["#6a1c0c", "#a82c0c", "#e2480f", "#ff8a22", "#ffc04a"], ["#3a1a14", "#6a2010", "#a8340e", "#e2560f", "#ff9a2e"], ["#2a1c1a", "#462420", "#6e2c18", "#a03c14", "#d2601c"], ["#26201f", "#3a302e", "#544642", "#6e5c56", "#8a7870"], ["#2a2625", "#403a38", "#5a5350", "#78706c", "#98908c"]][f]; return puff(f, 8, "qba", hot, .5, .97, body=1)
@sprite("flame", "q_roll", 4)
def _(f): n = fbm(4, ("qr", f), 3, (1.8, 1)); m = 1.1 - np.abs(Y) * 1.5 - n * .8 * np.abs(Y * 2) + (n - .5) * .5 - np.abs(X) ** 6; return pix(steps(m, (.1, "#b8300c", .95), (.32, "#f26a16", 1), (.58, "#ffb42e", 1), (.86, "#fff6b8", 1)))
@sprite("flame", "q_cinder", 4)
def _(f): d = np.maximum(np.abs(X * .9 + Y * .4), np.abs(Y * .8 - X * .3)) * (1.4 + f * .35); return steps(1 - d, (0, "#a8260c", 1), (.25, "#ff6a18", 1), (.55, "#ffc04a", 1), (.8, "#fff6d2", 1))
@sprite("flame", "q_char")
def _(f): n = fbm(6, "qch", 3); m = 1.1 - R - n * .7; c = np.abs(fbm(5, "qcr", 2) - .5) < .03; o = steps(m, (.05, "#241a18", .5), (.2, "#141010", .9)); q = c & (m > .2); o[q] = [*hexc("#ff6a18"), 255]; return o

# ===== teleport: folded space, lime on indigo =====
@sprite("rift", "o_gate", 8)
def _(f):
    e = np.hypot(X * 1.55, Y); a = np.arctan2(Y, X * 1.55); w = e + .05 * np.sin(a * 6 + f * .8) + .03 * np.sin(a * 11 - f * .8); rim = np.exp(-np.abs(w - .82) * 16); inn = w < .8; sw = .5 + .5 * np.sin(a * 3 + 5 / (e + .2) + f * .8); o = grad(rim, [(0, "#4ad81c", 0), (.15, "#7af02a", .5), (.5, "#d0ff6a", .95), (1, "#ffffff", 1)]); b = blank(); pc = np.array([hexc(c) for c in ("#0c0a2a", "#1a1658", "#2c2a8c", "#5a5ad0")]); b[inn, :3] = pc[np.clip(sw * 4, 0, 3).astype(int)][inn]; b[inn, 3] = 240; return over(b, o)
@sprite("rift", "o_slit", 6)
def _(f): t = f / 5; w = .04 + .3 * math.sin(t * math.pi); m = 1 - np.abs(X + .06 * np.sin(Y * 9 + f)) / np.maximum(w * (1 - Y ** 2), .01); return grad(m, [(0, "#4ad81c", 0), (.05, "#7af02a", .8), (.35, "#e8ffb0", 1), (.7, "#ffffff", 1)])
@sprite("rift", "o_fold", 4)
def _(f): a = f * .5; u, v = X * math.cos(a) + Y * math.sin(a), -X * math.sin(a) + Y * math.cos(a); m = poly([(-.8, -.2), (.1, -.7), (.8, .15), (-.1, .7)]) if f % 2 else poly([(-.6, -.6), (.75, -.3), (.4, .7), (-.7, .2)]); o = blank(); q = m > 0; o[q] = [*hexc("#2c2a8c"), 200]; o[q & (u > v)] = [*hexc("#5ad81c"), 200]; o[q & (m < .08)] = [*hexc("#f0ffc8"), 255]; return o
@sprite("rift", "o_dot", 2)
def _(f): return steps(1 - np.maximum(np.abs(X), np.abs(Y)) * (1.3 + f * .5), (0, "#4ad81c", 1), (.35, "#c8ff5a", 1), (.65, "#ffffff", 1))
@sprite("rift", "o_ring", 6)
def _(f): t = 1 - f / 5; m = np.clip(1 - np.abs(R - (.2 + .7 * t)) / (.06 + .08 * (1 - t)), 0, 1) * (np.sin(TH * 12 + f) > -.5); return grad(m, [(0, "#4ad81c", 0), (.2, "#7af02a", .7), (.6, "#e0ff9a", 1), (1, "#ffffff", 1)])

# ===== serums =====
@sprite("serum", "p_leaf", 4)
def _(f): b = .42 - f * .06; w = b * np.sin(np.clip((X + .9) / 1.8, 0, 1) * np.pi) ** .8; m = 1 - np.abs(Y - .12 * np.sin(X * 2 + f)) / np.maximum(w, .02); o = steps(m * (np.abs(X) < .9), (0, "#8a4a0c", 1), (.16, "#e08a1c", 1), (.45, "#ffc75a", 1), (.8, "#fff3cc", 1)); return o
@sprite("serum", "p_vein", 4)
def _(f): d = bolt(("pv", f), .3, .055, 3); return over(grad(np.exp(-d * .5), [(0, "#c86a10", 0), (.3, "#e0861c", .25), (1, "#ffb84a", .6)]), steps(1.3 - d, (0, "#ffa52e", .95), (.4, "#ffe9b0", 1), (.7, "#ffffff", 1)))
@sprite("serum", "w_split", 4)
def _(f): r = rng(("ws", f)); d = np.abs(X) * r.uniform(1.6, 2.4) + np.abs(Y) * 1.08; c = ("#ff2a96", "#ff9ad0", "#ffe4f2") if f % 2 == 0 else ("#12c4ae", "#7af5e0", "#e2fffa"); return steps(1 - d, (0, "#24103a", 1), (.1, c[0], 1), (.42, c[1], 1), (.72, c[2], 1))
@sprite("serum", "w_tear", 4)
def _(f): d = bolt(("wt", f), .55, .06, 1); m = steps(1.25 - d, (0, "#ff2a96" if f % 2 else "#12c4ae", 1), (.45, "#ffffff", 1)); return over(np.roll(steps(1.1 - d, (0, "#12c4ae" if f % 2 else "#ff2a96", .8)), 9, 1), m)
@sprite("serum", "d_petal", 4)
def _(f): cu = np.sin(Y * 1.6) * (.1 + f * .1); m = 1 - np.hypot((X - cu) * (1.9 + f * .3), Y * 1.05); c = (("#a83a2c", "#ff7a62", "#ffc2ae", "#fff0e6"), ("#b8462f", "#ff9678", "#ffd8c4", "#fff6ee"), ("#a8342e", "#f86a5a", "#ffb4a2", "#ffeae0"), ("#4a3020", "#8a6038", "#b98a54", "#dcb888"))[f]; return over(steps(m, (0, c[0], 1), (.12, c[1], 1), (.42, c[2], 1), (.78, c[3], 1)), steps((np.abs(X - cu) < .035) * (m > .15) * 1., (.5, c[1], .8)))
@sprite("serum", "beat", 4)
def _(f): t = f / 3; m = np.clip(1 - np.abs(R - (.45 + .4 * t)) / (.3 * (1 - t * .55)), 0, 1) ** 1.4; return grad(m, [(0, "#ffffff", 0), (.4, "#ffffff", .4), (1, "#ffffff", 1)])
@sprite("serum", "drop", 2)
def _(f): d = np.hypot(X * 1.6, np.where(Y > .2, (Y - .2) * 1.5, (Y - .2) * .8)); return steps(1 - d * 1.1, (0, "#6a6a72", .9), (.18, "#d8dce2", .9), (.55, "#ffffff", 1))

# ===== city, people, accidents =====
@sprite("city", "c_fire", 8)
def _(f):
    yy = (1 - Y) / 2; n = fbm(3.6, ("cf", f), 3, (1, .85)); w = .92 - .62 * yy ** 1.1; m = (1 - np.abs(X + (n - .5) * .5 * yy) / np.maximum(w, .02)) * .95 - n * yy * 1.0 - (yy > .95) * 2 + .06; return pix(steps(m, (.03, "#b8300c", 1), (.18, "#f26a16", 1), (.38, "#ffb42e", 1), (.62, "#fff0a0", 1)))
@sprite("city", "c_smoke", 8)
def _(f): return puff(f, 8, "c_smoke", ["#26262b", "#3a3a40", "#54545c", "#72727a"], .42, .95, body=.85)
@sprite("city", "c_steam", 8)
def _(f): return puff(f, 8, "c_steam", ["#ccd5da", "#e0e7ea", "#f1f5f6", "#ffffff"], .34, .92, body=.7)
@sprite("city", "c_water", 4)
def _(f): d = np.hypot(X * 1.4, np.where(Y > .1, (Y - .1) * 1.5, (Y - .1) * (.8 + f * .1))); return pix(steps(1 - d * (1.1 + f * .12), (0, "#2a6fb0", .9), (.2, "#5aa8e0", .95), (.5, "#b4e0f8", 1), (.78, "#ffffff", 1)))
@sprite("city", "star4", 2)
def _(f): a = TH + np.pi / 2; m = 1.05 - R / (.36 + .5 * np.abs(np.cos(a * 2.5)) ** 1.6); return steps(m, (0, "#a8641c", 1), (.14, "#ffcf3a", 1), (.45, "#fff2b8", 1))
@sprite("city", "plus")
def _(f): m = (np.abs(X) < .26) & (np.abs(Y) < .74) | (np.abs(Y) < .26) & (np.abs(X) < .74); i = (np.abs(X) < .15) & (np.abs(Y) < .63) | (np.abs(Y) < .15) & (np.abs(X) < .63); return over(steps(m * 1., (.5, "#1f7a52", 1)), steps(i * 1., (.5, "#a6ffd0", 1)))
@sprite("city", "bang")
def _(f): b = lambda k: (np.abs(X) < .2 + k - (Y + 1) * .06) & (Y > -.86 - k) & (Y < .3 + k) | (np.hypot(X, Y - .66) < .22 + k); return over(steps(b(.08) * 1., (.5, "#5a2a08", 1)), steps(b(0) * 1., (.5, "#ffcf3a", 1)))
@sprite("city", "bill", 2)
def _(f): m = (np.abs(X + f * Y * .3) < .8) & (np.abs(Y) < .42); i = (np.abs(X + f * Y * .3) < .7) & (np.abs(Y) < .32); return over(steps(m * 1., (.5, "#3f6e3c", 1)), steps(i * (.6 + .4 * (R < .2)), (.5, "#9ccf8a", 1), (.9, "#e8f8d8", 1)))
@sprite("city", "bubble", 2)
def _(f): d = np.maximum(np.abs(X) / .86, np.abs(Y + .12) / .56); m = (d < 1) | ((np.abs(X + .25) < .2) & (Y > .3) & (Y < .78 - (X + .45) * .9)); i = d < .82; o = over(steps(m * 1., (.5, "#23262e", 1)), steps(i * 1., (.5, "#ffffff", 1))); [o.__setitem__((np.hypot(X - k, Y + .12) < .1) if f == 0 else (np.abs(Y + .12 - k * .7) < .07) & (np.abs(X) < .55), [*hexc("#3a6ea8"), 255]) for k in (-.4, 0, .4)]; return o
@sprite("city", "confetti", 4)
def _(f): c = ("#ff5a5a", "#ffd23f", "#4ad0a0", "#5a9cff")[f]; m = (np.abs(X) < .55) & (np.abs(Y) < .8 - .3 * (f % 2)); return steps(m * (1 - .3 * (Y > .2)), (.1, mix(hexc(c), [0, 0, 0], .25).astype(int).tolist() if False else c, 1))
@sprite("city", "scan")
def _(f): m = np.exp(-np.abs(Y) * 30) * (1 - np.abs(X) ** 6); return grad(m, [(0, "#8affd8", 0), (.15, "#8affd8", .3), (.7, "#ffffff", 1)])

# ===== bare hands, reveals, heroes, the emergency services =====
@sprite("duel", "x_smack", 4)
def _(f): t = f / 3; a = TH + f * .25; sp = .34 + .6 * t + .22 * np.abs(np.cos(a * 4.5)) ** 3; m = 1.02 - R / sp; hole = R < (.0, .2, .45, .72)[f]; m = np.where(hole, -1, m); return pix(steps(m, (0, "#7a2a08", 1), (.08, "#ff8a1c", 1), (.24, "#ffd75a", 1), (.46, "#ffffff", 1)))
@sprite("duel", "x_swipe", 4)
def _(f): r = np.hypot(X, (Y + .75) * 1.05); th = np.arctan2(X, Y + .75); hd = -1.1 + f * .62; g = np.clip(1 - np.abs(r - 1.12) / (.22 * np.clip(1 - np.abs(th - hd) / 1.0, 0, 1) + .001), 0, 1); return pix(steps(g * (np.abs(th - hd) < 1), (.02, "#5a6a80", .7), (.25, "#c8d8ec", .95), (.6, "#ffffff", 1)))
@sprite("duel", "x_guard", 4)
def _(f): t = f / 3; ang = np.abs(TH + np.pi / 2); d = np.abs(R - (.5 + .38 * t)); m = np.clip(1 - d / (.17 * (1 - .6 * t)), 0, 1) * (ang < 1.15 + .3 * t); return pix(steps(m, (.02, "#27446e", 1), (.3, "#6aa8ea", 1), (.65, "#eaf6ff", 1)))
@sprite("duel", "x_clash", 4)
def _(f): t = f / 3; a = np.minimum(np.abs(X - Y), np.abs(X + Y)) * .7; m = np.clip(1 - a / (.13 * (1 - t * .7) * np.clip(1.2 - R, 0, 1) + .001), 0, 1) * (R < .55 + .45 * t) * (R > t * .5); return pix(steps(m, (.02, "#c23a10", 1), (.3, "#ffc23a", 1), (.62, "#ffffff", 1)))
@sprite("duel", "x_ray")
def _(f): u = (X + 1) / 2; m = np.clip(1 - np.abs(Y) / np.maximum(.06 + .72 * u, .02), 0, 1) ** .7 * (1 - u) ** .8 * smooth(0, .12, u); return grad(m, [(0, "#ffffff", 0), (.3, "#ffffff", .25), (1, "#ffffff", .9)])
@sprite("duel", "x_star", 4)
def _(f): a = TH + np.pi / 2; m = 1.04 - R / ((.34, .38, .3, .26)[f] + (.55, .5, .6, .4)[f] * np.abs(np.cos(a * (2.5, 2, 3, 2.5)[f])) ** (2.2, 3, 2.6, 1.2)[f]); return steps(m, (0, "#8a8f9c", 1), (.1, "#e6e9f0", 1), (.4, "#ffffff", 1))
@sprite("duel", "x_card", 4)
def _(f): w = (.74, .5, .12, .5)[f]; q = (np.abs(X) < w) & (np.abs(Y) < .92); i = (np.abs(X) < w - .1) & (np.abs(Y) < .8); d = np.abs(X) / max(w, .1) + np.abs(Y) * 1.1; return over(steps(q * 1., (.5, "#c88a2a", 1)), steps(i * 1., (.5, "#2a1c4a", 1)), steps((1 - d) * i, (.12, "#ffc83c", 1), (.4, "#fff2c0", 1)))
@sprite("duel", "x_print")
def _(f): return pix(steps(np.maximum(1 - np.hypot(X * 2.3, (Y + .28) * 1.6), 1 - np.hypot(X * 3, (Y - .6) * 3)), (0, "#23262e", .75)))
@sprite("duel", "x_siren", 2)
def _(f): c = ("#ff2a2a", "#2a6aff")[f]; return grad(1 - R, [(0, c, 0), (.4, c, .25), (.72, c, .75), (.86, "#ffffff", .95), (1, "#ffffff", 1)])
@sprite("duel", "x_vault", 4)
def _(f): r = rng(("coin", f)); w = (.8, .56, .16, .56)[f]; m = 1 - np.hypot(X / w, Y / .8); return pix(steps(m, (0, "#8a5a10", 1), (.12, "#ffc83c", 1), (.4, "#fff0a8", 1), (.52, "#e8a01c", 1)))
