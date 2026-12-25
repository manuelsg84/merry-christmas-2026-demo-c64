; ---------------------------------------------------------------
; Reproductor SID de 3 voces con dos canciones.
; A = cancion (0/1), JSR music_init / JSR music_play (50 Hz)
; ---------------------------------------------------------------

mp    = $f0                     ; puntero pagina cero

music_init
        tay                     ; punteros y parametros de la cancion A
        lda s_speed,y
        sta speed
        lda s_stepb,y
        sta stepb
        lda s_filt,y
        sta filt
        lda s_first,y
        tay
        ldx #0
-       lda s_lo,y
        sta trk_lo,x
        lda s_hi,y
        sta trk_hi,x
        iny
        inx
        cpx #3
        bne -
        ldx #$18
        lda #0
        sta sfxp
-       sta $d400,x
        dex
        bpl -
        ldx #2
-       lda trk_lo,x
        sta tlo,x
        lda trk_hi,x
        sta thi,x
        lda #1
        sta dur,x
        lda #0
        sta gate,x
        sta wpos,x
        sta inst,x              ; nada heredado de la otra cancion
        sta note,x
        sta age,x
        dex
        bpl -
        lda #1
        sta tick
        lda #0
        sta beat
        sta bstep
        lda filt
        beq +
        lda #$a4                ; resonancia, solo voz 3
+        sta $d417
        rts

music_play
        lda filt                ; volumen y paso bajo
        ora vol
        sta $d418
        inc flfo                ; barrido lento del filtro
        lda flfo
        bpl +
        eor #$ff
+       lsr a
        clc
        adc #$18
        sta $d416
        dec tick
        bne _voices
        lda speed
        sta tick
        inc bstep               ; pulso para las luces (cada negra)
        lda bstep
        cmp stepb
        bcc +
        lda #0
        sta bstep
        inc beat
+       ldx #2
-       dec dur,x
        bne +
        jsr fetch
+       dex
        bpl -
_voices ldx #2
_vloop  jsr voice
        dex
        bpl _vloop
        ldy sfxp                ; efecto de sonido en la voz 2
        beq _nofx
        lda sfxt0,y
        beq _fxend
        sta $d40b
        lda sfxt0+1,y
        sta $d408
        iny
        iny
        sty sfxp
_nofx   rts
_fxend  sta sfxp
        sta $d40b
        ldy inst+1              ; devolver a la voz 2 el sonido de su instrumento
        lda i_ad,y
        sta $d40c
        lda i_sr,y
        sta $d40d
        rts

; --- lanzar el efecto A (posicion en sfxt0)
sfx     sei
        sta sfxp
        lda #0
        sta $d40b
        sta $d407
        sta $d40a+2             ; ataque inmediato
        lda #$f8
        sta $d40d
        cli
        rts
; --- Z=0 si la voz X la esta usando un efecto.  Conserva A solo si vale 0
muted   cpx #1
        bne +
        lda sfxp
        php
        lda #0
        plp
        rts
+       lda #0
        rts
sfxp    .byte 0
; pares onda, frecuencia (byte alto), uno por fotograma; 0 = fin
sfxt0   .byte 0
SFX_OK  .byte $11,$4e,$11,$4e,$11,$4e,$11,$68,$11,$68,$11,$68,$11,$83,$11,$83,$11,$83,$11,$83,$10,$83,$10,$83,0
SFX_GOLD .byte $11,$4e,$11,$4e,$11,$68,$11,$68,$11,$83,$11,$83,$11,$9c,$11,$9c,$11,$83,$11,$83,$11,$9c,$11,$9c,$11,$9c,$11,$9c,$10,$9c,$10,$9c,0
SFX_CR  .byte $81,$28,$81,$20,$81,$18,$81,$14,$81,$10,$81,$0c,$81,$0a,$80,$08,$80,$08,0
SFX_END .byte $11,$68,$11,$68,$11,$68,$11,$68,$11,$4e,$11,$4e,$11,$4e,$11,$4e,$11,$34,$11,$34,$11,$34,$11,$34,$11,$34,$11,$34,$10,$34,$10,$34,0
SFX_TIRA .byte $11,$48,$11,$45,$11,$42,$11,$3f,$11,$3c,$11,$39,$11,$36,$11,$33,$11,$30,$11,$2d,$11,$2a,$11,$27,$11,$24,$11,$21,$11,$1e,0
SFX_PLOF .byte $81,$0c,$81,$09,$81,$06,$80,$05,$80,$04,0
SFX_DIANA .byte $11,$34,$11,$34,$11,$34,$11,$46,$11,$46,$11,$46,$11,$58,$11,$58,$11,$58,$11,$68,$11,$68,$11,$68,$11,$68,$11,$68,$11,$68,$11,$58,$11,$58,$11,$58,$11,$68,$11,$68,$11,$68,$11,$8b,$11,$8b,$11,$af,$11,$af,$11,$8b,$11,$8b,$11,$af,$11,$af,$11,$8b,$11,$8b,$11,$af,$11,$af,$11,$8b,$11,$8b,$11,$af,$11,$af,$10,$8b,$10,$8b,$10,$8b,$10,$8b,$10,$8b,0
        .cerror *-sfxt0 > 255, "efectos demasiado largos"

