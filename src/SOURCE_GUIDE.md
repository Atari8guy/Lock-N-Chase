# Lock 'n' Chase — Atari 8-bit v1.0: developer guide

## Rebuilding
Use Python 3 from this directory. The game assembler and build scripts need only the standard library.

```
python build_release.py
python test_compatibility.py
python test_cartridge.py
python test_antic_lists.py
```

`build_release.py` is the authoritative entry point. It produces the standard XEX, developer XEX, raw 16 KiB ROM and Atari CAR (type 2), plus three flattened assembly files and the bootstrap source. `build.py` contains the generator, small two-pass assembler, ANTIC list alignment, and XEX segment writer. Its standalone main and `build_dev.py` are historical compatibility helpers, not the final release build commands. `layout.py` defines the maze; `layout_old.py` supports historical imports/tests. The generated assembly is MADS-style, but reproducibility was tested with the bundled Python assembler, not an external MADS installation. The developer XEX alone links `dev.asm`.

## Architecture and memory

| Resource | XEX | Cartridge |
|---|---|---|
| Program entry and RAM code | $2000–$4708 | Same, copied from ROM $8000–$A7FF (40 pages) |
| Screen and HUD | $4800–$4BFF | Same |
| Player/missile DMA | $5000–$57FF | Same |
| Navigation map | $6000–$65FF | Same |
| Game state | $6700–$67FF | Same |
| Raster work buffer | $6800 onward | Same |
| Custom character set | $7000–$73FF | Same |
| Player 1 snapshot | $7800–$83FF | $1000–$1BFF |
| Player 2 snapshot | $8400–$8FFF | $7400–$7FFF |
| Static generated data | $9000–$9A4A | ROM $B400–$BE4A |
| Boot vectors | XEX RUNAD $02E0 | ROM $BFFA–$BFFF |

The snapshot layout comprises four screen pages, six map pages, one game-state page and one zero-page state page. Restore only per-player variables; global high score, menu selection and active-player bookkeeping are preserved. Cartridge boot deliberately does not boot DOS. Code is copied to writable RAM because dynamic display-list manipulation is required.

## Source tour

The labels below are stable anchors in `engine.asm` and the flattened source. `build.py` generates table bytes and character glyphs; change the generator rather than editing generated data directly.

| Labels | Role / invariants |
|---|---|
| `start`, `main`, `realframe` | Initialize OS shadows, custom font, PMG, VBI-driven frame loop and PAL/NTSC detection. |
| `newvault`, `lookup`, `putmap`, `drawmap`, `render` | Reset map, keep 37×41 collision grid separate from 160×168 colour-clock art; restore adjacent coins after a gate change. |
| `readstick`, `moveplayer`, `candidate` | Buffered direction input, movement phase 0–3, tile traversal. Gate selection changes only on a complete perpendicular threshold crossing. |
| `drawplayer`, `thief_dli`, `drawpolice` | Erase and redraw PMG masks; P0 thief, P1–3 officers, four missiles combined for fourth officer. Raster scheduling merges thief colours with horizontal green gate bands. |
| `lockdoor`, `hold_gate_cops`, `tickdoors`, `red_visual` | Two manual locks; 10 Hz duration clock, warning graphics do not alter collision. Held cops are released when their door opens. |
| `tickauto`, `gate_random` | Four independent randomized timer slots; only 27 horizontal thresholds eligible. Reject occupied thresholds or active red locks. Reopen after 24 timer ticks (1.92 s PAL / 2.0 s NTSC at the current divider). |
| `checktrap` | Only corner traps earn the simultaneous-officer bonus; single-lock immobilization has no award. |
| `updatepolice`, `varied_police`, `resetactors` | Head start on spawn; preserve baseline AI and use vault-dependent speed offsets; independent gaze animation. |
| `lootupdate`, `lootpickup`, `lootpaint` | Bonus thresholds, durations and value tables; money at (18,20), treasure at (18,28). Maintain coin under the bonus. |
| `addpoints`, `effective_speed`, `hudupdate`, `player_hud` | Six decimal digits, one extra life at 20k, forced speed at 100k, rollover at 300k with internal count, independent player state. |
| `audio_reset`, `audio_request`, `audio_tick`, `audio_next` | Nonblocking 50 Hz POKEY sequencer; coin pop, effect priority, two-voice cues and background pulse. |
| `title_enter`, `game_enter`, `alternate_turn`, `save_player`, `load_player` | Title/attract mode, single and alternating two-player matches. Demo must never modify real high score. |

## Graphics and timing constraints

- ANTIC mode 4 uses a 1 KB custom glyph set and shared foreground colours. The red officer uses fifth-player missile colour, shared with red locks; both can become purple during money stun.
- Dynamic DLI writes change the thief's horizontal colour bands and PF2 for horizontal green gates. Do not add vertical green gates without redesigning palette allocation. Coins deliberately avoid the green gate scanlines.
- ANTIC increments the low 10 bits of its display-list address. Both display lists, including JVB operands, must remain within a single 1 KB page. The build checks this; `test_antic_lists.py` models the hardware wrap.
- Timer values and speed offsets are calibrated approximations, not measurements of original code. Keep the accepted first-vault movement and AI baseline unless explicitly retuning.
- Hardware validation matters: the Python CPU model does not emulate actual OS, ANTIC DMA timing, GTIA output or POKEY audio. Test visual and audio changes on Altirra or hardware.

## Developer edition

While playing, keys 1–9 and 0 jump to vaults 1–10. E, S and R seed the score and call the actual scoring routine to exercise 20,000, 100,000 and 300,000 thresholds. These commands are not linked into the standard XEX or cartridge. Restart between independent milestone tests. Debug scores are not comparable with normal games.

## Tests

All 28 `test*.py` entry points were rerun for v1.0; all returned exit status 0. One entry point is a compatibility wrapper for the horizontal-gate suite. `logs/` and `test_status.txt` retain the output. `historical_logs/` are from v0.17/v0.18. To rerun all scripts, execute `python run_tests.py` in this folder. Run each script from this folder because historical tests read other scripts as relative paths. The test model uses synthetic ROM font data and does not simulate cycle-accurate video/audio or the real OS boot sequence. Later vaults and extended sessions remain less thoroughly playtested than the opening vault.

Optional manual regeneration: install Pillow and ReportLab; run `python render_manual_art.py`, then `python make_manual.py`. The illustrations use screen memory and PMG bitmap data with approximate RGB colours, not emulator captures.
