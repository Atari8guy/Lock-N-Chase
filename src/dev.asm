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
