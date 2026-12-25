"""Animation set. Times in seconds. Negative x swings a limb forward. Every action has anticipation, hit and recovery."""
from .core import *
OUT = {}
def K(d, smooth=True):
    if not isinstance(d, dict): return d
    r = {}
    for t, v in d.items():
        hard = isinstance(v, tuple); v = list(v)
        r[f"{t:.4g}" if "." in f"{t:.4g}" else f"{t:.1f}"] = v if hard or not smooth else {"post": v, "lerp_mode": "catmullrom"}
    return r
def A(name, length=None, loop=False, **bones):
    """bone=rotation, bone=(rotation, position) or bone=(rotation, position, scale)."""
    b = {}
    for n, v in bones.items():
        v = v if isinstance(v, tuple) else (v,); e = {}
        for key, val in zip(("rotation", "position", "scale"), v):
            if val is not None: e[key] = K(val)
        b[n] = e
    a = {"bones": b}
    if length: a["animation_length"] = length
    if loop: a["loop"] = loop
    OUT[f"animation.{NS}.{name}"] = a
S = lambda f, a, ph=0, o=0: f"{o} + math.sin(query.anim_time * {f} + {ph}) * {a}"
G = lambda a, ph=0, o=0, f=38.17: f"{o} + math.cos(query.modified_distance_moved * {f} + {ph}) * {a} * math.clamp(query.modified_move_speed, 0, 1)"
Z = [0, 0, 0]

