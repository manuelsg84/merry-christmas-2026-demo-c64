; =====================================================================
;  FELIZ NAVIDAD 26 - DOS ESCENAS (pueblo y lago helado)   64tass
;  ESPACIO cambia de escena con fundido a negro. C64 PAL.
;  Bitmap multicolor + sprites multiplexados + nieve + luces + SID
; =====================================================================
        .cpu "6502"
BMP     = $6000                 ; bitmap visible
CLEAN   = $2000                 ; copia limpia (para borrar copos)
SCREEN  = $5c00
SPRPTR  = SCREEN+$3f8
FCELL   = $8000                 ; por celda: indice de color blanco (0 = tapa la nieve)
NF      = 44                    ; copos de nieve en el bitmap
SPLIT   = STARY-7               ; linea donde se reutilizan los sprites 2-7
SANTAY  = SPLIT-22-14           ; altura minima del vuelo (+0..13)

p       = $02
q       = $04
c       = $06
t0      = $08
t1      = $09

S_FLAKE = 0
S_GOLD  = 2
S_SLED  = 4
S_DEER  = 6
S_STAR  = 10
S_SMOKE = 18
S_BOY   = 22
S_TREN  = 38                    ; NK locomotoras y NK vagones
S_SKATE = S_TREN+2*NK
S_SPIN  = S_SKATE+8
NSTEAM  = 8
nib     = $84b0
ftab    = $8500

        * = $0801
        .word (+), 2026
        .null $9e, format("%d", start)
+       .word 0

start   sei
        cld
        ldx #$ff
        txs
        lda #$35                ; RAM bajo BASIC y KERNAL, E/S visible
        sta $01
        lda #$7f
        sta $dc0d
        sta $dd0d
        lda $dc0d
        lda $dd0d
        lda #0
        sta $d011
        sta $d020
        sta $d015
        #pages $9800,$e000,EPAGES       ; musica, rutas y tablas
        #pages CFILE,$c800,CPAGES       ; pantalla de creditos
        .for k := 5, k >= 0, k -= 1     ; imagenes de color (de arriba abajo: se solapan)
        #pages $8000+k*$400,$8800+k*$400,4
        .next
        #pages $6000,$a000,32           ; bitmap limpio del lago
        ldx #NF-1               ; copos iniciales
-       jsr random
        cmp #160
        bcs -
        sta fx,x
-       jsr random
        cmp #200
        bcs -
        sta fy,x
        dex
        bpl --
        lda $dd00
        and #$fc
        ora #$02                ; banco VIC $4000-$7fff
        sta $dd00
        lda #$78                ; pantalla $5c00, bitmap $6000
        sta $d018
        lda #$d8
        sta $d016
        lda #0
        sta $d017
        sta $d01d
        lda #<nmi
        sta $fffa
        lda #>nmi
        sta $fffb
        lda #$01
        sta $d01a
        lda #0
        sta scene
        jsr gboot
        jsr cboot
        jsr setup

main    lda frame
-       cmp frame
        beq -
        jsr update
        jsr snow
        jsr f1key               ; F1: creditos
        cmp f1prev
        beq +
        sta f1prev
        cmp #0
        bne +
        jsr creditos
        jmp main
+       jsr spckey              ; barra espaciadora: otra escena
        cmp kprev
        beq main
        sta kprev
        cmp #0
        bne main
        jsr gquit               ; recoger regalos y marcador
        lda #1                  ; fundido a negro, cambio y fundido de entrada
-       sta level
        jsr fade
        lda level
        asl a                   ; baja tambien la musica
        eor #15
        sta vol
        ldx #4
        jsr wait
        inc level
        lda level
        cmp #6
        bne -
        lda scene
        eor #1
        sta scene
        jsr setup
        jmp main

update  lda scene
        bne +
        jsr calc
        jmp lights1
+       jsr calc2
        jmp lights2

wait    lda frame
-       cmp frame
        beq -
        dex
        bne wait
        rts

; ------------------------------------------------------------------ preparar escena
setup   sei
        lda #0
        sta $d011               ; pantalla apagada (borde negro)
        sta $d015
        sta $d418
        sta frame
        sta sxl
        sta sxh
        sta bpl_
        sta bph
        sta tpos
        sta tpos+1
        ldx #NF-1
