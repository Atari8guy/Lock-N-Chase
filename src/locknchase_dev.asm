; Lock N Chase - Atari 8-bit maintenance release 1.01. NMOS 6502, MADS syntax.
; Custom ANTIC 4 tiles; OS VBI for clock, keyboard and joystick.
    org $2000
mp = $80
sp = $82
px = $84
py = $85
cx = $86
cy = $87
dir = $88
want = $89
lastx = $8a
lasty = $8b
remaining = $8c
frame = $8d
speed = $8e
fireold = $8f
anim = $90
slot = $91
tile = $92
tmp = $93
coin_timer = $94
vault = $95
startold = $ae
score = $96 ; six decimal screen-code digits, ends at $9b
score_wraplo = $af
score_wraphi = $b0
speed_forced = $b1
lockx = $9c
locky = $9e
locktime = $a0
locktype = $a2
phase = $a4
nx = $a5
ny = $a6
oldpm = $a7
pmx = $a8
pmy = $a9
steps = $aa
cadence = $ab
shape = $ac
gate_entry = $ad ; direction of entry into current manual doorway, zero if none
; Police state in dedicated RAM (arrays of four bytes).
ex = $6700
ey = $6704
ed = $6708
ephase = $670c
enx = $6710
eny = $6714
eold = $6718
eanim = $671c
eidx = $6720
echoice = $6721
ebest = $6722
ebscore = $6723
efirst = $6724
ecand = $6725
ecount = $6726
etx = $6727
ety = $6728
escratch = $6729
erand = $672a
eclock = $672b
caught = $672c
ebuf = $672d
epmx = $672e
epmy = $672f
epose = $6730
epx = $6731
epy = $6732
invuln = $6733
inputraw = $6734
lives = $6735
extraearned = $6736
gameover = $6737
bonustimer = $6738
trapindex = $6739
trapcount = $673a
trapcop = $673b
trapend = $673c
trapstart = $673d
trapmsg = $673e
lootkind = $673f ; 0 none, 1 money bag, 2 treasure
lootindex = $6740 ; next scheduled event
loottime = $6741 ; tenths of a second
lootclock = $6742 ; divider of 50 Hz movement clock
bagcount = $6743 ; bags actually collected this vault
stuntime = $6744 ; tenths of a second
lootaward = $6745
lootmsg = $6746
 tunnelrow = $6747
 autotimer = $6748
 autoindex = $6749
 autoclos = $674a
 highscore = $6780 ; six displayed digits, retained across START
 high_wraplo = $6786
 high_wraphi = $6787
 firepending = $6750
 canddir = $6751
 gateindex = $6752
 gateclosed = $6753
 gatecoin = $6754
; Audio state, independent of gameplay timers. POKEY channel 1 = coins;
; channels 2/3 = priority-based effects and two-voice musical cues.
 audio_phase = $6755
 audio_id = $6756
 audio_pos = $6757
 audio_left = $6758
 coin_alt = $6759
 dli_row = $675a
 dli_delay = $675b
 dli_pose = $675c
 dli_nextpose = $675d


menu_mode = $675e ; 0 real game, 1 title, 2 demonstration
menu_ticks = $675f
menu_secs = $6760
menu_button = $6761
demo_index = $6762
option_old = $6763
difficulty = $6764 ; 0 slowest, 1 slow (previous normal), 2 fast, 3 fastest
select_old = $6765
player_acc = $6766
cop_acc = $6767
video_fps = $6768
players_mode = $6769 ; 0 one player, 1 two players (title selection)
active_player = $676a ; 0 or 1
player_ready = $676b ; two saved-state flags
player_dead = $676d ; two elimination flags
snapshot_hi = $676f
snapshot_pages = $6770
redclock = $6771 ; 10 Hz red lock divider, saved with each player
eheld = $6772 ; four cops, 0 free or lock slot + 1
visualtile = $6776 ; scratch for warning renderer
color_count = $6777
color_offset = $6778
color_start = $6779
auto_times = $677b ; four independently cycling automatic gates
cop_delay = $677a ; frames until police mobilize after entry or respawn
; 24-line merged P0 DLI buffer, outside player snapshots
raster_p0 = $6800
thief_row = $6846
auto_ids = $6790 ; four active shared threshold indices + 1, 0 = idle
 gate_rng = $6794
 gate_pick = $6795
 bg_pos = $6796 ; fourth POKEY channel, gameplay pulse
 bg_left = $6797
 bag_loop = $6798 ; cue 4 originated from a visible money bag
; Snapshots at $7800-$83ff and $8400-$8fff. 12 pages each.
; 4 screen pages, 6 map pages, 1 game state page, 1 zero-page state.


; ===== SYSTEM INITIALIZATION / OS SHADOWS / CUSTOM FONT =====
start:
    cld
    lda #$40
    sta $d40e
    lda #<thief_dli
    sta $0200
    lda #>thief_dli
    sta $0201
    lda #6
    sta dli_row
    lda #0
    sta $022f
    sta $d400
    sta $d01d
    sta $d01b
    sta $026f
    sta $d208
    sta $d201
    sta $d203
    sta $d205
    sta $d207
    ; Boot menus and high-speed SIO loaders may leave POKEY serial
    ; receive mode enabled, holding audio timer 4 (background music).
    ; Restore normal free-running audio and keyboard scanning, including
    ; the OS shadow, before the title or gameplay sound begins.
    sta $d20f          ; reset POKEY serial state while channels are silent
    lda #3
    sta $0232          ; SSKCTL: OS serial/keyboard control shadow
    sta $d20f          ; SKCTL: normal keyboard scan, no serial timer gating
    ldx #0
copyfont:
    lda $e000,x
    sta $7000,x
    lda $e100,x
    sta $7100,x
    lda $e200,x
    sta $7200,x
    lda $e300,x
    sta $7300,x
    inx
    bne copyfont
    ldx #0
copyglyph:
    lda glyphs,x
    sta $7300,x
    inx
    cpx #glyphs_end-glyphs
    bne copyglyph
    ldx #0
copylootglyph:
    lda lootglyphs,x
    sta $7200,x
    inx
    cpx #lootglyphs_end-lootglyphs
    bne copylootglyph
    ; Each generated wall glyph record contains its slot and eight bytes.
    lda #<wallglyphs
    sta mp
    lda #>wallglyphs
    sta mp+1
    ldx #wallcount
copy_wall_record:
    ldy #0
    lda (mp),y
    asl a
    asl a
    asl a
    sta sp
    lda (mp),y
    lsr a
    lsr a
    lsr a
    lsr a
    lsr a
    clc
    adc #$70
    sta sp+1
    ldy #1
copy_wall_byte:
    lda (mp),y
    dey
    sta (sp),y
    iny
    iny
    cpy #9
    bne copy_wall_byte
    clc
    lda mp
    adc #9
    sta mp
    bcc copy_wall_next
    inc mp+1
copy_wall_next:
    dex
    bne copy_wall_record
    ldx #0
copybluehud:
    lda bluehudglyphs,x
    sta $7028,x ; codes 5..15, reserved for blue HUD digits and P
    inx
    cpx #88
    bne copybluehud
    ldx #0
copydigits1:
    lda scoreglyphs,x
    sta $7370,x
    inx
    cpx #32
    bne copydigits1
    ldx #0
copydigits2:
    lda scoreglyphs+32,x
    sta $73d0,x
    inx
    cpx #48
    bne copydigits2
    lda #<displaylist
    sta $0230
    lda #>displaylist
    sta $0231
    lda #$70
    sta $02f4
    lda #$84 ; deeper royal blue vault walls
    sta $02c4
    lda #$0e ; white interior wall markings, gate marks and dollar sign
    sta $02c5
    lda #$c6 ; green HUD/status colour
    sta $02c6
    lda #$4a ; red-pink locked gates and fifth-player officer
    sta $02c7
    lda #$00 ; black corridors
    sta $02c8
    lda #5
    sta speed
    lda $d014
    and #$0e
    bne ntsc
    lda #4
    sta speed
ntsc:
    ; Single-line PM DMA: P0 thief, P1-P3 cops, M3-M0 fifth-player cop.
    lda #$50
    sta $d407
    lda #0
    sta $d008
    sta $d009
    sta $d00a
    sta $d00b
    sta $d01c
    sta $d002
    sta $d003
    sta $d004
    sta $d005
    sta $d006
    sta $d007
    lda #$1e
    sta $02c0
    sta $d012
    lda #$88
    sta $02c1
    sta $d013
    lda #$2c
    sta $02c2
    sta $d014
    lda #$ca
    sta $02c3
    sta $d015
    lda #0
    sta $d00c
    lda #$11
    sta $026f
    sta $d01b
    ldx #5
    lda #16
inithigh:
    sta highscore,x
    dex
    bpl inithigh
    lda #0
    sta high_wraplo
    sta high_wraphi
    lda #1
    sta difficulty
    lda #0
    sta players_mode
    sta active_player
    lda #60
    ldx speed
    cpx #5
    beq fps_ready
    lda #50
fps_ready:
    sta video_fps
    ; Three custom dot glyphs; the third uses PF2/PF3 via bit 7.
    ldx #7
dotcopy:
    lda playerlabel,x
    sta $7360,x ; code 108, retired vertical-door glyph; preserve ROM Y
    lda dotblue,x
    sta $71d0,x ; code 58
    lda dotwhite,x
    sta $71d8,x ; code 59
    lda dotcolor,x
    sta $70d0,x ; code 26
    dex
    bpl dotcopy
; ===== FRAME SCHEDULER AND GAME MODE DISPATCH =====
    lda #$ff
    sta $02fc
    jsr title_enter
main:
    lda $14
waitframe:
    cmp $14
    beq waitframe
    lda menu_mode
    beq realframe
    jmp menu_frame
realframe:
    jsr dev_key
    lda $d01f
    and #4
    cmp option_old
    beq real_option_done
    sta option_old
    cmp #0
    bne real_option_done
    jsr title_enter
    jmp main
real_option_done:
    jsr audio_tick
    lda $d01f
    and #1
    cmp startold
    beq startdone
    sta startold
    cmp #0
    bne startdone
    jsr reset_match
startdone:
playframe:
    lda gameover
    beq checkcaught
    jmp main
checkcaught:
    lda caught
    beq activeframe
    dec caught
    lda caught
    beq capturefinish
    jsr drawplayer
    jmp main
capturefinish:
    lda menu_mode
    beq capture_real
    jsr title_enter
    jmp main
capture_real:
    jsr alternate_turn
    bcc capture_no_switch
    jmp main
capture_no_switch:
    lda lives
    bne respawn
    ; The final hat remains visible until START.
    lda #1
    sta gameover
    lda #11
    jsr audio_request
    ldx #39
endtextloop:
    lda gameovertext,x
    sta $4b98,x
    dex
    bpl endtextloop
    jsr showlives
    jmp main
respawn:
    jsr resetactors
    lda #60
    sta invuln
    jsr restorehelp
    jmp main
activeframe:
    lda bonustimer
    beq bonuswaitdone
    dec bonustimer
    bne bonuswaitdone
    jsr restorehelp
bonuswaitdone:
    lda invuln
    beq activeaudio
    dec invuln
activeaudio:
    lda menu_mode
    beq real_input
    jsr demo_steer
    jmp input_done
real_input:
    jsr game_fire
    cmp fireold
    beq firedone
    sta fireold
    cmp #0
    bne firedone
    lda lastx
    cmp #$ff
    beq firedone
    lda #10
    sta firepending
firedone:
    lda firepending
    beq nofirepending
    dec firepending
    jsr lockdoor
nofirepending:
    jsr readstick
input_done:
    jsr redclock_tick
    dec frame
    bne notick
    lda speed
    sta frame
    jsr tickauto
notick:
    jsr effective_speed
    cmp #1
    beq normal_player
    jsr varied_player
normal_player:
    ; Player: 50 movement steps/sec on PAL and NTSC.
    ; Input and rendering still run every frame, and doors keep their own clock.
    lda speed
    cmp #5
    bne runstep
    inc cadence
    lda cadence
    cmp #6
    bcc runstep
    lda #0
    sta cadence
    jmp skipstep
runstep:
    jsr effective_speed
    cmp #1
    bne loot_tick_only
    jsr moveplayer
loot_tick_only:
    jsr lootupdate
skipstep:
    jsr drawplayer
    jsr updatepolice
    jsr drawpolice
    jsr checkcapture
    jmp main
resetgame:
    lda #5
    sta lives
    lda #0
    sta extraearned
    sta gameover
    sta score_wraplo
    sta score_wraphi
    sta speed_forced
    ldx #5
    lda #16
resetscore:
    sta score,x
    dex
    bpl resetscore
    lda #1
    sta vault
    lda $d01f
    and #1
    sta startold
    jsr newvault
    lda #3
    jsr audio_request
    rts
; ===== VAULT INITIALIZATION / MAP AND SCREEN =====
newvault:
    lda #0
    sta firepending
    sta lootkind
    sta lootindex
    sta loottime
    sta lootclock
    sta bagcount
    sta stuntime
    ldx #0
clearscreen:
    sta $4800,x
    sta $4900,x
    sta $4a00,x
    sta $4b00,x
    inx
    bne clearscreen
    ldx #0
copymap1:
    lda maze_data+0,x
    sta $6000,x
    lda maze_data+256,x
    sta $6100,x
    lda maze_data+512,x
    sta $6200,x
    lda maze_data+768,x
    sta $6300,x
    lda maze_data+1024,x
    sta $6400,x
    inx
    bne copymap1
    ldx #0
copymap2:
    lda maze_data+1280,x
    sta $6500,x
    inx
    cpx #237
    bne copymap2
    ldx #0
copyart1:
    lda maze_art+0,x
    sta $4850,x
    lda maze_art+256,x
    sta $4950,x
    lda maze_art+512,x
    sta $4a50,x
    inx
    bne copyart1
    ldx #0
copyart2:
    lda maze_art+768,x
    sta $4b50,x
    inx
    cpx #72
    bne copyart2
    ; Alternate the active pair of side exits on each vault.
    lda vault
    and #1
    beq lowtunnel
    lda #20
    sta tunnelrow
    lda #28
    bne shutother
lowtunnel:
    lda #28
    sta tunnelrow
    lda #20
shutother:
    sta cy
    lda #0
    sta cx
    lda #1
    jsr putmap
    lda #1
    sta cx
    jsr putmap
    lda #36
    sta cx
    lda #1
    jsr putmap
    lda #35
    sta cx
    lda #1
    jsr putmap
    lda #0
    sta autoindex
    sta autoclos
    lda $14
    eor $d20a
    ora #1
    sta gate_rng
    ldx #3
auto_init:
    lda #0
    sta auto_ids,x
    lda auto_initial,x
    sta auto_times,x
    dex
    bpl auto_init
    lda #initial_coins
    sta remaining
    lda #0
    sta locktime
    sta locktime+1
    sta redclock
    sta dir
    sta want
    sta anim
    sta phase
    sta cadence
    sta gate_entry
    lda #$ff
    sta lastx
    lda #1
    sta fireold
    lda #28
    sta px
    lda #38
    sta py
    ldx #0
clearpm:
    lda #0
    sta $5300,x
    sta $5400,x
    sta $5500,x
    sta $5600,x
    sta $5700,x
    inx
    bne clearpm
    sta oldpm
    ldx #39
