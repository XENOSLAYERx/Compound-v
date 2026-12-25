"""Entity definitions for both packs. Citizens and adjusters are steered by script along routes from city.py, so they
carry no pathfinding goals; laboratory subjects use the game's own AI."""
from .core import *
JOBS = ["paramedic", "firefighter", "police", "reporter", "cook", "courier", "builder", "clerk"]
ACTS = ["move", "work", "talk", "cower", "flee", "down", "treat", "arrest", "cheer", "surrender", "air"]
EGG = {}
def bp(n, comp, groups=None, events=None, props=None, spawnable=True, summon=True):
    d = {"identifier": f"{NS}:{n}", "is_spawnable": spawnable, "is_summonable": summon}
    if props: d["properties"] = props
    e = {"description": d, "components": comp}
    if groups: e["component_groups"] = groups
    if events: e["events"] = events
    write_json(BP / "entities" / f"{n}.json", {"format_version": "1.21.80", "minecraft:entity": e})
def rp(n, geo, anims, animate, mat="entity_emissive_alpha", egg=None, rc="controller.render.hh.basic", extra=None, scale=None):
    one = isinstance(geo, str); names = {"default": geo} if one else geo; d = {"identifier": f"{NS}:{n}", "materials": {"default": mat}, "textures": {k: f"textures/{NS}/entity/{v.replace('.', '_')}" for k, v in names.items()}, "geometry": {k: f"geometry.{NS}.{v}" for k, v in names.items()},
         "animations": {k: v if v.startswith("controller.") else f"animation.{NS}.{v}" for k, v in anims.items()}, "scripts": {"animate": animate}, "render_controllers": [rc]}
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
    bp("citizen", {**body(1.9, .6, 20, .25, ["citizen", "mob"]), **step, **nofall, **HEAD}, {f"{NS}:gone": GONE["components"]}, {**leave, "minecraft:entity_spawned": {"randomize": [{"weight": 1, "set_property": {f"{NS}:job": i}} for i in range(8)]}}, {**ACT(), **job})
    work = {f"work{i}": f"work.{j}" for i, j in enumerate(JOBS)}
    npc = {k: f"npc.{k}" for k in ("idle", "walk", "run", "talk", "cower", "flee", "down", "treat", "arrest", "cheer", "surrender", "look", "hurt")}
    ctl = {"c_main": f"controller.animation.{NS}.citizen", "c_hurt": f"controller.animation.{NS}.hurt"}
    lookq = {"look": f"query.property('{NS}:act') == 'move' || query.property('{NS}:act') == 'talk'"}
    rp("citizen", {j: f"citizen.{j}" for j in JOBS}, {**npc, **work, **ctl}, [lookq, "c_main", "c_hurt"], rc="controller.render.hh.citizen", egg=("#2D5A92", "#EEF1EA"))
    bp("runner", {**body(1.9, .6, 30, .3, ["runner", "mob"], .3), **step, **nofall}, {f"{NS}:gone": GONE["components"]}, leave, ACT())
    rp("runner", "runner", {**npc, **work, **ctl, "punch": "npc.punch"}, ["look", "c_main", "c_hurt"], egg=("#5A7A3A", "#D8F09A"))
    glide = {f"{NS}:gone": GONE["components"], f"{NS}:airborne": {"minecraft:physics": {"has_gravity": False}}}
    air = {**leave, f"{NS}:lift": {"add": {"component_groups": [f"{NS}:airborne"]}}, f"{NS}:land": {"remove": {"component_groups": [f"{NS}:airborne"]}, "add": {"component_groups": [f"{NS}:grounded"]}}}; glide[f"{NS}:grounded"] = {"minecraft:physics": {"has_gravity": True}}
    for n, w, a, egg in (("halyard", "halyard.walk", "halyard.swing", ("#F27A1E", "#1F9A8C")), ("tungsten", "npc.walk", "tungsten.glide", ("#D8722E", "#F0B848"))):
        bp(n, {**body(1.95, .65, 200, .3, ["adjuster", "mob"], .9), **step, **nofall, **HEAD}, glide, air, ACT())
        rp(n, n, {"idle": f"{n}.idle", "walk": w, "air": a, "look": "npc.look", "talk": "npc.talk", "hurt": "npc.hurt", "act1": "halyard.haul" if n == "halyard" else "tungsten.arc", "c_main": f"controller.animation.{NS}.adjuster", "c_hurt": f"controller.animation.{NS}.hurt"}, [{"look": f"query.property('{NS}:act') != 'air'"}, "c_main", "c_hurt"], egg=egg)

