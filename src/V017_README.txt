LOCK 'N' CHASE — Atari 8-bit compatibility build v0.17

Based on v0.16n. No gameplay, maze, sound, or timer changes.
Both editions now load at $2000 rather than $1800, avoiding the resident
DOS area on common default DOS 2.x configurations. This is not a guarantee
of compatibility with every DOS configuration. Title records moved to the
static data segment. Title version updated. ANTIC list alignment retained.

Memory layout (inclusive):
$2000-$4708 standard engine / $2000-$479C developer engine
$4800-$4BFF screen memory
$5000-$57FF player/missile graphics
$6000-$65FF navigation map (reserved pages)
$6700-$68FF working state and raster buffer
$7000-$73FF character set
$7800-$83FF player 1 snapshot
$8400-$8FFF player 2 snapshot
$9000-$9A4A static maze, artwork and title records
$02E0-$02E1 XEX RUNAD
Uses the existing OS vertical blank service, ROM font at $E000, stack,
zero page and OS shadows. No extended/banked RAM or XL-only OS calls.

Provisional target: 48 KB Atari 400/800 and 64 KB or more XL/XE, GTIA,
standard OS and joystick. Remove cartridges, disable BASIC on XL/XE.
No claim of verified real-hardware, OS-A/B, CTIA, or DOS compatibility.
The new instruction-level restricted-memory test uses actual XEX segments
and rejects RAM accesses at $A000-$CFFF and ROM writes; it does not emulate
an Atari OS, real DOS loader, ANTIC, GTIA, or POKEY.

Suggested Altirra acceptance tests:
1. Boot standard XEX on Atari 800XL, 64 KB, standard XL OS, BASIC off.
2. Boot on Atari 800, 48 KB, OS-B, GTIA, no cartridges. Repeat on PAL and NTSC.
3. Title, ten-second attract mode, START/fire, SELECT/OPTION, return to title.
4. Play a few lives, collect a money bonus, close red locks, check green gates,
   yellow coins, music, sprite colours, flicker and smoothness.
5. Two-player mode: alternate after capture, confirm joystick input and states.
6. Optional: developer XEX keys 1-9/0 jump to vaults 1-10; E/S/R test score events.
7. Optional: load XEX via actual DOS 2.x, with default memory configuration.

Build: python build.py; python build_dev.py (Python 3, no dependencies).
27 test entry points passed during this compatibility pass (one is an alias
of the horizontal gate test). Full logs included in logs/.
Tests are instruction-level and register simulations only. No actual
emulator/hardware session was performed in this environment.
