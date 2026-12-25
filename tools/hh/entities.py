"""Entity definitions for both packs. Citizens and adjusters are steered by script along routes from city.py, so they
carry no pathfinding goals; laboratory subjects use the game's own AI."""
from .core import *
from .vehicles import SPEC, SEDANS
JOBS = ["paramedic", "firefighter", "police", "reporter", "cook", "courier", "builder", "clerk"]
ACTS = ["move", "work", "talk", "cower", "flee", "down", "treat", "arrest", "cheer", "surrender", "air", "out", "drag", "table", "change", "ride"]
EGG = {}
def bp(n, comp, groups=None, events=None, props=None, spawnable=True, summon=True):
    d = {"identifier": f"{NS}:{n}", "is_spawnable": spawnable and n not in ("halyard", "tungsten", "runner", "dummy"), "is_summonable": summon}
    if props: d["properties"] = props
    e = {"description": d, "components": comp}
    if groups: e["component_groups"] = groups
    if events: e["events"] = events
    write_json(BP / "entities" / f"{n}.json", {"format_version": "1.21.80", "minecraft:entity": e})
def rp(n, geo, anims, animate, mat="entity_emissive_alpha", egg=None, rc="controller.render.hh.basic", tex=None, pre=None, init=None, scale=None):
    one = isinstance(geo, str); names = {"default": geo} if one else geo; d = {"identifier": f"{NS}:{n}", "materials": {"default": mat}, "textures": {k: f"textures/{NS}/entity/{v.replace('.', '_')}" for k, v in names.items()}, "geometry": {k: f"geometry.{NS}.{v}" for k, v in names.items()},
         "animations": {k: v if v.startswith("controller.") else f"animation.{NS}.{v}" for k, v in anims.items()}, "scripts": {"animate": animate}, "render_controllers": rc if isinstance(rc, list) else [rc]}
    if tex: d["textures"] = tex
    if pre: d["scripts"]["pre_animation"] = pre
    if init: d["scripts"]["initialize"] = init
    if scale: d["scripts"]["scale"] = scale
    if egg: d["spawn_egg"] = {"base_color": egg[0], "overlay_color": egg[1]}; EGG[n] = 1
    write_json(RP / "entity" / f"{n}.entity.json", {"format_version": "1.10.0", "minecraft:client_entity": {"description": d}})
def body(h, w, hp, speed, fam, kb=0.0, **k):
    c = {"minecraft:type_family": {"family": fam}, "minecraft:health": {"value": hp, "max": hp}, "minecraft:collision_box": {"width": w, "height": h}, "minecraft:movement": {"value": speed}, "minecraft:physics": {}, "minecraft:pushable": {"is_pushable": True, "is_pushable_by_piston": True},
         "minecraft:knockback_resistance": {"value": kb}, "minecraft:persistent": {}, "minecraft:breathable": {"total_supply": 15, "suffocate_time": 0}, "minecraft:nameable": {"allow_name_tag_renaming": False, "always_show": False}, "minecraft:conditional_bandwidth_optimization": {}, "minecraft:loot": {"table": "loot_tables/empty.json"}}
    c.update({f"minecraft:{a}": b for a, b in k.items()}); return c
HEAD = {"minecraft:behavior.look_at_player": {"priority": 8, "look_distance": 7, "probability": .05}, "minecraft:behavior.random_look_around": {"priority": 9}}
ACT = lambda: {f"{NS}:act": {"type": "enum", "values": ACTS, "default": "move", "client_sync": True}}
GONE = {"components": {"minecraft:instant_despawn": {}}}