-       lda #0
        sta ohi,x
        lda fx,x                ; el vapor puede acabar fuera de la pantalla:
        cmp #160                ; ningun copo debe heredar una posicion asi
        bcc +
        and #127
        sta fx,x
+       lda fy,x
        cmp #200
        bcc +
        and #127
        sta fy,x
+       dex
        bpl -
        ldx #NSTEAM-1           ; y el vapor empieza de cero en la chimenea
        lda #0
-       sta life,x
        dex
        bpl -
        ldx scene
        lda cofs,x
        sta cleanofs
        lda srcb,x
        sta p+1
        lda #>BMP
        sta q+1
        ldy #0
        sty p
        sty q
        ldx #31                 ; 31 paginas + 64 bytes
-       lda (p),y
        sta (q),y
        iny
        bne -
        inc p+1
        inc q+1
        dex
        bne -
-       lda (p),y
        sta (q),y
        iny
        cpy #64
        bne -
        ldx #0
        lda scene
        bne +
-       .for i := 0, i < 4, i += 1
        lda $9000+i*256,x
        sta FCELL+i*256,x
        .next
        inx
        bne -
        jmp ++
+
-       .for i := 0, i < 4, i += 1
        lda $9c00+i*256,x
        sta FCELL+i*256,x
        .next
        inx
        bne -
+       lda #5                  ; empezar en negro
        sta level
        jsr fade
        lda #15
        sta vol
        jsr ginit
        jsr rinit
        lda scene
        jsr music_init
        jsr update
        ldx scene
        lda prio0,x
        sta $d01b
        lda mcol0,x
        sta $d01c
        lda irqlo,x
        sta $fffe
        lda irqhi,x
        sta $ffff
        lda #251
        sta $d012
        lda #1
        sta $d019
        lda #$3b
        sta $d011
        cli
fadein  ldx #2
        jsr wait
        lda #$ff
        sta $d015
-       dec level
        jsr fade
        ldx #4
        jsr wait
        lda level
        bne -
        lda #$ff
        sta lbeat
        rts

; ------------------------------------------------------------------ fundido: nivel 0 (normal) a 5 (negro)
fade    ldx #15
_n      txa
        ldy level
        beq +
-       stx t0
        tax
        lda darker,x
        ldx t0
        dey
        bne -
+       sta nib,x
        dex
        bpl _n
        ldx #0                  ; tabla de 256 para los dos colores de cada celda
-       txa
        lsr a
        lsr a
        lsr a
        lsr a
        tay
        lda nib,y
        asl a
        asl a
        asl a
        asl a
        sta t0
        txa
        and #15
        tay
        lda nib,y
        ora t0
        sta ftab,x
        inx
        bne -
        ldx scene               ; fondo y colores de sprites
        ldy bgcol,x
        lda nib,y
        sta $d021
        ldx #NCOL-1
-       ldy colini,x
        lda nib,y
        sta cols,x
        dex
        bpl -
        ldx #0
        lda scene
        beq +
        jmp _dos
+       #fcopy $8800
_dos    #fcopy $9400

pages   .macro                  ; copia de paginas en linea
        ldx #0
        ldy #\3
-       lda \1,x
        sta \2,x
        inx
        bne -
        inc *-7
        inc *-7
        dey
        bne -
        .endm
fcopy   .macro
-       .for i := 0, i < 4, i += 1
        ldy \1+i*250,x
        lda ftab,y
        sta SCREEN+i*250,x
        ldy \1+$400+i*250,x
        lda ftab,y
        sta $d800+i*250,x
        .next
        inx
        cpx #250
        bne -
        rts
        .endm

; ------------------------------------------------------------------ IRQs
irq_bot pha                     ; zona inferior: nino, estrella, humo
        txa
        pha
        lda #%00001000
        sta $d01c
        ; la estrella (sprite 4) primero: es la mas alta
        .for i in [4,2,3,5,6,7]
        lda lo_y+i-2
        sta $d001+i*2
        lda lo_x+i-2
        sta $d000+i*2
        lda lo_p+i-2
        sta SPRPTR+i
        lda lo_c+i-2
        sta $d027+i
        .next
        lda lo_msb
        ora flk_msb
        sta $d010
        lda c25l
        sta $d025
        lda c26
        sta $d026
        lda #<irq_top
        sta $fffe
        lda #>irq_top
        sta $ffff
        lda #251
        sta $d012
        lda #1
        sta $d019
        pla
        tax
        pla
