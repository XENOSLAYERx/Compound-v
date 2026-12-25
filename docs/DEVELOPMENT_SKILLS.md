# Development skills

Installed 2026-12-25. All three packs are MIT licensed; licences are in `.claude/skill-licenses/`.

| Pack | Commit | Skills | Installed with | Verified by |
|---|---|---|---|---|
| sbenson2/game-development | `de100b6` | 1 | `npx skills add sbenson2/game-development -a claude-code -g -y` | files identical to source |
| setcodes/gamedev-skills | `096c224` | 3 | `claude plugin marketplace add` + `claude plugin install` | `claude plugin list` shows 1.1.0 enabled |
| bindaksu/gamedev-skills | `1ec60d3` | 46 | `./install.sh --claude` | files identical to source |

## Why they are also committed here
Global installs live in `~/.claude`, which is wiped when a cloud session ends. Declaring the plugin in project settings was
tested with an empty config folder and **did not** load. The 50 skills are therefore committed under `.claude/skills/`,
which Claude Code loads in every session, on any machine, with no download.

On a computer that opens this repo, nothing needs installing. Adding the global setcodes plugin as well would list its
three skills twice.

## Which skill for which task
| Task | Skill |
|---|---|
| Game feel, hit feedback, timing | `gamedev-game-feel-designer`, `game-development` (references/game-feel.md) |
| Powers, damage, enemies | `gamedev-combat-designer` |
| Particles, texture and model budgets | `gamedev-technical-artist` |
| HUD, menus, touch | `gamedev-hud-engineer`, `gamedev-ui-designer`, `gamedev-ux-designer` |
| Citizens, schedules, city events | `gamedev-simulation-designer`, `game-development` (references/ai.md) |
| World, dialogue | `gamedev-narrative-designer`, `gamedev-script-writer` |
| City layout | `gamedev-level-layout-designer` |
| Sound | `gamedev-audio-designer` |
| Performance | `gamedev-optimization-compatibility` |
| Testing, review | `gamedev-qa-verifier`, `gamedev-reviewer` |
| Accessibility, flashing effects | `gamedev-accessibility-specialist` |

Godot, Unity, Metal, backend, monetisation and store skills came with the packs and do not apply to a Bedrock add-on.

## Updating
Clone the pack, read what changed, copy its skill folders over `.claude/skills/`, and update the commit in the table.
