"""All audio is synthesised here from oscillators and filtered noise. Nothing is sampled."""
import subprocess, wave
from concurrent.futures import ThreadPoolExecutor
from .core import *
SR = 32000
t_ = lambda d: np.arange(int(SR * d)) / SR
def noise(d, key): return rng(("snd", key)).uniform(-1, 1, int(SR * d))
def filt(x, lo=0, hi=1e9, soft=.25):
    F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); g = np.ones_like(f)
    if lo: g *= 1 / (1 + (lo / np.maximum(f, 1)) ** (1 / soft))
    if hi < SR: g *= 1 / (1 + (f / hi) ** (1 / soft))
    return np.fft.irfft(F * g, len(x))
def osc(freq, d, kind="sin", fm=0, fmr=2.0, ph=0):
    t = t_(d); f = freq(t) if callable(freq) else np.full_like(t, float(freq)); p = 2 * np.pi * np.cumsum(f) / SR + ph
    p = p + fm * np.sin(p * fmr)
    return {"sin": np.sin(p), "saw": 2 * ((p / 2 / np.pi) % 1) - 1, "sq": np.sign(np.sin(p)), "tri": 2 / np.pi * np.arcsin(np.sin(p))}[kind]
def env(d, a=.005, dec=None, hold=0, curve=5):
    t = t_(d); e = np.minimum(t / max(a, 1e-4), 1); dec = dec or d
    return e * np.where(t < a + hold, 1, np.exp(-curve * (t - a - hold) / dec)) * np.minimum((d - t) / .008, 1)
glide = lambda a, b, k=4: lambda t: b + (a - b) * np.exp(-k * t)
def mixd(d, *parts):
    o = np.zeros(int(SR * d))
    for at, x in parts:
        i = int(at * SR); n = min(len(x), len(o) - i)
        if n > 0: o[i:i + n] += x[:n]
    return o
def room(x, amt=.25, d=.35, key="r"):
    ir = noise(d, key) * np.exp(-7 * t_(d) / d); ir = filt(ir, 200, 5000); n = len(x) + len(ir)
    w = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(ir, n), n); w /= np.abs(w).max() + 1e-9
    return np.concatenate([x, np.zeros(len(ir))]) + amt * w * np.abs(x).max()
def loop(x, f=.12):
    n = int(SR * f); r = np.linspace(0, 1, n); y = x[:-n].copy(); y[:n] = y[:n] * r + x[-n:] * (1 - r); return y