nmi     rti

irq_top pha                     ; fin de pantalla: Santa, copos cercanos y musica
        txa
        pha
        tya
        pha
        lda #%00110000
        sta $d01c
        .for i := 2, i < 8, i += 1
        lda up_y+i-2
        sta $d001+i*2
        lda up_x+i-2
        sta $d000+i*2
        lda up_p+i-2
        sta SPRPTR+i
        lda up_c+i-2
        sta $d027+i
        .next
        .for i := 0, i < 2, i += 1
        lda nf_x+i
        sta $d000+i*2
        lda nf_y+i
        sta $d001+i*2
        lda nf_p+i
        sta SPRPTR+i
        ldy nf_k+i
        lda nib,y
        sta $d027+i
        .next
        lda up_msb
        ora flk_msb
        sta $d010
        lda c25u
        sta $d025
        lda c26
        sta $d026
        lda #<irq_bot
        sta $fffe
        lda #>irq_bot
        sta $ffff
        lda #SPLIT
        sta $d012
        lda #1
        sta $d019
        jsr music_play
        inc frame
        pla
        tay
        pla
        tax
        pla
        rti

; --- escena 2: 8 sprites fijos por fotograma, sin multiplexar
irq_two pha
        txa
        pha
        tya
        pha
        .for i := 0, i < 8, i += 1
        lda v_x+i
        sta $d000+i*2
        lda v_y+i
        sta $d001+i*2
        lda v_p+i
        sta SPRPTR+i
        ldy v_c+i
        lda c2,y
        sta $d027+i
        .next
        lda v_msb
        sta $d010
        lda v_pri
        sta $d01b
        lda c225
        sta $d025
        lda c26
        sta $d026
        lda #1
        sta $d019
        jsr music_play
        inc frame
        pla
        tay
        pla
        tax
        pla
        rti

; ------------------------------------------------------------------ calculo de sprites
calc    ; --- Santa: avanza 1 pixel por fotograma
        inc sxl
        bne +
        inc sxh
+       lda sxh
        cmp #>520
        bne +
        lda sxl
        cmp #<520
        bne +
        lda #0
        sta sxl
        sta sxh
+       lda sxl                 ; altura ondulante
        lsr a
        and #63
        tax
        lda wave,x
        lsr a
        clc
        adc #SANTAY
        sta t1
        lda #0
        sta up_msb
        ldx #5
_san    lda sxl
        sec
        sbc san_off,x
        sta t0
        lda sxh
        sbc #0
        bcc _hide
        beq _show
        lda t0                  ; x >= 256
        cmp #<344
        bcs _hide
        lda up_msb
        ora bit2,x
        sta up_msb
        lda t0
        jmp _setx
_show   lda t0
_setx   sta up_x,x
        lda t1
        jmp _sety
_hide   lda #0
        sta up_x,x
        lda #0
_sety   sta up_y,x
        dex
        bpl _san
        lda frame               ; galope
        lsr a
        lsr a
        and #3
        clc
        adc #S_DEER
        sta up_p+4
        lda frame
        lsr a
        lsr a
        clc
        adc #2
        and #3
        clc
        adc #S_DEER
        sta up_p+5

        ; --- nino en trineo
        lda #0
        sta lo_msb
        lda #<path_x
        clc
        adc bpl_
        sta p
        lda #>path_x
        adc bph
        sta p+1
        lda bph                 ; pausa al terminar
        cmp #>NPATH
        bcc _run
        bne _wait
        lda bpl_
        cmp #<NPATH
        bcc _run
_wait   lda #0
        sta lo_y
        sta lo_y+1
        beq _adv
_run    ldy #0
        lda (p),y
        sta lo_x
        sta lo_x+1
        lda p
        clc
        adc #<(path_y-path_x)
        sta p
        lda p+1
        adc #>(path_y-path_x)
        sta p+1
        lda (p),y
        sta lo_y
        sta lo_y+1
        lda p
        clc
        adc #<(path_f-path_y)
        sta p
        lda p+1
        adc #>(path_f-path_y)
        sta p+1
        lda (p),y
        tax
        lsr a
        bcc +
        lda #%00001100
        sta lo_msb