; --- leer el siguiente evento de la voz X
fetch   lda tlo,x
        sta mp
        lda thi,x
        sta mp+1
        ldy #0
_next   lda (mp),y
        bmi _cmd
        cmp #$7f
        beq _rest
        sta note,x
        iny
        lda (mp),y
        sta dur,x
        iny
        sty ftmp
        ldy inst,x
        lda i_wave,y
        sta wpos,x
        lda #$ff
        sta gate,x
        lda #0
        sta age,x
        jsr muted               ; un efecto de sonido ocupa la voz?
        bne _nosid
        ldy sidoff,x
        sta $d404,y             ; onda a cero: ataque limpio
        sty stmp
        ldy inst,x
        lda i_ad,y
        pha
        lda i_sr,y
        ldy stmp
        sta $d406,y
        pla
        sta $d405,y
_nosid  ldy ftmp
        jmp _done
_rest   iny
        lda (mp),y
        sta dur,x
        iny
        lda #$fe
        sta gate,x
_done   tya
        clc
        adc mp
        sta tlo,x
        lda mp+1
        adc #0
        sta thi,x
        rts
_cmd    cmp #$ff
        beq _loop
        and #$7f
        sta inst,x
        iny
        bne _next
_loop   lda trk_lo,x
        sta mp
        lda trk_hi,x
        sta mp+1
        ldy #0
        beq _next

; --- actualizar la voz X (cada fotograma)
voice   lda sidoff,x
        sta stmp
        lda dur,x               ; soltar la nota 2 fotogramas antes de la siguiente
        cmp #1
        bne +
        lda tick
        cmp #3
        bcs +
        lda #$fe
        sta gate,x
+       ldy wpos,x              ; tabla de ondas
        lda wt_w,y
        cmp #$ff
        bne +
        lda wt_n,y
        tay
        lda wt_w,y
+       and gate,x
        sta wtmp
        lda wt_n,y
        bpl _rel
        and #$7f
        bpl _setn
_rel    clc
        adc note,x
_setn   iny
        sty ytmp
        tay
        lda noche.freqlo,y
        sta flo
        lda noche.freqhi,y
        sta fhi
        lda ytmp
        sta wpos,x
        ; vibrato en instrumentos melodicos
        inc age,x
        ldy inst,x
        lda i_vib,y
        beq _novib
        lda age,x
        cmp #16
        bcc _novib
        and #7
        tay
        lda fhi
        lsr a
        cpy #4
        bcs _down
        cpy #2
        bcc +
        asl a
+       clc
        adc flo
        sta flo
        bcc _novib
        inc fhi
        jmp _novib
_down   cpy #6
        bcc +
        asl a
+       sta fttmp
        lda flo
        sec
        sbc fttmp
        sta flo
        bcs _novib
        dec fhi
_novib  inc pwph,x              ; barrido de ancho de pulso
        jsr muted
        beq +
        rts
+       lda pwph,x
        bpl +
        eor #$ff
+       pha
        lsr a
        lsr a
        lsr a
        lsr a
        clc
        adc #4
        ldy stmp
        sta $d403,y
        pla
        asl a
        asl a
        asl a
        asl a
        sta $d402,y
        lda flo
        sta $d400,y
        lda fhi
        sta $d401,y
        lda wtmp
        sta $d404,y
        rts