FOE = {"any_of": [{"test": "is_family", "subject": "other", "value": f} for f in ("player", "citizen", "adjuster", "subject_stable", "subject_brief")]}
MON = {"any_of": [{"test": "is_family", "subject": "other", "value": "subject_wild"}, {"all_of": [{"test": "is_family", "subject": "other", "value": "monster"}, {"test": "is_family", "subject": "other", "operator": "!=", "value": "subject"}]}]}
def subjects():
    """Nine outcomes: Perennial makes a loyal, stable animal; Wildtype a hostile, erratic one; Daylily a brief, gentle one."""
    calm, wake = f"{NS}:sedated", f"{NS}:awake"
    T = {"zombie": (1.95, .7), "wolf": (1.0, .8), "skeleton": (1.95, .6)}
    S = {  # hp, speed, knockback resistance, attack, melee options, gait animation set
        "zombie_perennial": (90, .2, .9, 10, dict(speed_multiplier=1.1, cooldown_time=1.8), dict(idle="rootbound.idle", walk="rootbound.walk", attack="rootbound.attack"), ("#74A052", "#FFA62E"), 1.25),
        "zombie_wildtype": (60, .24, .4, 7, dict(speed_multiplier=1.3, cooldown_time=1.1), dict(idle="split.idle", walk="split.walk", attack="split.attack"), ("#7A8AA0", "#FF4AAC"), 1.05),
        "zombie_daylily": (30, .27, 0, 3, dict(speed_multiplier=1.2, cooldown_time=1.0), dict(idle="bloomed.idle", walk="bloomed.walk", attack="bloomed.attack", more="bloomed.fire"), ("#8CC45A", "#FF7A60"), 1.0),
        "wolf_perennial": (50, .33, .6, 7, dict(speed_multiplier=1.5, cooldown_time=1.2), dict(idle="wolf.idle", walk="wolf.trot", attack="wolf.bite"), ("#A8895E", "#FFA62E"), 1.25),
        "wolf_wildtype": (34, .38, .1, 6, dict(speed_multiplier=1.5, cooldown_time=.7), dict(idle="wolf.idle", walk="wolf.bound", attack="wolf.bite", more="wolf.tails"), ("#4A4470", "#2EE8D0"), 1.1),
        "wolf_daylily": (20, .42, 0, 3, dict(speed_multiplier=1.4, cooldown_time=.8), dict(idle="wolf.idle", walk="wolf.prance", attack="wolf.bite", more="wolf.ruff"), ("#F4DCC0", "#FF7A60"), 1.0),
        "skeleton_perennial": (40, .25, .3, 4, None, dict(idle="skel.idle", walk="npc.walk", attack="skel.strike", aim="skel.aim", more="skel.core"), ("#E2DDCC", "#E88A1C"), 1.05),
        "skeleton_wildtype": (36, .3, .1, 4, dict(speed_multiplier=1.4, cooldown_time=.45), dict(idle="skel.idle", walk="npc.walk", attack="skel.strike", more="skel.extra"), ("#E2DDCC", "#A83A98"), 1.0),
        "skeleton_daylily": (24, .28, 0, 2, dict(speed_multiplier=1.1, cooldown_time=1.4), dict(idle="skel.idle", walk="npc.walk", attack="skel.strike", more="skel.crown"), ("#E2DDCC", "#5FA046"), 1.0)}
    for n, (hp, sp, kb, atk, melee, an, egg, sc) in S.items():
        kind, sap = n.split("_"); h, w = T[kind]; wild, brief = sap == "wildtype", sap == "daylily"; fam = ["subject", {"perennial": "subject_stable", "wildtype": "subject_wild", "daylily": "subject_brief"}[sap], "mob"] + (["monster"] if wild else [])
        c = {**body(round(h * sc, 2), round(w * sc, 2), hp, sp, fam, kb, attack={"damage": atk}, scale={"value": sc}), "minecraft:jump.static": {}, "minecraft:can_climb": {}, "minecraft:movement.basic": {}, "minecraft:navigation.walk": {"can_path_over_water": True, "avoid_damage_blocks": True, "can_open_doors": True}, "minecraft:follow_range": {"value": 20, "max": 20}, **HEAD, "minecraft:behavior.float": {"priority": 0}, "minecraft:behavior.random_stroll": {"priority": 7, "speed_multiplier": .8}}
        c["minecraft:damage_sensor"] = {"triggers": [{"cause": "fall", "deals_damage": "no"}]}
        ai = {"minecraft:behavior.hurt_by_target": {"priority": 1, **({} if wild else {"entity_types": [{"filters": {"none_of": [{"test": "is_family", "subject": "other", "value": f} for f in ("player", "citizen", "adjuster")]}}]})}, "minecraft:behavior.nearest_attackable_target": {"priority": 2, "must_see": True, "reselect_targets": True, "within_radius": 16, "entity_types": [{"filters": FOE if wild else MON, "max_dist": 16}]}}
        if melee: ai["minecraft:behavior.melee_box_attack"] = {"priority": 3, "track_target": True, **melee}
        else: ai["minecraft:behavior.ranged_attack"] = {"priority": 3, "attack_interval_min": 1.2, "attack_interval_max": 1.8, "attack_radius": 14.0, "speed_multiplier": 1.1}; c["minecraft:shooter"] = {"def": "minecraft:arrow"}; c["minecraft:equipment"] = {"table": "loot_tables/hh/bow.json"}
        if not wild: ai["minecraft:behavior.follow_owner"] = {"priority": 5, "speed_multiplier": 1.25, "start_distance": 7, "stop_distance": 3}; c["minecraft:tameable"] = {"probability": 0.0, "tame_items": "minecraft:golden_apple", "tame_event": {"event": f"{NS}:tamed", "target": "self"}}
        if kind == "wolf": ai["minecraft:behavior.leap_at_target"] = {"priority": 3, "yd": .42 if sap != "perennial" else .3, "target_dist": .4}
        groups = {f"{NS}:gone": GONE["components"], wake: ai, calm: {"minecraft:movement": {"value": 0.0}, "minecraft:is_sheared": {}}, f"{NS}:owned": {"minecraft:is_tamed": {}}}
        ev = {f"{NS}:leave": {"add": {"component_groups": [f"{NS}:gone"]}}, "minecraft:entity_spawned": {"add": {"component_groups": [wake]}}, f"{NS}:sedate": {"remove": {"component_groups": [wake]}, "add": {"component_groups": [calm]}}, f"{NS}:rouse": {"remove": {"component_groups": [calm]}, "add": {"component_groups": [wake]}}, f"{NS}:tamed": {"add": {"component_groups": [f"{NS}:owned"]}}}
        bp(f"subject_{n}", c, groups, ev, {f"{NS}:calm": {"type": "bool", "default": False, "client_sync": True}})
        a = {**{k: v for k, v in an.items() if k != "more"}, "look": "npc.look", "c_gait": f"controller.animation.{NS}.gait", "c_strike": f"controller.animation.{NS}.strike"}; on = ["look", "c_gait", "c_strike"]
        if "more" in an: a["more"] = an["more"]; on.append("more")
        if "aim" in an: a["c_aim"] = f"controller.animation.{NS}.aim"; on.append("c_aim")
        rp(f"subject_{n}", f"subject.{n}", a, on, egg=egg)
    write_json(BP / "loot_tables" / "hh" / "bow.json", {"pools": [{"rolls": 1, "entries": [{"type": "item", "name": "minecraft:bow", "weight": 1}]}]})

