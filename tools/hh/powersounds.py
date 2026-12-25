"""Voices of the twenty powers, bare-hand combat, serum reveals and the city's emergencies. All synthesised here."""
from .core import *
from . import sounds as s
def bank(B):
    N, osc, env, filt, mixd, room, loop, sat, glide, t_, SR = s.noise, s.osc, s.env, s.filt, s.mixd, s.room, s.loop, s.sat, s.glide, s.t_, s.SR
    hit = lambda f, d, k=3: sat(osc(glide(f, f * .3, 26), d) * env(d, .001, d * .5), k)
    burst = lambda d, key, lo, hi, a=.001, dec=None: filt(N(d, key), lo, hi) * env(d, a, dec or d * .4)
    bell = lambda f, d, m=3.01, a=.004, fm=1.2: osc(f, d, "sin", fm=fm, fmr=m) * env(d, a, d * .5)
    roar = lambda d, k, lo, hi: filt(N(d, k), lo, hi) * (1 + .35 * filt(N(d, k + 1), 0, 18) * 8)
    up = lambda d, p=2: (t_(d) / d) ** p
    swell = lambda d: np.hanning(int(SR * d))
    trem = lambda d, f, a=.4: 1 + a * np.sin(2 * np.pi * f * t_(d))
    # Heat Vision: a welding arc, high and hissing over a low growl
    B["heat.open"] = mixd(.35, (0, burst(.3, 200, 1800, 9000, .02)), (0, osc(glide(300, 900, 9), .3, "saw") * env(.3, .02, .16) * .25))
    B["heat.bolt"] = mixd(.4, (0, osc(glide(2600, 420, 16), .3, "saw", fm=.8) * env(.3, .001, .12) * .5), (0, burst(.25, 201, 2000, 9000) * .7), (0, hit(260, .16) * .5))
    B["heat.charge"] = loop(filt(osc(lambda t: 640 + 30 * np.sin(t * 60), 1.12, "saw", fm=1.2, fmr=.5), 400, 5200) * .3 + filt(N(1.12, 202), 2600, 9000) * .5)
    B["heat.beam"] = loop(sat(osc(82, 1.12, "saw", fm=1) * .5 + filt(N(1.12, 203), 1800, 8000) * .8 + osc(lambda t: 1180 + 40 * np.sin(t * 90), 1.12, "sq") * .07 + roar(1.12, 204, 90, 900) * .4, 2))
    B["heat.off"] = mixd(.8, (0, osc(glide(900, 90, 7), .5, "saw") * env(.5, .002, .22) * .4), (.05, burst(.7, 205, 2400, 9000, .02, .4) * .5))
    B["heat.erupt"] = room(sat(mixd(1.1, (0, hit(110, .6)), (0, burst(.9, 206, 120, 3200, .01, .4)), (.05, burst(.8, 207, 3000, 9000, .05, .3) * .5)), 2), .3)
    # Super Speed: air tearing, tape sped up
    whoosh = lambda d, k, a, b, c: filt(N(d, k), 300, 6000) * np.exp(-((t_(d) - c) / (d * .16)) ** 2) + osc(lambda t: a + (b - a) * np.exp(-((t - c) / (d * .14)) ** 2), d, "saw") * np.exp(-((t_(d) - c) / (d * .2)) ** 2) * .25
    B["speed.set"] = mixd(.4, (0, burst(.3, 210, 700, 3600, .08, .1) * .6), (.16, bell(1760, .22) * .3), (.22, bell(2349, .18) * .3))
    B["speed.dash"] = room(mixd(.55, (0, whoosh(.5, 211, 160, 1700, .09)), (0, hit(150, .2) * .7)), .2)
    B["speed.hit"] = mixd(.3, (0, hit(320, .14)), (0, burst(.1, 212, 1200, 8000)), (.01, bell(2600, .24) * .15))
    B["speed.stop"] = burst(.5, 213, 1700, 7000, .01, .25) * .5 + osc(lambda t: 2500 - 1500 * t + 60 * np.sin(t * 90), .5, "tri") * env(.5, .02, .2) * .3
    B["speed.blitz"] = room(sat(mixd(.9, *[(i * .055, whoosh(.3, 214 + i, 200, 1500 + i * 160, .06) * (.5 + i * .07)) for i in range(8)], (.44, hit(130, .4))), 1.8), .25)
    B["speed.cyclone"] = room(filt(N(1.5, 225), 200, 2600) * trem(1.5, 9, .6) * swell(1.5) + osc(lambda t: 170 + 260 * t + 50 * np.sin(t * 56), 1.5, "saw") * swell(1.5) * .22, .2)
    # Super Strength: meat, concrete, sub
    B["might.jab"] = mixd(.32, (0, hit(180, .2)), (0, burst(.08, 230, 500, 4000)), (.01, burst(.2, 231, 90, 500) * .6))
    B["might.hook"] = room(sat(mixd(.7, (0, hit(110, .5)), (0, burst(.2, 232, 260, 3600)), (.02, burst(.4, 233, 40, 260) * 1.2)), 2), .3)
    B["might.press"] = loop(sat(filt(N(1.12, 234), 30, 160) * 2.4 + osc(lambda t: 46 + 2 * np.sin(t * 60), 1.12) * .7, 1.6))
    B["might.leap"] = mixd(.7, (0, hit(110, .3)), (0, burst(.2, 235, 400, 3000)), (.04, burst(.6, 236, 180, 1800, .04, .3) * .8))
    B["might.slam"] = room(sat(mixd(1.4, (0, osc(glide(92, 24, 7), 1.1) * env(1.1, .001, .6)), (0, burst(.6, 237, 70, 2400, .001, .24)), *[(.12 + i * .07, burst(.09, 238 + i, 500, 3500) * .5 * (1 - i * .09)) for i in range(9)]), 2.4), .4, .8)
    # Telekinesis: glass harmonics bending, a held breath
    B["tele.push"] = room(mixd(.8, (0, osc(glide(620, 110, 6), .7, "tri", fm=1.4) * env(.7, .01, .3) * .6), (.02, hit(90, .4) * .7), (0, filt(N(.5, 250), 200, 1400) * env(.5, .04, .2) * .5)), .35)
    B["tele.catch"] = room(mixd(.7, (0, osc(glide(180, 520, 7), .5, "sin", fm=1.8, fmr=1.5) * env(.5, .05, .3) * .6), (.12, bell(1046, .5, 1.5) * .3)), .4)
    B["tele.hum"] = loop(osc(174.6, 2.12, "sin", fm=1.2, fmr=1.5) * .35 * trem(2.12, 3, .3) + osc(261.6, 2.12, "sin", fm=.6, fmr=2.01) * .25 * trem(2.12, 4, .3))
    B["tele.throw"] = mixd(.55, (0, osc(glide(320, 1300, 11), .3, "tri", fm=1) * env(.3, .02, .16) * .5), (.06, filt(N(.45, 251), 300, 3000) * env(.45, .04, .18) * .8))
    B["tele.slam"] = room(sat(mixd(1, (0, hit(84, .7)), (0, burst(.4, 252, 100, 1800)), (.02, osc(glide(700, 90, 9), .6, "tri", fm=2) * env(.6, .002, .25) * .4)), 2), .4)
    # Lightning: snap first, body later
    buzz = lambda d, k: sat(osc(lambda t: 100 + 6 * np.sin(t * 50), d, "saw", fm=2.5, fmr=7) * (rng(("bz", k)).random(int(SR * d) // 160 + 1).repeat(160)[:int(SR * d)] > .35), 1.5)
    B["volt.bolt"] = room(sat(mixd(.6, (0, burst(.05, 260, 1400, 1e5, .0004) * 1.6), (.004, buzz(.4, 1) * env(.4, .001, .16)), (.05, burst(.04, 261, 2200, 1e5) * .7), (.11, burst(.04, 262, 2200, 1e5) * .5)), 2), .25)
    B["volt.zap"] = mixd(.24, (0, burst(.12, 263, 2000, 1e5, .0005, .05)), (0, buzz(.2, 2) * env(.2, .001, .08) * .7))
    B["volt.charge"] = loop(filt(buzz(1.12, 3), 300, 6000) * .5 + osc(lambda t: 220 + 8 * np.sin(t * 40), 1.12, "tri") * .3)
    B["volt.release"] = mixd(.5, (0, osc(glide(1800, 200, 8), .4, "sq", fm=1) * env(.4, .002, .15) * .3), (0, buzz(.4, 4) * env(.4, .002, .18)))
    B["volt.thunder"] = room(sat(mixd(2.2, (0, burst(.09, 264, 700, 1e5, .0004) * 1.6), (.01, buzz(.5, 5) * env(.5, .001, .2)), (.03, filt(N(2, 265), 30, 420) * env(2, .004, .8, .1) * (1 + .6 * filt(N(2, 266), 0, 9) * 9) * 1.8)), 2.2), .5, .9)
    # Flight: pressure and cloth
    B["air.burst"] = room(mixd(.8, (0, hit(80, .4)), (0, filt(N(.7, 270), 160, 2400) * env(.7, .012, .26))), .25)
    B["air.lift"] = filt(N(.8, 271), 220, 2800) * env(.8, .18, .3) + osc(glide(90, 240, 3), .8) * env(.8, .1, .3) * .3
    B["air.hover"] = loop(filt(N(1.42, 272), 90, 900) * trem(1.42, 5, .35) * .9 + osc(70, 1.42) * .15)
    B["air.rush"] = loop(filt(N(1.42, 273), 300, 4200) * trem(1.42, 11, .25) * .9 + filt(N(1.42, 274), 60, 300) * .6)
    B["air.boom"] = room(sat(mixd(1.6, (0, osc(glide(120, 28, 9), .9) * env(.9, .001, .5)), (0, burst(.12, 275, 600, 9000)), (.07, burst(.1, 276, 400, 7000) * .7), (.05, filt(N(1.4, 277), 80, 1100) * env(1.4, .02, .6) * .7)), 2.4), .4, .8)
    # Invisibility: chimes played backwards and forwards
    chime = lambda fs, d, st: sum(mixd(d, (i * st, bell(f, d - i * st, 2.76, .003, .8) * .4)) for i, f in enumerate(fs))
    B["veil.in"] = room(chime((1975, 1661, 1318, 988, 740), .9, .06)[::-1] * .8 + filt(N(.9, 280), 3000, 9000) * up(.9) * .15, .35)
    B["veil.out"] = room(chime((740, 988, 1318, 1661, 1975), .9, .05) * .8, .35)
    B["veil.strike"] = room(mixd(.7, (0, burst(.2, 281, 2500, 1e5, .002, .06)), (0, bell(2637, .6, 2.76) * .4), (.01, hit(240, .2) * .8), (.03, bell(3520, .5, 1.41) * .3)), .35)
    B["veil.decoy"] = room(chime((988, 1480, 988, 1480), .7, .07) + mixd(.7, (.02, osc(lambda t: 500 + 200 * np.sin(t * 40), .5) * env(.5, .02, .2) * .2)), .3)
    # Sonic Scream: a throat made of saws
    voice = lambda d, f, wob=9: filt(sat(osc(lambda t: f * (1 + .035 * np.sin(t * wob * 6.28) + .02 * np.sin(t * 171)), d, "saw", fm=1.6, fmr=1.01) + osc(f * 1.505, d, "saw", fm=1) * .6, 2), 500, 5200)
    B["sonic.shout"] = room(mixd(.7, (0, voice(.55, 460) * env(.55, .015, .25)), (0, hit(130, .3)), (.02, filt(N(.4, 285), 800, 4500) * env(.4, .01, .15) * .5)), .4)
    B["sonic.scream"] = loop(voice(1.12, 620, 12) * .7 + filt(N(1.12, 286), 1500, 6000) * .3 + osc(64, 1.12, "saw") * .3)
    B["sonic.breath"] = filt(N(.6, 287), 500, 3600) * up(.6, 1.4) * env(.6, .02, 9)
    B["sonic.ping"] = room(mixd(1.4, (0, osc(1244, 1.2, "sin", fm=.3) * env(1.2, .002, .4) * .7)), .8, 1.1)
    B["sonic.echo"] = room(mixd(.6, (0, osc(1661, .5) * env(.5, .004, .15) * .4)), .7, .7)
    # Force Field: plucked glass plates
    plate = lambda f, d: osc(f, d, "sin", fm=2.2, fmr=1.41) * env(d, .001, d * .35)
    B["ward.form"] = room(sum(mixd(.9, (i * .05, plate(f, .7) * .3)) for i, f in enumerate((392, 523, 659, 784, 1046, 1318))), .3)
    B["ward.hit"] = room(mixd(.6, (0, plate(880, .5) * .5), (0, plate(1318, .4) * .3), (0, hit(200, .2) * .8), (0, burst(.05, 290, 2500, 1e5) * .5)), .3)
    B["ward.hum"] = loop(osc(196, 1.62, "sin", fm=.8, fmr=1.5) * .35 + osc(294, 1.62, "sin", fm=.5) * .25 * trem(1.62, 5, .4))
    B["ward.break"] = room(mixd(1.1, (0, hit(140, .4)), (0, burst(.1, 291, 1800, 1e5)), *[(.02 + i * .03, plate(900 + (i * 371) % 1900, .4) * .3 * (1 - i * .06)) for i in range(13)]), .35)
    # Energy Blast: a chest-deep fusion bloom
    B["nova.palm"] = mixd(.5, (0, osc(glide(190, 760, 14), .3, "saw", fm=1.6) * env(.3, .004, .12) * .5), (0, hit(150, .22)), (.01, burst(.3, 300, 400, 3000) * .5))
    B["nova.pop"] = room(sat(mixd(.7, (0, hit(120, .5)), (0, burst(.4, 301, 180, 3500))), 2), .25)
    B["nova.charge"] = loop(sat(osc(lambda t: 98 + 5 * np.sin(t * 28), 1.12, "saw", fm=1.4, fmr=.5) * .5 + osc(294, 1.12, "sin", fm=2, fmr=1.5) * .3 * trem(1.12, 8, .5) + filt(N(1.12, 302), 900, 4000) * .2, 1.6))
    B["nova.burst"] = room(sat(mixd(2.4, (0, osc(glide(150, 22, 5), 1.8) * env(1.8, .002, .9)), (0, burst(.2, 303, 800, 1e5)), (0, burst(1.6, 304, 80, 2600, .01, .6)), (.05, osc(glide(1600, 120, 4), 1, "saw", fm=1) * env(1, .01, .35) * .25)), 2.6), .5, .9)
    B["nova.dazzle"] = room(mixd(1, (0, osc(lambda t: 2400 + 300 * np.sin(t * 60), .8, "sin", fm=.6) * env(.8, .002, .3) * .5), (0, burst(.5, 305, 3000, 1e5)), (0, hit(160, .2) * .6)), .4)
    # Metal Skin: anvils
    clang = lambda f, d: sum(osc(f * m, d, "sin", fm=.7, fmr=1.41) * env(d, .0008, d * .4 / (1 + i * .4)) * a for i, (m, a) in enumerate(((1, .5), (1.51, .35), (2.31, .3), (3.42, .2), (4.9, .12))))
    B["steel.clang"] = room(mixd(.9, (0, clang(310, .8)), (0, hit(150, .24) * .9), (0, burst(.05, 310, 1500, 1e5) * .6)), .25)
    B["steel.lock"] = room(mixd(.8, *[(i * .07, clang(420 + (i * 137) % 300, .3) * .5) for i in range(6)], (.42, hit(120, .3))), .2)
    B["steel.step"] = mixd(.35, (0, clang(190, .3) * .5), (0, hit(95, .24)))
    B["steel.charge"] = mixd(.8, (0, filt(N(.8, 311), 200, 1800) * up(.8) * .5), (.0, osc(glide(70, 150, 2), .8, "saw", fm=.8) * env(.8, .1, .5) * .3), (.02, clang(240, .5) * .5))
    B["steel.shed"] = mixd(.8, *[(i * .06, clang(620 + (i * 211) % 500, .3) * .3) for i in range(9)])
    B["steel.clap"] = room(sat(mixd(1.3, (0, clang(140, 1.2)), (0, clang(217, 1) * .7), (0, hit(70, .6)), (0, burst(.1, 312, 900, 1e5))), 1.8), .5, .9)
    # Healing: warm fifths and breath
    B["mend.beat"] = room(mixd(.9, (0, bell(523, .8, 2) * .4), (.1, bell(784, .7, 2) * .35)), .4)
    B["mend.draw"] = loop(osc(261.6, 1.62, "tri") * .2 * trem(1.62, 3) + osc(392, 1.62, "sin", fm=.4) * .25 * trem(1.62, 5) + filt(N(1.62, 320), 2000, 6000) * .08)
    B["mend.rise"] = room(sum(mixd(1.3, (i * .11, bell(f, 1, 2, .02, .5) * .3)) for i, f in enumerate((392, 523, 659, 784, 1046))), .45, .7)
    B["mend.bloom"] = room(sum(mixd(2, (i * .06, bell(f, 1.6, 2, .05, .6) * .26)) for i, f in enumerate((196, 392, 494, 587, 784, 988))) + mixd(2, (0, filt(N(1.6, 321), 1500, 7000) * env(1.6, .3, .6) * .12)), .5, .9)
    # Phasing: a radio between stations
    B["phase.dash"] = mixd(.5, (0, osc(lambda t: 900 + 700 * np.sin(t * 70) * np.exp(-t * 5), .45, "sq", fm=.6) * env(.45, .003, .2) * .25), (0, filt(N(.4, 330), 800, 5000) * env(.4, .02, .16) * (np.sin(t_(.4) * 420) > 0) * .7))
    B["phase.hum"] = loop(filt(N(1.62, 331), 1200, 2400) * (np.sin(t_(1.62) * 188) > .2) * .35 + osc(lambda t: 311 + 6 * np.sin(t * 23), 1.62, "sq") * .12)
    B["phase.shift"] = room(mixd(.6, (0, osc(glide(1500, 160, 8), .5, "sq", fm=1.2) * env(.5, .004, .2) * .3), (.02, filt(N(.4, 332), 600, 4000) * (np.sin(t_(.4) * 300) > 0) * env(.4, .01, .2) * .6)), .3)
    B["phase.touch"] = mixd(.45, (0, hit(210, .2)), (.01, osc(lambda t: 1200 * np.exp(-6 * t) + 90 * np.sign(np.sin(t * 260)), .4, "sq") * env(.4, .002, .16) * .3))
    # Shapeshifting: wet cloth and bone
    wet = lambda d, k, f: filt(N(d, k), 200, 1500) * np.clip(filt(N(d, k + 1), 0, f) * f * .5, 0, 1.4)
    B["morph.boil"] = room(mixd(.9, (0, wet(.8, 340, 26) * env(.8, .05, .5)), (0, osc(lambda t: 130 + 60 * np.sin(t * 31), .7, "tri", fm=1.5) * env(.7, .05, .3) * .4)), .2)
    B["morph.lash"] = mixd(.45, (0, burst(.3, 342, 700, 5200, .03, .09)), (.05, hit(230, .16)), (.02, osc(glide(900, 200, 14), .25, "tri") * env(.25, .01, .1) * .3))
    B["morph.claw"] = mixd(.4, *[(i * .03, burst(.12, 343 + i, 1600, 7000, .008, .04) * .7) for i in range(3)], (.05, hit(170, .2)))
    B["morph.roar"] = room(sat(filt(osc(lambda t: (150 - 50 * t) * (1 + .1 * np.sin(t * 60)), 1.4, "saw", fm=2.4, fmr=.5) * env(1.4, .06, .7, .35), 70, 1900) + filt(N(1.4, 346), 300, 2400) * env(1.4, .08, .5, .2) * .5, 2.6), .4, .8)
    # Super Senses: the world turned down, one pulse turned up
    B["sense.beat"] = sat(mixd(.8, (0, hit(70, .24, 2)), (.2, hit(62, .22, 2) * .7), (0, osc(2093, .7) * env(.7, .01, .25) * .05)), 1.8)
    B["sense.focus"] = room(mixd(1.1, (0, filt(N(1, 350), 200, 6000) * (1 - up(1, .5)) * .5), (.1, osc(glide(400, 1568, 3), .9, "sin") * env(.9, .3, .4) * .3), (.5, hit(70, .3))), .4)
    B["sense.strike"] = mixd(.35, (0, burst(.05, 351, 2500, 1e5)), (.01, hit(280, .16)), (0, bell(3136, .3, 1.41) * .25))
    # Gravity: everything falls down a well
    B["grav.form"] = room(sat(mixd(1.1, (0, osc(glide(300, 34, 3), 1, "saw", fm=1.2, fmr=.5) * env(1, .05, .6) * .5), (0, filt(N(1, 360), 60, 700)[::-1] * up(1) * 1.2)), 1.8), .4)
    B["grav.pull"] = loop(sat(osc(lambda t: 41 + 3 * np.sin(t * 9), 1.62, "saw", fm=1.6, fmr=.5) * .6 + filt(N(1.62, 361), 40, 360) * trem(1.62, 5, .5) * 1.1, 1.8))
    B["grav.snap"] = room(sat(mixd(.9, (0, (filt(N(.25, 362), 200, 3000) * up(.25)) * .8), (.24, hit(60, .6)), (.24, burst(.2, 363, 500, 6000))), 2.2), .4)
    B["grav.crush"] = room(sat(mixd(1.4, (0, osc(glide(66, 22, 3), 1.2) * env(1.2, .01, .7)), (0, burst(.8, 364, 50, 900, .01, .4) * 1.4), *[(.1 + i * .09, burst(.08, 365 + i, 700, 4200) * .4) for i in range(7)]), 2.4), .4)
    # Duplication: every sound plays twice, a hair apart
    twin = lambda x, off=.045, k=1.08: mixd(len(x) / SR + off, (0, x * .8), (off, x * .6))
    B["twin.focus"] = twin(room(mixd(.5, (0, osc(740, .4, "tri") * env(.4, .01, .2) * .5)), .3), .09)
    B["twin.split"] = twin(mixd(.45, (0, osc(glide(300, 1200, 9), .35, "tri", fm=1) * env(.35, .005, .15) * .6), (0, burst(.2, 370, 900, 6000) * .6)), .06)
    B["twin.pop"] = twin(mixd(.3, (0, osc(glide(700, 1500, 30), .12) * env(.12, .001, .05) * .8), (.01, burst(.16, 371, 1500, 7000) * .5)), .05)
    B["twin.hit"] = twin(mixd(.3, (0, hit(210, .18)), (0, burst(.07, 372, 700, 5000))), .055)
    B["twin.swap"] = twin(mixd(.35, (0, osc(glide(1400, 500, 12), .15, "tri") * env(.15, .002, .08) * .6), (.12, osc(glide(500, 1400, 12), .15, "tri") * env(.15, .002, .08) * .6)), .04)
    # Ice: brittle, high, with cold air behind it
    ice = lambda n, k, d: mixd(d, *[(float(rng((k, i)).uniform(0, d * .5)), osc(float(rng((k, i, 1)).uniform(2200, 5200)), .14, "sin", fm=1.4, fmr=1.41) * env(.14, .0006, .04) * .4) for i in range(n)])
    B["frost.throw"] = mixd(.5, (0, burst(.35, 380, 1800, 8000, .02, .14) * .7), (0, ice(6, "ft", .4)))
    B["frost.form"] = room(ice(16, "ff", .8) + mixd(.8, (0, burst(.7, 381, 900, 5000, .1, .3) * .5)), .3)
    B["frost.stream"] = loop(filt(N(1.62, 382), 1400, 9000) * trem(1.62, 6, .2) * .8 + filt(N(1.62, 383), 200, 700) * .4 + ice(10, "fs", 1.62) * .5)
    B["frost.freeze"] = room(mixd(.9, *[(i * .035, burst(.06, 384 + i, 1500, 1e5, .0006, .02) * .8) for i in range(9)], (.3, bell(1760, .5, 1.41) * .3)), .3)
    B["frost.break"] = room(mixd(1, (0, hit(200, .24)), (0, burst(.14, 394, 1800, 1e5)), (0, ice(26, "fb", .9))), .3)
    # Fire: air catching
    B["flame.light"] = mixd(.6, (0, filt(N(.5, 400), 200, 3000) * env(.5, .03, .25)), (0, hit(200, .3) * .6), (.03, burst(.2, 401, 2500, 8000, .01, .06) * .4))
    B["flame.throw"] = mixd(.7, (0, roar(.6, 402, 160, 2200) * env(.6, .04, .26) * 1.2), (0, hit(130, .24) * .6))
    B["flame.boom"] = room(sat(mixd(1.3, (0, osc(glide(105, 30, 8), .9) * env(.9, .001, .45)), (0, roar(1.2, 404, 80, 2600) * env(1.2, .008, .45) * 1.3)), 2.2), .3)
    B["flame.stream"] = loop(sat(roar(1.62, 406, 70, 1600) * 1.2 + filt(N(1.62, 408), 1800, 6000) * .25, 1.8))
    B["flame.out"] = mixd(.8, (0, filt(N(.7, 409), 900, 7000) * env(.7, .02, .3) * .7), (0, osc(glide(180, 60, 6), .4) * env(.4, .01, .2) * .5))
    # Teleport: paper torn, then a cork
    rip = lambda d, k: filt(N(d, k), 900, 7500) * (.4 + np.clip(filt(N(d, k + 1), 0, 70) * 22, 0, 1.4))
    B["rift.aim"] = loop(osc(lambda t: 523 + 14 * np.sin(t * 27), 1.12, "sin", fm=1.6, fmr=2.5) * .3 + filt(N(1.12, 420), 2500, 7000) * .12)
    B["rift.in"] = room(mixd(.6, (0, rip(.2, 421) * env(.2, .004, .14)), (.12, osc(glide(1400, 130, 13), .4, "tri", fm=1) * env(.4, .004, .16) * .6)), .3)
    B["rift.out"] = room(mixd(.6, (0, osc(glide(130, 1000, 15), .16, "tri", fm=1) * env(.16, .01, .1) * .6), (.12, hit(240, .2)), (.12, rip(.2, 423) * env(.2, .002, .1) * .7)), .3)
    B["rift.cut"] = room(mixd(.8, (0, rip(.45, 425) * env(.45, .003, .25)), (.02, bell(1865, .6, 1.41) * .3), (.04, hit(170, .24))), .35)
    # bare hands
    B["combat.swing"] = filt(N(.22, 430), 400, 3400) * np.exp(-((t_(.22) - .07) / .04) ** 2)
    B["combat.hit"] = mixd(.26, (0, hit(200, .16)), (0, burst(.06, 431, 700, 5000)))
    B["combat.heavy"] = room(mixd(.55, (0, hit(120, .4)), (0, burst(.14, 432, 400, 4200))), .2)
    B["combat.block"] = mixd(.3, (0, hit(260, .14)), (0, burst(.1, 433, 1200, 5000) * .6), (0, osc(620, .2, "tri", fm=1.4, fmr=1.41) * env(.2, .001, .07) * .4))
    B["combat.counter"] = room(mixd(.6, (0, bell(1568, .5, 1.41) * .5), (.05, hit(140, .3)), (.05, burst(.1, 434, 800, 6000))), .25)
    B["combat.dodge"] = filt(N(.32, 435), 500, 4600) * np.exp(-((t_(.32) - .1) / .07) ** 2)
    # reveals, one per rarity, and the serum misfiring
    fan = lambda fs, d, st: room(sum(mixd(d, (i * st, (osc(f, d - i * st, "saw", fm=.5) * env(d - i * st, .01, d * .4) * .2 + bell(f * 2, d - i * st, 2) * .15))) for i, f in enumerate(fs)), .5, .8)
    B["reveal.common"] = fan((392, 494, 587), 1.2, .1); B["reveal.rare"] = fan((392, 494, 587, 784), 1.5, .1)
    B["reveal.epic"] = fan((311, 392, 466, 622, 784), 2, .11); B["reveal.legendary"] = fan((293.7, 370, 440, 587.3, 740, 880, 1174.7), 2.8, .12) + mixd(len(fan((293.7, 370, 440, 587.3, 740, 880, 1174.7), 2.8, .12)) / SR, (0, hit(60, 1) * .6))
    B["sap.surge"] = room(sat(mixd(.9, (0, osc(lambda t: 180 + 120 * np.sin(t * 43), .7, "saw", fm=1.5) * env(.7, .01, .3) * .5), (0, hit(90, .4))), 2), .3)
    B["sap.tick"] = mixd(.12, (0, osc(1400, .08) * env(.08, .001, .03) * .6))
    # emergencies and the crowd
    B["city.fire"] = loop(roar(2.12, 440, 60, 1300) * 1.1 + mixd(2.12, *[(float(rng(("cf", i)).uniform(0, 1.9)), burst(.05, 442 + i, 1200, 6000) * .8) for i in range(12)]))
    B["city.hose"] = loop(filt(N(1.62, 460), 700, 7000) * .7 + filt(N(1.62, 461), 120, 500) * .4)
    crowd = lambda n, d, lo, hi, k, sh: sum(mixd(d, (float(rng((k, i)).uniform(0, d * .3)), filt(osc(lambda t, f=float(rng((k, i, 1)).uniform(lo, hi)): f * (1 + sh * np.sin(t * 7 + f)), d * .6, "saw", fm=.8), 350, 2600) * env(d * .6, .08, d * .3) * .2)) for i in range(n))
    B["city.cheer"] = room(crowd(14, 1.8, 190, 430, "ch", .12) + mixd(1.8, *[(float(rng(("cl", i)).uniform(0, 1.5)), burst(.04, 470 + i, 900, 4500) * .3) for i in range(34)]), .3)
    B["city.panic"] = room(crowd(9, 1.2, 380, 760, "pn", .2), .35)
    B["city.glass"] = room(mixd(.9, (0, burst(.1, 510, 1800, 1e5)), *[(float(rng(("gl", i)).uniform(0, .5)), osc(float(rng(("gl", i, 1)).uniform(2400, 6000)), .15, "sin", fm=1, fmr=1.41) * env(.15, .0006, .04) * .4) for i in range(22)]), .3)
    B["hero.arrive"] = room(mixd(1.3, (0, hit(90, .5)), *[(.04 + i * .09, (osc(f, .8, "saw", fm=.5) * env(.8, .01, .35) * .25)) for i, f in enumerate((293.7, 440, 587.3))]), .4)
    B["story.sting"] = room(sat(mixd(2, (0, osc(glide(80, 40, 2), 1.6) * env(1.6, .003, .9)), (0, sum(osc(f, 1.8, "saw", fm=.4) * env(1.8, .02, .9) * .14 for f in (146.8, 174.6, 220, 293.7)))), 1.6), .6, 1)
    return B
