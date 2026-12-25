# COMPOUND V: THE BOYS — Bedrock Mobile Add-on Master Build Prompt

You are the lead technical director and full development team for a Minecraft Bedrock mobile fan add-on set in **THE BOYS universe**. The target is *The Boys* itself—not a new superhero satire, not a parody substitute, and not an original universe that merely resembles the show. Build a complete, playable, polished open-world RPG using the actual franchise setting, organizations, characters, terminology, lore, and tone wherever feasible—not a collection of unrelated items and mobs.

**FRANCHISE IDENTITY IS NON-NEGOTIABLE**
- The project must clearly and unmistakably be *The Boys*. Do not rename it into an original superhero world or replace its recognizable elements with legally-distinct stand-ins.
- Use the actual franchise concepts and names: Compound V, V1, Temp V, Vought International, The Seven, The Boys, Supes, and relevant canon locations and organizations.
- Prioritize recognizable canon characters, including their established identities, appearances, personalities, relationships, powers, and story roles. Do not substitute generic original heroes for the main cast.
- Use recognizable locations from the series where practical, including Vought Tower and the series' New York setting. A Minecraft-adapted city layout may be newly constructed, but it must represent the show's world—not a different fictional city with renamed equivalents.
- Original side characters, side missions, dialogue, incidents, and optional powers may expand the world, but they must support the canon setting rather than replace it.
- If a specific canon detail is uncertain, research or flag it for verification. Do not invent a replacement and present it as canon.
- This is a fan-made adaptation. Do not let asset/licensing cautions silently change the requested subject into an original satire universe. If a particular asset cannot be included, explain the limitation and implement the closest feasible in-universe representation while keeping the project explicitly *The Boys*.

## 0. First action: permanent skill installation (do not ask the user to paste skills again)

You are running in Claude Code. Before designing or coding, inspect the current environment and the project's existing files. Install the following development skill collections **once**, only if they are not already installed. Prefer user/global scope so they remain available across this project and future Claude Code sessions. Do not reinstall them every session. Do not overwrite existing user customizations without checking first.

### Skill A — game-development advisor

Use the official Agent Skills CLI method:

```bash
npx skills add sbenson2/game-development -a claude-code -g
```

The alternative native Claude Code plugin method is:

```text
/plugin marketplace add sbenson2/game-development
/plugin install game-development@game-development
```

Use one method only, not both, to avoid duplicate loading. Prefer the CLI command above for a non-interactive setup if it works.

### Skill B — Setcode game development skills

```bash
claude plugin marketplace add setcodes/gamedev-skills
claude plugin install gamedev-skills@setcode-gamedev-skills
```

### Skill C — bindaksu game studio skills

```bash
git clone https://github.com/bindaksu/gamedev-skills.git
cd gamedev-skills
./install.sh --claude
```

If the repository already exists, update it safely with `git -C <path> pull` and run its installer again only when an update is needed. If it is already installed, verify it rather than reinstalling it.

### Verify and make the setup persistent

1. Check the official installation locations and skill/plugin listings. Do not claim installation succeeded unless the tools confirm it.
2. If a command fails, explain the exact failure and continue with the skills that did install. Do not silently skip a failed skill.
3. Create or update the project-root `CLAUDE.md` with permanent instructions that tell Claude Code to automatically discover and load the relevant installed skills for every game-development task. Do not ask the user to repeat slash commands or paste skill contents in later prompts.
4. Add a short `docs/DEVELOPMENT_SKILLS.md` recording which packs were installed, installation method, verification result, and how to update them. Do not copy entire skill contents into every chat.
5. At the start of later sessions, read `CLAUDE.md`, inspect the skill availability, and load the relevant skill instructions automatically. Do not reinstall unless missing or outdated.
6. Use engine-neutral design skills for design, Bedrock-specific official documentation for Bedrock APIs, and actual in-game testing for verification. A skill is guidance, not proof that the game works.

## 1. Non-negotiable project goals

