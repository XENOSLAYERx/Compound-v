# Asset bible

Every model, texture, animation, particle, sound and building is made by code in `tools/`. Nothing is downloaded,
sampled or copied, and no reference picture is stored in this repository.

## Style
- One texture pixel per model unit, hard-edged shading, saturated colour, chunky layered pieces.
- One bold idea per character, readable as a silhouette from 20 blocks.
- Powered characters are drawn like Minecraft superhero skins: standard blocky bodies, flat colour in soft two-pixel
  patches, and a costume made of big plain shapes (collar, belt, gloves, boots, one chest mark).
- Each serum is a team: **Compound X** green and gold strong heroes with capes, **Wild** black and violet villains with
  one magenta and one teal hand, **Flash** fire in place of hair and hands.
- No extras. The owner turned down antlers, crowns, staffs, tanks and hats: "this is good" was the plain version.
- An animal or monster stays itself first. The zombie is a green zombie, the skeleton shows its bones.
- Skeleton faces are approved as they are. Do not redraw them.
- No gore. People are knocked out, never cut or bled.

## Sources
| Asset | Made in |
|---|---|
| Citizens, heroes | `tools/hh/cast.py` |
| Zombie, wolf and skeleton outcomes | `tools/hh/mobs.py` |
| Changed people | `tools/hh/grafts.py`: the citizen's own head and hair, with a full costume below |
| Vehicles | `tools/hh/vehicles.py` |
| Animations | `tools/hh/anims.py` |
| Blocks, signs, street furniture | `tools/hh/blocks.py`, `cityblocks.py` |
| Buildings, laboratory, cities | `tools/hh/city.py`, `metro.py` |
| Particles | `tools/hh/particles.py`, sprites in `fxart.py`, shared parts in `fxkit.py` |
| Player poses, glowing hands, injectors | `tools/hh/poses.py`, `attach.py` |
| Icons | `tools/hh/items.py` |
| Sounds | `tools/hh/sounds.py` and `powersounds.py`, from oscillators and filtered noise |

## What was looked at
Studied for proportion, colour and layout only. None of it was traced or shipped.
- About 30 street photographs of New York from the public COCO image set, for window rhythm, cornices, fire escapes,
  water towers, taxis and crossings.
- Vehicle photographs from the public Open Images set.
- Proportions of the vanilla zombie, wolf and skeleton, so the changed ones still read as those animals.
- The owner's style pictures and the reference list in `docs/brief/`.
- Published descriptions of hero and villain costumes, for what makes one read (few colours, one mark, clear outline).
  No character, emblem or costume was taken from them.

## Budgets
| What | Now | Limit |
|---|---|---|
| Texture memory | 24.9 MB | 32 MB |
| Heaviest model (bus) | 696 faces | 1,000 |
| Largest texture side | under 1,024 px | 1,024 px |
| Add-on file | 4.7 MB | 10 MB |

## Pictures in `docs/previews/`
`cast`, `mobs`, `changed_people`, `skeletons`, `vehicles`, `city`, `cities`, `lab`. All come from `tools/preview/`, not the game.