+       txa
        and #%11111110          ; (tamano*4 + dir*2)
        clc
        adc #S_BOY
        sta lo_p
        adc #1
        sta lo_p+1
_adv    inc bpl_
        bne +
        inc bph
+       lda bph
        cmp #>(NPATH+90)
        bne +
        lda bpl_
        cmp #<(NPATH+90)
        bne +
        lda #0
        sta bpl_
        sta bph
+
        ; --- estrella 3D
        lda #STARY
        sta lo_y+2
        lda #<STARX
        sta lo_x+2
        .if STARX > 255
        lda lo_msb
        ora #%00010000
        sta lo_msb
        .endif
        lda frame
        lsr a
        lsr a
        and #7
        clc
        adc #S_STAR
        sta lo_p+2
        lda beat
        and #1
        tax
        lda starcol,x
        sta lo_c+2

        ; --- humo de la chimenea
        ldx #2
_smk    lda frame
        lsr a
        clc
        adc smkph,x
        and #63
        sta t0
        lsr a
        sta t1
        lda #CHY
        sec
        sbc t1
        sta lo_y+3,x
        ldy t0
        lda drift,y
        clc
        adc #CHX
        sta lo_x+3,x
        lda t0
        lsr a
        lsr a
        lsr a
        lsr a
        clc
        adc #S_SMOKE
        sta lo_p+3,x
        dex
        bpl _smk

        ; --- copos cercanos (sprites 0 y 1), o el regalo de Santa
        jsr regalo
        bcc +
        rts
+       ldx #1
_nf     lda nf_y,x
        clc
        adc nf_v,x
        sta nf_y,x
        cmp #8
        bcs +
        jsr random
        sta nf_b,x
+       lda nf_y,x
        lsr a
        lsr a
        and #63
        tay
        lda wave,y
        clc
        adc nf_b,x
        bcc +
        lda #255
+       sta nf_x,x
        dex
        bpl _nf
        rts

; ------------------------------------------------------------------ luces al compas
luces   .macro
        lda beat
        cmp lbeat
        beq _x
        sta lbeat
        lsr a                   ; cada 16 negras cambia el patron
        lsr a
        lsr a
        lsr a
        and #1
        sta t1
        ldx #\1.NLIGHTS-1
_l      lda \1.light_lo,x
        sta p
        lda \1.light_hi,x
        sta p+1
        lda \1.light_gr,x
        ldy t1
        beq +
        and #1                  ; patron 2: alternancia de dos en dos
        asl a
+       clc
        adc lbeat
        and #3
        tay
        lda lcol,y
        ldy #0
        sta (p),y
        dex
        cpx #$ff
        bne _l
_x      rts
        .endm
lights1 #luces l1
lights2 #luces l2

; ------------------------------------------------------------------ nieve en el bitmap
snow    ldx #NF-1
_f      lda ohi,x               ; borrar: restaurar de la copia limpia
        beq _mv
        sta p+1
        sec
        sbc #>(BMP-CLEAN)
cleanofs = *-1
        sta q+1
        lda olo,x
        sta p
        sta q
        lda #0
        sta ohi,x
        tay
        lda (q),y
        sta (p),y
_mv     cpx #NF-NSTEAM          ; en el lago, los ultimos copos son vapor del tren
        bcc _nor
        lda scene
        beq _nor
        jsr steam
        bcs _skp
        jmp _nomv
_nor    cpx #NF/2               ; la mitad (lejanos) cae a media velocidad
        bcs +
        lda frame
        and #1
        bne _nomv
+       inc fy,x
        lda fy,x
        cmp #200
        bcc +
        lda #0
        sta fy,x
        jsr random
        lsr a
        cmp #128
        adc frame
        and #127
        sta fx,x
        jsr random
        and #31
        adc fx,x
        sta fx,x
+       txa                     ; balanceo
        asl a
        asl a
        asl a
        adc fy,x
        and #15
        bne _nomv
        jsr random
        and #3
        beq _nomv
        cmp #3
        beq +
        inc fx,x
        lda fx,x
        cmp #160
        bcc _nomv
        lda #0
        sta fx,x
        beq _nomv
+       lda fx,x
        beq _nomv
        dec fx,x