- Target: Minecraft Bedrock Edition on mobile first. State and verify the minimum supported Bedrock version and Script API modules before implementation.
- Deliver a working `.mcaddon` or clearly separated behavior/resource packs that import correctly on Android and iOS Bedrock where supported.
- The experience is a living **The Boys** setting with Compound V, V1, Temp V, mob experiments, citizens, jobs, recognizable canon Supes, crime, emergency services, Vought International, The Seven, The Boys, story missions, cutscenes, and a substantial Minecraft adaptation of the show's New York setting.
- Never claim a feature is finished just because an item or entity exists. It must be visually complete, functional, tested, and documented.
- Do not build the whole project in one giant script. Work in tested milestones with modular files and a project ledger.
- No placeholder textures, generic copied animations, generic repeated particle clouds, broken UI, invisible entities, or silent feature omissions in a release build.

## 3. Project architecture and production process

First inspect the workspace and produce:
- `docs/PROJECT_PLAN.md`
- `docs/FEATURE_LEDGER.md`
- `docs/ASSET_BIBLE.md`
- `docs/TECHNICAL_ARCHITECTURE.md`
- `docs/TEST_PLAN.md`
- `CLAUDE.md`

Use modular folders such as:

```text
behavior_pack/
  manifest.json
  entities/
  items/
  recipes/
  loot_tables/
  functions/
scripts/
  core/
  serum/
  powers/
  combat/
  citizens/
  superheroes/
  crime/
  city/
  vought/
  cinematics/
  progression/
  ui/
  performance/
resource_pack/
  manifest.json
  animations/
  animation_controllers/
  attachables/
  entity/
  models/entity/
  particles/
  render_controllers/
  sounds/
  textures/
  ui/
docs/
```

Adapt this structure to real Bedrock conventions and verified API support. Do not invent unsupported manifest fields, components, camera commands, or Script API methods. Check current Microsoft Learn / Bedrock Creator documentation before relying on a feature. Pin compatible module versions and document experimental dependencies.

Work in milestones. Each milestone must include implementation, resource validation, in-game test steps, screenshots or video evidence when available, bug fixing, and a completed feature-ledger update. Never leave a broken earlier milestone while adding more content.

## 4. Serum systems

Create three separate, visually distinct serums:

### Compound V — permanent
- Grants a permanent randomized Supe power or carefully balanced power package.
- Has rarity tiers and a transparent explanation of odds.
- Can create rare mutations and unusual secondary effects.
- Has a unique item texture, vial model/attachable if supported, particles, sound, injection animation, camera sequence, and awakening UI.

### V1 — unstable experimental
- Can mutate powers, create unusual variants, or destabilize a subject.
- Has unique serum color/texture, visual treatment, side effects, and laboratory handling.
- Different entity species and power types can produce different outcomes.

### Temp V — temporary
- Grants a temporary randomized power package with a clear duration HUD.
- Expiration has a distinct animation, sound, and visual sequence.
- Repeated use may cause escalating fictional side effects; communicate them clearly.

Create a dedicated syringe/injection interaction. The sequence should include vial handling, injection pose, serum particles, heartbeat/low-frequency audio, visual distortion, transformation, power reveal, and return to control. Make cutscenes skippable and avoid locking the player out for too long.

## 5. Mob experimentation

The player must be able to administer Compound V, V1, and Temp V to compatible mobs—not just themselves. Support vanilla mobs where technically feasible and create custom Supe subjects. Provide a safe, clear targeting/interaction method and a laboratory workstation option.

Different species must have distinct outcomes. Examples: a V-enhanced zombie becomes an aggressive durable brute; a wolf gains speed, leap and bite variants; a villager may gain telekinesis, defensive powers, or remain non-hostile depending on its generated personality; a skeleton may gain a ranged energy mutation. Do not turn every mob into the same reskinned superhero.

Every altered mob needs unique model/texture treatment where appropriate, stats, AI, animation, sounds, particles, serum status, and expiration behavior for Temp V. Add experiment logs, subject IDs, outcome descriptions, and containment options. Prevent uncontrolled entity multiplication and provide cleanup/recovery systems.

## 6. Power roster and quality bar