def people():
    step = {"minecraft:variable_max_auto_step": {"base_value": 1.0625, "controlled_value": 1.0625, "jump_prevented_value": .5625}, "minecraft:movement.basic": {}, "minecraft:navigation.walk": {"can_path_over_water": False}}
    nofall = {"minecraft:damage_sensor": {"triggers": [{"cause": "fall", "deals_damage": "no"}, {"cause": "suffocation", "deals_damage": "no"}]}}
    out = {"component_groups": {f"{NS}:gone": GONE["components"]}}
    leave = {f"{NS}:leave": {"add": {"component_groups": [f"{NS}:gone"]}}}
    job = {f"{NS}:job": {"type": "int", "range": [0, 7], "default": 0, "client_sync": True}, f"{NS}:spot": {"type": "int", "range": [0, 255], "default": 0}}
    tap = lambda act, text: {"on_interact": {"filters": {"all_of": [{"test": "is_family", "subject": "other", "value": "player"}, {"test": "enum_property", "subject": "self", "domain": f"{NS}:act", "value": act}]}, "event": f"{NS}:touch", "target": "self"}, "interact_text": f"action.{NS}.{text}"}
    grab = {"minecraft:interact": {"interactions": [tap("out", "grab"), tap("drag", "drop"), tap("table", "examine"), tap("cower", "grab"), tap("move", "talk"), tap("work", "talk"), tap("talk", "talk"), tap("cheer", "talk"), tap("down", "help")]}}; leave[f"{NS}:touch"] = {}
    bp("citizen", {**body(1.9, .6, 20, .25, ["citizen", "mob"]), **step, **nofall, **grab, "minecraft:behavior.look_at_player": {"priority": 8, "look_distance": 7, "probability": .05}}, {f"{NS}:gone": GONE["components"], f"{NS}:lying": {"minecraft:custom_hit_test": {"hitboxes": [{"width": 1.9, "height": .9, "pivot": [0, .45, 0]}]}}}, {**leave, f"{NS}:lie": {"add": {"component_groups": [f"{NS}:lying"]}}, f"{NS}:rise": {"remove": {"component_groups": [f"{NS}:lying"]}}}, {**ACT(), **job})
    work = {f"work{i}": f"work.{j}" for i, j in enumerate(JOBS)}
    npc = {k: f"npc.{k}" for k in ("idle", "walk", "run", "talk", "cower", "flee", "down", "treat", "arrest", "cheer", "surrender", "look", "hurt", "out", "drag", "table", "change", "ride")}
    ctl = {"c_main": f"controller.animation.{NS}.citizen", "c_hurt": f"controller.animation.{NS}.hurt"}
    lookq = {"look": f"query.property('{NS}:act') == 'move' || query.property('{NS}:act') == 'talk'"}
    rp("citizen", {j: f"citizen.{j}" for j in JOBS}, {**npc, **work, **ctl}, [lookq, "c_main", "c_hurt"], rc="controller.render.hh.citizen", egg=("#2D5A92", "#EEF1EA"))
    bp("runner", {**body(1.9, .6, 30, .3, ["runner", "mob"], .3), **step, **nofall, "minecraft:interact": {"interactions": [tap("surrender", "decide")]}}, {f"{NS}:gone": GONE["components"]}, leave, ACT())
    rp("runner", "runner", {**npc, **work, **ctl, "punch": "npc.punch"}, ["look", "c_main", "c_hurt"], egg=("#5A7A3A", "#D8F09A"))
    glide = {f"{NS}:gone": GONE["components"], f"{NS}:airborne": {"minecraft:physics": {"has_gravity": False}}}
    air = {**leave, f"{NS}:lift": {"add": {"component_groups": [f"{NS}:airborne"]}}, f"{NS}:land": {"remove": {"component_groups": [f"{NS}:airborne"]}, "add": {"component_groups": [f"{NS}:grounded"]}}}; glide[f"{NS}:grounded"] = {"minecraft:physics": {"has_gravity": True}}
    for n, w, a, egg in (("halyard", "halyard.walk", "halyard.swing", ("#F27A1E", "#1F9A8C")), ("tungsten", "npc.walk", "tungsten.glide", ("#D8722E", "#F0B848"))):
        bp(n, {**body(1.95, .65, 200, .3, ["adjuster", "mob"], .9), **step, **nofall, **HEAD}, glide, air, ACT())
        rp(n, n, {"idle": f"{n}.idle", "walk": w, "air": a, "look": "npc.look", "talk": "npc.talk", "hurt": "npc.hurt", "act1": "halyard.haul" if n == "halyard" else "tungsten.arc", "c_main": f"controller.animation.{NS}.adjuster", "c_hurt": f"controller.animation.{NS}.hurt"}, [{"look": f"query.property('{NS}:act') != 'air'"}, "c_main", "c_hurt"], egg=egg)