copyhud:
    lda hud1,x
    sta $4800,x
    lda hud2,x
    sta $4828,x
    lda helptext,x
    sta $4b98,x
    dex
    bpl copyhud
    lda #0
    sta cy
drawrow:
    lda #0
    sta cx
drawcol:
    jsr lookup
    cmp #2
    bcc drawskip
    jsr drawmap
drawskip:
    inc cx
    inc cx
    lda cx
    cmp #38
    bne drawcol
    inc cy
    inc cy
    lda cy
    cmp #42
    bne drawrow
    jsr paintinactive
    jsr treasure_progress
    pha
    jsr effective_speed
    tax
    pla
    lda dotcodes,x
    sta $4826
    jsr resetactors
    lda vault
    cmp #1
    beq newvault_ready
    lda video_fps
    asl a
    clc
    adc video_fps ; three seconds on entering a later vault
    sta cop_delay
newvault_ready:
    jsr hudupdate
    lda speed
    sta frame
    rts
; Coordinates cx/cy -> map pointer, screen pointer, tile in A.
; ===== NAVIGATION AND ART RENDERING =====
lookup:
    ldy cy
    lda maprow_lo,y
    sta mp
    lda maprow_hi,y
    sta mp+1
    ldy cx
    lda (mp),y
    rts
putmap:
    pha
    jsr lookup
    pla
    sta (mp),y
    rts
drawmap:
    jsr lookup
    ldx lootkind
    beq render
    cpx #1
    bne rendertreasurecheck
    ldx cx
    cpx #18
    bne render
    ldx cy
    cpx #20
    bne render
    beq renderbag
rendertreasurecheck:
    ldx cx
    cpx #18
    bne render
    ldx cy
    cpx #28
    bne render
    lda vault
    clc
    adc #11
    bne render
renderbag:
    lda #11
render:
rendernormal:
    cmp #5
    bne render_vertical_check
    jsr red_visual
render_vertical_check:
    cmp #4
    beq verticalrender
    cmp #6
    beq verticalrender
    cmp #24
    beq verticalrender
    tax
    jsr screenpointer
    lda tileleft,x
    sta (sp),y
    iny
    lda tileright,x
    sta (sp),y
    rts
; Vertical gate art is wholly inside its logical tile column, spanning
; the full corridor height. Restore the exact static cells when open.
verticalrender:
    cmp #6
    bne vertical_visual_ready
    jsr red_visual
vertical_visual_ready:
    sta gateclosed
    ldx #0
vgfind:
    lda vgx,x
    cmp cx
    bne vgnext
    lda vgy,x
    cmp cy
    beq vgfound
vgnext:
    inx
    cpx #vgcount
    bne vgfind
    rts
vgfound:
    lda vgaddrlo,x
    sta sp
    lda vgaddrhi,x
    sta sp+1
    ldy #0
    lda gateclosed
    cmp #24
    beq vgdrawclosed
    cmp #6
    beq vgdrawclosed
    lda vgopen0,x
    sta (sp),y
    ldy #40
    lda vgopen1,x
    sta (sp),y
    ldy #80
    lda vgopen2,x
    sta (sp),y
    rts
vgdrawclosed:
    lda vgclosed0,x
    sta (sp),y
    ldy #40
    lda vgclosed1,x
    sta (sp),y
    ldy #80
    lda vgclosed2,x
    sta (sp),y
    rts
vgdrawmanual:
    lda #226
    sta (sp),y
    ldy #40
    lda #227
    sta (sp),y
    ldy #80
    lda #230
    sta (sp),y
    rts
screenpointer:
    lda cy
    lsr a
    tay
    lda screenrow_lo,y
    sta sp
    lda screenrow_hi,y
    sta sp+1
    ldy cx
    rts
; Close the inactive side opening across all sixteen scanlines visually.
paintinactive:
    lda tunnelrow
    eor #8
    ; 20 and 28 differ by bit 3.
    sta cy
    lda #0
    sta cx
    jsr paintend
    lda #36
    sta cx
paintend:
    jsr screenpointer
    lda #90
    sta (sp),y
    iny
    sta (sp),y
    dec cy
    dec cy
    jsr screenpointer
    lda #93
    sta (sp),y
    iny
    sta (sp),y
    inc cy
    inc cy
    inc cy
    inc cy
    jsr screenpointer
    lda #91
    sta (sp),y
    iny
    sta (sp),y
    dec cy
    dec cy
    rts
playercoord:
    lda px
    sta cx
    lda py
    sta cy
    rts
; ===== THIEF HARDWARE SPRITE AND RASTER COLOURS =====
drawplayer:
    ; Erase P0 only; P1 belongs to the first officer.
    ldx oldpm
    ldy #8
    lda #0
pmerase:
    sta $5400,x
    inx
    dey
    bne pmerase
    lda px
    asl a
    asl a
    clc
    adc #48
    sta pmx
    lda py
    asl a
    asl a
    clc
    adc #48
    sta pmy
    lda phase
    beq pmposition
    lda dir
    cmp #1
    beq pmup
    cmp #2
    beq pmdown
    cmp #3
    beq pmleft
    lda pmx
    clc
    adc phase
    sta pmx
    jmp pmposition
pmleft:
    lda pmx
    sec
    sbc phase
    sta pmx
    jmp pmposition
pmup:
    lda pmy
    sec
    sbc phase
    sta pmy
    jmp pmposition
pmdown:
    lda pmy
    clc
    adc phase
    sta pmy
pmposition:
    lda pmx
    sta $d000
    lda pmy
    sta oldpm
    tax
    ; Capture poses 10-12 use the same hardware sprite as walking.
    lda caught
    beq normalpose
    cmp #33
    bcs capturepose1
    cmp #22
    bcs capturepose2
    lda #12
    bne posechosen
capturepose1:
    lda #10
    bne posechosen
capturepose2:
    lda #11
    bne posechosen
normalpose:
    ; Alternate gait every four pixels, direction-specific silhouette.
    lda dir
    asl a
    sta shape
    lda anim
    and #4
    beq gaitready
    inc shape
gaitready:
    lda shape
posechosen:
    asl a
    asl a
    asl a
    tay
    sty dli_nextpose
    lda #8
    sta shape
pmwrite:
    lda thiefbody,y
    sta $5400,x
    iny
    inx
    dec shape
    bne pmwrite
    ; Fixed horizontal gate bands use PF2, never PF1 or PF3.
    ; Merge a gate DLI if the thief's stream may overlap it.
    lda #$40
    sta $d40e
    lda dli_nextpose
    sta dli_pose
    ldx dli_row
    lda displaylist,x
    and #$7f
    sta displaylist,x
    lda #$84
    sta displaylist+12
    sta displaylist+16
    sta displaylist+20
    sta displaylist+24
    sta displaylist+29
    lda pmy
    and #7
    sta dli_delay
    clc
    adc #8
    sta color_count
    lda pmy
    sec
    sbc #48
    lsr a
    lsr a
    lsr a
    sta thief_row
    tax
    lda thiefdlirows,x
    sta dli_row
    tax
    lda displaylist,x
    ora #$80
    sta displaylist,x
    ; A following gate row can interrupt the current WSYNC stream.
    ; Remove it and extend this stream through the green band and restore.
    ldy thief_row
    iny
    lda raster_gate_rows,y
    beq raster_check_two
    ldx thiefdlirows,y
    lda #$04
    sta displaylist,x
    lda #14
    cmp color_count
    bcc raster_check_two
    sta color_count
raster_check_two:
    ldy thief_row
    iny
    iny
    lda raster_gate_rows,y
    beq raster_check_status
    ldx thiefdlirows,y
    lda #$04
    sta displaylist,x
    lda #22
    sta color_count
raster_check_status:
    lda thief_row
    cmp #20
    bne raster_build
    lda #$04
    sta displaylist+29
    lda #9
    cmp color_count
    bcc raster_build
    sta color_count
raster_build:
    ldx #0
    lda #$6c
raster_clear:
    sta raster_p0,x
    inx
    cpx color_count
    bne raster_clear
    ldx dli_delay
    ldy dli_pose
    lda #8
    sta color_offset
raster_copy:
    lda thiefcolors,y
    sta raster_p0,x
    inx
    iny
    dec color_offset
    bne raster_copy
    lda #$c0
    sta $d40e
    rts
; VCOUNT is in half-scanlines; DLI starts on the preceding line.
; PF2 green begins two blank scanlines early, to allow for ANTIC/GTIA
; register-write phase. Restore yellow before the coin pixels (rows 6/7).
thief_dli:
    pha
    txa
    pha
    tya
    pha
    lda $d40b
    cmp #22
    bcc raster_hud
    sec
    sbc #23
    lsr a
    lsr a
    tax
    cpx #21
    beq raster_status
    cpx thief_row
    beq raster_thief
    lda raster_gate_rows,x
    beq raster_exit
    ldx #5
raster_gate_line:
    sta $d40a
    ldy $d40b
    lda raster_pf_palette,y
    sta $d018
    dex
    bne raster_gate_line
    jmp raster_exit
raster_thief:
    ldx #0
raster_line:
    lda raster_p0,x
    sta $d40a
    sta $d012
    ldy $d40b
    lda raster_pf_palette,y
    sta $d018
    inx
    cpx color_count
    bne raster_line
    jmp raster_exit
raster_status:
    lda #$c6
    sta $d40a
    sta $d018
    jmp raster_exit
raster_hud:
    lda #$2c
    sta $d40a
    sta $d018
    lda #$4a
    ldx stuntime
    beq raster_copcolor_store
    lda #$6a
raster_copcolor_store:
    sta $d019
raster_exit:
    pla
    tay
    pla
    tax
    pla
    rti
thiefdlirows:
    .byte 6,7,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29
raster_gate_rows:
    .byte 0,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0,0,0,0
raster_pf_palette:
    .byte $2c,$2c,$2c,$2c,$2c,$2c,$2c,$2c,$2c,$2c,$2c,$2c,$2c,$2c,$2c,$2c
    .byte $2c,$2c,$2c,$2c,$2c,$2c,$2c,$2c,$2c,$2c,$2c,$2c,$2c,$2c,$2c,$2c
    .byte $2c,$2c,$2c,$2c,$2c,$2c,$2c,$2c,$c6,$c6,$2c,$2c,$2c,$2c,$2c,$2c
    .byte $2c,$2c,$2c,$2c,$2c,$2c,$2c,$2c,$c6,$c6,$2c,$2c,$2c,$2c,$2c,$2c
    .byte $2c,$2c,$2c,$2c,$2c,$2c,$2c,$2c,$c6,$c6,$2c,$2c,$2c,$2c,$2c,$2c
    .byte $2c,$2c,$2c,$2c,$2c,$2c,$2c,$2c,$c6,$c6,$2c,$2c,$2c,$2c,$2c,$2c
    .byte $2c,$2c,$2c,$2c,$2c,$2c,$2c,$2c,$2c,$2c,$2c,$2c,$c6,$c6,$c6,$c6
    .byte $c6,$c6,$c6,$c6,$c6,$c6,$c6,$c6,$c6,$c6,$c6,$c6,$c6,$c6,$c6,$c6
; ===== INPUT AND SUB-TILE MOVEMENT =====
readstick:
    jsr game_stick
    sta inputraw
    ; Prefer a perpendicular input when a diagonal includes current direction.
    lda dir
    cmp #1
    beq verticalinput
    cmp #2
    beq verticalinput
    lda inputraw
    jmp stickdecode
verticalinput:
    lda inputraw
    and #4
    beq stickleft
    lda inputraw
    and #8
    beq stickright
    lda inputraw
stickdecode:
    cmp #15
    beq stickdone
    lsr a
    bcc stickup
    lsr a
    bcc stickdown
    lsr a
    bcc stickleft
    lsr a
    bcc stickright
stickdone:
    rts
stickup:
    lda #1
    bne stickstore
stickdown:
    lda #2
    bne stickstore
stickleft:
    lda #3
    bne stickstore
stickright:
    lda #4
stickstore:
    sta want
    rts
moveplayer:
    lda phase
    beq choosemove
    ; Reverse instantly; return to the origin without committing the target tile.
    ldx dir
    lda opposite,x
    cmp want
    bne latecheck
    dec phase
    inc anim
    rts
latecheck:
    ; Permit a turn pressed just after crossing a junction (two pixels).
    lda phase
    cmp #3
    bcs advancepixel
    lda want
    beq advancepixel
    cmp dir
    beq advancepixel
    jsr candidate
    bcs advancepixel
    lda #0
    sta phase
    jmp acceptwant
choosemove:
    lda want
    beq trycurrent
    jsr candidate
    bcc acceptwant
trycurrent:
    lda dir
    beq nomoveearly
    jsr candidate
    bcs nomoveearly
    jmp moveok
acceptwant:
    lda want
    sta dir
moveok:
    lda cx
    sta nx
    lda cy
    sta ny
advancepixel:
    inc phase
    inc anim
    lda phase
    cmp #4
    bcc nomoveearly
    lda #0
    sta phase
    ; Commit only at the next tile centre. A door counts only after
    ; traversing its cell along the axis perpendicular to the lock.
    jsr remember_crossing
    lda nx
    sta px
    lda ny
    sta py
    jsr playercoord
    jsr lookup
    ; Track actual entry direction for the next completed step. A turn
    ; or reversal inside the gate cannot falsely select that gate.
    ldx #0
    cmp #3
    beq mark_entry
    cmp #4
    bne store_entry
mark_entry:
    ldx dir
store_entry:
    stx gate_entry
    cmp #2
    beq collect
    cmp #10
    beq nextvault
nomoveearly:
    rts
collect:
    lda #0
    jsr putmap
    jsr drawmap
    dec remaining
    jsr add20
    jsr audio_coin
    lda remaining
    bne scoreonly
    jsr openexits
    lda #9
    jsr audio_request
scoreonly:
    jsr hudupdate
movepaint:
    rts
nextvault:
    inc vault
    lda vault
    cmp #11
    bcc vaultok
    lda #10
    sta vault
vaultok:
    jsr newvault
    lda #9
    jsr audio_request
    rts
; Only a full, straight traversal through the correct door axis counts.
; H (3) blocks north/south travel, V (4) blocks east/west travel.
remember_crossing:
    lda gate_entry
    beq crossing_done
    cmp dir
    bne crossing_done
    jsr playercoord
    jsr lookup
    cmp #3
    beq crossing_h
    cmp #4
    bne crossing_done
    lda dir
    cmp #3
    bcc crossing_done
    bcs crossing_valid
crossing_h:
    lda dir
    cmp #3
    bcs crossing_done
crossing_valid:
    ; Do not let a buffered fire intended for another gate retarget.
    lda px
    cmp lastx
    bne crossing_changed
    lda py
    cmp lasty
    beq crossing_done
crossing_changed:
    lda #0
    sta firepending
    lda px
    sta lastx
    lda py
    sta lasty
crossing_done:
    rts
; A direction -> candidate cx/cy, carry set if blocked.
candidate:
    pha
    jsr playercoord
    pla
candidate_from:
    sta canddir
    cmp #1
    beq candup
    cmp #2
    beq canddown
    cmp #3
    beq candleft
    ; right, tunnel wrap only at the active side doors
    inc cx
    lda cx
    cmp #37
    bcc candcheck
    lda cy
    cmp tunnelrow
    bne blockednear
    lda #0
    sta cx
    beq candcheck
candleft:
    dec cx
    bpl candcheck
    lda cy
    cmp tunnelrow
    bne blockednear
    lda #36
    sta cx
    bne candcheck