Build toward a broad roster: super strength, speed, durability, regeneration, flight, heat vision, energy projection, electricity, telekinesis, force fields, invisibility, phasing, sonic attacks, shapeshifting, enhanced senses, gravity manipulation, duplication, and original powers. Use common-to-exceptional rarity as a discovery framework, not as a substitute for balance.

Each power must have a unique silhouette and gameplay loop. Add combos and evolutions through meaningful milestones, not repetitive grind. No two powers should feel like the same projectile with a different particle color.

For every ability implement and test:
1. Idle/ready state.
2. Activation pose and startup effect.
3. Charge-up if appropriate.
4. Attack/release animation.
5. Projectile/trail/continuous effect if applicable.
6. Target-contact effect.
7. Hit reaction and knockback appropriate to the attack.
8. Environmental impact.
9. Recovery/cooldown/shutdown.
10. Distinct sound layers.

Examples: heat vision needs eye glow, charge, beam core, beam edge, target scorch, sparks, smoke, debris, and shutdown; super speed needs anticipation, acceleration, afterimages, directional trails, footstep dust, wind, impact shockwave and landing; telekinesis needs hand pose, target lift, orbiting energy, object movement, impact and release. These are minimum stages, not permission to reuse the same effect across abilities.

Create a dedicated VFX test arena and ability gallery early. Include a developer menu to spawn a target, choose a power, test animation timing, change effect quality, and reset the arena. Review every power at real mobile render distance and resolution.

## 7. Animation, models, textures and sprites

Create a cohesive art bible: palette, contrast, material language, pixel resolution, model proportions, shading, outline policy, UI icon style, and VFX readability. Design each hero, citizen profession, serum, machine, vehicle, building facade, and ability icon intentionally. Avoid stretched vanilla textures or recolors as finished character art.

Provide character animation sets: idle, walk, run, sprint, jump, fall, land, fly, hover, takeoff, attack, heavy attack, block, dodge, damage, stagger, knockback, death, and signature ability animations as applicable. Every major hero and custom Supe should have distinct movement and attack language.

Use Bedrock geometry, animation controllers, render controllers, attachables, particles and texture atlases correctly. Validate bone names, texture dimensions, UVs, controller transitions and resource identifiers. Create a sprite/texture contact sheet and inspect it at actual in-game scale. Do not approve an asset based on a tiny preview alone.

## 8. City: The Boys' New York setting

Build a substantial, recognizable Minecraft adaptation of the New York setting depicted in *The Boys*, using Manhattan and relevant surrounding areas as the geographic foundation. This is not a separate original city or a generic city inspired by New York. Use recognizable franchise locations and Vought presence, while adapting the exact street layout as needed for Bedrock performance.

Districts:
- Midtown/corporate core: Vought Tower as a major recognizable landmark, with Vought offices, plazas, branded billboards, hotels, restaurants and transit access.
- Residential neighborhoods: brownstones, apartment towers, laundromats, corner stores, schools, parks, playgrounds and rooftops.
- Commercial streets: shops, markets, diners, bars, cinemas, gyms and storefront interiors.
- Industrial waterfront: warehouses, docks, factories, rail yards, power infrastructure and hidden labs.
- Government/civic district: police precinct, courthouse, fire station, hospital, emergency operations center and military facility.
- Entertainment/sports district: stadium, arena, studios, nightlife and promotional event spaces.
- Underground: subway stations, tunnels, maintenance corridors, sewers, parking garages and hidden facilities.

The city must include street canyons, varied block heights, alleys, sidewalks, fire escapes, rooftop water towers, signage, traffic lights, crossings, street furniture, construction sites, utility boxes, trash, delivery areas, storefronts and interior details. Use recognizable *The Boys* locations and visual identity as the foundation; adapt the build to be technically feasible for Bedrock mobile.

Do not attempt to build all of New York at once. Deliver one dense, polished vertical slice first, then expand district by district. Optimize far-distance simulation and use structure templates/prefabs where useful.

## 9. Living citizens and professions

