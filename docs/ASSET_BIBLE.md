# Asset bible

Every model, texture, animation, particle, sound and building is made by code in `tools/`. Nothing is downloaded,
sampled or copied, and no reference picture is stored in this repository.

## Style
- One texture pixel per model unit, hard-edged shading, saturated colour, chunky layered pieces.
- One bold idea per character, readable as a silhouette from 20 blocks.
- Each sap has its own language: **Perennial** bark and amber, **Wildtype** magenta and teal crystal that never mix,
  **Daylily** living fire.
- No gore. People are knocked out, never cut or bled.

## Sources
| Asset | Made in |
|---|---|
| Citizens, heroes | `tools/hh/cast.py` |
| Zombie, wolf and skeleton outcomes | `tools/hh/mobs.py` |
| Changed people | `tools/hh/grafts.py`, drawn over the same citizen |
| Vehicles | `tools/hh/vehicles.py` |
| Animations | `tools/hh/anims.py` |
| Blocks, signs, street furniture | `tools/hh/blocks.py`, `cityblocks.py` |
| Buildings, laboratory, cities | `tools/hh/city.py`, `metro.py` |
| Particles | `tools/hh/particles.py` |
| Sounds | `tools/hh/sounds.py`, from oscillators and filtered noise |

## What was looked at
Studied for proportion, colour and layout only. None of it was traced or shipped.
- About 30 street photographs of New York from the public COCO image set, for window rhythm, cornices, fire escapes,
  water towers, taxis and crossings.
- Vehicle photographs from the public Open Images set.
- Proportions of the vanilla zombie, wolf and skeleton, so the changed ones still read as those animals.
- The owner's style picture and the reference list in `docs/brief/`.

## Budgets
| What | Now | Limit |
|---|---|---|
| Texture memory | 11 MB | 32 MB |
| Heaviest model (bus) | 696 faces | 1,000 |
| Largest texture side | under 1,024 px | 1,024 px |
| Add-on file | 2.3 MB | 10 MB |

## Pictures in `docs/previews/`
`cast`, `mobs`, `changed_people`, `vehicles`, `city`, `cities`, `lab`. All come from `tools/preview/`, not the game.
