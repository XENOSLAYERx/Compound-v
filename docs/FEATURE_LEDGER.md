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
| Three saps on people: Ironwood, Shatter, Candle | yes | yes | no | Keeps the person's face and hair, in a new costume |
| Three saps on zombies, wolves, skeletons | yes | yes | no | Nine outcomes |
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
| Casebook menus: travel, supplies, subjects, detail | no | no | no | Simulated players cannot press menu buttons |
| Building Permit: city in your own world | no | n/a | no | Warns first; it replaces the ground |
| Sounds | load only | n/a | no | Never listened to by a person |
| Particles | load only | some | no | |
| Speed on a phone | no | n/a | no | On the server the longest building step was 26 ms |
| Player powers, heroes, crime, cinematic | no | effects only | no | Not connected, hidden from the menu |