candup:
    dec cy
    bpl candcheck
    bmi blockednear
canddown:
    ; The bottom gate doubles as the entry spawn. Never walk outside it.
    lda cy
    cmp #38
    bcs blockednear
    inc cy
    lda cy
    cmp #41
    bcc candcheck
blockednear:
    sec
    rts
candcheck:
    jsr lookup
    cmp #1
    beq blocked
    cmp #5
    beq blocked
    cmp #6
    beq blocked
    cmp #9
    beq blocked
    cmp #23
    beq blocked
    cmp #24
    beq blocked
    ; A half-cell immediately before a closed gate is not traversable.
    ; The next node is even/even and in bounds (except wrap endpoints).
    lda cx
    ora cy
    and #1
    beq candidate_tile
    lda cx
    pha
    lda cy
    pha
    lda canddir
    cmp #1
    beq peekup
    cmp #2
    beq peekdown
    cmp #3
    beq peekleft
    inc cx
    jmp peeklookup
peekup:
    dec cy
    jmp peeklookup
peekdown:
    inc cy
    jmp peeklookup
peekleft:
    dec cx
peeklookup:
    jsr lookup
    sta tmp
    pla
    sta cy
    pla
    sta cx
    lda tmp
    cmp #5
    beq blocked
    cmp #6
    beq blocked
    cmp #9
    beq blocked
    cmp #23
    beq blocked
    cmp #24
    beq blocked
candidate_tile:
    jsr lookup
    clc
    rts
blocked:
    sec
    rts
; Fire closes the last marked gate exited; two simultaneous locks.
; ===== MANUAL RED DOOR MANAGEMENT =====
lockdoor:
    lda lastx
    cmp #$ff
    beq lockdoneearly
    sta cx
    lda lasty
    sta cy
    jsr thiefgateoccupied
    bcs lockdoneearly
    jsr lookup
    cmp #3
    beq lockvalid
    cmp #4
    beq lockvalid
lockdoneearly:
    rts
lockvalid:
    sta tile
    ldx #0
    lda locktime
    beq lockfree
    inx
    lda locktime+1
    bne lockdone
lockfree:
    stx slot
    lda #0
    sta firepending
    lda cx
    sta lockx,x
    lda cy
    sta locky,x
    lda tile
    sta locktype,x
    pha
    jsr effective_speed
    tay
    pla
    lda red_duration,y
    sta locktime,x
    lda tile
    clc
    adc #2
    jsr putmap
    jsr drawmap
    jsr hold_gate_cops
    lda #2
    jsr audio_request
    jsr checktrap
lockdone:
    rts
 ; Exact 10 Hz on PAL/NTSC, independent of the movement scheduler.
redclock_tick:
    inc redclock
    lda redclock
    ldx speed
    cpx #4
    beq redclock_pal
    cmp #6
    bcc redclock_done
    bcs redclock_run
redclock_pal:
    cmp #5
    bcc redclock_done
redclock_run:
    lda #0
    sta redclock
    jsr tickdoors
redclock_done:
    rts
; Values in tenths of a second; guide timings are approximate measurements.
red_duration:
    .byte 250,210,170,130
red_warning:
    .byte 100,80,70,80
; Convert to an open-looking tile on alternating warning frames. The map
; stays locked (5/6), even if the warning phase temporarily hides the bar.
red_visual:
    sta visualtile
    ldx #0
red_visual_find:
    lda locktime,x
    beq red_visual_next
    lda lockx,x
    cmp cx
    bne red_visual_next
    lda locky,x
    cmp cy
    bne red_visual_next
    pha
    jsr effective_speed
    tay
    pla
    lda red_warning,y
    sec
    sbc locktime,x
    bcc red_visual_solid
    and #4
    bne red_visual_solid
    lda visualtile
    sec
    sbc #2
    rts
red_visual_next:
    inx
    cpx #2
    bne red_visual_find
red_visual_solid:
    lda visualtile
    rts
; Hold any officer already in/committed to the doorway. Also account for
; the vertical artwork being one character left of its logical node.
; Existing held cops remain assigned to their first door until release.
hold_gate_cops:
    ldx #0
hold_gate_loop:
    lda eheld,x
    bne hold_gate_next
    lda ex,x
    ldy ey,x
    jsr near_gate
    bcs hold_gate_mark
    lda ephase,x
    beq hold_gate_next
    lda enx,x
    ldy eny,x
    jsr near_gate
    bcs hold_gate_mark
    jmp hold_gate_next
hold_gate_mark:
    lda slot
    clc
    adc #1
    sta eheld,x
hold_gate_next:
    inx
    cpx #4
    bne hold_gate_loop
    rts
release_gate_cops:
    lda slot
    clc
    adc #1
    ldx #3
release_gate_loop:
    cmp eheld,x
    bne release_gate_next
    pha
    lda #0
    sta eheld,x
    pla
release_gate_next:
    dex
    bpl release_gate_loop
    rts
tickdoors:
    ldx #0
tickone:
    stx slot
    lda locktime,x
    beq ticknext
    dec locktime,x
    beq tickopen
    pha
    jsr effective_speed
    tay
    pla
    lda red_warning,y
    cmp locktime,x
    bcc ticknext
    lda lockx,x
    sta cx
    lda locky,x
    sta cy
    jsr drawmap
    jmp ticknext
tickopen:
    lda lockx,x
    sta cx
    lda locky,x
    sta cy
    lda locktype,x
    jsr putmap
    jsr drawmap
    jsr release_gate_cops
    lda #1
    jsr audio_request
ticknext:
    ldx slot
    inx
    cpx #2
    bne tickone
    rts
 ; Four independent automatic slots, randomly select one of 27 horizontal thresholds.
; Red gates and occupied gates are never overwritten. Same map positions.
; ===== AUTOMATIC HORIZONTAL GREEN GATES =====
tickauto:
    lda #0
    sta autoindex
auto_loop:
    ldx autoindex
    dec auto_times,x
    bne auto_next
    lda auto_ids,x
    beq auto_pick
    sec
    sbc #1
    tax
    jsr auto_coords
    lda autogatetype,x
    jsr putmap
    jsr drawmap
    ldx autoindex
    lda #0
    sta auto_ids,x
    jsr gate_random
    and #31
    asl a
    clc
    adc #72 ; double whole 24-tick closed + 24..55-tick open cycle
    jmp auto_settime
auto_pick:
    jsr gate_random
    and #31
    cmp #27
    bcs autobusy
    clc
    adc #21 ; H thresholds follow the 21 V thresholds in the shared table
    sta gate_pick
    tax
    jsr auto_coords
    jsr lookup
    cmp #3
    bne autobusy
auto_check:
    jsr gateoccupied
    bcs autobusy
    ldx gate_pick
    lda autogatetype,x
    clc
    adc #20
    jsr putmap
    jsr drawmap
    ldx autoindex
    lda gate_pick
    clc
    adc #1
    sta auto_ids,x
    lda #24
    bne auto_settime
autobusy:
    lda #4
auto_settime:
    ldx autoindex
    sta auto_times,x
auto_next:
    inc autoindex
    lda autoindex
    cmp #4
    beq auto_finished
    jmp auto_loop
auto_finished:
    rts
auto_coords:
    lda autogatex,x
    sta cx
    lda autogatey,x
    sta cy
    rts
gate_random:
    lda gate_rng
    asl a
    bcc gate_random_ok
    eor #$1d
gate_random_ok:
    sta gate_rng
    rts
 ; Test an actor's current and in-flight anchor against the gate.
 ; Fine waypoints are four clocks/lines apart. Keep the adjacent waypoint
 ; clear before closing a gate, so no 8x8 sprite is bisected.
gateoccupied:
    jsr thiefgateoccupied
    bcs gatebusy
    jmp gatecops
thiefgateoccupied:
    lda px
    ldy py
    jsr near_gate
    bcs gatebusy
    lda phase
    beq thiefgateclear
    lda nx
    ldy ny
    jsr near_gate
    bcs gatebusy
thiefgateclear:
    clc
    rts
gatecops:
    ldx #0
gatecoploop:
    lda ex,x
    ldy ey,x
    jsr near_gate
    bcs gatebusy
    lda ephase,x
    beq gatecopnext
    lda enx,x
    ldy eny,x
    jsr near_gate
    bcs gatebusy
gatecopnext:
    inx
    cpx #4
    bne gatecoploop
    clc
    rts
gatebusy:
    sec
    rts
near_gate:
    sec
    sbc cx
    bcs near_xabs
    eor #$ff
    clc
    adc #1
near_xabs:
    cmp #2
    bcs near_clear
    tya
    sec
    sbc cy
    bcs near_yabs
    eor #$ff
    clc
    adc #1
near_yabs:
    cmp #2
    bcs near_clear
    sec
    rts
near_clear:
    clc
    rts
auto_initial:
    .byte 72,80,88,96
add20:
    ldy #2
    lda #3
    bne addpoints
; A = decimal digit column, Y = units of that column.
; ===== DECIMAL SCORING AND MILESTONES =====
addpoints:
    clc
    adc #1 ; legacy award columns use five-digit indexing
    sta trapmsg
addloop:
    ldx trapmsg
adddigit:
    inc score,x
    lda score,x
    cpx #0
    bne addordinary
    cmp #19 ; 300000 rolls over to zero, retaining the excess award
    bcc addnext
    lda #16
    sta score,x
    inc score_wraplo
    bne addnext
    inc score_wraphi
    jmp addnext
addordinary:
    cmp #26
    bcc addnext
    lda #16
    sta score,x
    dex
    bpl adddigit
addnext:
    dey
    bne addloop
    ; A single extra life at 20,000, and a single speed increase at 100,000.
    lda extraearned
    bne check_speed_milestone
    lda score
    cmp #17
    bcs award_extra
    lda score+1
    cmp #18
    bcc check_speed_milestone
award_extra:
    lda #1
    sta extraearned
    inc lives
    lda #8
    jsr audio_request
check_speed_milestone:
    lda speed_forced
    bne adddone
    lda score
    cmp #17
    bcc adddone
    lda #1
    sta speed_forced
    lda #59
    sta $4826
    lda #8
    jsr audio_request
adddone:
    rts
; Preserve the title speed selection. The override is part of each player snapshot.
effective_speed:
    lda speed_forced
    beq effective_selected
    lda #3
    rts
effective_selected:
    lda difficulty
    rts
hudupdate:
    lda menu_mode
    bne highdraw
    ; Compare cumulative 300k rollover counts, then the six displayed digits.
    lda score_wraphi
    cmp high_wraphi
    bcc highdraw
    bne highreplace
    lda score_wraplo
    cmp high_wraplo
    bcc highdraw
    bne highreplace
    ldx #0
highcompare:
    lda score,x
    cmp highscore,x
    bcc highdraw
    bne highreplace
    inx
    cpx #6
    bne highcompare
    beq highdraw
highreplace:
    lda score_wraplo
    sta high_wraplo
    lda score_wraphi
    sta high_wraphi
    ldx #5
highcopy:
    lda score,x
    sta highscore,x
    dex
    bpl highcopy
highdraw:
    ldx #0
    stx tmp
highdrawloop:
    lda highscore,x
    sec
    sbc #16
    tay
    bne highvisible
    cpx #5
    beq highvisible
    lda tmp
    bne highvisible
    lda #0
    beq highstore
highvisible:
    lda #1
    sta tmp
    lda scorecodes,y
highstore:
    sta $4814,x
    inx
    cpx #6
    bne highdrawloop
    ldx #0
    stx tmp
scorecopy:
    lda score,x
    sta $482e,x
    sec
    sbc #16
    tay
    bne scorevisible
    cpx #5
    beq scorevisible
    lda tmp
    bne scorevisible
    lda #0
    beq scorestore
scorevisible:
    lda #1
    sta tmp
    lda scorecodes,y
    ora #$80
scorestore:
    sta $4806,x
    inx
    cpx #6
    bne scorecopy
    lda remaining
    ldx #16
hundreds:
    cmp #100
    bcc hundredsdone
    sec
    sbc #100
    inx
    bne hundreds
hundredsdone:
    stx $4840
    ldx #16
tens:
    cmp #10
    bcc tensdone
    sec
    sbc #10
    inx
    bne tens
tensdone:
    stx $4841
    clc
    adc #16
    sta $4842
    lda vault
    cmp #10
    bne vaultsingle
    lda #17
    sta $484d
    lda #16
    sta $484e
    jmp vaultshown
vaultsingle:
    clc
    adc #16
    sta $484d
    lda #0
    sta $484e
vaultshown:
showlives:
    lda lives
    clc
    adc #16
    sta $4bbe
    jsr player_hud
    rts
; Vault progress in the two unused columns at the far right.
; Draw the current treasure and each cleared vault, bottom to top.
; Screen is cleared on newvault, so new games and demos cannot leak icons.
treasure_progress:
    lda #<$4b96
    sta sp
    lda #>$4b96
    sta sp+1
    lda vault
    sta tmp
    ldx #12
progress_loop:
    ldy #0
    lda tileleft,x
    sta (sp),y
    iny
    lda tileright,x
    sta (sp),y
    dec tmp
    beq progress_done
    lda sp
    sec
    sbc #40
    sta sp
    bcs progress_next
    dec sp+1
progress_next:
    inx
    jmp progress_loop
progress_done:
    rts
openexits:
    lda #12
    sta cx
    lda #2
    sta cy
    lda #10
    jsr putmap
    jsr drawmap
    lda #28
    sta cx
    lda #38
    sta cy
    lda #10
    jsr putmap
    jsr drawmap
    ldx #39
wincopy:
    lda wintext,x
    sta $4b98,x
    dex
    bpl wincopy
    jmp showlives
restorehelp:
    ldx #39
restorehelploop:
    lda helptext,x
    sta $4b98,x
    dex
    bpl restorehelploop
    lda remaining
    bne restorehelpdone
    jsr openexits
restorehelpdone:
    jsr hudupdate
    rts
; Reset positions only. Collected coins, score and door timers remain intact.
; ===== SPAWN, RESPAWN AND POLICE MOVEMENT =====
resetactors:
    lda #0
    sta firepending
    ldx #0
actorclear:
    sta $5300,x
    sta $5400,x
    sta $5500,x
    sta $5600,x
    sta $5700,x
    inx
    bne actorclear
    sta oldpm
    sta phase
    sta gate_entry
    sta dir
    sta want
    sta anim
    sta eclock
    sta player_acc
    sta cop_acc
    sta caught
    sta bonustimer
    sta invuln
    sta stuntime
    sta cadence
    lda video_fps
    asl a ; two seconds before police mobilize on any actor reset
    sta cop_delay
    jsr audio_reset
    lda #$ff
    sta lastx
    lda #28
    sta px
    lda #38
    sta py
    lda #$a7
    sta erand
    ldx #3
resetcop:
    lda spawnx,x
    sta ex,x
    sta enx,x
    lda spawny,x
    sta ey,x
    sta eny,x
    lda #0
    sta ed,x
    sta ephase,x
    sta eold,x
    sta eanim,x
    sta eheld,x
    dex
    bpl resetcop
    jsr drawplayer
    jsr drawpolice
    rts
; Preserve exact first-vault cadence; later vaults use ranked rate offsets.
updatepolice:
    lda cop_delay
    beq cop_delay_done
    dec cop_delay
    rts
cop_delay_done:
    lda stuntime
    beq policeunstunned
    rts