FOE = {"any_of": [{"test": "is_family", "subject": "other", "value": f} for f in ("player", "citizen", "adjuster", "subject_stable", "subject_brief", "hh_double", "hh_decoy")]}
MON = {"any_of": [{"test": "is_family", "subject": "other", "value": "subject_wild"}, {"all_of": [{"test": "is_family", "subject": "other", "value": "monster"}, {"test": "is_family", "subject": "other", "operator": "!=", "value": "subject"}]}]}
def subjects():
    """Nine outcomes: Perennial makes a loyal, stable animal; Wildtype a hostile, erratic one; Daylily a brief, gentle one."""
    calm, wake = f"{NS}:sedated", f"{NS}:awake"
    T = dict(zombie_perennial=(2.5, 1.4), zombie_wildtype=(2.1, .9), zombie_daylily=(2.0, .7), wolf_perennial=(1.9, 1.5), wolf_wildtype=(1.6, 1.1), wolf_daylily=(1.4, .9), skeleton_perennial=(2.2, .8), skeleton_wildtype=(2.1, .8), skeleton_daylily=(2.1, .7), human_perennial=(2.0, .8), human_wildtype=(1.95, .7), human_daylily=(1.95, .6))
    S = {  # hp, speed, knockback resistance, attack, melee options, gait animation set
        "zombie_perennial": (90, .2, .9, 10, dict(speed_multiplier=1.1, cooldown_time=1.8), dict(idle="rootbound.idle", walk="rootbound.walk", attack="rootbound.attack"), ("#5D8C3F", "#FF9A1F"), 1.0),
        "zombie_wildtype": (60, .24, .4, 7, dict(speed_multiplier=1.3, cooldown_time=1.1), dict(idle="split.idle", walk="split.walk", attack="split.attack"), ("#5D8C3F", "#FF3FAE"), 1.0),
        "zombie_daylily": (30, .27, 0, 3, dict(speed_multiplier=1.2, cooldown_time=1.0), dict(idle="bloomed.idle", walk="bloomed.walk", attack="bloomed.attack", more="bloomed.fire"), ("#5D8C3F", "#F2452F"), 1.0),
        "wolf_perennial": (50, .33, .6, 7, dict(speed_multiplier=1.5, cooldown_time=1.2), dict(idle="wolf.idle", walk="wolf.trot", attack="wolf.bite"), ("#8A8B93", "#1F8576"), 1.0),
        "wolf_wildtype": (34, .38, .1, 6, dict(speed_multiplier=1.5, cooldown_time=.7), dict(idle="wolf.idle", walk="wolf.bound", attack="wolf.bite", more="wolf.tails"), ("#2B2538", "#FF3FAE"), 1.0),
        "wolf_daylily": (20, .42, 0, 3, dict(speed_multiplier=1.4, cooldown_time=.8), dict(idle="wolf.idle", walk="wolf.prance", attack="wolf.bite", more="wolf.ruff"), ("#2C2022", "#FF7F2A"), 1.0),
        "skeleton_perennial": (40, .25, .3, 4, None, dict(idle="skel.idle", walk="npc.walk", attack="skel.strike", aim="skel.aim", more="skel.core"), ("#E2DDCC", "#1F8576"), 1.0),
        "skeleton_wildtype": (36, .3, .1, 4, dict(speed_multiplier=1.4, cooldown_time=.45), dict(idle="skel.idle", walk="npc.walk", attack="skel.strike", more="skel.extra"), ("#E2DDCC", "#5B3F96"), 1.0),
        "skeleton_daylily": (24, .28, 0, 2, dict(speed_multiplier=1.1, cooldown_time=1.4), dict(idle="skel.idle", walk="npc.walk", attack="skel.strike", more="skel.crown"), ("#E2DDCC", "#EC5A3C"), 1.0),
        "human_perennial": (130, .24, .8, 12, dict(speed_multiplier=1.25, cooldown_time=1.4), dict(idle="oak.idle", walk="oak.walk", attack="oak.slam"), ("#1F8576", "#EAB038"), 1.0),
        "human_wildtype": (80, .33, .3, 9, dict(speed_multiplier=1.35, cooldown_time=.8), dict(idle="shatter.idle", walk="shatter.walk", attack="shatter.slash"), ("#5B3F96", "#35F0DC"), 1.0),
        "human_daylily": (55, .4, 0, 7, dict(speed_multiplier=1.4, cooldown_time=.7), dict(idle="candle.idle", walk="candle.run", attack="candle.strike", more="candle.fire"), ("#34323E", "#EC5A3C"), 1.0)}
    for n, (hp, sp, kb, atk, melee, an, egg, sc) in S.items():
        kind, sap = n.split("_"); h, w = T[n]; wild, brief = sap == "wildtype", sap == "daylily"; fam = ["subject", {"perennial": "subject_stable", "wildtype": "subject_wild", "daylily": "subject_brief"}[sap], "mob"] + (["monster"] if wild else [])
        c = {**body(round(h * sc, 2), round(w * sc, 2), hp, sp, fam, kb, attack={"damage": atk}, scale={"value": sc}), "minecraft:jump.static": {}, "minecraft:can_climb": {}, "minecraft:movement.basic": {}, "minecraft:navigation.walk": {"can_path_over_water": True, "avoid_damage_blocks": True, "can_open_doors": True}, "minecraft:follow_range": {"value": 20, "max": 20}, **HEAD, "minecraft:behavior.float": {"priority": 0}, "minecraft:behavior.random_stroll": {"priority": 7, "speed_multiplier": .8}}
        c["minecraft:damage_sensor"] = {"triggers": [{"cause": "fall", "deals_damage": "no"}]}
        ai = {"minecraft:behavior.hurt_by_target": {"priority": 1, **({} if wild else {"entity_types": [{"filters": {"none_of": [{"test": "is_family", "subject": "other", "value": f} for f in ("player", "citizen", "adjuster")]}}]})}, "minecraft:behavior.nearest_attackable_target": {"priority": 2, "must_see": True, "reselect_targets": True, "within_radius": 16, "entity_types": [{"filters": FOE if wild else MON, "max_dist": 16}]}}
        if melee: ai["minecraft:behavior.melee_box_attack"] = {"priority": 3, "track_target": True, **melee}
        else: ai["minecraft:behavior.ranged_attack"] = {"priority": 3, "attack_interval_min": 1.2, "attack_interval_max": 1.8, "attack_radius": 14.0, "speed_multiplier": 1.1}; c["minecraft:shooter"] = {"def": "minecraft:arrow"}; c["minecraft:equipment"] = {"table": "loot_tables/hh/bow.json"}
        if not wild: ai["minecraft:behavior.follow_owner"] = {"priority": 5, "speed_multiplier": 1.25, "start_distance": 7, "stop_distance": 3}; c["minecraft:tameable"] = {"probability": 0.0, "tame_items": "minecraft:golden_apple", "tame_event": {"event": f"{NS}:tamed", "target": "self"}}
        if kind == "wolf": ai["minecraft:behavior.leap_at_target"] = {"priority": 3, "yd": .42 if sap != "perennial" else .3, "target_dist": .4}
        groups = {f"{NS}:gone": GONE["components"], wake: ai, calm: {"minecraft:movement": {"value": 0.0}, "minecraft:is_sheared": {}}, f"{NS}:owned": {"minecraft:is_tamed": {}}}
        ev = {f"{NS}:leave": {"add": {"component_groups": [f"{NS}:gone"]}}, "minecraft:entity_spawned": {"add": {"component_groups": [wake]}}, f"{NS}:sedate": {"remove": {"component_groups": [wake]}, "add": {"component_groups": [calm]}}, f"{NS}:rouse": {"remove": {"component_groups": [calm]}, "add": {"component_groups": [wake]}}, f"{NS}:tamed": {"add": {"component_groups": [f"{NS}:owned"]}}}
        bp(f"subject_{n}", c, groups, ev, {f"{NS}:calm": {"type": "bool", "default": False, "client_sync": True}, **({f"{NS}:job": {"type": "int", "range": [0, 7], "default": 0, "client_sync": True}} if kind == "human" else {})})
        a = {**{k: v for k, v in an.items() if k != "more"}, "look": "npc.look", "c_gait": f"controller.animation.{NS}.gait", "c_strike": f"controller.animation.{NS}.strike"}; on = ["look", "c_gait", "c_strike"]
        if "more" in an: a["more"] = an["more"]; on.append("more")
        if "aim" in an: a["c_aim"] = f"controller.animation.{NS}.aim"; on.append("c_aim")
        if kind == "human": rp(f"subject_{n}", {**{j: f"bare.{j}" for j in JOBS}, "graft": f"graft.{sap}"}, a, on, egg=egg, rc=["controller.render.hh.citizen", "controller.render.hh.graft"])
        else: rp(f"subject_{n}", f"subject.{n}", a, on, egg=egg)
    write_json(BP / "loot_tables" / "hh" / "bow.json", {"pools": [{"rolls": 1, "entries": [{"type": "item", "name": "minecraft:bow", "weight": 1}]}]})