_nomv   ldy fy,x
        lda rowlo,y
        sta p
        lda rowhi,y
        sta p+1
        tya
        lsr a
        lsr a
        lsr a
        tay
        lda crowlo,y
        sta c
        lda crowhi,y
        sta c+1
        lda fx,x
        pha
        lsr a
        lsr a
        tay                     ; Y = columna de celda
        lda (c),y
        beq _hid                ; un objeto cercano tapa el copo
        asl a
        asl a
        sta t0
        lda coll,y
        clc
        adc p
        sta p
        sta olo,x
        lda colh,y
        adc p+1
        sta p+1
        sta ohi,x
        pla
        and #3
        tay
        lda pmask,y
        sta t1
        tya
        ora t0
        tay
        lda pbits,y
        cpx #NF-NSTEAM
        bcc +
        ldy scene               ; el vapor usa el azul claro del fondo (bits 00)
        beq +
        lda #0
+       sta t0
        ldy #0
        lda (p),y
        and t1
        ora t0
        sta (p),y
        dex
        cpx flast               ; $ff, o menos copos durante el juego
        beq +
        jmp _f
+       rts
_hid    pla
_skp    dex
        cpx flast
        beq +
        jmp _f
+       rts

random  lda seed                ; LFSR de 16 bits
        asl a
        rol seed+1
        bcc +
        eor #$2d
+       sta seed
        eor seed+1
        rts

; --- vapor: sube y se renueva en la chimenea.  Acarreo = no dibujar
steam   dec life-(NF-NSTEAM),x
        bmi _new
        dec fy,x
        lda life-(NF-NSTEAM),x
        and #3
        bne +
        dec fx,x                ; el viento lo arrastra
+       lda fy,x                ; fuera por arriba o por la izquierda: no dibujar
        cmp #200
        bcs +
        lda fx,x
        cmp #160
+       rts
_new    lda tpos                ; chimenea fuera de los tuneles?
        cmp #<HUMO0
        lda tpos+1
        sbc #>HUMO0
        bcc _no
        lda tpos
        cmp #<HUMO1
        lda tpos+1
        sbc #>HUMO1
        bcs _no
        jsr random
        and #15
        adc #9
        sta life-(NF-NSTEAM),x
        lda v_msb
        asl a                   ; bit 7 = sprite 7
        lda v_x+7
        ror a
        sec
        sbc #4
        cmp #160
        bcs _no
        sta fx,x
        lda v_y+7
        sec
        sbc #49
        sta fy,x
        cmp #200
        rts
_no     lda #0                  ; en reposo: volver a mirar en el proximo fotograma
        sta life-(NF-NSTEAM),x
        sec
        rts

; ------------------------------------------------------------------ patinadores y tren
calc2   lda #0
        sta v_msb
        inc ph1
        lda frame
        and #1
        beq +
        dec ph2
+       lda ph1                 ; patinador 0: orbita grande
        ldx #0
        jsr big
        lda ph1                 ; patinador 1: misma orbita, medio lago detras
        clc
        adc #150
        ldx #1
        jsr big
        ldy ph2                 ; patinador 2: orbita interior, sentido contrario
        lda ox2,y
        sta s_x+2
        lda oy2,y
        sta s_y+2
        lda ph2
        eor #$80
        ldx #2
        jsr pose
        jsr game                ; patinador 3: pirueta en el centro o jugador
        ldx #2                  ; ordenar: el mas cercano (Y mayor) delante
_pas    ldy #0
_cmp    stx t0
        ldx ord,y
        lda s_y,x
        ldx ord+1,y
        cmp s_y,x
        bcs +
        lda ord,y
        pha
        txa
        sta ord,y
        pla
        sta ord+1,y
+       ldx t0
        iny
        cpy #3
        bne _cmp
        dex
        bpl _pas
        ldy #3
_put    ldx ord,y
        lda s_x,x
        clc
        adc #40
        sta v_x,y
        bcc +
        lda v_msb
        ora bit0,y
        sta v_msb
+       lda s_y,x
        sta v_y,y
        lda s_p,x
        sta v_p,y
        txa
        sta v_c,y
        dey
        bpl _put
        ; tren: sprite 7 = locomotora, 6-4 = vagones
        lda #$0f
        sta v_pri
        lda gst
        beq +
        jsr gprio