def player():
    # --- saps ---
    A("player.inject", 3.4, leftArm={0: Z, .35: [-62, 0, -14], .9: [-78, 6, -18], 1.5: [-78, 4, -18], 1.62: [-86, 0, -22], 2.3: [-70, 0, -10], 3.4: Z},
      rightArm={0: Z, .3: [-118, 0, 22], .62: [-126, 0, 26], .8: [-104, -46, 8], 1.36: [-112, -54, 4], 1.5: [-70, -62, 0], 2.05: [-70, -62, 0], 2.4: [-24, 10, 16], 3.4: Z},
      head={0: Z, .4: [12, -12, 0], .7: [-14, 14, 0], 1.0: [24, -22, 0], 1.5: [28, -24, 0], 1.62: [-22, 0, 6], 2.2: [18, 0, -4], 2.6: [-10, 0, 0], 3.4: Z},
      body={0: Z, 1.5: [6, 0, 0], 1.64: [-10, 0, 0], 2.3: [14, 0, 0], 3.4: Z}, root=(None, {0: Z, 1.6: Z, 1.72: [.5, 0, 0], 1.8: [-.5, 0, 0], 1.9: [.4, 0, 0], 2.0: Z}))
    A("player.awaken", 3.2, root=(None, {0: Z, .5: [0, -2, 0], 1.1: [0, 3, 0], 1.7: [0, 7, 0], 2.3: [0, 7.6, 0], 2.55: [0, 0, 0], 2.7: [0, -1.4, 0], 3.2: Z}),
      body={0: Z, .5: [26, 0, 0], 1.2: [-8, 0, 0], 2.3: [-14, 0, 0], 2.6: [20, 0, 0], 3.2: Z}, head={0: Z, .5: [34, 0, 0], 1.2: [-26, 0, 0], 2.3: [-38, 0, 0], 2.6: [22, 0, 0], 3.2: Z},
      rightArm={0: Z, .5: [-48, 0, -34], 1.2: [-12, 0, 74], 2.3: [16, 0, 92], 2.6: [-20, 0, 26], 3.2: Z}, leftArm={0: Z, .5: [-48, 0, 34], 1.2: [-12, 0, -74], 2.3: [16, 0, -92], 2.6: [-20, 0, -26], 3.2: Z},
      rightLeg={0: Z, .5: [-26, 0, 0], 1.2: [6, 0, 5], 2.3: [16, 0, 8], 2.6: [-30, 0, 0], 3.2: Z}, leftLeg={0: Z, .5: [14, 0, 0], 1.2: [2, 0, -5], 2.3: [6, 0, -8], 2.6: [22, 0, 0], 3.2: Z})
    A("player.wilt", 1.9, body={0: Z, .5: [16, 0, 4], 1.2: [34, 0, -4], 1.9: Z}, head={0: Z, .5: [26, 10, 0], 1.2: [46, -8, 0], 1.9: Z}, rightArm={0: Z, .7: [-34, 0, 10], 1.3: [-52, 0, 4], 1.9: Z}, leftArm={0: Z, .7: [10, 0, -8], 1.3: [-46, 0, -4], 1.9: Z}, rightLeg={0: Z, 1.2: [-34, 0, 0], 1.9: Z}, leftLeg={0: Z, 1.2: [24, 0, 0], 1.9: Z}, root=(None, {0: Z, 1.2: [0, -3, 0], 1.9: Z}))
    # --- Kiln: both palms work a bellows, then pour ---
    A("player.kiln_charge", .8, True, rightArm=[S(450, 5, 0, -44), S(450, 6, 90, -34), 8], leftArm=[S(450, 5, 0, -44), S(450, -6, 90, 34), -8], body=[S(450, 1.5, 0, 9), 0, 0], head=[-6, 0, 0], rightLeg=[8, 0, 4], leftLeg=[-14, 0, -4], root=(None, [0, -1, 0]))
    A("player.kiln_beam", .4, True, rightArm=["query.target_x_rotation - 88 + math.random(-1.5, 1.5)", -14, 0], leftArm=["query.target_x_rotation - 88 + math.random(-1.5, 1.5)", 14, 0], body=[S(900, 1, 0, -7), 0, 0], rightLeg=[26, 0, 6], leftLeg=[-24, 0, -6], root=(None, [0, -1.6, S(1800, .25, 0, .8)]))
    A("player.kiln_vent", 1.1, rightArm={0: [-88, -14, 0], .14: [42, 0, 38], .7: [30, 0, 30], 1.1: Z}, leftArm={0: [-88, 14, 0], .14: [42, 0, -38], .7: [30, 0, -30], 1.1: Z}, body={0: [-7, 0, 0], .16: [24, 0, 0], .7: [15, 0, 0], 1.1: Z}, head={0: Z, .16: [30, 0, 0], .5: [-24, 0, 0], 1.1: Z})
    # --- Express: starting blocks, knife run, heel brake ---
    A("player.express_set", .25, "hold_on_last_frame", body={0: Z, .16: [52, 0, 0], .25: [60, 0, 0]}, rightArm={0: Z, .25: [-30, 0, 6]}, leftArm={0: Z, .25: [62, 0, -8]}, rightLeg={0: Z, .25: [-62, 0, 0]}, leftLeg={0: Z, .25: [46, 0, 0]}, head={0: Z, .25: [-34, 0, 0]}, root=(None, {0: Z, .25: [0, -4, 2]}))
    A("player.express_dash", .35, body={0: [60, 0, 0], .06: [38, 0, 0], .35: [30, 0, 0]}, rightArm={0: [-30, 0, 6], .07: [70, 0, 14], .35: [58, 0, 12]}, leftArm={0: [62, 0, -8], .07: [74, 0, -14], .35: [58, 0, -12]}, rightLeg={0: [-62, 0, 0], .06: [54, 0, 0], .16: [-60, 0, 0], .26: [54, 0, 0], .35: [-30, 0, 0]}, leftLeg={0: [46, 0, 0], .06: [-62, 0, 0], .16: [54, 0, 0], .26: [-60, 0, 0], .35: [30, 0, 0]}, head={0: [-34, 0, 0], .35: [-20, 0, 0]})
    A("player.express_brake", .55, body={0: [30, 0, 0], .1: [-26, 24, 0], .32: [-16, 16, 0], .55: Z}, rightArm={0: [58, 0, 12], .1: [-40, 0, 66], .55: Z}, leftArm={0: [58, 0, -12], .1: [-24, 0, -74], .55: Z}, rightLeg={0: Z, .1: [-48, 0, 8], .34: [-34, 0, 6], .55: Z}, leftLeg={0: Z, .1: [22, 0, -8], .55: Z}, root=(None, {0: Z, .1: [0, -2.4, 1.5], .55: Z}))
    # --- Mooring: a deckhand on a line ---
    A("player.mooring_catch", .45, rightArm={0: Z, .1: [34, 0, 24], .2: [-98, 0, 0], .45: [-74, -10, 0]}, leftArm={0: Z, .2: [-40, 20, 0], .45: [-60, 26, 0]}, body={0: Z, .1: [0, 26, 0], .2: [6, -20, 0], .45: [-6, 0, 0]}, rightLeg={0: Z, .2: [-20, 0, 0], .45: [16, 0, 0]}, leftLeg={0: Z, .2: [22, 0, 0], .45: [-16, 0, 0]})
    A("player.mooring_hold", 1.6, True, rightArm=["query.target_x_rotation - " + str(70) + " + math.sin(query.anim_time * 225) * 4", S(225, 5, 60, -12), 0], leftArm=["query.target_x_rotation - 48 + math.sin(query.anim_time * 225 + 90) * 6", 28, 0], body=[-7, S(225, 3), 0], rightLeg=[18, 0, 4], leftLeg=[-18, 0, -4], root=(None, [0, S(225, .3, 0, -.9), 0]))
    A("player.mooring_throw", .55, body={0: [-7, 0, 0], .13: [-10, 48, 0], .24: [16, -42, 0], .55: Z}, rightArm={0: [-70, -12, 0], .13: [-86, 64, 0], .24: [-92, -36, 0], .36: [-60, -44, 0], .55: Z}, leftArm={0: [-48, 28, 0], .13: [-70, 60, 0], .24: [-50, -10, 0], .55: Z}, rightLeg={0: [18, 0, 0], .24: [-28, 0, 0], .55: Z}, leftLeg={0: [-18, 0, 0], .24: [26, 0, 0], .55: Z})
    A("player.mooring_slam", .6, rightArm={0: [-70, -12, 0], .18: [-176, 0, 8], .28: [-30, 0, 0], .42: [-24, 0, 0], .6: Z}, leftArm={0: [-48, 28, 0], .18: [-170, 0, -8], .28: [-30, 0, 0], .42: [-24, 0, 0], .6: Z}, body={0: Z, .18: [-18, 0, 0], .28: [38, 0, 0], .42: [30, 0, 0], .6: Z}, root=(None, {0: Z, .18: [0, 1.6, 0], .28: [0, -2.4, 0], .6: Z}))
    # --- Circuit: precise, fingertip, then a clap that closes the loop ---
    A("player.circuit_tag", .32, rightArm={0: Z, .07: [-40, 34, 30], .13: [-96, -8, 0], .2: [-92, -6, 0], .32: Z}, body={0: Z, .07: [0, 14, 0], .13: [0, -16, 0], .32: Z}, head={0: Z, .13: [4, 8, 0], .32: Z})
    A("player.circuit_charge", 1.0, True, rightArm=[S(360, 3, 0, -78), 0, "58 + math.random(-3, 3)"], leftArm=[S(360, 3, 90, -78), 0, "-58 + math.random(-3, 3)"], head=[S(360, 2, 0, -8), 0, 0], body=[-4, 0, 0], root=(None, [0, S(360, .4, 0, .6), 0]))
    A("player.circuit_close", .7, rightArm={0: [-78, 0, 58], .08: [-70, 0, 78], .15: [-90, -34, 0], .4: [-86, -30, 0], .7: Z}, leftArm={0: [-78, 0, -58], .08: [-70, 0, -78], .15: [-90, 34, 0], .4: [-86, 30, 0], .7: Z}, body={0: [-4, 0, 0], .08: [-14, 0, 0], .15: [14, 0, 0], .7: Z}, head={0: Z, .15: [18, 0, 0], .3: [-12, 0, 0], .7: Z})
    # --- Piledriver: weight, hips, follow-through ---
    A("player.pile_jab_r", .3, rightArm={0: Z, .06: [38, 0, 16], .12: [-94, -14, 0], .18: [-90, -12, 0], .3: Z}, leftArm={0: Z, .12: [-52, 30, 0], .3: Z}, body={0: Z, .06: [0, 26, 0], .12: [6, -34, 0], .3: Z}, rightLeg={0: Z, .12: [20, 0, 0], .3: Z}, leftLeg={0: Z, .12: [-22, 0, 0], .3: Z})
    A("player.pile_jab_l", .3, leftArm={0: Z, .06: [38, 0, -16], .12: [-94, 14, 0], .18: [-90, 12, 0], .3: Z}, rightArm={0: Z, .12: [-52, -30, 0], .3: Z}, body={0: Z, .06: [0, -26, 0], .12: [6, 34, 0], .3: Z}, leftLeg={0: Z, .12: [20, 0, 0], .3: Z}, rightLeg={0: Z, .12: [-22, 0, 0], .3: Z})
    A("player.pile_hook", .62, rightArm={0: Z, .2: [52, 0, 48], .29: [-112, -40, 0], .4: [-138, -56, 0], .62: Z}, leftArm={0: Z, .2: [-60, 0, -10], .29: [26, 0, -26], .62: Z}, body={0: Z, .2: [18, 52, 0], .29: [-8, -52, 0], .4: [-12, -58, 0], .62: Z}, root=(None, {0: Z, .2: [0, -3, 0], .29: [0, 1.6, -2], .62: Z}), rightLeg={0: Z, .2: [-18, 0, 6], .29: [30, 0, 0], .62: Z}, leftLeg={0: Z, .2: [-30, 0, -6], .29: [-18, 0, 0], .62: Z})
    A("player.pile_crouch", .5, True, body=[S(1440, .8, 0, 34), 0, 0], head=[-28, 0, 0], rightArm=[44, 0, 18], leftArm=[44, 0, -18], rightLeg=[-46, 0, 10], leftLeg=[-46, 0, -10], root=(None, [S(2880, .18), -4, 2]))
    A("player.pile_leap", .5, "hold_on_last_frame", body={0: [34, 0, 0], .1: [-12, 0, 0], .5: [10, 0, 0]}, rightArm={0: [44, 0, 18], .1: [-172, 0, 10], .5: [-160, 0, 14]}, leftArm={0: [44, 0, -18], .1: [20, 0, -22], .5: [30, 0, -34]}, rightLeg={0: [-46, 0, 10], .1: [22, 0, 0], .5: [-56, 0, 0]}, leftLeg={0: [-46, 0, -10], .1: [30, 0, 0], .5: [24, 0, 0]})
    A("player.pile_slam", .8, body={0: [10, 0, 0], .06: [58, 0, 0], .34: [54, 0, 0], .8: Z}, rightArm={0: [-160, 0, 0], .06: [-72, 0, 0], .34: [-70, 0, 0], .8: Z}, leftArm={0: [30, 0, -34], .06: [36, 0, -62], .34: [32, 0, -54], .8: Z}, rightLeg={0: Z, .06: [36, 0, 0], .34: [34, 0, 0], .8: Z}, leftLeg={0: Z, .06: [-78, 0, 0], .34: [-74, 0, 0], .8: Z}, root=(None, {0: Z, .06: [0, -6, 0], .34: [0, -5.6, 0], .8: Z}), head={0: Z, .06: [-20, 0, 0], .5: [-44, 0, 0], .8: Z})

