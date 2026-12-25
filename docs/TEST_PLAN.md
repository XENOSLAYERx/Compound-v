# Test plan

## Automatic
`tools/bds_test.sh <server> [groups]` copies the ready-made world and plays the groups, five at a time: about four minutes
for all of them, about one for up to five.

| Group | Covers |
|---|---|
| `lab` | Start, starting items, cells, knock out, drag, strap, all 12 outcomes, serum used on nobody goes into the player |
| `fight` | Seven powered characters each land a hit; five special moves each show their own tell |
| `street` | Citizens and traffic appear, move, stay on the road; signals change |
| `car` | Getting in, driving, carrying a captive, police, running somebody over, all eight vehicles |
| `world` | Second city, water, Laboratory Kit |
| `powers1` `powers2` `powers3` | Tap, hold and sneak of all twenty powers and bare hands: effects shown, damage, movement, effect allowance |
| `serum` | All three on yourself: used up, scene, power, mutation, wilting, skipping, five-power limit |
| `heroes` | Landing, fighting a monster, confronting a wanted player, surviving, retreating |
| `robbery` `fire` `hunt` | Each case from start to payment, with crews and vehicles |
| `film` | Starts by itself, shows both heroes, ends, skips; contracts; talking to people |
| `prop` | Diagnostic only; run it by name |

Tests drive the add-on through `/scriptevent hh:dev <order>`, which operators can also use. A mistake in the scripts is
written to the log as `HH FAULT` and fails the run.

`tools/validate.py` checks references between files, including every effect, sound and pose a script names and every value
an effect needs from its caller.

**Last run, 2026-12-25:** build passed; validate 0 problems (31,132 checks); server tests 0 failures in 14 groups (201 checks).

## By hand on a phone (nobody has done this yet)
1. Open `HOTHOUSE.mcworld`. You should wake up in the laboratory.
2. Walk outside. Is it smooth? If not, Casebook, Detail, Low.
3. Punch a citizen until they drop, tap them, walk, sneak to let go.
4. Tap a car to get in and drive. Is steering comfortable with the joystick?
5. Put somebody in the car, drive to the lab, get out, tap a table.
6. Hold Compound X and tap the person. Try Wild and Flash too.
7. Casebook, Travel, another city. How long before the street is there?
8. Drive across a bridge.
9. Listen: engine, horn, punches, powers, heartbeat. Too loud, too quiet?
10. Use Compound X while looking at nobody. Is the camera comfortable? Does sneak skip it?
11. Try a power in first person. Is the glow on the hand where it should be?
12. Stand on a street for ten seconds. The film should play once.
13. Casebook, Training yard, Effect theatre: which effects still look weak?
14. Casebook, Training yard, Developer desk, Start an event: robbery, then fire.
15. Wait four minutes with a Candle. It should become a person again.