+
        lda tpos
        sta t0
        lda tpos+1
        sta t1
        ldx #7
_tr     lda #0
        sta v_y,x
        lda t1
        bmi _nx                 ; aun no ha salido
        cmp #>NT
        bcc +
        bne _nx
        lda t0
        cmp #<NT
        bcs _nx
+       ldy #0
        lda t0
        clc
        adc #<tr_x
        sta p
        lda t1
        adc #>tr_x
        sta p+1
        lda (p),y
        sta v_x,x
        lda t0
        clc
        adc #<tr_y
        sta p
        lda t1
        adc #>tr_y
        sta p+1
        lda (p),y
        sta v_y,x
        lda t0
        clc
        adc #<tr_f
        sta p
        lda t1
        adc #>tr_f
        sta p+1
        lda (p),y
        lsr a
        pha
        bcc +
        lda v_msb
        ora bit0,x
        sta v_msb
+       pla
        lsr a
        pha
        bcc +
        lda v_pri
        ora bit0,x
        sta v_pri
+       pla
        clc
        adc trbase-4,x
        sta v_p,x
_nx     lda t0                  ; siguiente vagon, LAG pasos mas atras
        sec
        sbc #LAG
        sta t0
        bcs +
        dec t1
+       dex
        cpx #4
        bcs _tr
        inc tpos
        bne +
        inc tpos+1
+       lda tpos
        cmp #<(NT+3*LAG+120)
        bne +
        lda tpos+1
        cmp #>(NT+3*LAG+120)
        bne +
        lda #0
        sta tpos
        sta tpos+1
+       rts
big     tay
        lda ox1,y
        sta s_x,x
        lda oy1,y
        sta s_y,x
        tya
pose    asl a                   ; mitad de la orbita: hacia la izquierda
        lda #0
        rol a
        eor #1
        sta t1
        lda s_y,x               ; cerca = dibujo grande
        cmp #YBIG
        bcc +
        lda t1
        ora #4
        sta t1
+       txa
        asl a
        asl a
        asl a
        adc frame
        and #$10                ; impulso alterno
        beq +
        lda t1
        ora #2
        sta t1
+       lda t1
        clc
        adc #S_SKATE
        sta s_p,x
        rts

; ------------------------------------------------------------------ datos
seed    .word $ac26
frame   .byte 0
lbeat   .byte $ff
sxl     .byte 0
sxh     .byte 0
bpl_    .byte 0
bph     .byte 0
starcol .byte 7,1
scene   .byte 0
kprev   .byte $10
level   .byte 0
cofs    .byte >(BMP-CLEAN),$c0  ; $6000-$2000 ; $6000-$a000
srcb    .byte >CLEAN,$a0
prio0   .byte 0,$0f
mcol0   .byte 0,$ff
bgcol   .byte 6,14
irqlo   .byte <irq_top,<irq_two
irqhi   .byte >irq_top,>irq_two
darker  .byte 0,15,9,14,11,11,0,10,9,0,8,9,11,12,11,12
; colores que participan en el fundido (mismo orden que cols)
colini  .byte 7,7,2,2,8,8, 9,2,7,15,15,15, 1,5,10,1, 0
        .byte 2,4,5,6, 5,8,6,2  ; patinadores y tren (vagones y locomotora)