def people():
    A("npc.look", None, True, head=["query.target_x_rotation", "query.target_y_rotation", 0])
    A("npc.idle", 4, True, body=[S(90, 1), S(45, 2.5), 0], rightArm=[S(90, 2), 0, S(90, 1.2, 0, 3)], leftArm=[S(90, 2, 60), 0, S(90, -1.2, 0, -3)], rightForearm=[-8, 0, 0], leftForearm=[-8, 0, 0], hips=(None, [S(45, .35), 0, 0]))
    A("npc.walk", None, True, rightLeg=[G(34), 0, 0], leftLeg=[G(34, 180), 0, 0], rightShin=[G(-22, 70, 22), 0, 0], leftShin=[G(-22, 250, 22), 0, 0], rightArm=[G(26, 180), 0, 4], leftArm=[G(26), 0, -4], rightForearm=[-16, 0, 0], leftForearm=[-16, 0, 0], body=[3, G(5, 90), 0], hips=(None, [0, G(.5, 0, 0, 76.34), 0]))
    A("npc.run", None, True, rightLeg=[G(56, 0, -8), 0, 0], leftLeg=[G(56, 180, -8), 0, 0], rightShin=[G(-42, 60, 44), 0, 0], leftShin=[G(-42, 240, 44), 0, 0], rightArm=[G(58, 180), 0, 8], leftArm=[G(58), 0, -8], rightForearm=[-82, 0, 0], leftForearm=[-82, 0, 0], body=[14, G(9, 90), 0], hips=(None, [0, G(1.1, 0, .5, 76.34), 0]))
    A("npc.talk", 2.4, True, rightArm={0: [-24, 0, 8], .5: [-52, 14, 12], 1.0: [-34, -8, 6], 1.6: [-58, 20, 16], 2.4: [-24, 0, 8]}, rightForearm={0: [-46, 0, 0], .5: [-70, 0, 0], 1.0: [-40, 0, 0], 1.6: [-64, 0, 0], 2.4: [-46, 0, 0]}, leftArm=[S(150, 5, 0, -10), 0, -6], leftForearm=[-28, 0, 0], body=[2, S(150, 4), 0], head=[S(300, 3), S(150, 3), 0])
    A("npc.cower", .5, True, hips=(None, ["math.random(-.12, .12)", -5, 1]), body=[38, 0, 0], head=[24, 0, "math.random(-1.5, 1.5)"], rightArm=[-138, 24, 0], leftArm=[-138, -24, 0], rightForearm=[-64, 0, 0], leftForearm=[-64, 0, 0], rightLeg=[-62, 0, 6], leftLeg=[-62, 0, -6], rightShin=[82, 0, 0], leftShin=[82, 0, 0])
    A("npc.flee", None, True, rightLeg=[G(60, 0, -8, 44), 0, 0], leftLeg=[G(60, 180, -8, 44), 0, 0], rightShin=[G(-42, 60, 44, 44), 0, 0], leftShin=[G(-42, 240, 44, 44), 0, 0], rightArm=[S(720, 16, 0, -150), 0, 22], leftArm=[S(720, 16, 120, -150), 0, -22], rightForearm=[-24, 0, 0], leftForearm=[-24, 0, 0], body=[8, G(12, 90, 0, 44), 0])
    A("npc.down", 3, True, hips=([0, 0, 0], [0, -10, 3]), body=[S(120, 2, 0, -18), 0, 7], head=[S(120, 4, 0, 22), 0, 10], rightArm=[-46, -34, 0], rightForearm=[-52, -20, 0], leftArm=[26, 0, -26], rightLeg=[-84, 14, 0], leftLeg=[-76, -12, 0], leftShin=[34, 0, 0], rightShin=[4, 0, 0])
    A("npc.treat", 1.4, True, hips=(None, [0, -6, 0]), body=[S(514, 3, 0, 30), 0, 0], head=[16, 0, 0], rightArm=[S(514, 12, 0, -62), -14, 0], leftArm=[S(514, 12, 180, -62), 14, 0], rightForearm=[-20, 0, 0], leftForearm=[-20, 0, 0], rightLeg=[-88, 0, 0], rightShin=[88, 0, 0], leftLeg=[-4, 0, 0], leftShin=[94, 0, 0])
    A("npc.arrest", None, True, rightArm=[-84, -4, 0], leftArm=[-78, 22, 0], leftForearm=[-12, 14, 0], body=[4, 8, 0], rightLeg=[14, 0, 5], leftLeg=[-14, 0, -5])
    A("npc.cheer", .8, True, rightArm=[S(450, 14, 0, -164), 0, 10], leftArm=[S(450, 14, 180, -164), 0, -10], hips=(None, [0, "math.abs(math.sin(query.anim_time * 225)) * 2", 0]), head=[-10, 0, 0])
    A("npc.surrender", 2, True, rightArm=[-170, 0, 16], leftArm=[-170, 0, -16], rightForearm=[-40, 30, 0], leftForearm=[-40, -30, 0], hips=(None, [0, -6, 0]), rightLeg=[0, 0, 0], leftLeg=[0, 0, 0], rightShin=[90, 0, 0], leftShin=[90, 0, 0], head=[S(180, 2, 0, 14), 0, 0])
    A("npc.hurt", .35, body={0: Z, .07: [-18, 14, 0], .35: Z}, head={0: Z, .07: [-22, -12, 8], .35: Z}, rightArm={0: Z, .07: [30, 0, 26], .35: Z}, leftArm={0: Z, .07: [22, 0, -30], .35: Z})
    A("npc.punch", .5, rightArm={0: Z, .14: [40, 0, 20], .23: [-96, -10, 0], .5: Z}, rightForearm={0: Z, .14: [-88, 0, 0], .23: [0, 0, 0], .5: Z}, body={0: Z, .14: [0, 28, 0], .23: [8, -30, 0], .5: Z})
    # one working routine per profession, in job order
    A("work.paramedic", 2.6, True, body=[S(138, 2, 0, 10), S(138, 10, 0, 12), 0], leftArm=[-34, 0, -22], leftForearm=[-50, 0, 0], rightArm=[S(276, 12, 0, -40), 34, 0], rightForearm=[-54, 0, 0], head=[24, 18, 0])
    A("work.firefighter", 2, True, rightArm=[S(180, 8, 0, -52), -20, 0], leftArm=[S(180, 8, 40, -66), 26, 0], rightForearm=[-30, 0, 0], leftForearm=[-14, 0, 0], body=[-6, S(180, 14), 0], rightLeg=[18, 0, 5], leftLeg=[-20, 0, -5])
    A("work.police", 5, True, rightArm=[-14, 0, 26], rightForearm=[-70, -40, 0], leftArm=[-14, 0, -26], leftForearm=[-70, 40, 0], head={0: Z, 1: [0, 38, 0], 2.2: [0, 38, 0], 3: [0, -34, 0], 4.2: [0, -34, 0], 5: Z}, body=[-3, 0, 0])
    A("work.reporter", 3, True, rightArm=[S(120, 4, 0, -70), 20, 0], rightForearm=[-74, 0, 0], leftArm={0: [-20, 0, -8], .8: [-70, -30, -20], 1.6: [-30, 0, -8], 3: [-20, 0, -8]}, leftForearm=[-40, 0, 0], head=[S(240, 3), S(120, 9), 0])
    A("work.cook", 1.6, True, rightArm=[S(450, 9, 0, -56), S(450, 14, 90, -4), 0], rightForearm=[-34, 0, 0], leftArm=[-48, 16, 0], leftForearm=[-36, 0, 0], body=[8, S(225, 5), 0], head=[18, S(112.5, 14), 0])
    A("work.courier", 2.8, True, leftArm=[-54, 14, 0], leftForearm=[-62, 0, 0], rightArm={0: [-40, -18, 0], .6: [-52, -26, 0], .8: [-40, -18, 0], 1.4: [-52, -26, 0], 1.6: [-40, -18, 0], 2.8: [-40, -18, 0]}, rightForearm=[-66, 0, 0], head=[26, S(128.6, 8), 0], rightShin=[0, 0, 0])
    A("work.builder", 1.2, True, rightArm={0: [-150, 0, 10], .32: [-160, 0, 12], .44: [-54, 0, 0], .56: [-60, 0, 0], 1.2: [-150, 0, 10]}, rightForearm={0: [-54, 0, 0], .32: [-70, 0, 0], .44: [-8, 0, 0], 1.2: [-54, 0, 0]}, leftArm=[-46, 20, 0], leftForearm=[-20, 0, 0], body={0: [-4, 12, 0], .32: [-8, 16, 0], .44: [20, -10, 0], 1.2: [-4, 12, 0]}, head=[16, 0, 0])
    A("work.clerk", 2.2, True, leftArm=[-50, 24, 0], leftForearm=[-58, 0, 0], rightArm=[S(655, 3, 0, -48), S(330, 5, 0, -22), 0], rightForearm=[-62, 0, 0], head=[S(164, 6, 0, 24), 0, 0])
    # --- Adjusters ---
    A("halyard.idle", 3.2, True, body=[S(112.5, 1.2, 0, -3), 10, 0], rightArm=[8, 0, 14], rightForearm=[-24, 0, 0], leftArm=[-6, 0, -34], leftForearm=[-86, 42, 0], rightLeg=[4, 0, 6], leftLeg=[-8, 10, -8], hips=(None, [.6, 0, 0]))
    A("halyard.walk", None, True, rightLeg=[G(38), 0, 5], leftLeg=[G(38, 180), 0, -5], rightShin=[G(-24, 70, 24), 0, 0], leftShin=[G(-24, 250, 24), 0, 0], rightArm=[G(24, 180), 0, 14], leftArm=[G(24), 0, -14], rightForearm=[-26, 0, 0], leftForearm=[-26, 0, 0], body=[4, G(9, 90), G(4)], hips=(None, [G(.9), G(.6, 0, 0, 76.34), 0]))
    A("halyard.haul", .9, rightArm={0: Z, .2: [-150, 0, 20], .32: [-100, 0, 0], .55: [-10, 0, 24], .9: Z}, rightForearm={0: Z, .2: [-60, 0, 0], .32: Z, .55: [-96, 0, 0], .9: Z}, leftArm={0: Z, .32: [-86, 20, 0], .55: [-30, 0, -10], .9: Z}, body={0: Z, .2: [-14, 34, 0], .32: [12, -24, 0], .55: [-18, 20, 0], .9: Z}, rightLeg={0: Z, .32: [-30, 0, 0], .9: Z}, leftLeg={0: Z, .32: [30, 0, 0], .9: Z})
    A("halyard.swing", 1.2, True, rightArm=[-176, 0, 4], leftArm=[S(300, 14, 0, 10), 0, -40], body=[S(300, 8, 0, 16), 0, 0], rightLeg=[S(300, 14, 60, 24), 0, 0], leftLeg=[S(300, 18, 20, -20), 0, 0], leftShin=[40, 0, 0], rightShin=[20, 0, 0])
    A("tungsten.idle", 5, True, body=[S(72, 1, 0, -4), 0, 0], rightArm=[24, 0, -10], rightForearm=[-40, -52, 0], leftArm=[24, 0, 10], leftForearm=[-40, 52, 0], head=[-6, S(72, 12), 0], coatL=[S(72, 2, 0, 4), 0, 0], coatR=[S(72, 2, 40, 4), 0, 0])
    A("tungsten.glide", None, True, root=(None, [0, S(110, 1.4, 0, 3), 0]), body=[20, 0, 0], head=[-14, 0, 0], rightArm=[34, 0, 20], leftArm=[34, 0, -20], rightForearm=[-12, 0, 0], leftForearm=[-12, 0, 0], rightLeg=[22, 0, 3], leftLeg=[30, 0, -3], rightShin=[16, 0, 0], leftShin=[24, 0, 0], coatL=[S(420, 8, 0, 44), 0, -10], coatR=[S(420, 8, 70, 44), 0, 10])
    A("tungsten.arc", .8, rightArm={0: Z, .16: [-60, 60, 40], .26: [-94, -6, 0], .5: [-92, -4, 0], .8: Z}, leftArm={0: Z, .16: [-30, 0, -30], .26: [30, 0, -34], .8: Z}, body={0: Z, .16: [-6, 26, 0], .26: [4, -28, 0], .8: Z}, coatL={0: Z, .26: [40, 0, -16], .8: Z}, coatR={0: Z, .26: [40, 0, 16], .8: Z})