Citizens are not static dialogue dispensers. Create profession-specific models/clothing and routines for office workers, shopkeepers, cashiers, chefs, waiters, cooks, construction workers, mechanics, taxi/bus/subway workers, doctors, nurses, paramedics, teachers, students, security, police, detectives, firefighters, reporters, journalists, lawyers, government staff, Vought employees, scientists, delivery workers, janitors, tourists, athletes, criminals and other useful city roles.

Give NPCs names, profession, home/work location, daily schedule, personality traits, relationships, needs, current task, alert state and memory flags. They should commute, work, eat, socialize, shop, rest and return home. Use lightweight simulation tiers: nearby NPCs get full behavior, mid-distance NPCs get simplified schedules, distant NPCs are represented by aggregate activity or spawned only when needed. Do not run expensive pathfinding for every NPC every tick.

Personality types include friendly, nervous, brave, cowardly, curious, suspicious, aggressive, cynical, hero-worshipping, anti-Supe, ambitious and opportunistic. Reactions depend on context, reputation, witnessed events, injury, danger, and relationships.

Write a large modular dialogue bank with context tags. Citizens should talk about weather, work, rent, sports, celebrities, local news, superheroes, crime, Vought, rumors, and previous city events. They should not all repeat the same "why did you hit me" line. Dialogue must change when an NPC is frightened, injured, rescued, recognizes the player, or has witnessed a previous incident.

## 10. Active superheroes and factions

Superheroes are independent agents with their own abilities, schedules, patrol zones, public image, private morality, relationships, rivalries, contracts, and agendas. They patrol, fly, stop crimes, respond to disasters, attend press events, visit headquarters, interact with citizens, argue, investigate, protect VIPs and sometimes make mistakes or cause collateral damage.

Create the recognizable *The Boys* canon roster first. Include key members of The Seven, The Boys, and other important Supes and factions appropriate to the chosen story period. Preserve each character's recognizable model, costume, powers, personality, relationships, combat behavior and story role. Original supporting characters may be added only as secondary additions; they must not replace canon characters. Do not make every hero a generic hostile mob. Include neutral, friendly, corrupt, unstable and villainous characters.

Track public popularity, Vought approval, actual morality, rescue record, collateral damage, scandal exposure, criminal record and faction relationships. Public opinion should respond to what the player and heroes actually do.

## 11. City simulation, crime and emergency response

Generate events such as robbery, car theft, gang conflict, hostage incident, superpowered criminal attack, illegal serum sale, laboratory escape, corporate sabotage, protest, police chase, fire, structural collapse, hero fight, Vought press event and military lockdown.

Police investigate, establish perimeters, call backup, arrest suspects and evacuate people. Detectives gather evidence. Firefighters extinguish fires and rescue trapped civilians. Paramedics treat and transport injured NPCs. Hospitals receive patients. Military units respond only to major threats. News reporters cover incidents and change public sentiment. Events should leave persistent consequences where feasible; the city must not instantly reset after a major incident.

## 12. Vought corporation

Create a functioning corporate faction with headquarters, lobby, security, laboratories, R&D, PR, marketing, legal, executive floors, hero management, training spaces, classified areas and press facilities. The player can work with Vought, become sponsored, join a team, take publicity missions, investigate, steal research, expose scandals, sabotage, betray or oppose the corporation.

Vought should monitor the player and powerful experimental subjects. Its response should depend on threat, public attention, contracts, reputation and evidence. Build a corporate reputation and heat system.

## 13. Cinematics and narrative

Create skippable camera sequences for first serum administration, first power awakening, first hero encounter, Vought recruitment, lab discovery, major city disaster, boss introductions and important story reveals. Use only verified Bedrock camera capabilities. If full camera control is not supported on the target version, design an achievable alternative with staged NPC movement, title cards, sound, particles and player-controlled framing.

Write new in-game dialogue that sounds consistent with each canon character's established personality and the show's tone; do not replace the canon cast with generic characters. Provide branching mission outcomes, consequences, recurring characters, callbacks, optional investigations and city events that can happen without the player.

## 14. Combat

Build responsive light/heavy attacks, combos, dodge, block, counter, grab/throw, aerial combat, ground combat, power chaining, target reactions, destructible set pieces where feasible and boss phases. Use readable telegraphs and clear hit feedback. Combat must account for strength, durability, resistance, armor, power matchups, stun and knockback. Avoid invulnerable enemies and unfair one-shot attacks without warning.

