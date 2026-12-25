# Technical architecture

Minecraft Bedrock 1.26.70 or later, `@minecraft/server` 2.12.0 and `@minecraft/server-ui` 2.4.0. Stable APIs only, so no
experiments need switching on.

## Files
`tools/` is the source. `behavior_pack/`, `resource_pack/` and `dist/` are produced by it and never edited by hand.

| Command | Does |
|---|---|
| `python3 tools/build.py` | Builds both packs and `dist/HOTHOUSE.mcaddon` |
| `python3 tools/validate.py` | Checks every reference between files |
| `python3 tools/world.py <server>` | Makes `dist/HOTHOUSE.mcworld` by letting a server build New York |
| `tools/bds_test.sh <server>` | Plays the add-on with simulated players. Run `world.py` first |

## Scripts
| File | Job |
|---|---|
| `main.js` | Starts everything, items, first join |
| `lib.js` | Vectors, effects, and the per-player Low, Medium and High limits |
| `plan.js` | Pure arithmetic: which city, street and building belongs where |
| `world.js` | Places the city around players, laboratories, travel |
| `people.js` | Citizens: walking, fear, knock-outs, police |
| `captive.js` | Dragging, tables, cells, cars, using serums on people |
| `subjects.js` | The 12 outcomes and what each does |
| `traffic.js`, `signals.js` | Driving, moving and parked cars, lights |
| `powers/index.js` | Buttons, energy, cooldowns and the display for all powers |
| `powers/{beams,elements,body,mind,space}.js` | The twenty powers; `kit.js` is their toolbox, `fists.js` bare hands |
| `saps.js` | Compound X on yourself: odds, scene, mutations, running out |
| `fame.js` | Reputation, wanted level, Halcyon standing, credit, power levels |
| `talk.js` | Names, tempers, hours of the day, lines |
| `heroes.js` | Halyard and Tungsten |
| `events.js` | Robbery, fire, runaway graft, emergency vehicles and crews |
| `jobs.js`, `cinema.js` | Contracts; the arrival film |
| `yard.js` | Training yard, effect theatre, developer desk, `/scriptevent hh:dev` |
| `casebook.js` | Menus |

The build leaves out anything `main.js` does not reach.

## Effects
`fxkit.py` turns short descriptions into particle files, `fxart.py` draws the sprites, `particles.py` holds the 306 effects.
Every effect scales its count by the player's preset (`variable.q`). Each player also has an allowance of emitters per tick:
18 on Low, 36 on Medium, 80 on High. Effects marked extra are dropped first.

## The endless city
- A **tile** is 120 x 76 blocks: one avenue, one street, one block of buildings. A **city** is 8 x 10 tiles with a river on
  two sides. Neighbouring cities never share a style.
- `metro.py` cuts all buildings into 757 small structures. The layout is arithmetic, so only a list of finished tiles is
  saved.
- Building stops for the tick after 8 ms. No piece is over about 24,000 blocks, because one piece cannot be interrupted.
- One temporary ticking area, `hh_build`, holds the chunks while a tile is placed.

## Things learned the hard way
- Bedrock's script engine rejects `export const [a, b] = ...`.
- A property set on the tick an entity spawns reads back as its old value until the next tick. A random spawn event
  overwrote the job, so scripts now choose it.
- An unconscious person needs a low, wide touch box, otherwise a tap on the body misses.
- Touches arrive as an interact event, or through the entity's own `hh:touch` event. Both lead to `touch()`, which ignores
  the second.
- A particle's direction mode is `custom` or `derive_from_velocity`. Anything else is silently ignored.
- A player whose movement is locked for a scene cannot get into a vehicle either.
- Servers started side by side share `server.properties`, so `bds.py` starts them one after another.
- Simulated players do not keep far chunks loaded, so tests add their own ticking area.
