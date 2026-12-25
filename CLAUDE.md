# HOTHOUSE — project instructions

Minecraft Bedrock add-on, mobile first. An original superpowered New York RPG.

## Setting (read this before writing any content)
- The game is **HOTHOUSE**, an original world defined in `docs/WORLD_BIBLE.md`. Names, characters, costumes,
  organisations, serums and story all come from that file. The serum is called **Compound X** (with Wild and Flash versions).
- `docs/brief/` holds the owner's original brief, unedited. Follow it for **systems, scope, quality bar and process**.
  Do not follow it for setting: do not add characters, logos, costumes, props, places or plots from *The Boys* or any
  other existing franchise, renamed or not.

## For every task
1. Read `docs/PROJECT_PLAN.md`, `docs/FEATURE_LEDGER.md`, `docs/ASSET_BIBLE.md`, `docs/TECHNICAL_ARCHITECTURE.md`.
2. Load the installed skills that fit the task, without being asked. They are committed in `.claude/skills/`, so they are
   always present; never ask the owner to paste them. `docs/DEVELOPMENT_SKILLS.md` maps task to skill.
3. Do not reinstall skills each session. If `.claude/skills/` is incomplete, follow `docs/DEVELOPMENT_SKILLS.md`.
4. Check Bedrock formats and Script API against official sources (the `@minecraft/*` type packages, Mojang/bedrock-samples,
   Microsoft Learn). Never invent components, fields or methods.
5. Generated files are never hand-edited. Change `tools/` and run `python3 tools/build.py`.
6. Before calling anything done: `python3 tools/build.py && python3 tools/validate.py && tools/bds_test.sh`.
   State which of these ran. A server test does not prove how something looks on a phone; say so in the ledger.
7. Keep the ledger, test plan, asset bible and skills record current.
8. Mobile budget first; every ability keeps its own silhouette, motion, particles and sound.
9. Ship no reference photos. Record where every asset came from.