def creatures():
    # Rootbound: heavy, knuckles first
    A("rootbound.idle", 4, True, body=[S(90, 2, 0, 12), 0, S(45, 2)], rightArm=[S(90, 3, 0, -14), 0, 6], leftArm=[S(90, 3, 40, -14), 0, -6], rightForearm=[-12, 0, 0], leftForearm=[-12, 0, 0], head=[-8, S(45, 9), 0], mane=[S(90, 3), 0, 0])
    A("rootbound.walk", None, True, body=[16, G(10, 90, 0, 26), G(6, 0, 0, 26)], rightArm=[G(38, 180, -18, 26), 0, 6], leftArm=[G(38, 0, -18, 26), 0, -6], rightLeg=[G(26, 0, 0, 26), 0, 0], leftLeg=[G(26, 180, 0, 26), 0, 0], hips=(None, [0, G(1.4, 0, 0, 52), 0]), head=[-14, 0, 0], mane=[G(8, 0, 0, 52), 0, 0])
    A("rootbound.attack", .9, rightArm={0: Z, .4: [-186, 0, 14], .52: [-46, 0, 0], .68: [-42, 0, 0], .9: Z}, leftArm={0: Z, .4: [-186, 0, -14], .52: [-46, 0, 0], .68: [-42, 0, 0], .9: Z}, body={0: Z, .4: [-30, 0, 0], .52: [38, 0, 0], .68: [34, 0, 0], .9: Z}, hips=(None, {0: Z, .4: [0, 2, 0], .52: [0, -3, 0], .9: Z}))
    # Marrow Split: drags the big arm, twitches, buds move apart
    A("split.idle", 1.6, True, body=["math.random(-1, 1)", 8, S(225, 3, 0, -7)], rightArm=[S(225, 5, 0, 6), 0, 8], leftArm=["-30 + math.random(-6, 6)", 0, -14], leftForearm=[-60, 0, 0], head=[S(450, 3), S(225, 16), "math.random(-3, 3)"], bud=[S(337, 9), S(225, -24), S(450, 6)])
    A("split.walk", None, True, body=[10, G(14, 90), G(9, 0, -9)], rightArm=[G(12, 180, 24), 0, 8], rightForearm=[-14, 0, 0], leftArm=[G(50), 0, -10], leftForearm=[-50, 0, 0], rightLeg=[G(18), 0, 0], leftLeg=[G(46, 180), 0, 0], leftShin=[G(-26, 250, 26), 0, 0], hips=(None, [0, G(1.2), 0]), bud=[S(500, 10), S(300, 20), 0])
    A("split.attack", .8, rightArm={0: Z, .3: [70, 0, 40], .44: [-120, -46, 0], .8: Z}, body={0: Z, .3: [10, 58, 0], .44: [10, -62, 0], .8: Z}, bud=(None, None, {0: [1, 1, 1], .44: [1.35, 1.35, 1.35], .8: [1, 1, 1]}))
    # Cinder: never still; the fire leads and the body follows
    fire = dict(flame=([S(260, 5), 0, S(190, 5)], None, [S(520, .07, 0, 1), S(610, .16, 40, 1.05), S(520, .07, 90, 1)]), rightFlame=(None, None, [1, S(700, .22, 0, 1), S(560, .2, 60, 1)]), leftFlame=(None, None, [1, S(700, .22, 120, 1), S(560, .2, 200, 1)]))
    A("bloomed.idle", 3, True, body=[S(240, 2), 0, S(120, 3, 90)], head=[S(120, 4, 30), S(240, 6), S(120, 4, 60)], rightArm=[S(240, 6, 0, -14), 0, 14], leftArm=[S(240, 6, 120, -14), 0, -14], rightForearm=[-30, 0, 0], leftForearm=[-30, 0, 0])
    A("bloomed.fire", 6, True, **fire)
    A("bloomed.walk", None, True, rightLeg=[G(34), 0, 0], leftLeg=[G(34, 180), 0, 0], rightShin=[G(-26, 70, 26), 0, 0], leftShin=[G(-26, 250, 26), 0, 0], body=[8, 0, G(5)], head=[-6, 0, G(-6)], rightArm=[G(20, 90, 24), 0, 16], leftArm=[G(20, 270, 24), 0, -16], rightForearm=[-24, 0, 0], leftForearm=[-24, 0, 0])
    A("bloomed.attack", .7, body={0: Z, .25: [-22, 0, 0], .36: [30, 0, 0], .7: Z}, rightArm={0: Z, .25: [-170, 0, 30], .36: [-60, 0, 0], .7: Z}, leftArm={0: Z, .25: [-170, 0, -30], .36: [-60, 0, 0], .7: Z}, head={0: Z, .25: [20, 0, 0], .36: [-24, 0, 0], .7: Z})
    A("bloomed.wither", 1.4, "hold_on_last_frame", body={0: Z, 1.4: [40, 0, 0]}, head={0: Z, 1.4: [60, 0, 0]}, rightArm={0: Z, 1.4: [-40, 0, 0]}, leftArm={0: Z, 1.4: [-40, 0, 0]}, flame=(None, None, {0: [1, 1, 1], .8: [.5, .2, .5], 1.4: [0, 0, 0]}), root=(None, None, {0: [1, 1, 1], 1.4: [.86, .7, .86]}))
    # wolves: three gaits
    def gait(n, f, amp, phases, bodyrot, lift):
        d = {}
        for leg, ph in zip(("legFR", "legFL", "legBR", "legBL"), phases): d[leg] = [G(amp, ph, 0, f), 0, 0]; d[leg + "2"] = [G(-amp * .7, ph + 70, amp * .7, f), 0, 0]
        A(n, None, True, body=(bodyrot, [0, G(lift, 0, 0, f * 2 if phases[0] != phases[1] else f), 0]), head=[G(-5, 0, 0, f), 0, 0], tail=[G(10, 0, -20, f), S(300, 8), 0], jaw=[S(700, 5, 0, 8), 0, 0], **d)
    gait("wolf.trot", 40, 34, (0, 180, 180, 0), [0, G(3, 90, 0, 40), 0], .5)
    gait("wolf.bound", 34, 56, (0, 25, 170, 195), [G(9, 60, 0, 34), 0, 0], 1.8)
    gait("wolf.prance", 46, 40, (0, 180, 90, 270), [G(3, 0, 0, 46), 0, G(5, 0, 0, 46)], 1)
    A("wolf.idle", 4, True, head=[S(90, 3), S(45, 12), 0], tail=[-16, S(270, 12), 0], body=(None, [0, S(90, .15), 0]), jaw=[S(720, 3, 0, 4), 0, 0])
    A("wolf.bite", .45, head={0: Z, .14: [-24, 0, 0], .22: [26, 0, 0], .45: Z}, jaw={0: Z, .14: [44, 0, 0], .22: [0, 0, 0], .45: Z}, body=(None, {0: Z, .14: [0, 0, 1.6], .22: [0, 0, -3.4], .45: Z}))
    A("wolf.tails", 1.2, True, tail=[S(300, 12), S(300, 18, 0, -10), 0], tail2=[S(300, 12, 90), S(300, -18, 90, 10), 0]); A("wolf.ruff", 2, True, ruff=([S(300, 4), 0, 0], None, [S(540, .08, 0, 1), S(630, .14, 40, 1.04), S(540, .08, 90, 1)]), tail=([S(300, 10), S(420, 12), 0], None, None))
    # skeletons
    A("skel.idle", 3, True, body=[S(120, 1.5), 0, S(60, 2)], rightArm=[S(120, 3), 0, 4], leftArm=[S(120, 3, 90), 0, -4], rightForearm=[-14, 0, 0], leftForearm=[-14, 0, 0], head=[0, 0, "math.random(-.6, .6)"])
    A("skel.aim", None, True, leftArm=["query.target_x_rotation - 88", "query.target_y_rotation - 4", 0], rightArm=["query.target_x_rotation - 84", "query.target_y_rotation - 30", 0], rightForearm=[S(720, 3, 0, -34), 0, 0], body=[0, -14, 0], head=[0, 14, 0])
    A("skel.core", 1.2, True, core=(None, None, [S(300, .07, 0, 1), S(300, .07, 0, 1), S(300, .07, 0, 1)]))
    A("skel.extra", 1.4, True, rightArm2=[S(257, 7), 0, S(257, 7)], leftArm2=[S(257, 7, 130), 0, S(257, -7, 40)], rightForearm2=[S(514, 9), 0, S(257, 8, 60)], leftForearm2=[S(514, 9, 90), 0, S(257, -8, 100)])
    A("skel.crown", 6, True, core=(None, None, [S(420, .05, 0, 1), S(420, .05, 0, 1), S(420, .05, 0, 1)]), **fire)
    A("skel.strike", .6, rightArm={0: Z, .2: [-150, 0, 20], .3: [-50, -20, 0], .6: Z}, leftArm={0: Z, .2: [-60, 0, -40], .3: [20, 0, -20], .6: Z}, body={0: Z, .2: [-12, 24, 0], .3: [22, -24, 0], .6: Z})