def props():
    ghost = lambda t: {"minecraft:type_family": {"family": ["hh_fx", "inanimate"]}, "minecraft:health": {"value": 1, "max": 1}, "minecraft:collision_box": {"width": .1, "height": .1}, "minecraft:physics": {"has_gravity": False, "has_collision": False}, "minecraft:pushable": {"is_pushable": False, "is_pushable_by_piston": False}, "minecraft:damage_sensor": {"triggers": [{"cause": "all", "deals_damage": "no"}]}, "minecraft:timer": {"looping": False, "time": t, "time_down_event": {"event": f"{NS}:leave", "target": "self"}}, "minecraft:conditional_bandwidth_optimization": {}}
    for n, t, mat in (("afterimage", .5, "entity_alphablend"), ("rubble", 2.25, "entity_emissive_alpha"), ("cage", 30, "entity_emissive_alpha")):
        bp(n, ghost(t), {f"{NS}:gone": GONE["components"]}, {f"{NS}:leave": {"add": {"component_groups": [f"{NS}:gone"]}}}, spawnable=False); rp(n, f"fx.{n}", {"main": f"fx.{n}"}, ["main"], mat, rc="controller.render.hh.prop")
    bp("dummy", {**body(1.95, .8, 1000, 0.0, ["hh_dummy", "inanimate"], 1.0), "minecraft:pushable": {"is_pushable": False, "is_pushable_by_piston": False}}, {f"{NS}:gone": GONE["components"]}, {f"{NS}:leave": {"add": {"component_groups": [f"{NS}:gone"]}}})
    rp("dummy", "dummy", {"hit": "dummy.hit"}, [], egg=("#EAD9AE", "#CF2F26"))