policeunstunned:
    lda vault
    cmp #1
    bne varied_police_jump
    jsr effective_speed
    cmp #1
    beq normal_police
varied_police_jump:
    jmp varied_police
normal_police:
    inc eclock
    lda speed
    cmp #5
    beq copntscclock
    lda eclock
    cmp #5
    bcc copclockrun
    jmp copclockskip
copntscclock:
    lda eclock
    cmp #3
    bcc copclockrun
copclockskip:
    lda #0
    sta eclock
    rts
copclockrun:
    lda #0
    sta eidx
policeloop:
    jsr movecop
    inc eidx
    lda eidx
    cmp #4
    bne policeloop
    rts
movecop:
    ldx eidx
    lda eheld,x
    beq cop_not_held
    rts
cop_not_held:
    lda ephase,x
    bne copadvance
    jsr choosecop
    ldx eidx
    lda ebest
    beq copnomove
    sta ed,x
    jsr copcandidate
    bcs copnomove
    ldx eidx
    lda cx
    sta enx,x
    lda cy
    sta eny,x
copadvance:
    inc ephase,x
    inc eanim,x
    lda ephase,x
    cmp #4
    bcc copnomove
    lda #0
    sta ephase,x
    lda enx,x
    sta ex,x
    lda eny,x
    sta ey,x
copnomove:
    rts
; Evaluate legal directions, avoiding reversal except at a dead end.
; Four personalities: direct, ahead, flank, and roving guard.
; Randomized tie order and occasional random turns prevent fixed loops.
choosecop:
    ldx eidx
    lda ex,x
    ora ey,x
    and #1
    beq copjunction
    lda ed,x
    beq copjunction
    jsr copcandidate
    bcs copjunction
    ldx eidx
    lda ed,x
    sta ebest
    rts
copjunction:
    jsr targetcop
    lda #0
    sta ebest
    lda #$ff
    sta ebscore
    lda erand
    asl a
    bcc randomok
    eor #$1d
randomok:
    sta erand
    and #3
    clc
    adc #1
    sta ecand
    lda #4
    sta ecount
    ldx eidx
    lda ed,x
    tax
    lda opposite,x
    sta efirst
copscan:
    lda ecand
    cmp efirst
    beq copscannext
    jsr copcandidate
    bcs copscannext
    ; One decision in eight is a roaming turn rather than pure pursuit.
    lda vault
    cmp #1
    beq cop_roam_normal
    lda eidx
    cmp #2 ; green officer, only later vaults
    bne cop_roam_normal
    lda erand
    and #$18
    jmp cop_roam_check
cop_roam_normal:
    lda erand
    and #$38
cop_roam_check:
    beq coprandompick
    lda cx
    sec
    sbc etx
    bcs copabsx
    eor #$ff
    clc
    adc #1
copabsx:
    sta escratch
    lda cy
    sec
    sbc ety
    bcs copabsy
    eor #$ff
    clc
    adc #1
copabsy:
    clc
    adc escratch
    cmp ebscore
    bcs copscannext
    sta ebscore
    lda ecand
    sta ebest
    jmp copscannext
coprandompick:
    lda ecand
    sta ebest
    rts
copscannext:
    inc ecand
    lda ecand
    cmp #5
    bcc copscanwrap
    lda #1
    sta ecand
copscanwrap:
    dec ecount
    bne copscan
    lda ebest
    bne copchoicedone
    ; Dead end: reverse if it is still legal.
    lda efirst
    beq copchoicedone
    jsr copcandidate
    bcs copchoicedone
    lda efirst
    sta ebest
copchoicedone:
    rts
copcandidate:
    pha
    ldx eidx
    lda ex,x
    sta cx
    lda ey,x
    sta cy
    pla
    jsr candidate_from
    bcs copcandidateblocked
    cmp #10
    beq copcandidateblocked
    clc
    rts
copcandidateblocked:
    sec
    rts
; Targets are clamped inside maze. Flanker targets a side of the thief.
targetcop:
    lda px
    sta etx
    lda py
    sta ety
    lda eidx
    beq targetdone
    cmp #1
    beq targetahead
    cmp #2
    beq targetflank
    ; Guard alternates between the opposite corner and direct pursuit.
    lda erand
    and #$40
    beq targetdone
    lda #36
    sec
    sbc px
    sta etx
    lda #40
    sec
    sbc py
    sta ety
    rts
targetflank:
    lda px
    cmp #18
    bcc targetright
    jmp targetleft
targetahead:
    lda dir
    cmp #1
    beq targetup
    cmp #2
    beq targetdown
    cmp #3
    beq targetleft
    cmp #4
    bne targetdone
targetright:
    lda etx
    clc
    adc #8
    cmp #37
    bcc targetstorex
    lda #36
targetstorex:
    sta etx
    rts
targetleft:
    lda etx
    sec
    sbc #8
    bcs targetstorex
    lda #0
    beq targetstorex
targetup:
    lda ety
    sec
    sbc #8
    bcs targetstorey
    lda #0
    beq targetstorey
targetdown:
    lda ety
    clc
    adc #8
    cmp #41
    bcc targetstorey
    lda #40
targetstorey:
    sta ety
targetdone:
    rts
 ; Three full police players and a fourth full-resolution sprite made from M3..M0.
; Fifth-player mode gives all missiles the pink/red COLPF3 colour.
; ===== POLICE HARDWARE SPRITE RENDERING =====
drawpolice:
    lda stuntime
    beq copnormalcolor
    lda #$6a
    sta $02c1
    sta $d013
    sta $02c2
    sta $d014
    sta $02c3
    sta $d015
    jmp copcolorsdone
copnormalcolor:
    lda #$88
    sta $02c1
    sta $d013
    lda #$2c
    sta $02c2
    sta $d014
    lda #$ca
    sta $02c3
    sta $d015
copcolorsdone:
    lda #0
    sta eidx
    ldx eold+3
    ldy #8
clearmissile:
    sta $5300,x
    inx
    dey
    bne clearmissile
copdrawloop:
    ldx eidx
    lda ex,x
    asl a
    asl a
    clc
    adc #48
    sta epmx
    lda ey,x
    asl a
    asl a
    clc
    adc #48
    sta epmy
    lda ephase,x
    beq copposition
    lda ed,x
    cmp #1
    beq copup
    cmp #2
    beq copdown
    cmp #3
    beq copleft
    lda epmx
    clc
    adc ephase,x
    sta epmx
    jmp copposition
copleft:
    lda epmx
    sec
    sbc ephase,x
    sta epmx
    jmp copposition
copup:
    lda epmy
    sec
    sbc ephase,x
    sta epmy
    jmp copposition
copdown:
    lda epmy
    clc
    adc ephase,x
    sta epmy
copposition:
    ; Direction controls legs. A separate real-time clock controls gaze,
    ; offset for each officer so they do not all glance in unison.
    lda ed,x
    asl a
    asl a
    asl a
    asl a
    asl a
    sta epose
    lda eanim,x
    and #4
    asl a
    ora epose
    sta epose
    lda $14
    clc
    adc coplookoffset,x
    and #16
    ora epose
    sta epose
    lda stuntime
    bne cop_stun_pose
    lda eheld,x
    beq copposeready
    ; Officers held by a door retain the stunned pose after money expires.
    lda $14
    lsr a
    lsr a
cop_stun_pose:
    and #2
    asl a
    asl a
    clc
    adc #160
    sta epose
copposeready:
    lda eidx
    cmp #3
    bcs drawmissiles
    ; P1 / P2 / P3: pointer to respective PMG page.
    lda #0
    sta mp
    lda eidx
    clc
    adc #$55
    sta mp+1
    lda epmx
    ldx eidx
    sta $d001,x
    ldy eold,x
    ldx #8
    lda #0
clearcopplayer:
    sta (mp),y
    iny
    dex
    bne clearcopplayer
    ldx eidx
    lda epmy
    sta eold,x
    tay
    ldx epose
    lda #8
    sta ebuf
writecopplayer:
    lda copbody,x
    sta (mp),y
    iny
    inx
    dec ebuf
    bne writecopplayer
    jmp copdrawnext
drawmissiles:
    ; M3 is leftmost, M0 rightmost; each is two colour clocks wide.
    ; The full eight-bit player mask can therefore be used unchanged.
    lda epmx
    sta $d007
    clc
    adc #2
    sta $d006
    adc #2
    sta $d005
    adc #2
    sta $d004
    ldx eidx
    lda epmy
    sta eold,x
    tax
    ldy epose
    lda #8
    sta ebuf
writemissile:
    lda copbody,y
    sta $5300,x
    iny
    inx
    dec ebuf
    bne writemissile
copdrawnext:
    inc eidx
    lda eidx
    cmp #4
    beq copdrawdone
    jmp copdrawloop
copdrawdone:
    rts
coplookoffset:
    .byte 0,8,16,24
; Contact uses sprite centre proximity, independent of hardware collision latches.
; Capture: pause, reset positions, keep score/coins/doors.
; ===== CAPTURE, LIVES AND CORNER TRAPS =====
checkcapture:
    lda stuntime
    ora invuln
    beq captureactive
    rts
captureactive:
    ldx #0
captureloop:
    lda ex,x
    asl a
    asl a
    clc
    adc #48
    sta epx
    lda ey,x
    asl a
    asl a
    clc
    adc #48
    sta epy
    lda ephase,x
    beq capturepos
    lda ed,x
    cmp #1
    beq captureup
    cmp #2
    beq capturedown
    cmp #3
    beq captureleft
    lda epx
    clc
    adc ephase,x
    sta epx
    jmp capturepos
captureleft:
    lda epx
    sec
    sbc ephase,x
    sta epx
    jmp capturepos
captureup:
    lda epy
    sec
    sbc ephase,x
    sta epy
    jmp capturepos
capturedown:
    lda epy
    clc
    adc ephase,x
    sta epy
capturepos:
    lda epx
    sec
    sbc pmx
    bcs captureabsx
    eor #$ff
    clc
    adc #1
captureabsx:
    cmp #5
    bcs capturenext
    lda epy
    sec
    sbc pmy
    bcs captureabsy
    eor #$ff
    clc
    adc #1
captureabsy:
    cmp #6
    bcc capturehit
capturenext:
    inx
    cpx #4
    beq capturedone
    jmp captureloop
capturedone:
    rts
capturehit:
    lda caught
    ora gameover
    bne captureignored
    dec lives
    jsr hudupdate
    lda #0
    sta bonustimer
    lda #45
    sta caught
    lda #10
    jsr audio_request
    ldx #39
capturetextloop:
    lda capturetext,x
    sta $4b98,x
    dex
    bpl capturetextloop
    jsr showlives
    jsr drawplayer
captureignored:
    rts

 ; Award once, at the instant the second door is closed. Table describes
; actual isolated corner components of the provisional maze.
checktrap:
    lda locktime
    beq trapreturn
    lda locktime+1
    beq trapreturn
    ldx #0
trapfind:
    ldy #0
    jsr matchgatea
    bne trapswap
    ldy #1
    jsr matchgateb
    beq trapfound
trapswap:
    ldy #1
    jsr matchgatea
    bne trapnext
    ldy #0
    jsr matchgateb
    beq trapfound
trapnext:
    inx
    cpx #trap_pairs
    bne trapfind
trapreturn:
    rts
matchgatea:
    lda lockx,y
    cmp trapax,x
    bne gateamiss
    lda locky,y
    cmp trapay,x
gateamiss:
    rts
matchgateb:
    lda lockx,y
    cmp trapbx,x
    bne gatebmiss
    lda locky,y
    cmp trapby,x
gatebmiss:
    rts
trapfound:
    lda trapoffset,x
    sta trapstart
    clc
    adc traplength,x
    sta trapend
    lda #0
    sta trapcount
    sta trapcop
trapcoploop:
    ldx trapcop
    ldy trapstart
trapcellloop:
    lda ex,x
    cmp trapcellx,y
    bne trapcellnext
    lda ey,x
    cmp trapcelly,y
    beq trapcopfound
trapcellnext:
    iny
    cpy trapend
    bne trapcellloop
    jmp trapcopnext
trapcopfound:
    inc trapcount
trapcopnext:
    inc trapcop
    lda trapcop
    cmp #4
    bne trapcoploop
    lda trapcount
    beq trapnobonus
    tax
    ldy trapunits,x
    lda trapcolumn,x
    jsr addpoints
    jsr hudupdate
    lda #90
    sta bonustimer
    lda #7
    jsr audio_request
    ; Copy the generic message, then write the score amount.
    ldx #39
traptextloop:
    lda traptext,x
    sta $4b98,x
    dex
    bpl traptextloop
    ldx trapcount
    lda trapthousands,x
    sta $4b98+22
    lda traphundreds,x
    sta $4b98+23
    jsr showlives
trapnobonus:
    rts

; Money at (18,20), treasures at (18,28); both overlay live map tiles.
; Called on the 50 Hz movement cadence, so timers work identically on PAL/NTSC.
; ===== BONUS APPEARANCE, COLLECTION AND EXPIRATION =====
lootupdate:
    inc lootclock
    lda lootclock
    cmp #5
    bcc lootevents
    lda #0
    sta lootclock
    lda stuntime
    beq loottick
    dec stuntime
loottick:
    lda loottime
    beq lootevents
    dec loottime
    bne lootevents
    lda #0
    sta lootkind
    jsr lootpaint
lootevents:
    ldx lootindex
    cpx #7
    bcs lootpickup
    lda remaining
    cmp lootthreshold,x
    bcc lootspawn
    bne lootpickup
lootspawn:
    lda loottypes,x
    sta lootkind
    inc lootindex
    pha
    jsr effective_speed
    tax
    pla
    lda loot_durations,x
    sta loottime
    jsr lootpaint
    lda lootkind
    cmp #1
    bne lootpickup
    lda #4
    jsr audio_request
lootpickup:
    lda lootkind
    beq lootreturn
    lda phase
    bne lootreturn
    lda lootkind
    cmp #1
    bne loottreasurepos
    lda px
    cmp #18
    bne lootreturn
    lda py
    cmp #20
    beq lootready
    bne lootreturn
loottreasurepos:
    lda px
    cmp #18
    bne lootreturn
    lda py
    cmp #28
    beq lootready
lootreturn:
    rts
lootready:
    lda lootkind
    cmp #1
    bne lootgettreasure
    ldx bagcount
    cpx #3
    bcs bagmax
    inc bagcount
bagmax:
    lda #30
    sta stuntime
    lda #6
    bne lootcollect
lootgettreasure:
    lda vault
    clc
    adc #3
    tax
    lda #5
lootcollect:
    stx lootaward
    jsr audio_request
    lda #0
    sta lootkind
    sta loottime
    jsr lootpaint
    ldx lootaward
    ldy lootunits,x
    lda lootcolumn,x
    jsr addpoints
    jsr hudupdate
    ; Copy a common message and insert 4 digits and item name.
    ldx #39
lootcopymsg:
    lda loottext,x
    sta $4b98,x
    dex
    bpl lootcopymsg
    ldx lootaward
    lda lootthousands,x
    sta $4b98+23
    lda loothundreds,x
    sta $4b98+24
    lda lootnamelo,x
    sta mp
    lda lootnamehi,x
    sta mp+1
    ldy #0
lootcopyname:
    lda (mp),y
    sta $4b98,y
    iny
    cpy #12
    bne lootcopyname
    jsr showlives
    lda #90
    sta bonustimer