sat = lambda x, k=2: np.tanh(x * k) / np.tanh(k)
N = noise
def bank():
    B = {}
    # saps
    B["sap.uncork"] = room(mixd(.3, (0, osc(glide(320, 900, 30), .09, "sin") * env(.09, .002, .05)), (.03, filt(N(.2, 1), 2500, 9000) * env(.2, .01, .12) * .4)), .3)
    B["sap.inject"] = mixd(.8, (0, filt(N(.06, 2), 3000) * env(.06, .001, .03) * .7), (.05, filt(N(.6, 3), 700, 3800) * env(.6, .05, .4) * .5 * (1 + .5 * osc(23, .6))), (.05, osc(glide(900, 180, 5), .6, "tri") * env(.6, .02, .4) * .3))
    beat = lambda: osc(glide(88, 38, 22), .24) * env(.24, .004, .16)
    B["sap.heartbeat"] = sat(mixd(.62, (0, beat()), (.2, beat() * .7)), 2.2)
    chord = lambda fs, d, k="tri", a=.4: sum(osc(f, d, k, fm=.6) * env(d, a, d * .7, curve=3) for f in fs) / len(fs)
    B["sap.awaken"] = room(mixd(2.4, (0, filt(N(1.5, 4), 300, 5000) * (t_(1.5) / 1.5) ** 3 * .6), (0, osc(lambda t: 60 + 500 * (t / 1.5) ** 3, 1.5, "saw") * (t_(1.5) / 1.5) ** 2 * .25), (1.48, sat(osc(glide(130, 34, 9), .8) * env(.8, .002, .5), 3)), (1.48, filt(N(.7, 5), 500, 7000) * env(.7, .002, .3) * .6)), .45, .8)
    B["sap.perennial"] = room(sum(mixd(1.6, (i * .09, osc(f, 1.2, "sin", fm=1.1, fmr=3.01) * env(1.2, .004, .7) * .4)) for i, f in enumerate((293.7, 440, 587.3, 740, 880))), .4, .6)
    B["sap.wildtype"] = room(sat(sum(mixd(1.5, (i * .07, osc(lambda t, f=f: f * (1 + .04 * np.sin(t * 37 + f)), 1.1, "sq") * env(1.1, .004, .5) * .22)) for i, f in enumerate((207, 293, 311, 466, 659))), 1.6), .35, .5)
    B["sap.daylily"] = room(sum(mixd(1.9, (i * .13, osc(f, 1.2, "sin") * env(1.2, .03, .7) * .35)) for i, f in enumerate((659, 784, 988, 1175))) + mixd(1.9, (0, filt(N(1.8, 6), 3000, 9000) * env(1.8, .5, 1) * .12)), .4, .7)
    B["sap.wilt"] = room(sum(mixd(1.8, (i * .16, osc(glide(f, f * .7, 1.5), 1.2, "tri") * env(1.2, .02, .7) * .35)) for i, f in enumerate((784, 622, 466, 349))) + mixd(1.8, (.2, filt(N(1.4, 7), 400, 2500) * env(1.4, .2, .8) * .25)), .35)
    # kiln
    roar = lambda d, k, lo, hi: filt(N(d, k), lo, hi) * (1 + .35 * filt(N(d, k + 1), 0, 18) * 8)
    B["kiln.charge"] = loop(sat(roar(1.32, 10, 60, 420) * 1.2 + osc(lambda t: 74 + 4 * np.sin(t * 19), 1.32, "saw") * .14, 1.5))
    B["kiln.pour"] = loop(sat(roar(1.12, 12, 90, 1500) + filt(N(1.12, 14), 2500, 7000) * .3 + osc(98, 1.12, "saw") * .25, 2.2))
    B["kiln.light"] = mixd(.6, (0, filt(N(.5, 15), 200, 3000) * env(.5, .03, .25)), (0, osc(glide(220, 70, 12), .4) * env(.4, .002, .25)))
    B["kiln.vent"] = filt(N(1.3, 16), 1800, 9500) * env(1.3, .02, .7, .15) * .8 + mixd(1.3, (0, osc(glide(2100, 1500, 3), .9) * env(.9, .05, .4) * .12))
    B["kiln.crack"] = room(mixd(.6, *[(i * .045 + .02 * (i % 3), filt(N(.05, 20 + i), 1500, 9000) * env(.05, .001, .02) * (1 - i * .08)) for i in range(8)], (0, osc(glide(180, 50, 14), .4) * env(.4, .001, .2))), .3)
    # express
    B["express.set"] = mixd(.3, (0, filt(N(.22, 30), 500, 2600) * env(.22, .06, .1) * .6), (.12, osc(1244, .12) * env(.12, .002, .07) * .35), (.12, osc(1568, .12) * env(.12, .002, .07) * .3))
    B["express.go"] = room(mixd(.55, (0, filt(N(.45, 31), 400, 6000) * env(.45, .012, .22)), (0, osc(lambda t: 180 + 1500 * np.exp(-((t - .06) / .05) ** 2), .4, "saw") * env(.4, .01, .16) * .3), (0, osc(glide(150, 60, 14), .22) * env(.22, .001, .12) * .8)), .2)
    B["express.hit"] = mixd(.4, (0, sat(osc(glide(300, 60, 26), .22) * env(.22, .001, .1), 3)), (0, filt(N(.16, 32), 900, 7000) * env(.16, .001, .05)), (.02, osc(2093, .3) * env(.3, .002, .14) * .16))
    B["express.brake"] = filt(N(.5, 33), 1800, 7000) * env(.5, .01, .25) * .5 + osc(lambda t: 2500 - 1400 * t + 60 * np.sin(t * 90), .5, "tri") * env(.5, .02, .22) * .3
    # mooring
    creak = lambda d, f, k: filt(sat(osc(lambda t: f * (1 + .15 * np.sin(t * 9)), d, "saw") * (filt(N(d, k), 0, 40) * 14), 2), 150, 2200)
    B["mooring.catch"] = room(mixd(.6, (0, osc(glide(160, 420, 9), .25, "tri") * env(.25, .01, .15) * .6), (.12, sat(osc(glide(140, 70, 16), .3) * env(.3, .001, .14), 3)), (.1, creak(.4, 120, 40) * env(.4, .02, .2) * .7)), .3)
    B["mooring.hold"] = loop(creak(1.72, 82, 42) * .5 + osc(lambda t: 110 + 3 * np.sin(t * 7.3), 1.72, "tri") * .35 + filt(N(1.72, 43), 100, 500) * .25)
    B["mooring.throw"] = mixd(.5, (0, filt(N(.4, 44), 250, 2200) * env(.4, .05, .16)), (.04, osc(glide(520, 130, 9), .35, "tri") * env(.35, .01, .18) * .6))
    B["mooring.slam"] = room(sat(mixd(.8, (0, osc(glide(110, 32, 12), .6) * env(.6, .001, .3)), (0, filt(N(.4, 45), 120, 1600) * env(.4, .001, .16) * .8), (.05, filt(N(.6, 46), 1500, 6000) * env(.6, .02, .3) * .2)), 2), .3)
    # circuit
    buzz = lambda d, k: sat(osc(lambda t: 100 + 6 * np.sin(t * 50), d, "saw", fm=2.5, fmr=7) * (rng(("bz", k)).random(int(SR * d) // 160 + 1).repeat(160)[:int(SR * d)] > .35), 1.5)
    B["circuit.tag"] = mixd(.25, (0, filt(N(.04, 50), 3000) * env(.04, .0005, .02)), (.004, osc(1760, .2, "sq") * env(.2, .001, .06) * .3), (.05, buzz(.15, 1) * env(.15, .002, .08) * .4))
    B["circuit.charge"] = loop(filt(buzz(1.12, 2), 300, 6000) * .5 + osc(lambda t: 220 + 8 * np.sin(t * 40), 1.12, "tri") * .3)
    B["circuit.close"] = room(sat(mixd(.9, (0, filt(N(.08, 51), 900) * env(.08, .0005, .04) * 1.4), (.01, buzz(.5, 3) * env(.5, .001, .2)), (0, osc(glide(240, 42, 18), .5) * env(.5, .001, .24)), (.09, filt(N(.06, 52), 2000) * env(.06, .001, .03)), (.17, filt(N(.06, 53), 2000) * env(.06, .001, .03) * .7)), 2), .4, .6)
    B["circuit.zap"] = mixd(.22, (0, filt(N(.12, 54), 2000) * env(.12, .0005, .05)), (0, buzz(.18, 4) * env(.18, .001, .08) * .7))
    # piledriver
    thud = lambda f, d: sat(osc(glide(f, f * .3, 26), d) * env(d, .001, d * .5), 3)
    B["pile.jab"] = mixd(.28, (0, thud(190, .18)), (0, filt(N(.07, 60), 500, 4000) * env(.07, .001, .03)))
    B["pile.hook"] = room(mixd(.5, (0, thud(130, .4)), (0, filt(N(.18, 61), 300, 3800) * env(.18, .001, .07)), (.03, osc(196, .3, "tri") * env(.3, .002, .14) * .3)), .25)
    B["pile.press"] = loop(sat(filt(N(1.12, 62), 30, 160) * 2.4 + osc(lambda t: 46 + 2 * np.sin(t * 60), 1.12) * .7, 1.6))
    B["pile.leap"] = mixd(.6, (0, thud(120, .24)), (.02, filt(N(.5, 63), 180, 1800) * env(.5, .03, .25)))
    B["pile.slam"] = room(sat(mixd(1.3, (0, osc(glide(95, 26, 7), 1) * env(1, .001, .55)), (0, filt(N(.5, 64), 80, 2600) * env(.5, .001, .2)), *[(.12 + i * .07, filt(N(.09, 65 + i), 500, 3500) * env(.09, .001, .04) * .5 * (1 - i * .09)) for i in range(9)]), 2.2), .35, .7)
    # subjects and city
    B["subject.rootbound"] = room(sat(filt(osc(lambda t: 62 + 12 * np.sin(t * 5), 1.2, "saw", fm=1.6, fmr=.5) * env(1.2, .15, .6, .3), 60, 900) + creak(1.2, 50, 80) * .7, 2), .3)
    B["subject.split"] = sat(osc(lambda t: 240 + 160 * np.sin(t * 13), .8, "saw", fm=2) * env(.8, .05, .4) * .5 + osc(lambda t: 371 - 200 * np.sin(t * 11), .8, "sq") * env(.8, .1, .4) * .25, 1.6)
    B["subject.bloomed"] = room(filt(N(1, 82), 900, 5000) * env(1, .3, .4) * .4 + osc(lambda t: 520 + 40 * np.sin(t * 26), 1, "tri") * env(1, .2, .5) * .4, .3)
    B["city.ambience"] = loop(filt(N(8.4, 90), 40, 340) * 1.1 + filt(N(8.4, 91), 400, 1800) * .16 + mixd(8.4, (1.4, osc(349, .35, "sq") * env(.35, .03, .3, .2) * .035), (5.1, osc(294, .5, "sq") * env(.5, .03, .4, .3) * .03), (3.2, filt(N(1.6, 92), 200, 900) * np.hanning(int(SR * 1.6)) * .4)), .4)
    B["city.siren"] = filt(osc(lambda t: 820 + 330 * np.sin(t * 2 * np.pi * .55 - 1.5), 3.6, "tri", fm=.4), 300, 3500) * env(3.6, .1, 3.6, 3)
    B["city.alarm"] = sum(mixd(1.6, (i * .2, osc(2200 if i % 2 else 1860, .16, "sq") * env(.16, .002, .16, .1) * .35)) for i in range(8))
    B["city.radio"] = filt(mixd(.9, (0, N(.05, 93) * .6), (.06, sat(osc(lambda t: 190 + 70 * np.sign(np.sin(t * 41)) + 30 * np.sin(t * 17), .7, "saw") * (np.sin(t_(.7) * 33) > -.3), 2) * .5), (.8, N(.08, 94) * .5)), 500, 2600)
    B["city.register"] = room(mixd(.7, (0, osc(2637, .5) * env(.5, .001, .25) * .5), (.06, osc(3520, .5) * env(.5, .001, .25) * .4), (.2, filt(N(.2, 95), 600, 3000) * env(.2, .002, .08) * .6)), .2)
    B["city.shutter"] = mixd(.18, (0, filt(N(.03, 96), 2000) * env(.03, .0005, .015)), (.07, filt(N(.05, 97), 1200) * env(.05, .0005, .02) * .8))
    B["city.hammer"] = mixd(.25, (0, osc(1320, .2, fm=2, fmr=1.41) * env(.2, .0005, .07) * .6), (0, filt(N(.04, 98), 800) * env(.04, .0005, .02)))
    B["city.dummy"] = mixd(.7, (0, thud(150, .2) * .7), *[(.04, osc(f, .6) * env(.6, .001, .3) * .18) for f in (523, 791, 1210)])
    # vehicles and captives
    eng = lambda d, f, k: sat(sum(osc(f * m, d, "saw", fm=.8, fmr=.5) * a for m, a in ((1, .5), (2, .28), (3.01, .14))) * (1 + .3 * osc(f / 2, d)) + filt(N(d, k), 60, 700) * .5, 1.6)
    B["car.engine"] = filt(loop(eng(1.12, 58, 120)), 40, 1800); B["car.start"] = room(mixd(1.1, (0, filt(eng(.5, 26, 121), 60, 2400) * env(.5, .02, .5, .3) * .8), (.42, filt(osc(glide(40, 105, 6), .65, "saw", fm=1) * env(.65, .02, .4, .1), 50, 2200))), .15)
    B["car.door"] = mixd(.4, (0, filt(N(.05, 122), 900, 4000) * env(.05, .001, .02) * .5), (.08, thud(120, .25)), (.08, filt(N(.12, 123), 200, 2400) * env(.12, .001, .05) * .7)); B["car.horn"] = filt(sum(osc(f, .7, "saw") for f in (349, 440)) * env(.7, .015, .25, .4) * .5, 250, 3800)
    B["car.skid"] = filt(osc(lambda t: 1250 + 180 * np.sin(t * 31) - 300 * t, .7, "tri", fm=1.4, fmr=.7) * env(.7, .02, .3, .2) * .5 + filt(N(.7, 124), 900, 4200) * env(.7, .01, .3, .2) * .4, 500, 6000); B["car.crash"] = room(sat(mixd(1, (0, thud(90, .5)), (0, filt(N(.4, 125), 400, 7000) * env(.4, .001, .13)), *[(.05 + i * .06, osc(f, .3, fm=2, fmr=1.41) * env(.3, .001, .09) * .25) for i, f in enumerate((1410, 990, 1720, 760))]), 1.8), .25)
    B["captive.punch"] = mixd(.3, (0, thud(170, .2)), (0, filt(N(.06, 126), 700, 5000) * env(.06, .0008, .025))); B["captive.out"] = room(mixd(1.3, (0, thud(110, .4)), *[(.18 + i * .1, osc(f, .5, "sin") * env(.5, .004, .2) * .22) for i, f in enumerate((1568, 1319, 1760, 1175, 1480))]), .3, .5)
    B["captive.drag"] = filt(N(.5, 127), 180, 1500) * env(.5, .12, .25) * .5; B["captive.strap"] = mixd(.6, (0, filt(N(.25, 128), 700, 4500) * env(.25, .06, .1) * .5), (.24, osc(1900, .1, fm=2, fmr=1.41) * env(.1, .0005, .03) * .5), (.27, thud(240, .1) * .5))
    B["lab.hum"] = loop(osc(110, 4.4) * .3 + osc(165.3, 4.4) * .16 + filt(N(4.4, 99), 60, 260) * .5 + osc(880, 4.4) * .02 * (1 + osc(.5, 4.4)))
    B["ui.select"] = mixd(.14, (0, osc(660, .1, "tri") * env(.1, .002, .05)), (.04, osc(990, .1, "tri") * env(.1, .002, .05)))
    B["ui.deny"] = mixd(.22, (0, osc(196, .1, "sq") * env(.1, .002, .08) * .4), (.09, osc(165, .12, "sq") * env(.12, .002, .09) * .4))
    B["ui.ready"] = mixd(.3, (0, osc(1175, .28) * env(.28, .002, .12) * .6), (0, osc(1760, .28) * env(.28, .002, .1) * .3))
    B["ui.title"] = room(mixd(1.8, (0, thud(70, .7)), (0, chord((146.8, 220, 293.7, 440), 1.7, "saw", .02) * .5)), .5, .9)
    return B
CAT = {"city.ambience": ("ambient", .5, 24, True), "lab.hum": ("ambient", .5, 12, True), "city.siren": ("neutral", .8, 64, True), "ui": ("ui", .8, 8, False)}
def emit():
    out = RP / "sounds" / NS; out.mkdir(parents=True, exist_ok=True); defs = {}
    def one(kv):
        n, x = kv; x = np.nan_to_num(x); x = filt(x, 24, 14000); peak = .5 if n.startswith(("ui", "city.amb", "lab")) else .86; x = x / (np.abs(x).max() + 1e-9) * peak
        f = out / f"{n.replace('.', '_')}.ogg"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-", "-map_metadata", "-1", "-fflags", "+bitexact", "-flags:a", "+bitexact", "-c:a", "libvorbis", "-q:a", "2", str(f)], input=(x * 32767).astype("<i2").tobytes(), check=True)
        return n, len(x) / SR, f.stat().st_size
    with ThreadPoolExecutor(4) as ex: res = list(ex.map(one, bank().items()))
    for n, d, s in res:
        c, v, dist, st = CAT.get(n) or CAT.get(n.split(".")[0]) or ("player" if n.split(".")[0] in ("kiln", "express", "mooring", "circuit", "pile", "sap") else "neutral", 1.0, 32, False)
        defs[f"{NS}.{n}"] = {"category": c, "max_distance": dist, "sounds": [{"name": f"sounds/{NS}/{n.replace('.', '_')}", "volume": v, **({"stream": True} if st else {})}]}
    write_json(RP / "sounds" / "sound_definitions.json", {"format_version": "1.14.0", "sound_definitions": defs})
    return len(res), round(sum(r[2] for r in res) / 1024)