def vehicles():
    """Eight vehicles. A player drives with the stick, as on a horse; traffic.js steers the ones with a computer driver."""
    for n, q in SPEC.items():
        w = {"van": 2.5, "ambulance": 2.5, "engine": 2.8, "bus": 2.8}.get(n, 2.2); seats = [{"position": [x, y, -z], "min_rider_count": 0, "max_rider_count": len(q["seats"]), "lock_rider_rotation": 181 if i == 0 else 90} for i, (x, y, z) in enumerate(q["seats"])]
        c = {"minecraft:type_family": {"family": ["vehicle", "inanimate"]}, "minecraft:health": {"value": q["hp"], "max": q["hp"]}, "minecraft:collision_box": {"width": w, "height": round(q["h"] - .2, 2)}, "minecraft:custom_hit_test": {"hitboxes": [{"width": round(min(q["half"] * 1.5, 5), 2), "height": q["h"], "pivot": [0, q["h"] / 2, 0]}]}, "minecraft:movement": {"value": .12, "max": 1.4}, "minecraft:movement.basic": {}, "minecraft:physics": {}, "minecraft:pushable": {"is_pushable": False, "is_pushable_by_piston": False}, "minecraft:knockback_resistance": {"value": 1.0}, "minecraft:persistent": {}, "minecraft:is_collidable": {}, "minecraft:input_ground_controlled": {}, "minecraft:jump.static": {"jump_power": 0.0},
             "minecraft:variable_max_auto_step": {"base_value": 1.0625, "controlled_value": 1.0625, "jump_prevented_value": 1.0625}, "minecraft:damage_sensor": {"triggers": [{"cause": k, "deals_damage": "no"} for k in ("fall", "suffocation", "entity_attack", "contact")]}, "minecraft:breathable": {"total_supply": 15, "suffocate_time": 0, "breathes_water": True}, "minecraft:loot": {"table": "loot_tables/empty.json"}, "minecraft:conditional_bandwidth_optimization": {},
             "minecraft:rideable": {"seat_count": len(seats), "controlling_seat": 0, "family_types": ["player", "citizen"], "interact_text": f"action.{NS}.drive", "pull_in_entities": False, "crouching_skip_interact": True, "seats": seats}}
        P = {f"{NS}:speed": {"type": "float", "range": [-1.0, 2.0], "default": 0.0, "client_sync": True}, f"{NS}:steer": {"type": "float", "range": [-35.0, 35.0], "default": 0.0, "client_sync": True}, f"{NS}:paint": {"type": "int", "range": [0, 5], "default": 0, "client_sync": True}, f"{NS}:siren": {"type": "bool", "default": False, "client_sync": True}, f"{NS}:npc": {"type": "bool", "default": False, "client_sync": True}}
        bp(f"vehicle_{n}", c, {f"{NS}:gone": GONE["components"]}, {f"{NS}:leave": {"add": {"component_groups": [f"{NS}:gone"]}}, "minecraft:entity_spawned": {"randomize": [{"weight": 1, "set_property": {f"{NS}:paint": i}} for i in range(6)]} if n == "sedan" else {}}, P)
        a = {"drive": "vehicle.drive"}; on = ["drive"]
        if n in ("police", "ambulance", "engine"): a["siren"] = "vehicle.siren"; on.append({"siren": f"query.property('{NS}:siren')"})
        tex = {f"p{i}": f"textures/{NS}/entity/vehicle_sedan_{k}" for i, k in enumerate(SEDANS)} if n == "sedan" else None; v = f"query.property('{NS}:speed')"
        rp(f"vehicle_{n}", f"vehicle.{n}", a, on, egg={"taxi": ("#F5B81C", "#1A1A1E"), "sedan": ("#274D8A", "#CFD4D8"), "police": ("#ECEFF2", "#2A56B0"), "suv": ("#3B4650", "#CFD4D8"), "van": ("#D8D2C4", "#2C6A54"), "ambulance": ("#F2F2EE", "#D8342C"), "engine": ("#B3201C", "#F2C23A"), "bus": ("#E8ECF0", "#2A66B0")}[n], rc="controller.render.hh.sedan" if n == "sedan" else "controller.render.hh.vehicle", tex=tex,
           init=["variable.roll = 0;", "variable.surge = 0;", "variable.pv = 0;"], pre=[f"variable.roll = variable.roll + {v} * 153 * 20 * query.delta_time;", f"variable.surge = math.lerp(variable.surge, ({v} - variable.pv) * 14, 0.12);", f"variable.pv = math.lerp(variable.pv, {v}, 0.07);"])

