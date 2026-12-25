# Test plan

## Automatic
`tools/bds_test.sh <server>` copies the ready-made world and plays five groups at once, in about a minute.

| Group | Covers |
|---|---|
| `lab` | Start, starting items, cells, knock out, drag, strap, all 12 outcomes, sap used on nobody |
| `fight` | Seven powered characters each land a hit; five special moves each show their own tell |
| `street` | Citizens and traffic appear, move, stay on the road; signals change |
| `car` | Getting in, driving, carrying a captive, police, running somebody over, all eight vehicles |
| `world` | Second city, water, Laboratory Kit |
| `prop` | Diagnostic only; run it by name |

`tools/validate.py` checks references between files.

**Last run, 2026-12-25:** build passed; validate 0 problems; server tests 0 failures in 5 groups (88 checks).

## By hand on a phone (nobody has done this yet)
1. Open `HOTHOUSE.mcworld`. You should wake up in the laboratory.
2. Walk outside. Is it smooth? If not, Casebook, Detail, Low.
3. Punch a citizen until they drop, tap them, walk, sneak to let go.
4. Tap a car to get in and drive. Is steering comfortable with the joystick?
5. Put somebody in the car, drive to the lab, get out, tap a table.
6. Hold a sap and tap the person. Watch all three.
7. Casebook, Travel, another city. How long before the street is there?
8. Drive across a bridge.
9. Listen: engine, horn, punches, sap sounds. Too loud, too quiet?
10. Wait four minutes with a Candle. It should become a person again.
