LOCK 'N' CHASE — release candidate v0.18

User reported v0.17 XEX working on Atari 800, 48K, OS-B (video standard not specified).
The standard and developer v0.18 XEX files differ from their v0.17 equivalents
only in the title version digit. No gameplay changes.

Cartridge: standard 16 KiB, CART type 2, no banking. The raw ROM is 16384 bytes;
CAR has a 16-byte header. Boot via the emulator's cartridge facility, not XEX loader.
Cartridge code copies the engine from ROM $8000-$A7FF to RAM $2000-$47FF.
Read-only maze/art/title data stays in ROM $B400-$BE4A. The bootstrap is at
$BEC0; OS vectors at $BFFA-$BFFF. Player snapshots use RAM $1000-$1BFF and
$7400-$7FFF. A minimum of 32K RAM is theoretically sufficient for this cartridge
layout, but 48K remains the recommended test configuration. No DOS boot required.

Build: python build_release.py (Python 3, no dependencies).
The v0.17 build.py and build_dev.py are retained as supporting tools; use
build_release.py as the entry point for this release. Source files generated:
locknchase.asm, locknchase_dev.asm, locknchase_cart_engine.asm, cartridge_boot.asm.

Test: python test_cartridge.py; python test_antic_lists.py.
Actual cartridge bytes booted in the instruction-level model with protected ROM;
multiplayer isolation, scoring, controller selection, game-over, restart and demo
isolation passed in PAL and NTSC simulation. Both XEX files verified byte-for-byte
against v0.17 except for one title digit. No actual Atari OS or video/audio
emulation was performed for v0.18. Old regression tests and logs retained from
v0.17; some older tests hardcode that version and snapshot addresses.

Altirra cartridge test: select standard 16K cartridge, Atari 800 48K OS-B,
GTIA, cold boot. Check title, start, coins, sound, locks, multiplayer, restart.
Repeat on XL/XE and both video standards if possible. If cartridge fails to boot,
use the confirmed XEX; report machine and cartridge mapper configuration.

Fan conversion; public distribution requires consideration of original rights.