GHOSTS = ("gold", "veil", "pink", "blue", "phase")
def ghosts():
    """One figure in five colours. Each ramp goes shadow, body, light, edge."""
    from PIL import Image
    base = np.asarray(Image.open(RP / "textures" / NS / "entity" / "fx_afterimage.png").convert("RGBA"), float); L = base[..., 0] / 255
    for n, stops, a in (("gold", ("#a8480a", "#f08a14", "#ffc83c", "#fff6c8"), .8), ("veil", ("#5a7a9a", "#8ab8d0", "#c8ecf0", "#ffffff"), .55), ("pink", ("#7a1250", "#d8308e", "#ff74bc", "#ffe0f2"), .92), ("blue", ("#143a86", "#2f74e0", "#74b4ff", "#e2f2ff"), .92), ("phase", ("#0c5a66", "#1f9aa4", "#62e6e2", "#e0fffb"), .62)):
        pc = np.array([hexc(c) for c in stops], float); q = np.clip((L - .3) / .7 * 3, 0, 2.999); i = np.floor(q).astype(int); f = (q - i)[..., None]; o = np.zeros_like(base); o[..., :3] = pc[i] * (1 - f) + pc[i + 1] * f; o[..., 3] = np.where(base[..., 3] > 0, 255 * a, 0); save_png(RP / "textures" / NS / "entity" / f"fx_ghost_{n}.png", o)