def fx():
    A("fx.afterimage", .5, "hold_on_last_frame", root=(None, None, {0: [1, 1, 1], .5: [.55, 1, .1]}), body=[34, 0, 0], head=[-20, 0, 0], rightArm=[64, 0, 12], leftArm=[-56, 0, -8], leftForearm=[-70, 0, 0], rightForearm=[-30, 0, 0], rightLeg=[-58, 0, 0], rightShin=[44, 0, 0], leftLeg=[48, 0, 0], leftShin=[30, 0, 0])
    A("fx.rubble", 2.2, "hold_on_last_frame", **{f"slab{i}": ({0: [30, 0, 0], .08 + (i % 3) * .03: [-10, 0, 0], .3: Z, 1.5: Z, 2.2: [24, 0, 0]}, {0: [0, -9, 0], .08 + (i % 3) * .03: [0, 5, 0], .22 + (i % 3) * .03: [0, 0, 0], 1.5: Z, 2.2: [0, -12, 0]}) for i in range(12)})
    A("fx.cage", None, True, ring0=["query.life_time * 210", 0, 0], ring1=[90, "query.life_time * -260", 0], ring2=["query.life_time * 170", "query.life_time * 190", 45], root=(None, None, [S(400, .06, 0, 1), S(400, .06, 0, 1), S(400, .06, 0, 1)]))
    A("dummy.hit", .9, spring=(None, None, {0: [1, 1, 1], .06: [1.2, .7, 1.2], .2: [.92, 1.16, .92], .4: [1.05, .95, 1.05], .9: [1, 1, 1]}), body={0: Z, .07: [-24, 6, 0], .24: [16, -4, 0], .44: [-9, 0, 0], .66: [4, 0, 0], .9: Z}, head={0: Z, .1: [-26, 0, 10], .3: [18, 0, -6], .9: Z})