NCOL    = *-colini
cols
up_c    .fill 6,0
lo_c    .fill 6,0
c25u    .byte 0
c25l    .byte 0
c26     .byte 0
nfc     .byte 0
c225    .byte 0
c2      .fill 8,0
ph1     .byte 0
ph2     .byte 0
tpos    .word 0
s_x     .fill 4,0
s_y     .fill 4,0
s_p     .fill 4,0
ord     .byte 0,1,2,3
v_x     .fill 8,0
v_y     .fill 8,0
v_p     .fill 8,0
v_c     .byte 0,1,2,3,4,5,6,7
v_msb   .byte 0
v_pri   .byte 0
bit0    .byte 1,2,4,8,16,32,64,128
trbase  .byte S_TREN+NK,S_TREN+NK,S_TREN+NK,S_TREN
life    .fill NSTEAM,0
lcol    .byte 2,7,13,3
smkph   .byte 0,21,42
bit2    .byte 4,8,16,32,64,128
; sprites 2,3 = dorado izq/der ; 4,5 = trineo ; 6,7 = renos
san_off .byte 98,74,98,74,48,22
up_x    .fill 6,0
up_y    .fill 6,0
up_p    .byte S_GOLD,S_GOLD+1,S_SLED,S_SLED+1,S_DEER,S_DEER
up_msb  .byte 0
lo_x    .fill 6,0
lo_y    .fill 6,0
lo_p    .fill 6,0
lo_msb  .byte 0
flk_msb .byte 0
nf_x    .byte 80,200
nf_y    .byte 60,160
nf_p    .byte S_FLAKE,S_FLAKE+1
nf_k    .byte 1,1               ; color (indice de nib)
nf_v    .byte 2,1
nf_b    .byte 80,200
wave    .char trunc(13.5+13.5*sin(range(64)*pi/32))
drift   .char trunc(range(64)*0.22+2.5*sin(range(64)*pi/14))
pmask   .byte %00111111,%11001111,%11110011,%11111100
pbits   .byte 0,0,0,0
        .byte %01000000,%00010000,%00000100,%00000001
        .byte %10000000,%00100000,%00001000,%00000010
        .byte %11000000,%00110000,%00001100,%00000011
rowt    = BMP+(range(200)/8)*320+range(200)%8
rowlo   .byte <rowt
rowhi   .byte >rowt
colt    = range(40)*8
coll    .byte <colt
colh    .byte >colt
crowt   = FCELL+range(25)*40
crowlo  .byte <crowt
crowhi  .byte >crowt
        .include "path.asm"
        .include "juego_datos.asm"
fx      = FCELL+$400            ; variables de los copos, fuera del PRG
fy      = fx+NF
olo     = fy+NF
ohi     = olo+NF
codigo_fin
        .cerror * > CLEAN, "codigo demasiado largo"

        * = CLEAN
        .binary "bitmap.bin"
        * = $4000
        .binary "sprites.bin"
        .binary "lago/sprites2.bin"
        .include "juego.asm"    ; en el hueco entre sprites y pantalla
juego_fin
        .cerror * > SCREEN, "demasiados sprites o juego demasiado largo"
; --- a partir de aqui, datos que start recoloca
        * = $6000               ; -> $a000
        .binary "lago/bitmap.bin"
        .fill $7f40-*,0         ; detras del bitmap: regalo de Santa
regspr  .macro
        .for v in \@
        .byte v>>16,(v>>8)&255,v&255
        .next
        .fill 64-3*21,0
        .endm
        #regspr $000000,$000000,$000000,$00c300,$012480,$011880,$00db00,$003c00,$001800,$001800,$001800,$001800,$001800,$001800,$001800,$03ffc0,$001800,$001800,$001800,$001800,$001800
        #regspr $000000,$000000,$000000,$000000,$000000,$000000,$000000,$000000,$07ffe0,$07ffe0,$07ffe0,$03ffc0,$03ffc0,$03ffc0,$03ffc0,$03ffc0,$03ffc0,$03ffc0,$03ffc0,$03ffc0,$03ffc0
        * = $8000               ; -> $8800
        .binary "screen.bin"
        * = $8400
        .binary "colram.bin"
        * = $8800
        .binary "flakecell.bin"
        * = $8c00
        .binary "lago/screen.bin"
        * = $9000
        .binary "lago/colram.bin"
        * = $9400
        .binary "lago/flakecell.bin"
        * = $9800               ; -> $e000
        .logical $e000
        .include "lago/rutas.asm"
l1      .block
        .include "lights.asm"
        .bend
l2      .block
        .include "lago/lights.asm"
        .bend
noche   .block
        .include "noche.asm"
        .bend
musica_lago .block
        .include "musica_lago.asm"
        .bend
        .include "music2.asm"
        .cerror * > $fff0, "datos demasiado largos"
EPAGES  = (*-$e000+255)/256
        .here
CFILE                           ; -> $c800
        .logical $c800
        .include "creditos.asm"
        .include "santa.asm"
        .include "marcador.asm"
        .cerror * > $d000, "creditos demasiado largos"
creditos_fin
CPAGES  = (*-$c800+255)/256
        .here
        .cerror * > $c000, "fichero demasiado largo"