def props():
    ghost = lambda t: {"minecraft:type_family": {"family": ["hh_fx", "inanimate"]}, "minecraft:health": {"value": 1, "max": 1}, "minecraft:collision_box": {"width": .1, "height": .1}, "minecraft:physics": {"has_gravity": False, "has_collision": False}, "minecraft:pushable": {"is_pushable": False, "is_pushable_by_piston": False}, "minecraft:damage_sensor": {"triggers": [{"cause": "all", "deals_damage": "no"}]}, "minecraft:timer": {"looping": False, "time": t, "time_down_event": {"event": f"{NS}:leave", "target": "self"}}, "minecraft:conditional_bandwidth_optimization": {}}
    gone, leave = {f"{NS}:gone": GONE["components"]}, {f"{NS}:leave": {"add": {"component_groups": [f"{NS}:gone"]}}}
    for n, t, mat in (("rubble", 2.25, "entity_emissive_alpha"), ("cage", 30, "entity_emissive_alpha"), ("chunk", 30, "entity_emissive_alpha"), ("dome", 12, "entity_alphablend")):
        bp(n, ghost(t), gone, leave, spawnable=False); rp(n, f"fx.{n}", {"main": f"fx.{n}"}, ["main"], mat, rc="controller.render.hh.prop")
    # copies of a person: a speed ghost, a decoy that draws attackers, and a double that fights beside its owner
    tint = {f"{NS}:tint": {"type": "int", "range": [0, 4], "default": 0, "client_sync": True}}; tex = {f"t{i}": f"textures/{NS}/entity/fx_ghost_{k}" for i, k in enumerate(GHOSTS)}; geo = {"default": "fx.afterimage"}
    bp("afterimage", ghost(.5), gone, leave, tint, spawnable=False); rp("afterimage", geo, {"main": "fx.afterimage"}, ["main"], "entity_alphablend", rc="controller.render.hh.ghost", tex=tex)
    still = {"minecraft:pushable": {"is_pushable": False, "is_pushable_by_piston": False}, "minecraft:damage_sensor": {"triggers": [{"cause": "all", "deals_damage": "no"}]}}
    bp("decoy", {**body(1.8, .6, 40, 0.0, ["hh_decoy", "player", "mob"], 1.0), **still, "minecraft:timer": {"looping": False, "time": 9, "time_down_event": {"event": f"{NS}:leave", "target": "self"}}}, gone, leave, tint, spawnable=False)
    rp("decoy", geo, {"idle": "npc.idle", "look": "npc.look"}, ["idle", "look"], "entity_alphablend", rc="controller.render.hh.ghost", tex=tex)
    ai = {"minecraft:behavior.float": {"priority": 0}, "minecraft:behavior.owner_hurt_by_target": {"priority": 1}, "minecraft:behavior.owner_hurt_target": {"priority": 2}, "minecraft:behavior.nearest_attackable_target": {"priority": 3, "must_see": True, "reselect_targets": True, "within_radius": 14, "entity_types": [{"filters": {"any_of": MON["any_of"] + [{"test": "is_family", "subject": "other", "value": "hh_dummy"}]}, "max_dist": 14}]}, "minecraft:behavior.leap_at_target": {"priority": 4, "yd": .36, "target_dist": .5}, "minecraft:behavior.melee_box_attack": {"priority": 5, "track_target": True, "speed_multiplier": 1.5, "cooldown_time": .55}, "minecraft:behavior.follow_owner": {"priority": 6, "speed_multiplier": 1.5, "start_distance": 5, "stop_distance": 2}}
    bp("double", {**body(1.8, .6, 30, .34, ["hh_double", "mob"], .2, attack={"damage": 5}), **ai, "minecraft:jump.static": {}, "minecraft:movement.basic": {}, "minecraft:navigation.walk": {"can_path_over_water": True, "avoid_damage_blocks": True}, "minecraft:follow_range": {"value": 20, "max": 20}, "minecraft:variable_max_auto_step": {"base_value": 1.0625, "controlled_value": 1.0625, "jump_prevented_value": .5625}, "minecraft:damage_sensor": {"triggers": [{"cause": "fall", "deals_damage": "no"}]}, "minecraft:tameable": {"probability": 0.0, "tame_items": "minecraft:golden_apple", "tame_event": {"event": f"{NS}:tamed", "target": "self"}}, "minecraft:timer": {"looping": False, "time": 17, "time_down_event": {"event": f"{NS}:leave", "target": "self"}}}, {**gone, f"{NS}:owned": {"minecraft:is_tamed": {}}}, {**leave, f"{NS}:tamed": {"add": {"component_groups": [f"{NS}:owned"]}}}, tint, spawnable=False)
    rp("double", geo, {"idle": "npc.idle", "walk": "npc.run", "attack": "npc.punch", "look": "npc.look", "c_gait": f"controller.animation.{NS}.gait", "c_strike": f"controller.animation.{NS}.strike"}, ["look", "c_gait", "c_strike"], "entity_alphablend", rc="controller.render.hh.ghost", tex=tex)
    bp("dummy", {**body(1.95, .8, 1000, 0.0, ["hh_dummy", "inanimate"], 1.0), "minecraft:pushable": {"is_pushable": False, "is_pushable_by_piston": False}}, {f"{NS}:gone": GONE["components"]}, {f"{NS}:leave": {"add": {"component_groups": [f"{NS}:gone"]}}})
    rp("dummy", "dummy", {"hit": "dummy.hit"}, [], egg=("#EAD9AE", "#CF2F26"))