lootdone:
    rts
lootpaint:
    ; Repaint both locations, including any item displaced by a new event.
    lda #18
    sta cx
    lda #20
    sta cy
    jsr drawmap
    lda #18
    sta cx
    lda #28
    sta cy
    jmp drawmap

; Bonus visibility in tenths of a second, by selected speed.
loot_durations:
    .byte 120,100,80,60

; 24 rows, 2 HUD rows, 21 playfield rows, 1 help row.
displaylist:
    .byte $70,$70,$70,$c4
    .word $4800
    .byte $70,$44
    .word $4850
    .byte $04,$04,$04,$04,$04,$04
    .byte $04,$04,$04,$04,$04,$04,$04
    .byte $04,$04,$04,$04,$04,$04,$84
    .byte $02,$41
    .word displaylist

; --- POKEY audio sequencer, 50 Hz, nonblocking ---
; ===== POKEY AUDIO SEQUENCER =====
audio_reset:
    lda #0
    sta audio_phase
    sta audio_id
    sta audio_pos
    sta audio_left
    sta bg_pos
    sta bg_left
    sta bag_loop
    sta coin_timer
    sta coin_alt
    sta $d201
    sta $d203
    sta $d205
    sta $d207
    rts
; Short coin pops only when no other cue is active.
audio_coin:
    lda menu_mode
    bne coin_done
    lda audio_id
    bne coin_done
    lda coin_alt
    eor #1
    sta coin_alt
    beq coin_low
    lda #35
    bne coin_pitch
coin_low:
    lda #47
coin_pitch:
    sta $d200
    lda #$a5
    sta $d201
    lda #3
    sta coin_timer
coin_done:
    rts
; A = cue number (larger numbers have higher priority).
; Preserves X and Y, and starts the first note immediately.
audio_request:
    pha
    lda menu_mode
    beq audio_real
    pla
    rts
audio_real:
    pla
    cmp audio_id
    bcc audio_reject
    sta audio_id
    lda #0
    sta bag_loop
    sta $d207
    lda audio_id
    cmp #4
    bne audio_request_ready
    lda lootkind
    cmp #1
    bne audio_request_ready
    sta bag_loop
audio_request_ready:
    txa
    pha
    ldx audio_id
    lda audio_offsets,x
    sta audio_pos
    ; Every accepted musical/effect cue preempts a coin pop.
    lda #0
    sta coin_timer
    sta $d201
audio_begin:
    jsr audio_next
    pla
    tax
audio_reject:
    rts
; Main-loop clock continues during capture and game over.
audio_tick:
    lda speed
    cmp #5
    bne audio_run
    inc audio_phase
    lda audio_phase
    cmp #6
    bcc audio_run
    lda #0
    sta audio_phase
    rts
audio_run:
    lda coin_timer
    beq audio_effect
    dec coin_timer
    beq coin_silence
    lda #$a2
    sta $d201
    jmp audio_effect
coin_silence:
    lda #0
    sta $d201
audio_effect:
    lda audio_id
    beq audio_idle
    cmp #4
    bne audio_effect_step
    lda bag_loop
    beq audio_effect_step
    lda lootkind
    cmp #1
    bne audio_end_jump
    lda caught
    ora gameover
    bne audio_end_jump
audio_effect_step:
    dec audio_left
    bne audio_busy
    jmp audio_next
audio_end_jump:
    jmp audio_end
audio_busy:
    rts
audio_idle:
    lda menu_mode
    ora caught
    ora gameover
    bne bg_silence
    lda lootkind
    cmp #1
    bne bg_tick
    lda #4
    jmp audio_request
bg_tick:
    lda bg_left
    beq bg_note
    dec bg_left
    bne bg_done
bg_note:
    ldx bg_pos
    lda bg_data,x
    bne bg_read
    ldx #0
    lda bg_data,x
bg_read:
    sta bg_left
    inx
    lda bg_data,x
    sta $d206
    inx
    lda bg_data,x
    sta $d207
    inx
    stx bg_pos
bg_done:
    rts
bg_silence:
    lda #0
    sta $d207
    sta bg_left
    rts
; Quiet repeating gameplay pulse, measured approximate pitch and rhythm.
bg_data:
    .byte 6,60,$a3,4,53,$a2,5,60,$a3,3,90,$a2,0
; Each record: duration in 20 ms ticks, AUDF2, AUDC2, AUDF3, AUDC3.
; Duration zero terminates a cue and silences both voices.
audio_next:
    ldx audio_pos
    lda audio_data,x
    beq audio_end
    sta audio_left
    inx
    lda audio_data,x
    sta $d202
    inx
    lda audio_data,x
    sta $d203
    inx
    lda audio_data,x
    sta $d204
    inx
    lda audio_data,x
    sta $d205
    inx
    stx audio_pos
    rts
audio_end:
    lda audio_id
    cmp #4
    bne audio_stop
    lda bag_loop
    beq audio_stop
    lda lootkind
    cmp #1
    bne audio_stop
    lda caught
    ora gameover
    bne audio_stop
    lda audio_offsets+4
    sta audio_pos
    jmp audio_next
audio_stop:
    lda #0
    sta bag_loop
    sta bg_left
    sta audio_id
    sta audio_left
    sta $d203
    sta $d205
    rts

audio_offsets:
    .byte 0,audio_unlock-audio_data,audio_lock-audio_data,audio_start-audio_data,audio_appear-audio_data,audio_treasure-audio_data,audio_bag-audio_data,audio_trap-audio_data,audio_extra-audio_data,audio_vault-audio_data,audio_capture-audio_data,audio_gameover-audio_data
audio_data:
audio_unlock:
    .byte $02,$64,$84,$00,$00
    .byte $03,$96,$83,$00,$00
    .byte 0
audio_lock:
    .byte $02,$26,$86,$00,$00
    .byte $04,$5c,$85,$00,$00
    .byte 0
audio_start:
    .byte $05,$79,$a6,$b5,$a3
    .byte $05,$60,$a6,$90,$a3
    .byte $05,$50,$a6,$79,$a3
    .byte $09,$3c,$a7,$60,$a3
    .byte 0
audio_appear:
    ; Reference-inspired motif at approximately 80% tempo (88 ticks).
    .byte 13,35,$a7,0,0
    .byte 8,47,$a6,0,0
    .byte 18,28,$a3,0,0
    .byte 10,35,$a7,0,0
    .byte 15,23,$a7,0,0
    .byte 6,26,$a6,0,0
    .byte 18,31,$a4,0,0
    .byte 0
audio_treasure:
    .byte $03,$28,$a7,$50,$a3
    .byte $05,$20,$a7,$40,$a3
    .byte $08,$18,$a4,$30,$a2
    .byte 0
audio_bag:
    .byte $05,$30,$a8,$00,$00
    .byte $05,$49,$a8,$00,$00
    .byte $05,$30,$a7,$00,$00
    .byte $07,$49,$a6,$00,$00
    .byte 0
audio_trap:
    .byte $04,$48,$a7,$00,$00
    .byte $04,$36,$a7,$60,$a3
    .byte $08,$28,$a7,$50,$a4
    .byte 0
audio_extra:
    .byte $04,$2d,$a6,$00,$00
    .byte $04,$20,$a8,$00,$00
    .byte $04,$19,$a8,$00,$00
    .byte $0c,$15,$a6,$00,$00
    .byte 0
audio_vault:
    .byte $05,$60,$a7,$90,$a4
    .byte $05,$48,$a7,$79,$a4
    .byte $05,$3c,$a7,$60,$a4
    .byte $05,$30,$a7,$50,$a4
    .byte $0c,$24,$a7,$3c,$a4
    .byte 0
audio_capture:
    .byte $04,$30,$87,$00,$00
    .byte $05,$50,$86,$00,$00
    .byte $06,$6e,$a7,$a5,$a3
    .byte $08,$90,$a6,$d8,$a3
    .byte $0a,$b5,$a4,$00,$00
    .byte 0
audio_gameover:
    .byte $08,$60,$a6,$90,$a3
    .byte $08,$79,$a6,$b5,$a3
    .byte $08,$90,$a6,$d8,$a3
    .byte $10,$b5,$a5,$f2,$a3
    .byte 0

; Title/attract mode. Use the stock ROM font in a separate ANTIC 2 list.
; Screen RAM is shared; halt DMA while rebuilding it. No game DLI on title.
; ===== TITLE SCREEN AND ATTRACT MODE =====
title_enter:
    lda #$40
    sta $d40e
    lda #0
    sta $022f
    sta $d400
    sta $d01d
    jsr audio_reset
    ldx #0
    lda #0
title_clear:
    sta $4800,x
    sta $4900,x
    sta $4a00,x
    sta $4b00,x
    inx
    bne title_clear
    ; Each title record is address low/high, length, then screen codes.
    lda #<title_records
    sta mp
    lda #>title_records
    sta mp+1
title_record:
    ldy #0
    lda (mp),y
    sta sp
    iny
    lda (mp),y
    beq title_text_done
    sta sp+1
    iny
    lda (mp),y
    sta tmp
    ldy #3
    ldx #0
title_text_copy:
    lda (mp),y
    pha
    tya
    pha
    txa
    tay
    pla
    sta tile
    pla
    sta (sp),y
    ldy tile
    iny
    inx
    cpx tmp
    bne title_text_copy
    tya
    clc
    adc mp
    sta mp
    bcc title_record
    inc mp+1
    jmp title_record
title_text_done:
    jsr title_players
    lda $d01f
    and #4
    sta option_old
    jsr title_difficulty
    lda $d01f
    and #2
    sta select_old
    ldx #5
title_high:
    lda highscore,x
    sta $4a43,x
    dex
    bpl title_high
    lda #<title_list
    sta $0230
    lda #>title_list
    sta $0231
    lda #$e0
    sta $02f4
    lda #$0e
    sta $02c5
    lda #0
    sta $02c6
    sta $02c8
    lda #$22
    sta $022f
    lda #1
    sta menu_mode
    lda #10
    sta menu_secs
    jsr menu_reload
    jsr menu_pressed
    sta menu_button
    rts
; OR of active-low START and joystick fire, converted to 0/1.
menu_pressed:
    lda $d01f
    and #1
    beq menu_press_yes
    lda $d010
    and #1
    beq menu_press_yes
    lda #0
    rts
menu_press_yes:
    lda #1
    rts
menu_reload:
    lda speed
    cmp #4
    beq menu_pal
    lda #60
    bne menu_clock
menu_pal:
    lda #50
menu_clock:
    sta menu_ticks
    rts
menu_frame:
    lda menu_mode
    cmp #1
    bne menu_start_check
    jsr title_option
    lda $d01f
    and #2
    cmp select_old
    beq menu_start_check
    sta select_old
    cmp #0
    bne menu_start_check
    inc difficulty
    lda difficulty
    and #3
    sta difficulty
    jsr title_difficulty
    lda #10
    sta menu_secs
    jsr menu_reload
menu_start_check:
    jsr menu_pressed
    cmp menu_button
    beq menu_count
    sta menu_button
    cmp #0
    beq menu_count
    lda #0
    sta menu_mode
    jsr game_enter
    jmp main
menu_count:
    dec menu_ticks
    bne menu_continue
    jsr menu_reload
    dec menu_secs
    bne menu_continue
    lda menu_mode
    cmp #1
    beq demo_enter
    jsr title_enter
    jmp main
menu_continue:
    lda menu_mode
    cmp #2
    bne menu_idle
    jmp playframe
menu_idle:
    jmp main
demo_enter:
    lda #2
    sta menu_mode
    lda #0
    sta demo_index
    lda #20
    sta menu_secs
    jsr game_enter
    ldx #23
demo_banner_copy:
    lda demo_banner,x
    sta $4b98,x
    dex
    bpl demo_banner_copy
    jmp main
demo_banner:
    .byte 36,37,45,47,0,48,50,37,51,51,0,51,52,33,50,52,0,47,50,0,38,41,50,37
game_enter:
    lda #$40
    sta $d40e
    lda #0
    sta $022f
    sta $d400
    sta $d01d
    lda #<displaylist
    sta $0230
    lda #>displaylist
    sta $0231
    lda #$70
    sta $02f4
    lda #$c6
    sta $02c6
    jsr reset_match
    lda $d01f
    and #4
    sta option_old
    lda #3
    sta $d01d
    lda #$c0
    sta $d40e
    lda #$3e
    sta $022f
    rts
; Demonstration follows legal outer corridors, using normal movement/collision.
demo_steer:
    lda phase
    bne demo_done
    ldx demo_index
    lda px
    cmp demo_x,x
    bne demo_direction
    lda py
    cmp demo_y,x
    bne demo_direction
    inx
    cpx #8
    bcc demo_next
    ldx #2
demo_next:
    stx demo_index
demo_direction:
    lda demo_dir,x
    sta want
demo_done:
    rts
demo_x:
    .byte 28,4,4,32,32,28,28,4
demo_y:
    .byte 28,28,4,4,12,12,36,36
demo_dir:
    .byte 1,3,1,4,2,3,2,3
; ANTIC display lists must not cross a 1 KB boundary.
; build.py adds padding here when needed.
title_list:
    .byte $70,$70,$70,$42
    .word $4800
    .byte $02,$02,$02,$02,$02,$47
    .word $48f0 ; 20-column double-height logo, rows 6-7
    .byte $42
    .word $4940 ; normal 40-column text resumes at row 8
    .byte $02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$41
    .word title_list

; Difficulty tuning: normal preserves the previously validated scheduler exactly.
; Other modes use rate accumulators, allowing up to two moves in a video frame.
; Timed loot and door updates remain at their original real-time cadence.
; ===== DIFFICULTY AND MOVEMENT RATE ACCUMULATORS =====
varied_player:
    pha
    jsr effective_speed
    tax
    pla
    lda player_acc
    clc
    adc player_rates,x
vp_loop:
    cmp video_fps
    bcc vp_save
    sec
    sbc video_fps
    pha
    jsr moveplayer
    jsr lootpickup
    pla
    jmp vp_loop
vp_save:
    sta player_acc
    rts
varied_police:
    ldy vault
    pha
    jsr effective_speed
    tax
    pla
    lda vault_bonus,y
    cpx #0
    bne vc_rate
    lda vault_bonus_slow,y
vc_rate:
    clc
    adc cop_rates,x
    adc cop_acc
vc_loop:
    cmp video_fps
    bcc vc_save
    sec
    sbc video_fps
    pha
    jsr copclockrun
    pla
    jmp vc_loop
vc_save:
    sta cop_acc
    rts
player_rates:
    .byte 35,50,55,60
cop_rates:
    .byte 28,40,45,50
; Indexed by vault (1..10); non-monotonic ranking from strategy guide.
vault_bonus:
    .byte 0,0,1,2,3,8,6,4,11,9,12
vault_bonus_slow:
    .byte 0,0,1,2,3,6,5,4,8,7,9
dotcodes:
    .byte 58,26,154,59
dotblue:
    .byte 0,0,0,$14,$14,0,0,0
dotwhite:
    .byte 0,0,0,$28,$28,0,0,0
dotcolor:
    .byte 0,0,0,$3c,$3c,0,0,0
title_difficulty:
    lda difficulty
    asl a
    asl a
    asl a
    tax
    ldy #0
title_speed_copy:
    lda difficulty_names,x
    sta $49eb,y ; row 12, column 11
    inx
    iny
    cpy #8
    bne title_speed_copy
    rts