sidoff  .byte 0,7,14
trk_lo  .fill 3,0
trk_hi  .fill 3,0
s_lo    .byte <noche.track1,<noche.track2,<noche.track3,<musica_lago.track1,<musica_lago.track2,<musica_lago.track3
s_hi    .byte >noche.track1,>noche.track2,>noche.track3,>musica_lago.track1,>musica_lago.track2,>musica_lago.track3
s_first .byte 0,3
s_speed .byte noche.SPEED,musica_lago.SPEED
s_stepb .byte noche.STEPB,musica_lago.STEPB
s_filt  .byte noche.FILT*$10,musica_lago.FILT*$10
speed   .byte 0
stepb   .byte 0
filt    .byte 0
vol     .byte 15
;             plomo camp metal may  men  sept dim  bajo bomb caja plato
i_ad    .byte $08,$0a,$18,$08,$08,$08,$08,$08,$08,$08,$02,$08,$2a,$1a,$1a,$1a
i_sr    .byte $98,$09,$a7,$36,$36,$36,$36,$66,$76,$76,$00,$55,$a9,$79,$79,$79
i_vib   .byte 1,0,1,0,0,0,0,0,0,0,0,0,1,0,0,0
i_wave  .byte w_lead-wt_w,w_bell-wt_w,w_brass-wt_w,w_maj-wt_w,w_min-wt_w,w_dom-wt_w
        .byte w_dim-wt_w,w_bass-wt_w,w_kick-wt_w,w_snare-wt_w,w_hat-wt_w
        .byte w_sbass-wt_w,w_slead-wt_w,w_smin-wt_w,w_smaj-wt_w,w_sdim-wt_w

; onda / nota (bit 7 = nota absoluta) ; $ff = saltar a la posicion
wt_w
w_lead  .byte $41,$41,$ff
w_bell  .byte $41,$11,$11,$ff
w_brass .byte $41,$21,$ff
w_maj   .byte $41,$41,$41,$41,$41,$41,$ff
w_min   .byte $41,$41,$41,$41,$41,$41,$ff
w_dom   .byte $41,$41,$41,$41,$41,$41,$ff
w_dim   .byte $41,$41,$41,$41,$41,$41,$ff
w_bass  .byte $41,$41,$ff
w_kick  .byte $81,$41,$41,$41,$41,$ff
w_snare .byte $81,$41,$81,$81,$81,$81,$41,$ff
w_hat   .byte $81,$81,$80,$ff
w_sbass .byte $41,$21,$ff
w_slead .byte $41,$41,$ff
w_smin  .byte $41,$41,$41,$41,$ff
w_smaj  .byte $41,$41,$41,$41,$ff
w_sdim  .byte $41,$41,$41,$41,$ff
wt_n    .byte 12,0,1
        .byte 12,12,0,5
        .byte 0,0,8
n_maj   .byte 0,0,4,4,7,7,n_maj-wt_n
n_min   .byte 0,0,3,3,7,7,n_min-wt_n
n_dom   .byte 0,0,4,4,10,10,n_dom-wt_n
n_dim   .byte 0,0,3,3,6,6,n_dim-wt_n
n_bass  .byte 12,0,n_bass-wt_n+1
n_kick  .byte $80+80,$80+38,$80+31,$80+26,0,n_kick-wt_n+4
n_snare .byte $80+75,$80+46,$80+78,$80+74,$80+80,$80+76,0,n_snare-wt_n+6
n_hat   .byte $80+94,$80+92,$80+94,n_hat-wt_n+2
n_sbass .byte 0,0,n_sbass-wt_n+1
n_slead .byte 0,0,n_slead-wt_n
n_smin  .byte 0,3,7,12,n_smin-wt_n
n_smaj  .byte 0,4,7,12,n_smaj-wt_n
n_sdim  .byte 0,3,6,12,n_sdim-wt_n

tlo     .fill 3,0
thi     .fill 3,0
dur     .fill 3,0
note    .fill 3,0
inst    .fill 3,0
gate    .fill 3,0
wpos    .fill 3,0
age     .fill 3,0
pwph    .byte 0,40,80
tick    .byte 0
beat    .byte 0
bstep   .byte 0
flfo    .byte 0
stmp    .byte 0
ftmp    .byte 0
wtmp    .byte 0
ytmp    .byte 0
fttmp   .byte 0
flo     .byte 0
fhi     .byte 0
