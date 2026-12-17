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
    lda erand
    and #$38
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