difficulty_names:
    .byte 51,44,47,55,37,51,52,0 ; SLOWEST
    .byte 51,44,47,55,0,0,0,0 ; SLOW
    .byte 38,33,51,52,0,0,0,0 ; FAST
    .byte 38,33,51,52,37,51,52,0 ; FASTEST

; Two-player selection and alternating turn management.
; Player 2 may use joystick 2 or share joystick 1.
title_option:
    lda $d01f
    and #4
    cmp option_old
    beq title_option_done
    sta option_old
    cmp #0
    bne title_option_done
    lda players_mode
    eor #1
    sta players_mode
    jsr title_players
    lda #10
    sta menu_secs
    jsr menu_reload
title_option_done:
    rts
title_players:
    lda players_mode
    clc
    adc #17
    sta $4a60 ; row 15 col 8
    rts
reset_match:
    lda #0
    sta active_player
    sta player_ready
    sta player_ready+1
    sta player_dead
    sta player_dead+1
    jmp resetgame
game_stick:
    lda $0278
    and #15
    ldx players_mode
    beq game_stick_done
    ; In either turn accept intentional shared-stick input first. Filter
    ; impossible opposite-direction combinations from either port.
    tax
    lda valid_sticks,x
    cmp #15
    bne game_stick_done
    lda $0279
    and #15
    tax
    lda valid_sticks,x
game_stick_done:
    rts
valid_sticks:
    .byte 15,15,15,15,15,5,6,7,15,9,10,11,15,13,14,15
game_fire:
    lda players_mode
    beq shared_fire
    lda $d011
    and #1
    beq game_fire_done
shared_fire:
    lda $d010
    and #1
game_fire_done:
    rts
 ; Fixed two-player score positions. P1 red on left, P2 blue on right.
; Active player marked by a dot beside their label. Solo HUD is unchanged.
player_hud:
    lda menu_mode
    bne hud_disabled
    lda players_mode
    bne hud_enabled
hud_disabled:
    rts
hud_enabled:
    lda #236
    sta $4801
    lda scorecodes+1
    ora #$80
    sta $4802
    lda #15
    sta $481a
    lda #7
    sta $481b
    lda #0
    sta $4803
    sta $481c
    lda active_player
    beq hud_active_one
    lda #58
    sta $481c
    jmp hud_active_done
hud_active_one:
    lda #154
    sta $4803
hud_active_done:
    lda #0
    sta $677f ; HUD side index, scratch outside per-player state
hud_side_loop:
    ldx $677f
    lda hud_dest,x
    sta mp
    lda #$48
    sta mp+1
    cpx active_player
    beq hud_current
    lda player_ready,x
    beq hud_blank
    lda snapshot_bases,x
    clc
    adc #11
    sta sp+1
    lda #score-$84
    sta sp
    jmp hud_source_ready
hud_current:
    lda #score
    sta sp
    lda #0
    sta sp+1
hud_source_ready:
    ldx #0
    stx tmp
hud_digit_loop:
    txa
    tay
    lda (sp),y
    sec
    sbc #16
    tay
    bne hud_digit_visible
    cpx #5
    beq hud_digit_visible
    lda tmp
    bne hud_digit_visible
    lda #0
    beq hud_digit_store
hud_digit_visible:
    lda #1
    sta tmp
    lda $677f
    bne hud_digit_blue
    lda scorecodes,y
    ora #$80
    bne hud_digit_store
hud_digit_blue:
    tya
    clc
    adc #5
hud_digit_store:
    sta tile
    txa
    tay
    lda tile
    sta (mp),y
    inx
    cpx #6
    bne hud_digit_loop
    jmp hud_side_done
hud_blank:
    lda #0
    ldy #4
hud_blank_loop:
    sta (mp),y
    dey
    bpl hud_blank_loop
    ldy #5
    lda #5
    cpx #1
    beq hud_blank_store
    lda scorecodes
    ora #$80
hud_blank_store:
    sta (mp),y
hud_side_done:
    inc $677f
    lda $677f
    cmp #2
    beq player_hud_done
    jmp hud_side_loop
player_hud_done:
    rts
hud_dest:
    .byte $06,$1d
; Return carry set if we switched players. Single player unchanged.
alternate_turn:
    lda players_mode
    beq no_alternate
    ldx active_player
    lda lives
    bne check_other
    lda #1
    sta player_dead,x
check_other:
    txa
    eor #1
    tax
    lda player_dead,x
    bne no_alternate
    ; Stop DLI and screen DMA while copying the board. PMG is reset on resume.
    lda #$40
    sta $d40e
    lda #0
    sta $022f
    sta $d400
    sta $d01d
    jsr save_player
    lda active_player
    eor #1
    sta active_player
    tax
    lda player_ready,x
    beq first_turn
    jsr load_player
    jsr resetactors
    jmp resume_turn
first_turn:
    jsr resetgame
resume_turn:
    lda #60
    sta invuln
    jsr restorehelp
    jsr game_fire
    sta fireold
    lda $d01f
    and #1
    sta startold
    lda #3
    sta $d01d
    lda #$c0
    sta $d40e
    lda #$3e
    sta $022f
    sec
    rts
no_alternate:
    clc
    rts
snapshot_bases:
    .byte $78,$84
; Pages to copy: screen, maze map. Per-player state and ZP saved separately.
snapshot_sources:
    .byte $48,$49,$4a,$4b,$60,$61,$62,$63,$64,$65
snapshot_setup:
    ldx active_player
    lda snapshot_bases,x
    sta snapshot_hi
    lda #0
    sta mp
    sta sp
    sta snapshot_pages
    rts
; ===== MULTIPLAYER STATE SNAPSHOTS =====
save_player:
    jsr snapshot_setup
save_board_loop:
    ldx snapshot_pages
    lda snapshot_sources,x
    sta mp+1
    lda snapshot_hi
    sta sp+1
    jsr copy_snapshot_page
    inc snapshot_hi
    inc snapshot_pages
    lda snapshot_pages
    cmp #10
    bne save_board_loop
    lda #$67
    sta mp+1
    lda snapshot_hi
    sta sp+1
    jsr copy_snapshot_page
    inc sp+1
    ldy #0
save_zp_loop:
    lda $84,y
    sta (sp),y
    iny
    cpy #$2e
    bne save_zp_loop
    ldx active_player
    lda #1
    sta player_ready,x
    rts
load_player:
    jsr snapshot_setup
load_board_loop:
    ldx snapshot_pages
    lda snapshot_sources,x
    sta sp+1
    lda snapshot_hi
    sta mp+1
    jsr copy_snapshot_page
    inc snapshot_hi
    inc snapshot_pages
    lda snapshot_pages
    cmp #10
    bne load_board_loop
    lda snapshot_hi
    sta mp+1
    ; Restore only per-player bytes, never global high score or mode variables.
    ldy #0
load_state_loop:
    lda (mp),y
    sta $6700,y
    iny
    cpy #$4b
    bne load_state_loop
    ldy #$50
load_gate_loop:
    lda (mp),y
    sta $6700,y
    iny
    cpy #$55
    bne load_gate_loop
    ldy #$71
    lda (mp),y
    sta redclock
    ldy #$7b
load_autotimes:
    lda (mp),y
    sta $6700,y
    iny
    cpy #$7f
    bne load_autotimes
    ldy #$90
load_auto_ids:
    lda (mp),y
    sta $6700,y
    iny
    cpy #$95
    bne load_auto_ids
    inc mp+1
    ldy #0
load_zp_loop:
    lda (mp),y
    sta $84,y
    iny
    cpy #$2e
    bne load_zp_loop
    rts
copy_snapshot_page:
    ldy #0
copy_snapshot_loop:
    lda (mp),y
    sta (sp),y
    iny
    bne copy_snapshot_loop
    rts

playerlabel:
    .byte 0,$fc,$cc,$fc,$c0,$c0,0,0
; Test-only keyboard controls: 1..9, 0 jump to vaults 1..10.
; E/S/R seed score just below 20k/100k/300k and award next coin now.
; Actual scoring code processes the threshold. Never linked into normal XEX.
dev_key:
    lda $02fc
    cmp #$ff
    beq dev_done
    tay
    lda #$ff
    sta $02fc
    tya
    ldx #9
dev_find:
    cmp dev_keys,x
    beq dev_jump
    dex
    bpl dev_find
    ldx #0
    cmp #42 ; E
    beq dev_score
    ldx #6
    cmp #62 ; S
    beq dev_score
    ldx #12
    cmp #40 ; R
    bne dev_done
dev_score:
    ldy #0
dev_seed_loop:
    lda dev_scores,x
    sta score,y
    inx
    iny
    cpy #6
    bne dev_seed_loop
    jsr add20
    jsr hudupdate
dev_done:
    rts
dev_jump:
    inx
    stx vault
    lda #$40
    sta $d40e
    lda #0
    sta $022f
    sta $d400
    sta $d01d
    sta gameover
    lda lives
    bne dev_alive
    inc lives
dev_alive:
    jsr newvault
    lda #3
    sta $d01d
    lda #$c0
    sta $d40e
    lda #$3e
    sta $022f
    rts
dev_keys:
    .byte 31,30,26,24,29,27,51,53,48,50
dev_scores:
    .byte 16,17,25,25,25,16 ; 019990
    .byte 16,25,25,25,25,16 ; 099990
    .byte 18,25,25,25,25,16 ; 299990

; Generated data (see build.py)
initial_coins = 92
maprow_lo:
    .byte $00,$25,$4A,$6F,$94,$B9,$DE,$03,$28,$4D,$72,$97,$BC,$E1,$06,$2B,$50,$75,$9A,$BF,$E4,$09,$2E,$53,$78,$9D,$C2,$E7,$0C,$31,$56,$7B,$A0,$C5,$EA,$0F,$34,$59,$7E,$A3,$C8
maprow_hi:
    .byte $60,$60,$60,$60,$60,$60,$60,$61,$61,$61,$61,$61,$61,$61,$62,$62,$62,$62,$62,$62,$62,$63,$63,$63,$63,$63,$63,$63,$64,$64,$64,$64,$64,$64,$64,$65,$65,$65,$65,$65,$65
screenrow_lo:
    .byte $50,$78,$A0,$C8,$F0,$18,$40,$68,$90,$B8,$E0,$08,$30,$58,$80,$A8,$D0,$F8,$20,$48,$70
screenrow_hi:
    .byte $48,$48,$48,$48,$48,$49,$49,$49,$49,$49,$49,$4A,$4A,$4A,$4A,$4A,$4A,$4A,$4B,$4B,$4B
tileleft:
    .byte $60,$62,$64,$60,$68,$EA,$EC,$EE,$F0,$72,$74,$C0,$C2,$C4,$C6,$C8,$CA,$CC,$CE,$D0,$D2,$D4,$60,$76
tileright:
    .byte $61,$63,$65,$61,$69,$EB,$ED,$EF,$F1,$73,$75,$C1,$C3,$C5,$C7,$C9,$CB,$CD,$CF,$D1,$D3,$D5,$61,$77
glyphs:
    .byte $00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00
    .byte $55,$55,$55,$55,$55,$55,$55,$55
    .byte $55,$55,$55,$55,$55,$55,$55,$55
    .byte $00,$00,$00,$00,$00,$00,$0F,$0F
    .byte $00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$FF,$FF,$00,$00,$00,$00
    .byte $00,$00,$FF,$FF,$00,$00,$00,$00
    .byte $03,$03,$03,$03,$03,$03,$03,$03
    .byte $C0,$C0,$C0,$C0,$C0,$C0,$C0,$C0
    .byte $02,$0A,$2A,$03,$0A,$2A,$08,$20
    .byte $80,$A0,$A8,$C0,$A0,$A8,$20,$08
    .byte $02,$0A,$2A,$03,$0A,$2A,$02,$08
    .byte $80,$A0,$A8,$C0,$A0,$A8,$80,$20
    .byte $00,$00,$00,$FF,$FF,$00,$00,$00
    .byte $00,$00,$00,$FF,$FF,$00,$00,$00
    .byte $40,$40,$40,$40,$40,$40,$40,$40
    .byte $01,$01,$01,$01,$01,$01,$01,$01
    .byte $00,$00,$FF,$FF,$00,$00,$00,$00
    .byte $00,$00,$FF,$FF,$00,$00,$00,$00
glyphs_end:
lootglyphs:
    .byte $02,$2A,$22,$2A,$02,$02,$2A,$02
    .byte $80,$A0,$80,$A0,$A0,$20,$A0,$80
    .byte $00,$0A,$0A,$0A,$0F,$2A,$AA,$00
    .byte $00,$A0,$A0,$A0,$F0,$A8,$AA,$00
    .byte $00,$22,$2A,$2E,$2A,$2A,$3F,$00
    .byte $00,$88,$A8,$E8,$A8,$A8,$FC,$00
    .byte $00,$02,$08,$2A,$2B,$2A,$2A,$00
    .byte $00,$80,$20,$A8,$E8,$A8,$A8,$00
    .byte $00,$2A,$A0,$0A,$2F,$2A,$AA,$00
    .byte $00,$A8,$0A,$A0,$E8,$A8,$AA,$00
    .byte $02,$0B,$2C,$2E,$2E,$2C,$0B,$02
    .byte $80,$E0,$38,$38,$B8,$38,$E0,$80
    .byte $00,$02,$2A,$2F,$2E,$2F,$2A,$00
    .byte $00,$80,$A8,$F8,$B8,$F8,$A8,$00
    .byte $00,$00,$A8,$BE,$BE,$28,$00,$00
    .byte $00,$00,$2A,$BE,$BE,$28,$00,$00
    .byte $02,$0A,$2A,$BF,$02,$02,$0A,$00
    .byte $80,$A0,$A8,$FE,$80,$80,$A0,$00
    .byte $0A,$2F,$2F,$0A,$00,$00,$00,$00
    .byte $80,$80,$80,$AA,$2A,$22,$00,$00
    .byte $00,$28,$AA,$AA,$2A,$0A,$02,$00
    .byte $00,$28,$AA,$AA,$A8,$A0,$80,$00
lootglyphs_end:
scoreglyphs:
    .byte $00,$FC,$CC,$CC,$CC,$FC,$00,$00
    .byte $00,$30,$F0,$30,$30,$FC,$00,$00
    .byte $00,$FC,$0C,$FC,$C0,$FC,$00,$00
    .byte $00,$FC,$0C,$FC,$0C,$FC,$00,$00
    .byte $00,$CC,$CC,$FC,$0C,$0C,$00,$00
    .byte $00,$FC,$C0,$FC,$0C,$FC,$00,$00
    .byte $00,$FC,$C0,$FC,$CC,$FC,$00,$00
    .byte $00,$FC,$0C,$30,$30,$30,$00,$00
    .byte $00,$FC,$CC,$FC,$CC,$FC,$00,$00
    .byte $00,$FC,$CC,$FC,$0C,$FC,$00,$00
scorecodes:
    .byte $6E,$6F,$70,$71,$7A,$7B,$7C,$7D,$7E,$7F
bluehudglyphs:
    .byte $00,$54,$44,$44,$44,$54,$00,$00
    .byte $00,$10,$50,$10,$10,$54,$00,$00
    .byte $00,$54,$04,$54,$40,$54,$00,$00
    .byte $00,$54,$04,$54,$04,$54,$00,$00
    .byte $00,$44,$44,$54,$04,$04,$00,$00
    .byte $00,$54,$40,$54,$04,$54,$00,$00
    .byte $00,$54,$40,$54,$44,$54,$00,$00
    .byte $00,$54,$04,$10,$10,$10,$00,$00
    .byte $00,$54,$44,$54,$44,$54,$00,$00
    .byte $00,$54,$44,$54,$04,$54,$00,$00
    .byte $00,$54,$44,$54,$40,$40,$00,$00