CTRL = {}
def captives():
    """Knocked out, dragged by the wrists, strapped to a table, slumped in a car, and the three changed people."""
    lie = lambda y, extra=None: ([-90, 0, 0], [0, y, 0])
    A("npc.out", 3.2, True, root=([-90, 0, 0], [0, 4.6, -17]), body=[S(112, 1.2), 0, 0], head=[S(112, 1.5, 40, -4), 0, 24], rightArm=[8, 0, 58], rightForearm=[-14, 0, 30], leftArm=[4, 0, -24], leftForearm=[-34, 0, -10], rightLeg=[-4, 0, 16], leftLeg=[-22, 8, -4], leftShin=[34, 0, 0])
    A("npc.ko", .7, root=({0: Z, .12: [10, 0, 0], .42: [-94, 0, 0], .52: [-84, 0, 0], .7: [-90, 0, 0]}, {0: Z, .12: [0, -1, 0], .42: [0, 4, -15], .52: [0, 6.5, -17], .7: [0, 4.6, -17]}), head={0: Z, .08: [30, 30, 0], .42: [-20, 0, 20], .7: [-4, 0, 24]}, rightArm={0: Z, .2: [-110, 0, 40], .42: [30, 0, 80], .7: [8, 0, 58]}, leftArm={0: Z, .2: [-90, 0, -40], .42: [30, 0, -60], .7: [4, 0, -24]}, rightLeg={0: Z, .3: [-40, 0, 10], .7: [-4, 0, 16]}, leftLeg={0: Z, .3: [-60, 0, -6], .7: [-22, 8, -4]}, leftShin={0: Z, .7: [34, 0, 0]})
    w = "query.modified_distance_moved"; J = lambda a, ph=0, o=0, f=140: f"{o} + math.sin({w} * {f} + {ph}) * {a}"
    A("npc.drag", None, True, root=([-62, J(3), 0], [0, -1.4, -15]), body=[J(2, 40, -4), 0, J(3, 90)], head=[J(4, 0, -34), 0, J(12, 60)], rightArm=([-196, 0, 10], [0, 2, 0]), leftArm=([-196, 0, -10], [0, 2, 0]), rightForearm=[-6, 0, -6], leftForearm=[-6, 0, 6], rightLeg=[J(4, 0, -26), 0, J(4, 0, 9)], leftLeg=[J(4, 120, -30), 0, J(4, 50, -5)], rightShin=[J(5, 70, 8), 0, 0], leftShin=[J(5, 200, 12), 0, 0])
    A("npc.table", 2.6, True, root=([-90, 0, 0], [0, 4.8, -17]), body=[S(138, 1.4), 0, S(277, 1.6)], head=[S(138, 5, 0, -6), S(277, 14), S(138, 5)], rightArm=[0, 0, "10 + math.random(-2, 2)"], leftArm=[0, 0, "-10 + math.random(-2, 2)"], rightForearm=[S(415, 7, 0, -9), 0, 0], leftForearm=[S(415, 7, 120, -9), 0, 0], rightLeg=[0, 0, 3], leftLeg=[S(277, 3, 0, -3), 0, -3], leftShin=[S(277, 4, 0, 5), 0, 0])
    A("npc.change", 1.5, root=([-90, 0, 0], {0: [0, 4.8, -17], .5: [0, 8, -17], 1.0: [0, 13, -17], 1.5: [0, 17, -17]}), body={0: Z, .4: [-22, 0, 0], .8: [-30, 0, 6], 1.5: [-36, 0, 0]}, head={0: Z, .4: [-30, 0, 0], 1.5: [-40, 0, 0]}, rightArm={0: Z, .4: [0, 0, 60], 1.5: [10, 0, 86]}, leftArm={0: Z, .4: [0, 0, -60], 1.5: [10, 0, -86]}, rightLeg={0: Z, 1.5: [20, 0, 12]}, leftLeg={0: Z, 1.5: [20, 0, -12]})
    A("npc.ride", 3, True, body=[S(120, 1.5, 0, 14), 0, 6], head=[S(120, 3, 0, 34), 0, 14], rightArm=[-12, 0, 5], leftArm=[-12, 0, -5], rightForearm=[-20, 0, 0], leftForearm=[-20, 0, 0], rightLeg=[-84, 8, 0], leftLeg=[-84, -8, 0], rightShin=[62, 0, 0], leftShin=[62, 0, 0])
    A("player.drag", None, True, body=[G(3, 0, 13), 0, 0], head=[-10, 0, 0], rightArm=[G(4, 0, 50), 0, 10], leftArm=[G(4, 180, 50), 0, -10], root=(None, [0, -.6, 0]))
    A("player.grab", .4, body={0: Z, .16: [52, 0, 0], .4: [13, 0, 0]}, rightArm={0: Z, .16: [-44, 0, 0], .4: [50, 0, 10]}, leftArm={0: Z, .16: [-44, 0, 0], .4: [50, 0, -10]}, root=(None, {0: Z, .16: [0, -4, 0], .4: Z})); A("player.none", .1, root=Z)
    # --- Ironwood: the arm is so heavy the rest of the body follows it
    A("oak.idle", 3.4, True, body=[S(106, 2, 0, 8), 0, S(106, 1, 0, -6)], head=[-6, 6, 4], rightArm=[S(106, 3, 0, -6), 0, 8], leftArm=[S(106, 3), 0, -8], leftForearm=[-22, 0, 0], rightLeg=[-6, 0, 6], leftLeg=[6, 0, -6])
    A("oak.walk", None, True, body=[8, G(8), G(4, 0, -5)], head=[-6, 0, 0], rightArm=[G(16, 180, -8), 0, 8], leftArm=[G(34), 0, -8], leftForearm=[-30, 0, 0], rightLeg=[G(30), 0, 4], leftLeg=[G(30, 180), 0, -4], rightShin=[G(-18, 70, 18), 0, 0], leftShin=[G(-18, 250, 18), 0, 0])
    A("oak.slam", .9, rightArm={0: Z, .3: [-172, 0, 14], .4: [-180, 0, 10], .5: [-38, 0, 0], .66: [-34, 0, 0], .9: Z}, body={0: [8, 0, 0], .3: [-20, 22, 0], .5: [48, -14, 0], .66: [44, -12, 0], .9: [8, 0, 0]}, leftArm={0: Z, .3: [-30, 0, -40], .5: [40, 0, -50], .9: Z}, rightLeg={0: Z, .5: [26, 0, 0], .9: Z}, leftLeg={0: Z, .5: [-44, 0, 0], .9: Z}, root=(None, {0: Z, .3: [0, 1, 0], .5: [0, -3.4, 0], .66: [0, -3, 0], .9: Z}))
    # --- Shatter: never still, never symmetrical
    A("shatter.idle", 1.6, True, body=[16, S(225, 5, 0, 12), S(675, 1.5)], head=["-8 + math.random(-3, 3)", "math.random(-8, 8)", S(225, 10, 0, 8)], leftArm=[S(225, 6, 0, -22), 0, -22], leftForearm=[S(450, 5, 0, -12), 0, 0], rightArm=[S(450, 8, 0, -30), 0, 14], rightForearm=[-70, 0, "math.random(-6, 6)"], rightLeg=[-22, 0, 8], leftLeg=[14, 0, -8], root=(None, [0, -1.4, 0]))
    A("shatter.walk", None, True, body=[24, G(16, 0, 8), 0], head=["-16 + math.random(-3, 3)", 0, G(12)], leftArm=[G(22, 0, 30), 0, -34], leftForearm=[-10, 0, 0], rightArm=[G(54, 180), 0, 12], rightForearm=[-60, 0, 0], rightLeg=[G(52, 0, -6), 0, 4], leftLeg=[G(52, 180, -6), 0, -4], rightShin=[G(-36, 60, 36), 0, 0], leftShin=[G(-36, 240, 36), 0, 0])
    A("shatter.slash", .55, leftArm={0: Z, .14: [-60, 0, -96], .26: [-96, 74, 0], .4: [-70, 84, 0], .55: Z}, body={0: Z, .14: [6, 46, 0], .26: [18, -52, 0], .55: Z}, rightArm={0: Z, .26: [44, 0, 30], .55: Z}, rightLeg={0: Z, .26: [-34, 0, 0], .55: Z}, leftLeg={0: Z, .26: [30, 0, 0], .55: Z})
    # --- Candle: weightless, arms trailing fire
    f = dict(flame=(["math.sin(query.life_time * 520) * 5", 0, "math.sin(query.life_time * 410) * 6"], None, ["1 + math.sin(query.life_time * 760) * .07", "1 + math.sin(query.life_time * 900) * .16", "1 + math.sin(query.life_time * 760) * .07"])); ff = (None, None, [1, "1 + math.sin(query.life_time * 830 + 60) * .2", 1])
    A("candle.fire", 1, True, **f, rightFlame=ff, leftFlame=ff)
    A("candle.idle", 2.2, True, root=(None, [0, S(164, 1.1, 0, 1.6), 0]), body=[-4, 0, 0], head=[S(164, 4, 0, -8), 0, 0], rightArm=[S(164, 5, 0, 8), 0, S(164, 6, 0, 24)], leftArm=[S(164, 5, 90, 8), 0, S(164, -6, 0, -24)], rightForearm=[-20, 0, 0], leftForearm=[-20, 0, 0], rightLeg=[8, 0, 3], leftLeg=[-10, 0, -3], leftShin=[18, 0, 0])
    A("candle.run", None, True, root=(None, [0, 1.2, 0]), body=[30, 0, 0], head=[-24, 0, 0], rightArm=[62, 0, 18], leftArm=[62, 0, -18], rightForearm=[-14, 0, 0], leftForearm=[-14, 0, 0], rightLeg=[G(64, 0, -14), 0, 0], leftLeg=[G(64, 180, -14), 0, 0], rightShin=[G(-40, 60, 44), 0, 0], leftShin=[G(-40, 240, 44), 0, 0])
    A("candle.strike", .5, rightArm={0: Z, .12: [50, 0, 40], .22: [-104, -10, 0], .34: [-96, -8, 0], .5: Z}, leftArm={0: Z, .12: [50, 0, -40], .22: [-104, 10, 0], .34: [-96, 8, 0], .5: Z}, body={0: Z, .12: [-20, 0, 0], .22: [30, 0, 0], .5: Z}, head={0: Z, .22: [-26, 0, 0], .5: Z})