def render():
    base = {"geometry": "Geometry.default", "materials": [{"*": "Material.default"}], "textures": ["Texture.default"]}
    rc = {"controller.render.hh.basic": base, "controller.render.hh.prop": {**base, "ignore_lighting": True}, "controller.render.hh.ghost": {**base, "ignore_lighting": True, "arrays": {"textures": {"Array.t": [f"Texture.t{i}" for i in range(5)]}}, "textures": [f"Array.t[query.property('{NS}:tint')]"]}, "controller.render.hh.graft": {**base, "geometry": "Geometry.graft", "textures": ["Texture.graft"]}, "controller.render.hh.vehicle": {**base, "part_visibility": [{"*": True}, {"driver": f"query.property('{NS}:npc')"}]}, "controller.render.hh.sedan": {**base, "arrays": {"textures": {"Array.p": [f"Texture.p{i}" for i in range(6)]}}, "textures": [f"Array.p[query.property('{NS}:paint')]"], "part_visibility": [{"*": True}, {"driver": f"query.property('{NS}:npc')"}]}, "controller.render.hh.citizen": {"arrays": {"geometries": {"Array.g": [f"Geometry.{j}" for j in JOBS]}, "textures": {"Array.t": [f"Texture.{j}" for j in JOBS]}}, "geometry": f"Array.g[query.property('{NS}:job')]", "materials": [{"*": "Material.default"}], "textures": [f"Array.t[query.property('{NS}:job')]"]}}
    write_json(RP / "render_controllers" / "hothouse.render_controllers.json", {"format_version": "1.10.0", "render_controllers": rc})
    man = {"events": {"hurt": "game.player.hurt", "death": "game.player.die", "step": {"sound": "", "volume": 0, "pitch": 1}}, "pitch": [.85, 1.15], "volume": .8}; del man["events"]["step"]
    snd = {f"{NS}:{n}": man for n in ("citizen", "runner", "halyard", "tungsten")}
    for k in ("zombie", "wolf", "skeleton"):
        for s in ("perennial", "wildtype", "daylily"): v = {"zombie": "mob.zombie", "wolf": "mob.wolf", "skeleton": "mob.skeleton"}[k]; snd[f"{NS}:subject_{k}_{s}"] = {"events": {"hurt": f"{v}.hurt", "death": f"{v}.death", "ambient": f"{NS}.subject.{dict(perennial='rootbound', wildtype='split', daylily='bloomed')[s]}"}, "pitch": {"zombie": [.85, 1], "wolf": [1.2, 1.4], "skeleton": [1.05, 1.2]}[k], "volume": .7}
    for s in ("perennial", "wildtype", "daylily"): snd[f"{NS}:subject_human_{s}"] = man
    write_json(RP / "sounds.json", {"entity_sounds": {"entities": snd}})

def emit():
    EGG.clear(); ghosts(); people(); subjects(); vehicles(); props(); render(); return len(list((BP / "entities").glob("*.json")))