wallglyphs:
    .byte $5A,$55,$55,$55,$55,$55,$55,$55,$55
    .byte $5B,$55,$55,$55,$55,$00,$00,$00,$00
    .byte $5D,$00,$00,$00,$00,$55,$55,$55,$55
    .byte $56,$55,$55,$55,$55,$56,$56,$56,$56
    .byte $57,$55,$55,$55,$55,$AA,$55,$55,$55
    .byte $58,$55,$55,$55,$55,$AA,$56,$56,$56
    .byte $59,$55,$55,$55,$55,$95,$95,$95,$95
    .byte $5C,$56,$56,$56,$56,$56,$56,$56,$56
    .byte $5E,$56,$56,$56,$56,$00,$00,$00,$00
    .byte $5F,$95,$95,$95,$95,$95,$95,$95,$95
    .byte $78,$00,$00,$00,$00,$56,$56,$56,$56
    .byte $79,$56,$56,$AA,$56,$56,$56,$56,$56
    .byte $3C,$55,$55,$AA,$55,$55,$55,$55,$55
    .byte $3D,$55,$55,$AA,$56,$56,$56,$56,$56
    .byte $3E,$56,$56,$AA,$55,$55,$55,$55,$55
    .byte $3F,$95,$95,$AA,$95,$95,$95,$95,$95
    .byte $1B,$95,$95,$95,$95,$00,$00,$00,$00
    .byte $1C,$00,$00,$00,$00,$95,$95,$95,$95
    .byte $1D,$56,$56,$56,$56,$55,$55,$55,$55
    .byte $1E,$55,$55,$55,$AA,$55,$55,$55,$55
    .byte $1F,$56,$56,$56,$AA,$55,$55,$55,$55
    .byte $20,$95,$95,$95,$95,$55,$55,$55,$55
    .byte $02,$56,$56,$56,$56,$03,$03,$03,$03
    .byte $03,$03,$03,$03,$03,$03,$03,$03,$03
    .byte $04,$03,$03,$03,$03,$56,$56,$56,$56
    .byte $62,$56,$56,$56,$56,$03,$00,$03,$00
    .byte $63,$03,$00,$03,$00,$03,$00,$03,$00
    .byte $66,$03,$00,$03,$00,$56,$56,$56,$56
wallglyphs_end:
wallcount = 28
vgx:
    .byte $06,$06,$06,$0A,$0A,$0A,$0E,$0E,$12,$12,$16,$16,$16,$1A,$1A,$1A,$1E,$1E,$1E,$1E,$1E
vgy:
    .byte $0C,$14,$1C,$04,$1C,$24,$0C,$1C,$0C,$24,$04,$0C,$1C,$0C,$1C,$24,$04,$0C,$14,$1C,$24
vgopen0:
    .byte $5E,$5E,$5E,$5E,$5E,$5E,$5E,$5E,$5E,$5E,$5E,$5E,$5E,$5E,$5E,$5E,$5E,$5E,$5E,$5E,$5E
vgopen1:
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
vgopen2:
    .byte $78,$78,$78,$78,$78,$78,$78,$78,$78,$78,$78,$78,$78,$78,$78,$78,$78,$78,$78,$78,$78
vgclosed0:
    .byte $82,$82,$82,$82,$82,$82,$82,$82,$82,$82,$82,$82,$82,$82,$82,$82,$82,$82,$82,$82,$82
vgclosed1:
    .byte $83,$83,$83,$83,$83,$83,$83,$83,$83,$83,$83,$83,$83,$83,$83,$83,$83,$83,$83,$83,$83
vgclosed2:
    .byte $84,$84,$84,$84,$84,$84,$84,$84,$84,$84,$84,$84,$84,$84,$84,$84,$84,$84,$84,$84,$84
vgcoinclosed:
    .byte $83,$83,$83,$83,$83,$83,$83,$83,$83,$83,$83,$83,$83,$83,$83,$83,$83,$83,$83,$83,$83
vgaddrlo:
    .byte $1E,$BE,$5E,$82,$62,$02,$26,$66,$2A,$0A,$8E,$2E,$6E,$32,$72,$12,$96,$36,$D6,$76,$16
vgaddrhi:
    .byte $49,$49,$4A,$48,$4A,$4B,$49,$4A,$49,$4B,$48,$49,$4A,$49,$4A,$4B,$48,$49,$49,$4A,$4B
vgcount = 21
autogatex:
    .byte $0A,$16,$1E,$06,$0E,$12,$16,$1A,$1E,$06,$1E,$06,$0A,$0E,$16,$1A,$1E,$0A,$12,$1A,$1E,$04,$0C,$14,$18,$1C,$20,$04,$0C,$10,$14,$18,$1C,$04,$08,$0C,$10,$14,$18,$1C,$20,$04,$0C,$10,$14,$18,$1C,$20
autogatey:
    .byte $04,$04,$04,$0C,$0C,$0C,$0C,$0C,$0C,$14,$14,$1C,$1C,$1C,$1C,$1C,$1C,$24,$24,$24,$24,$08,$08,$08,$08,$08,$08,$10,$10,$10,$10,$10,$10,$18,$18,$18,$18,$18,$18,$18,$18,$20,$20,$20,$20,$20,$20,$20
autogatetype:
    .byte $04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$04,$03,$03,$03,$03,$03,$03,$03,$03,$03,$03,$03,$03,$03,$03,$03,$03,$03,$03,$03,$03,$03,$03,$03,$03,$03,$03,$03
thiefbody:
    .byte $7E,$3C,$7E,$24,$7E,$3C,$24,$66
    .byte $00,$7E,$3C,$24,$7E,$3C,$18,$24
    .byte $7E,$3C,$7E,$3C,$7E,$3C,$24,$66
    .byte $00,$7E,$3C,$3C,$7E,$3C,$18,$24
    .byte $7E,$3C,$7E,$24,$7E,$3C,$24,$66
    .byte $00,$7E,$3C,$24,$7E,$3C,$18,$24
    .byte $7E,$3C,$7E,$2C,$7E,$3C,$28,$44
    .byte $00,$7E,$3C,$2C,$7E,$3C,$18,$28
    .byte $7E,$3C,$7E,$34,$7E,$3C,$14,$22
    .byte $00,$7E,$3C,$34,$7E,$3C,$18,$14
    .byte $00,$3C,$7E,$24,$7E,$3C,$18,$24
    .byte $00,$00,$00,$3C,$7E,$3C,$3C,$00
    .byte $00,$00,$00,$00,$00,$7E,$3C,$7E
thiefcolors:
    .byte $6C,$6C,$1E,$1E,$36,$1E,$36,$6C
    .byte $6C,$6C,$6C,$1E,$36,$1E,$36,$6C
    .byte $6C,$6C,$1E,$1E,$36,$1E,$36,$6C
    .byte $6C,$6C,$6C,$1E,$36,$1E,$36,$6C
    .byte $6C,$6C,$1E,$1E,$36,$1E,$36,$6C
    .byte $6C,$6C,$6C,$1E,$36,$1E,$36,$6C
    .byte $6C,$6C,$1E,$1E,$36,$1E,$36,$6C
    .byte $6C,$6C,$6C,$1E,$36,$1E,$36,$6C
    .byte $6C,$6C,$1E,$1E,$36,$1E,$36,$6C
    .byte $6C,$6C,$6C,$1E,$36,$1E,$36,$6C
    .byte $6C,$6C,$1E,$1E,$36,$1E,$36,$6C
    .byte $6C,$6C,$6C,$6C,$6C,$6C,$6C,$6C
    .byte $6C,$6C,$6C,$6C,$6C,$6C,$6C,$6C
spawnx:
    .byte $22,$22,$02,$02
spawny:
    .byte $14,$1C,$1C,$14
opposite:
    .byte $00,$02,$01,$04,$03
copbody:
    .byte $3C,$7E,$2C,$38,$7E,$5A,$24,$66
    .byte $3C,$7E,$2C,$38,$7E,$3C,$18,$24
    .byte $3C,$7E,$34,$1C,$7E,$5A,$24,$66
    .byte $3C,$7E,$34,$1C,$7E,$3C,$18,$24
    .byte $3C,$7E,$2C,$38,$7E,$5A,$24,$66
    .byte $3C,$7E,$2C,$38,$7E,$3C,$18,$24
    .byte $3C,$7E,$34,$1C,$7E,$5A,$24,$66
    .byte $3C,$7E,$34,$1C,$7E,$3C,$18,$24
    .byte $3C,$7E,$2C,$38,$7E,$5A,$24,$66
    .byte $3C,$7E,$2C,$38,$7E,$3C,$18,$24
    .byte $3C,$7E,$34,$1C,$7E,$5A,$24,$66
    .byte $3C,$7E,$34,$1C,$7E,$3C,$18,$24
    .byte $3C,$7E,$2C,$38,$7C,$3C,$28,$6C
    .byte $3C,$7E,$2C,$38,$3C,$38,$18,$28
    .byte $3C,$7E,$34,$1C,$7C,$3C,$28,$6C
    .byte $3C,$7E,$34,$1C,$3C,$38,$18,$28
    .byte $3C,$7E,$2C,$38,$3E,$3C,$14,$36
    .byte $3C,$7E,$2C,$38,$3C,$1C,$18,$14
    .byte $3C,$7E,$34,$1C,$3E,$3C,$14,$36
    .byte $3C,$7E,$34,$1C,$3C,$1C,$18,$14
    .byte $00,$3C,$7E,$5A,$7E,$3C,$42,$00
    .byte $24,$3C,$7E,$24,$7E,$3C,$24,$00
hud1:
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
hud2:
    .byte $33,$23,$2F,$32,$25,$00,$10,$10,$10,$10,$10,$00,$00,$00,$00,$00,$00,$00,$23,$2F,$29,$2E,$33,$00,$10,$10,$10,$00,$00,$00,$00,$36,$21,$35,$2C,$34,$00,$11,$00,$00
helptext:
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$15,$00
wintext:
    .byte $36,$21,$35,$2C,$34,$00,$2F,$30,$25,$2E,$01,$00,$00,$25,$38,$29,$34,$00,$21,$34,$00,$34,$2F,$30,$00,$2F,$32,$00,$22,$2F,$34,$34,$2F,$2D,$00,$00,$00,$00,$00,$00
capturetext:
    .byte $23,$21,$35,$27,$28,$34,$01,$00,$00,$32,$25,$33,$25,$34,$34,$29,$2E,$27,$00,$30,$2F,$33,$29,$34,$29,$2F,$2E,$33,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
gameovertext:
    .byte $27,$21,$2D,$25,$00,$2F,$36,$25,$32,$01,$00,$00,$30,$32,$25,$33,$33,$00,$33,$34,$21,$32,$34,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
traptext:
    .byte $30,$2F,$2C,$29,$23,$25,$00,$34,$32,$21,$30,$30,$25,$24,$01,$00,$22,$2F,$2E,$35,$33,$00,$10,$10,$10,$10,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
loottext:
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$23,$2F,$2C,$2C,$25,$23,$34,$25,$24,$00,$10,$10,$10,$10,$00,$30,$2F,$29,$2E,$34,$33,$00,$00,$00,$00,$00,$00
trap_pairs = 4
trapax:
    .byte $0A,$1E,$0A,$1E
trapay:
    .byte $04,$04,$24,$24
trapbx:
    .byte $04,$20,$04,$20
trapby:
    .byte $08,$08,$20,$20
trapoffset:
    .byte $00,$09,$0E,$17
traplength:
    .byte $09,$05,$09,$05
trapcellx:
    .byte $04,$04,$04,$04,$05,$06,$07,$08,$09,$1F,$20,$20,$20,$20,$04,$04,$04,$04,$05,$06,$07,$08,$09,$1F,$20,$20,$20,$20
trapcelly:
    .byte $04,$05,$06,$07,$04,$04,$04,$04,$04,$04,$04,$05,$06,$07,$21,$22,$23,$24,$24,$24,$24,$24,$24,$24,$21,$22,$23,$24
trapunits:
    .byte $00,$01,$03,$01,$02
trapcolumn:
    .byte $00,$02,$02,$01,$01
trapthousands:
    .byte $10,$10,$10,$11,$12
traphundreds:
    .byte $10,$11,$13,$10,$10
lootthreshold:
    .byte $48,$3E,$2F,$2A,$1B,$0C,$07
loottypes:
    .byte $01,$02,$01,$02,$01,$02,$01
lootunits:
    .byte $05,$01,$02,$04,$02,$03,$05,$01,$08,$01,$02,$04,$03,$05
lootcolumn:
    .byte $02,$01,$01,$01,$02,$02,$02,$02,$02,$01,$01,$02,$01,$01
lootthousands:
    .byte $10,$11,$12,$14,$10,$10,$10,$10,$10,$11,$12,$10,$13,$15
loothundreds:
    .byte $15,$10,$10,$10,$12,$13,$15,$11,$18,$10,$10,$14,$10,$10
lootname0:
    .byte $2D,$2F,$2E,$25,$39,$00,$22,$21,$27,$00,$00,$00
lootname1:
    .byte $2D,$2F,$2E,$25,$39,$00,$22,$21,$27,$00,$00,$00
lootname2:
    .byte $2D,$2F,$2E,$25,$39,$00,$22,$21,$27,$00,$00,$00
lootname3:
    .byte $2D,$2F,$2E,$25,$39,$00,$22,$21,$27,$00,$00,$00
lootname4:
    .byte $28,$21,$34,$00,$00,$00,$00,$00,$00,$00,$00,$00
lootname5:
    .byte $23,$32,$2F,$37,$2E,$00,$00,$00,$00,$00,$00,$00
lootname6:
    .byte $22,$32,$29,$25,$26,$23,$21,$33,$25,$00,$00,$00
lootname7:
    .byte $30,$28,$2F,$2E,$25,$00,$00,$00,$00,$00,$00,$00
lootname8:
    .byte $23,$2C,$2F,$23,$2B,$00,$00,$00,$00,$00,$00,$00
lootname9:
    .byte $23,$21,$2D,$25,$32,$21,$00,$00,$00,$00,$00,$00
lootname10:
    .byte $25,$39,$25,$27,$2C,$21,$33,$33,$25,$33,$00,$00
lootname11:
    .byte $2C,$21,$2D,$30,$00,$00,$00,$00,$00,$00,$00,$00
lootname12:
    .byte $2B,$25,$39,$00,$00,$00,$00,$00,$00,$00,$00,$00
lootname13:
    .byte $28,$25,$21,$32,$34,$00,$00,$00,$00,$00,$00,$00
lootnamelo:
    .byte <lootname0,<lootname1,<lootname2,<lootname3,<lootname4,<lootname5,<lootname6,<lootname7,<lootname8,<lootname9,<lootname10,<lootname11,<lootname12,<lootname13
lootnamehi:
    .byte >lootname0,>lootname1,>lootname2,>lootname3,>lootname4,>lootname5,>lootname6,>lootname7,>lootname8,>lootname9,>lootname10,>lootname11,>lootname12,>lootname13

program_end:
    org $9000