def vehicles():
    from .vehicles import SPEC
    v = "query.property('hh:speed')"; st = "query.property('hh:steer')"; roll = {f"wheel{i}{s}": ["variable.roll", 0, 0] for i in (0, 1) for s in "RL"}
    A("vehicle.drive", None, True, **roll, steerR=[0, f"-{st}", 0], steerL=[0, f"-{st}", 0], body=([f"math.clamp(variable.surge, -1, 1) * -1.6", 0, f"{st} * {v} * -.16"], [0, f"math.sin(query.life_time * 2600) * .05 + math.sin(query.life_time * 700) * math.clamp({v}, 0, .5) * .3", 0]))
    on = lambda ph: (None, None, [f"math.mod(query.life_time * 3 + {ph}, 1) < .5 ? 1 : .55"] * 3); A("vehicle.siren", 1, True, lightR=on(0), lightB=on(.5))
CAPT = ("out", "drag", "table", "change", "ride")
def controllers():
    def ctrl(n, initial, states): CTRL[f"controller.animation.{NS}.{n}"] = {"initial_state": initial, "states": states}
    act = "query.property('hh:act')"
    st = {"move": dict(animations=["idle", {"walk": "query.modified_move_speed > 0.05 && query.modified_move_speed <= 0.75"}, {"run": "query.modified_move_speed > 0.75"}], transitions=[{s: f"{act} == '{s}'"} for s in ("work", "talk", "cower", "flee", "down", "treat", "arrest", "cheer", "surrender", "out", "drag", "table", "change", "ride")], blend_transition=.2)}
    for s in ("work", "talk", "cower", "down", "treat", "arrest", "cheer", "surrender", "out", "drag", "table", "change", "ride"):
        an = [s] if s != "work" else [{f"work{i}": f"query.property('hh:job') == {i}"} for i in range(8)]
        st[s] = dict(animations=an, transitions=[{q: f"{act} == '{q}'"} for q in CAPT if s in CAPT and q != s] + [{"move": f"{act} != '{s}'"}], blend_transition=.22)
    st["flee"] = dict(animations=[{"flee": "query.modified_move_speed > 0.05"}, {"cower": "query.modified_move_speed <= 0.05"}], transitions=[{"move": f"{act} != 'flee'"}], blend_transition=.15)
    ctrl("citizen", "move", st)
    ctrl("hurt", "ok", {"ok": dict(transitions=[{"hit": "query.hurt_time > 0"}]), "hit": dict(animations=["hurt"], transitions=[{"ok": "query.all_animations_finished"}], blend_transition=.08)})
    ctrl("strike", "ready", {"ready": dict(transitions=[{"hit": "variable.attack_time > 0"}]), "hit": dict(animations=["attack"], transitions=[{"ready": "query.all_animations_finished"}], blend_transition=.08)})
    ctrl("gait", "idle", {"idle": dict(animations=["idle"], transitions=[{"walk": "query.modified_move_speed > 0.05"}], blend_transition=.2), "walk": dict(animations=["walk"], transitions=[{"idle": "query.modified_move_speed <= 0.05"}], blend_transition=.2)})
    ctrl("adjuster", "idle", {"idle": dict(animations=["idle"], transitions=[{"air": f"{act} == 'air'"}, {"walk": "query.modified_move_speed > 0.05"}], blend_transition=.25), "walk": dict(animations=["walk"], transitions=[{"air": f"{act} == 'air'"}, {"idle": "query.modified_move_speed <= 0.05"}], blend_transition=.2), "air": dict(animations=["air"], transitions=[{"idle": f"{act} != 'air'"}], blend_transition=.3)})
    ctrl("aim", "idle", {"idle": dict(transitions=[{"aim": "query.has_target"}]), "aim": dict(animations=["aim"], transitions=[{"idle": "!query.has_target"}], blend_transition=.2)})

def emit():
    OUT.clear(); CTRL.clear(); player(); people(); creatures(); fx(); captives(); vehicles(); controllers()
    groups = {}
    for k, v in OUT.items(): groups.setdefault(k.split(".")[2], {})[k] = v
    for g, a in groups.items(): write_json(RP / "animations" / f"{g}.animation.json", {"format_version": "1.8.0", "animations": a})
    write_json(RP / "animation_controllers" / "hothouse.animation_controllers.json", {"format_version": "1.10.0", "animation_controllers": CTRL})
    return OUT