def render():
    base = {"geometry": "Geometry.default", "materials": [{"*": "Material.default"}], "textures": ["Texture.default"]}
    rc = {"controller.render.hh.basic": base, "controller.render.hh.prop": {**base, "ignore_lighting": True}, "controller.render.hh.citizen": {"arrays": {"geometries": {"Array.g": [f"Geometry.{j}" for j in JOBS]}, "textures": {"Array.t": [f"Texture.{j}" for j in JOBS]}}, "geometry": f"Array.g[query.property('{NS}:job')]", "materials": [{"*": "Material.default"}], "textures": [f"Array.t[query.property('{NS}:job')]"]}}
    write_json(RP / "render_controllers" / "hothouse.render_controllers.json", {"format_version": "1.10.0", "render_controllers": rc})
    man = {"events": {"hurt": "game.player.hurt", "death": "game.player.die", "step": {"sound": "", "volume": 0, "pitch": 1}}, "pitch": [.85, 1.15], "volume": .8}; del man["events"]["step"]
    snd = {f"{NS}:{n}": man for n in ("citizen", "runner", "halyard", "tungsten")}
    for k in ("zombie", "wolf", "skeleton"):
        for s in ("perennial", "wildtype", "daylily"): v = {"zombie": "mob.zombie", "wolf": "mob.wolf", "skeleton": "mob.skeleton"}[k]; snd[f"{NS}:subject_{k}_{s}"] = {"events": {"hurt": f"{v}.hurt", "death": f"{v}.death", "ambient": f"{NS}.subject.{dict(perennial='rootbound', wildtype='split', daylily='bloomed')[s]}"}, "pitch": {"zombie": [.85, 1], "wolf": [1.2, 1.4], "skeleton": [1.05, 1.2]}[k], "volume": .7}
    write_json(RP / "sounds.json", {"entity_sounds": {"entities": snd}})

def emit():
    EGG.clear(); people(); subjects(); props(); render(); return len(list((BP / "entities").glob("*.json")))