maze_data:
    .byte $01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$00,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01
    .byte $01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$00,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01
    .byte $01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$09,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01
    .byte $01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$00,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01
    .byte $01,$01,$01,$01,$00,$00,$02,$00,$02,$00,$04,$00,$02,$00,$02,$00,$02,$00,$02,$00,$02,$00,$04,$00,$02,$00,$02,$00,$02,$00,$04,$00,$00,$01,$01,$01,$01
    .byte $01,$01,$01,$01,$00,$01,$01,$01,$01,$01,$01,$01,$00,$01,$01,$01,$01,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$01
    .byte $01,$01,$01,$01,$02,$01,$01,$01,$01,$01,$01,$01,$02,$01,$01,$01,$01,$01,$01,$01,$02,$01,$01,$01,$02,$01,$01,$01,$02,$01,$01,$01,$02,$01,$01,$01,$01
    .byte $01,$01,$01,$01,$00,$01,$01,$01,$01,$01,$01,$01,$00,$01,$01,$01,$01,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$01
    .byte $01,$01,$01,$01,$03,$01,$01,$01,$01,$01,$01,$01,$03,$01,$01,$01,$01,$01,$01,$01,$03,$01,$01,$01,$03,$01,$01,$01,$03,$01,$01,$01,$03,$01,$01,$01,$01
    .byte $01,$01,$01,$01,$00,$01,$01,$01,$01,$01,$01,$01,$00,$01,$01,$01,$01,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$01
    .byte $01,$01,$01,$01,$00,$01,$01,$01,$01,$01,$01,$01,$02,$01,$01,$01,$01,$01,$01,$01,$02,$01,$01,$01,$02,$01,$01,$01,$02,$01,$01,$01,$02,$01,$01,$01,$01
    .byte $01,$01,$01,$01,$00,$01,$01,$01,$01,$01,$01,$01,$00,$01,$01,$01,$01,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$01
    .byte $01,$01,$01,$01,$02,$00,$04,$00,$02,$00,$02,$00,$00,$00,$04,$00,$02,$00,$04,$00,$02,$00,$04,$00,$02,$00,$04,$00,$00,$00,$04,$00,$02,$01,$01,$01,$01
    .byte $01,$01,$01,$01,$00,$01,$01,$01,$01,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$01,$01,$01,$01,$01
    .byte $01,$01,$01,$01,$02,$01,$01,$01,$01,$01,$01,$01,$00,$01,$01,$01,$02,$01,$01,$01,$02,$01,$01,$01,$02,$01,$01,$01,$02,$01,$01,$01,$01,$01,$01,$01,$01
    .byte $01,$01,$01,$01,$00,$01,$01,$01,$01,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$01,$01,$01,$01,$01
    .byte $01,$01,$01,$01,$03,$01,$01,$01,$01,$01,$01,$01,$03,$01,$01,$01,$03,$01,$01,$01,$03,$01,$01,$01,$03,$01,$01,$01,$03,$01,$01,$01,$01,$01,$01,$01,$01
    .byte $01,$01,$01,$01,$00,$01,$01,$01,$01,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$01,$01,$01,$01,$01
    .byte $01,$01,$01,$01,$02,$01,$01,$01,$01,$01,$01,$01,$02,$01,$01,$01,$00,$01,$01,$01,$02,$01,$01,$01,$02,$01,$01,$01,$02,$01,$01,$01,$01,$01,$01,$01,$01
    .byte $01,$01,$01,$01,$00,$01,$01,$01,$01,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$01,$01,$01,$01,$01
    .byte $00,$00,$00,$00,$02,$00,$04,$00,$02,$01,$01,$01,$02,$01,$01,$01,$02,$00,$02,$00,$02,$01,$01,$01,$02,$01,$01,$01,$02,$00,$04,$00,$02,$00,$00,$00,$00
    .byte $01,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$01
    .byte $01,$01,$01,$01,$02,$01,$01,$01,$02,$01,$01,$01,$00,$01,$01,$01,$02,$01,$01,$01,$02,$01,$01,$01,$02,$01,$01,$01,$02,$01,$01,$01,$02,$01,$01,$01,$01
    .byte $01,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$01
    .byte $01,$01,$01,$01,$03,$01,$01,$01,$03,$01,$01,$01,$03,$01,$01,$01,$03,$01,$01,$01,$03,$01,$01,$01,$03,$01,$01,$01,$03,$01,$01,$01,$03,$01,$01,$01,$01
    .byte $01,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$01
    .byte $01,$01,$01,$01,$02,$01,$01,$01,$00,$01,$01,$01,$02,$01,$01,$01,$02,$01,$01,$01,$02,$01,$01,$01,$02,$01,$01,$01,$02,$01,$01,$01,$02,$01,$01,$01,$01
    .byte $01,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$01
    .byte $00,$00,$00,$00,$02,$00,$04,$00,$02,$00,$04,$00,$02,$00,$04,$00,$02,$00,$02,$00,$02,$00,$04,$00,$02,$00,$04,$00,$02,$00,$04,$00,$02,$00,$00,$00,$00
    .byte $01,$01,$01,$01,$00,$01,$01,$01,$01,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$01
    .byte $01,$01,$01,$01,$00,$01,$01,$01,$01,$01,$01,$01,$02,$01,$01,$01,$02,$01,$01,$01,$02,$01,$01,$01,$02,$01,$01,$01,$02,$01,$01,$01,$02,$01,$01,$01,$01
    .byte $01,$01,$01,$01,$00,$01,$01,$01,$01,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$01
    .byte $01,$01,$01,$01,$03,$01,$01,$01,$01,$01,$01,$01,$03,$01,$01,$01,$03,$01,$01,$01,$03,$01,$01,$01,$03,$01,$01,$01,$03,$01,$01,$01,$03,$01,$01,$01,$01
    .byte $01,$01,$01,$01,$00,$01,$01,$01,$01,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$01
    .byte $01,$01,$01,$01,$00,$01,$01,$01,$01,$01,$01,$01,$02,$01,$01,$01,$02,$01,$01,$01,$02,$01,$01,$01,$02,$01,$01,$01,$02,$01,$01,$01,$00,$01,$01,$01,$01
    .byte $01,$01,$01,$01,$00,$01,$01,$01,$01,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$00,$01,$01,$01,$01
    .byte $01,$01,$01,$01,$02,$00,$02,$00,$02,$00,$04,$00,$02,$00,$02,$00,$02,$00,$04,$00,$02,$00,$02,$00,$02,$00,$04,$00,$02,$00,$04,$00,$02,$01,$01,$01,$01
    .byte $01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$00,$01,$01,$01,$01,$01,$01,$01,$01
    .byte $01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$09,$01,$01,$01,$01,$01,$01,$01,$01
    .byte $01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$00,$01,$01,$01,$01,$01,$01,$01,$01
    .byte $01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$01,$00,$01,$01,$01,$01,$01,$01,$01,$01
maze_end:
maze_art:
    .byte $00,$00,$56,$57,$57,$57,$57,$57,$57,$57,$58,$57,$00,$00,$57,$57,$57,$57,$57,$57,$57,$57,$58,$57,$57,$57,$57,$57,$57,$57,$58,$57,$57,$57,$57,$59,$00,$00,$00,$00
    .byte $00,$00,$5C,$5A,$5B,$5B,$5B,$5B,$5B,$5B,$5E,$5B,$00,$00,$5B,$5B,$5B,$5B,$5B,$5B,$5B,$5B,$5E,$5B,$5B,$5B,$5B,$5B,$5B,$5B,$5E,$5B,$5B,$5B,$5A,$5F,$00,$00,$00,$00
    .byte $00,$00,$5C,$5A,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$5A,$5F,$00,$00,$00,$00
    .byte $00,$00,$5C,$5A,$00,$00,$5D,$5D,$5D,$5D,$78,$5D,$00,$00,$5D,$5D,$5D,$5D,$5D,$5D,$00,$00,$78,$5D,$00,$00,$5D,$5D,$00,$00,$78,$5D,$00,$00,$5A,$5F,$00,$00,$00,$00
    .byte $00,$00,$79,$3C,$00,$00,$3D,$3C,$3C,$3C,$3E,$3C,$00,$00,$3D,$3C,$3C,$3C,$3D,$3C,$00,$00,$79,$3C,$00,$00,$3D,$3C,$00,$00,$79,$3C,$00,$00,$3C,$3F,$00,$00,$00,$00
    .byte $00,$00,$5C,$5A,$00,$00,$5E,$5B,$5B,$5B,$5B,$5B,$00,$00,$5E,$5B,$5B,$5B,$5E,$5B,$00,$00,$5E,$5B,$00,$00,$5E,$5B,$00,$00,$5E,$5B,$00,$00,$5A,$5F,$00,$00,$00,$00
    .byte $00,$00,$5C,$5A,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$5A,$5F,$00,$00,$00,$00
    .byte $5A,$5A,$5C,$5A,$00,$00,$78,$5D,$5D,$5D,$5D,$5D,$00,$00,$78,$5D,$00,$00,$78,$5D,$00,$00,$78,$5D,$00,$00,$78,$5D,$00,$00,$78,$5D,$5D,$5D,$5A,$5F,$5A,$5A,$00,$00
    .byte $3C,$3C,$79,$3C,$00,$00,$79,$3C,$3C,$3C,$3D,$3C,$00,$00,$79,$3C,$00,$00,$3E,$3C,$00,$00,$79,$3C,$00,$00,$79,$3C,$00,$00,$79,$3C,$3C,$3C,$3C,$3F,$3C,$3C,$00,$00
    .byte $5B,$5B,$5E,$5B,$00,$00,$5E,$5B,$5B,$5B,$5C,$5A,$00,$00,$5C,$5A,$00,$00,$5B,$5B,$00,$00,$5C,$5A,$00,$00,$5C,$5A,$00,$00,$5E,$5B,$5B,$5B,$5B,$1B,$5B,$5B,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$5C,$5A,$00,$00,$5C,$5A,$00,$00,$00,$00,$00,$00,$5C,$5A,$00,$00,$5C,$5A,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $5D,$5D,$78,$5D,$00,$00,$78,$5D,$00,$00,$5C,$5A,$00,$00,$5C,$5A,$00,$00,$5D,$5D,$00,$00,$5C,$5A,$00,$00,$5C,$5A,$00,$00,$78,$5D,$00,$00,$5D,$1C,$5D,$5D,$00,$00
    .byte $3C,$3C,$79,$3C,$00,$00,$79,$3C,$00,$00,$79,$3C,$00,$00,$79,$3C,$00,$00,$3C,$3C,$00,$00,$79,$3C,$00,$00,$79,$3C,$00,$00,$79,$3C,$00,$00,$3C,$3F,$3C,$3C,$00,$00
    .byte $5B,$5B,$5E,$5B,$00,$00,$5E,$5B,$00,$00,$5E,$5B,$00,$00,$5E,$5B,$00,$00,$5B,$5B,$00,$00,$5E,$5B,$00,$00,$5E,$5B,$00,$00,$5E,$5B,$00,$00,$5B,$1B,$5B,$5B,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $5D,$5D,$78,$5D,$00,$00,$78,$5D,$5D,$5D,$78,$5D,$00,$00,$78,$5D,$00,$00,$5D,$5D,$00,$00,$78,$5D,$00,$00,$78,$5D,$00,$00,$78,$5D,$00,$00,$5D,$1C,$5D,$5D,$00,$00
    .byte $00,$00,$79,$3C,$00,$00,$3E,$3C,$3C,$3C,$79,$3C,$00,$00,$3E,$3C,$00,$00,$3D,$3C,$00,$00,$3E,$3C,$00,$00,$79,$3C,$00,$00,$79,$3C,$00,$00,$3C,$3F,$00,$00,$00,$00
    .byte $00,$00,$5C,$5A,$00,$00,$5B,$5B,$5B,$5B,$5E,$5B,$00,$00,$5B,$5B,$00,$00,$5E,$5B,$00,$00,$5B,$5B,$00,$00,$5E,$5B,$00,$00,$5E,$5B,$00,$00,$5A,$5F,$00,$00,$00,$00
    .byte $00,$00,$5C,$5A,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$5A,$5F,$00,$00,$00,$00
    .byte $00,$00,$5C,$5A,$5D,$5D,$5D,$5D,$5D,$5D,$78,$5D,$5D,$5D,$5D,$5D,$5D,$5D,$78,$5D,$5D,$5D,$5D,$5D,$5D,$5D,$78,$5D,$00,$00,$78,$5D,$5D,$5D,$5A,$5F,$00,$00,$00,$00
    .byte $00,$00,$1D,$1E,$1E,$1E,$1E,$1E,$1E,$1E,$1F,$1E,$1E,$1E,$1E,$1E,$1E,$1E,$1F,$1E,$1E,$1E,$1E,$1E,$1E,$1E,$1F,$1E,$00,$00,$1F,$1E,$1E,$1E,$1E,$20,$00,$00,$00,$00
title_records:
    .byte $5B,$48,$13,$21,$34,$21,$32,$29,$00,$18,$0D,$22,$29,$34,$00,$25,$24,$29,$34,$29,$2F,$2E
    .byte $D1,$48,$16,$1D,$1D,$1D,$1D,$1D,$1D,$1D,$1D,$1D,$1D,$1D,$1D,$1D,$1D,$1D,$1D,$1D,$1D,$1D,$1D,$1D,$1D
    .byte $F3,$48,$0E,$EC,$EF,$E3,$EB,$C0,$C7,$EE,$C7,$C0,$E3,$E8,$E1,$F3,$E5
    .byte $49,$49,$16,$1D,$1D,$1D,$1D,$1D,$1D,$1D,$1D,$1D,$1D,$1D,$1D,$1D,$1D,$1D,$1D,$1D,$1D,$1D,$1D,$1D,$1D
    .byte $9B,$49,$11,$25,$33,$23,$21,$30,$25,$00,$34,$28,$25,$00,$36,$21,$35,$2C,$34,$01
    .byte $E4,$49,$06,$33,$30,$25,$25,$24,$1A
    .byte $F7,$49,$0E,$33,$25,$2C,$25,$23,$34,$1A,$00,$23,$28,$21,$2E,$27,$25
    .byte $38,$4A,$0A,$28,$29,$27,$28,$00,$33,$23,$2F,$32,$25
    .byte $60,$4A,$18,$11,$00,$30,$2C,$21,$39,$25,$32,$00,$00,$2F,$30,$34,$29,$2F,$2E,$1A,$00,$23,$28,$21,$2E,$27,$25
    .byte $AF,$4A,$1B,$30,$32,$25,$33,$33,$00,$33,$34,$21,$32,$34,$00,$2F,$32,$00,$26,$29,$32,$25,$00,$34,$2F,$00,$30,$2C,$21,$39
    .byte $01,$4B,$1A,$2A,$2F,$39,$33,$34,$29,$23,$2B,$1A,$00,$2D,$2F,$36,$25,$00,$00,$26,$29,$32,$25,$1A,$00,$2C,$2F,$23,$2B
    .byte $50,$4B,$17,$2F,$30,$34,$29,$2F,$2E,$1A,$00,$32,$25,$34,$35,$32,$2E,$00,$34,$2F,$00,$34,$29,$34,$2C,$25
    .byte $A5,$4B,$0D,$24,$25,$36,$00,$34,$25,$33,$34,$00,$11,$0E,$10,$11
    .byte $00,$00
static_end:

    run start
