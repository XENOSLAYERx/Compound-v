THE BOYS: COMPOUND V — BEDROCK FAN ADD-ON REFERENCE + BUILD PACK

CONTENTS
- MASTER_PROMPT.md: full Claude Code build prompt for an add-on set in THE BOYS universe, including explicit anti-drift instructions, one-time installation and automatic skill-use instructions.
- CLAUDE.md: permanent project instructions so you do not need to paste skills in every session.
- REFERENCE_GALLERY.html: visual gallery with 20+ remote image references and links.
- REFERENCE_SOURCES.md: categorized source URLs and design notes.

IMPORTANT ABOUT PHOTOS
The gallery contains 20+ online photo/image references. The execution environment used to build this ZIP could not download remote image binaries, so the images are linked/hotloaded from their original hosts rather than embedded as offline files. Open REFERENCE_GALLERY.html while online. This is stated clearly so Claude does not mistake missing offline images for a broken gallery.

HOW TO USE
1. Extract the ZIP into a new Compound V project folder on the MacBook.
2. Open that folder with Claude Code.
3. Give Claude the instruction: "Read MASTER_PROMPT.md and CLAUDE.md. Execute the one-time skill setup, verify each installation, then begin the first milestone. Do not ask me to paste skills again."
4. Keep CLAUDE.md in the project root for future sessions.
5. Open REFERENCE_GALLERY.html in a browser to inspect the image board.

SKILL INSTALLATION
The master prompt includes the requested installation commands for:
- sbenson2/game-development
- setcodes/gamedev-skills
- bindaksu/gamedev-skills
It tells Claude to install only missing packs, verify success, avoid duplicate installations, and create a persistent project setup record.
