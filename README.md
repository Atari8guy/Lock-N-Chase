# Lock 'N' Chase — Atari 8-bit

An unofficial fan conversion of Data East's *Lock 'n' Chase* (as seen on the Mattel Intellivision) for Atari 8-bit computers. Written in 6502 assembly for the MADS assembler, with Python build and test tooling.

Current version: **v1.01** (maintenance release). Previous: v1.0 (30 November 2026).

## Downloads

| File | What it is |
|---|---|
| [`release/v1.01/locknchase_v1_01.xex`](release/v1.01/locknchase_v1_01.xex) | Standard executable — load with any XEX loader or Altirra |
| [`release/v1.01/locknchase_v1_01.car`](release/v1.01/locknchase_v1_01.car) | 16K cartridge with CAR header (standard 16K, type 2) |
| [`release/v1.01/locknchase_v1_01.rom`](release/v1.01/locknchase_v1_01.rom) | Raw 16,384-byte cartridge ROM (no header) |
| [`release/v1.01/locknchase_v1_01_dev.xex`](release/v1.01/locknchase_v1_01_dev.xex) | Developer build (vault select / score-milestone keys) — not for normal play |
| [`release/v1.0/locknchase_v1_0_manual.pdf`](release/v1.0/locknchase_v1_0_manual.pdf) | Illustrated manual (still applies to v1.01) |

SHA-256 checksums are in each release folder.

## Requirements

- Atari 400/800 or XL/XE, 48 KB RAM recommended
- GTIA, single POKEY; PAL or NTSC
- No VBXE, U1MB or stereo needed

## How to play

**Title screen:** SELECT cycles speed · OPTION toggles one/two players · START or fire to play.
**In game:** joystick moves; fire locks the last doorway you crossed. START restarts; OPTION returns to the title.
Collect all 92 coins, then escape through either yellow exit. See the manual for scoring and trapping rules.

## What changed in v1.01

Initialises POKEY SKCTL (`$D20F`) and its OS shadow SSKCTL (`$0232`) to `$03` at startup. Some boot menus and high-speed SIO loaders left POKEY in serial-receive mode, which held the audio timers and silenced the music. No gameplay changes. See [`release/v1.01/PATCH_NOTES.txt`](release/v1.01/PATCH_NOTES.txt).

## Repository layout

```
src/                 Full source: assembly, Python build scripts, tests, logs, manual art
release/v1.0/        Original v1.0 release package (XEX, CAR, ROM, dev XEX, manual, notes)
release/v1.01/       v1.01 maintenance release (XEX, CAR, ROM, dev XEX, patch notes)
```

`src/` holds the v1.01 source. The v1.0-only files (development history, per-version READMEs, manual generator and art) are kept alongside it; the commit history shows exactly what changed between v1.0 and v1.01.

## Building

Requires Python 3 and MADS.

```
cd src
python build_release.py
```

This produces the standard XEX, developer XEX, 16K CAR and raw ROM. `python run_tests.py` runs the automated tests. See `src/SOURCE_GUIDE.md` for details.

## Credits and rights

Original game: Data East. Intellivision edition: Mattel Electronics. Behavioural reference: Dale Hoffman's *Intellivision Lock 'n' Chase Text Game Instructions and Strategy Guide* v1.0 (July 2024) and the original Mattel manual.

Project direction, testing and references: Atari8guy. Assembly, build tooling and documentation assistance: AI-assisted.

This is an unofficial fan conversion, not endorsed by Data East, Mattel, or Atari. Original names, trademarks, artwork, music and game design remain the property of their owners. No third-party ROMs, manual scans or captured audio are included.
