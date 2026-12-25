# Feature ledger

**Server** = passed on a Bedrock Dedicated Server 1.26.7x with simulated players (`tools/bds_test.sh`).
**Picture** = the real model, texture and pose drawn by our own viewer, not by Minecraft.
**Phone** = seen by a person in the game. Nothing has this yet.

| Feature | Server | Picture | Phone | Notes |
|---|---|---|---|---|
| Start inside the laboratory | yes | yes | no | Ready-made world only |
| Laboratory Kit builds a full laboratory | yes | yes | no | Clears a level space where you stand |
| Zombie, wolf and skeleton waiting in the cells | yes | n/a | no | Restock from the Casebook |
| Knock a citizen out | yes | yes | no | A few punches; quicker from behind |
| Drag, let go by sneaking | yes | yes | no | Stays within 2 blocks |
| Load a captive into a car, take them out at the lab | yes | no | no | |
| Strap to a table | yes | yes | no | |
| Compound X, Wild and Flash on people: Ironwood, Shatter, Candle | yes | yes | no | Keeps the person's face, hair and name, in a new costume |
| The three serums on zombies, wolves, skeletons | yes | yes | no | Nine outcomes |
| Special moves: Ironwood slam, Shatter slash, Candle dash, Splitback blink, Fourblade fury | yes | no | no | Never fired before 2026-12-25: the script read a field that does not exist |
| Candle turns back into the person after four minutes | no | n/a | no | Coded; the tests do not wait four minutes |
| Police step in when they see a drag | yes | n/a | no | |
| Citizens walk their streets | yes | yes | no | Eight professions |
| Traffic, parked cars, signals | yes | yes | no | About three moving cars near you |
| Eight vehicles: seats and doors | yes | yes | no | |
| Driving | sedan only | n/a | no | Up to about 50 km/h; handling needs a human |
| Cars knock people over | yes | n/a | no | |
| Four city styles, built as you travel | one new city | yes | no | Costa checked on the server; the others in pictures |
| Rivers and bridges | water only | yes | no | Nobody has driven across one |
| Building Permit: city in your own world | no | n/a | no | Warns first; it replaces the ground |
| **Inject yourself**: needle, heartbeat, change, icon roulette, reveal by rarity | yes | no | no | Server checks the scene runs, ends, can be skipped with sneak and gives the power. The camera work has never been seen |
| Compound X keeps five powers; Wild adds one of ten mutations; Flash runs out | yes | n/a | no | Running out was triggered by the test, not waited for. Heavier comedowns after repeat doses are coded, not tested |
| **Twenty powers**, three moves each | yes, all 60 | yes | no | Each move fires, changes something and shows at least 14 effects (first jab: 10) |
| Bare hands: combo, block, counter, dodge, throw | combo, block, dodge | no | no | Counter timing not tested |
| Glowing hands, injectors, first-person arm | loads | yes | no | First person cannot be drawn by our viewer |
| Energy, cooldown, serum, wanted and mission display | no | icons only | no | |
| Power levels, reputation, wanted stars, Halcyon standing, credit | partly | n/a | no | Pay, standing and wanted checked; the climb to level 5 is not |
| **Halyard and Tungsten**: patrol, land, fight monsters, answer calls, confront a wanted player, retreat when beaten | yes | yes | no | |
| **Robbery**: runner, police car, ambulance, arrest, payment | yes | n/a | no | The menu for letting the runner go is not tested |
| **Fire**: trapped person, rescue, engine, hoses, paramedic, putting it out with ice | yes | n/a | no | |
| Runaway graft, and the boss contract | yes | n/a | no | |
| Contracts: delivery, rooftop run, first on the scene, boss, range | boss finished; delivery and roof started | n/a | no | |
| Citizens with names, tempers, hours of the day and answers | yes | n/a | no | Schedules are coded; the test checks names and answers |
| **Arrival film**, skippable | yes | no | no | Runs, shows both heroes, ends, can be skipped |
| Training yard: dummies, borrowing, effect theatre, developer desk | borrowing only | no | no | The rest is behind menus |
| Casebook menus | no | no | no | Simulated players cannot press menu buttons |
| Sounds (147) | load only | n/a | no | Never listened to by a person |
| Speed on a phone | no | n/a | no | Longest building step on the server was 30 ms. Busiest power tick: 36 effects on Medium |