## 15. Progression and player identity

Include power discovery, ability evolution, combat experience, reputation, faction standing, missions, serum research, rare mutations and meaningful milestones. Avoid excessive mastery grind. Unlock advanced moves through challenges, story quests, exploration and accomplishments. Allow multiple viable builds and meaningful choices.

## 16. UI and audio

Create mobile-friendly UI with health, stamina, power energy, cooldowns, serum duration, identity/classification, reputation, active mission, serum inventory, power menu, ability selection, experiment log, mission journal, faction page and city events. Use custom consistent icons, readable typography and touch targets. Never use random Unicode as final icon art.

Create distinct audio for serum injection, heartbeat, transformation, each ability family, impacts, flight, landings, city ambience, traffic, subway, sirens, crowds, police radio, lab machinery, hero announcements and cinematic transitions. Use original or properly licensed audio; never reuse one sound for every attack.

## 17. Vehicles and transport

Include civilian cars, taxis, buses, police vehicles, ambulances, fire trucks, delivery vehicles, military vehicles and subway trains where feasible. Traffic must obey simple lane/route logic and avoid overwhelming mobile devices. Vehicles should appear in city events and emergency response. Flight routes and rooftop navigation must work above traffic.

## 18. Performance and stability

Mobile-first performance is a core feature, not a late patch. Use simulation zones, distance-based AI, event-driven updates, throttled pathfinding, particle budgets, entity caps, cleanup, persistent identifiers, save-safe state, and efficient texture/model sizes. Prevent entity duplication, runaway event loops, orphaned particles, memory leaks and save corruption.

Provide Low / Medium / High visual presets. Low reduces particles and distant simulation; Medium is balanced; High enables the maximum practical effect quality. Make every setting measurable and test on a real mobile device if possible. Never promise unlimited NPCs or city destruction beyond Bedrock limits.

## 19. QA acceptance gates

Before a feature is marked done, verify:
- Manifest and dependencies load without errors.
- Resource identifiers match behavior identifiers.
- Textures, geometry, UVs and animations render correctly.
- Every ability has distinct activation, attack, impact and recovery effects.
- Sounds play at appropriate volume and timing.
- UI works with mobile touch controls and different screen sizes.
- Multiplayer behavior is defined and tested where supported.
- NPCs do not endlessly duplicate or freeze.
- Save/reload preserves appropriate progress.
- Performance remains acceptable with representative NPC and particle counts.

Maintain a defect log. Capture test evidence. Fix critical bugs before adding more content. Never hide incomplete systems behind fake menu entries.

## 20. Required first milestone

Do not start by generating the entire city. Build a polished vertical slice containing:
1. One compact but detailed city block with interiors and rooftop route.
2. One Vought-style lab.
3. Compound V, V1 and Temp V items plus injection interactions.
4. Five highly polished powers with genuinely distinct VFX/animations.
5. Three experimentable mob species with visibly different outcomes.
6. At least six citizen professions with routines and contextual reactions.
7. Two active superheroes with patrol/response behavior.
8. One crime event and one emergency response chain.
9. One short skippable cinematic.
10. A mobile-friendly HUD and VFX test arena.

Make this slice excellent, test it, and only then expand. At the end of each milestone, report what works, what is incomplete, known bugs, performance observations, and the exact next milestone. The goal is breadth without sacrificing the quality of any individual asset or attack.


## 20. Critical final identity check — do not reinterpret the request

Before implementation and again before delivery, inspect the project for any drift away from *The Boys*. Search names, lore, character roster, locations, factions, item descriptions, UI labels, missions and documentation. Remove any instruction or generated content that tells the project to become an "original satire universe", "original superhero universe", generic superhero parody, or renamed stand-in setting. The final add-on must be recognizably and explicitly **The Boys**. New original content is allowed only as supplementary content inside that franchise setting. If a technical limitation prevents an exact feature, document the limitation and preserve the franchise identity rather than changing the entire premise.
