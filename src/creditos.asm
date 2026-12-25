; =====================================================================
;  PANTALLA DE CREDITOS (F1).  Modo texto en el banco 3 del VIC:
;  pantalla $c400, letras $c000 (ROM + tildes).  Las escenas no se tocan.
; =====================================================================
CSCR    = $c400
CCHR    = $c000

; --- una vez al arrancar (con las IRQ cerradas): preparar letras
cboot   lda #$33                ; ROM de caracteres visible
        sta $01
        ldx #0
-       lda $d000,x
        sta CCHR,x
        lda $d100,x
        sta CCHR+$100,x
        inx
        bne -
        lda #$35
        sta $01
        lda #<glif
        sta r0
        lda #>glif
        sta r0+1
        lda #NGLIF
        sta t0
_g      ldy #0
        lda (r0),y              ; destino = CCHR + codigo*8
        sta r1
        lda #0
        sta r1+1
        .for i := 0, i < 3, i += 1
        asl r1
        rol r1+1
        .next
        lda r1+1
        ora #>CCHR
        sta r1+1
        inc r0
        bne +
        inc r0+1
+
-       lda (r0),y
        sta (r1),y
        iny
        cpy #8
        bne -
        lda #8
        jsr cadd
        dec t0
        bne _g
        rts
cadd    clc
        adc r0
        sta r0
        bcc +
        inc r0+1
+       rts

; --- leer teclas: A=0 si esta pulsada
f1key   lda #$fe
        bne +
spckey  lda #$7f
+       sta $dc00
        lda $dc01
        and #$10
        rts

creditos
        jsr gquit               ; si habia partida, cerrarla
        lda #1
-       sta level
        jsr fade
        ldx #4
        jsr wait
        inc level
        lda level
        cmp #6
        bne -
        lda #5
        sta level
        lda #0
        sta $d011
        sta $d015
        sta $d021
        ldx #1
        jsr wait
        ldx #0
-       lda #32
        .for i := 0, i < 4, i += 1
        sta CSCR+i*250,x
        .next
        inx
        cpx #250
        bne -
        ldx #38                 ; guirnaldas arriba y abajo
-       lda #BOMB
        sta CSCR+40,x
        sta CSCR+23*40,x
        dex
        dex
        bpl -
        lda #<textos
        sta r0
        lda #>textos
        sta r0+1
_lin    ldy #1
        lda (r0),y
        bmi _ver
        ora #>CSCR
        sta r1+1
        eor #>(CSCR^$d800)
        sta r2+1
        dey
        lda (r0),y
        sta r1
        sta r2
        ldy #2
        lda (r0),y
        sta t0
        iny
        lda (r0),y
        sta t1
        lda #4
        jsr cadd
        ldy #0
-       lda (r0),y
        sta (r1),y
        lda t1
        sta (r2),y
        iny
        cpy t0
        bne -
        lda t0
        jsr cadd
        jmp _lin
_ver    jsr cluces
        lda $dd00
        and #$fc                ; banco $c000-$ffff
        sta $dd00
        lda #$10
        sta $d018
        lda #$c8
        sta $d016
        lda #$1b
        sta $d011
        lda #0                  ; hay que soltar F1 antes de volver
        sta kprev
_bucle  ldx #1
        jsr wait
        jsr cluces
        jsr f1key
        sta t0
        jsr spckey
        and t0                  ; 0 = alguna pulsada
        cmp kprev
        beq _bucle
        sta kprev
        cmp #0
        bne _bucle
        ; --- vuelta a la escena, tal como estaba
        sta f1prev              ; las dos cuentan como pulsadas hasta soltarlas
        sta $d011
        lda $dd00
        and #$fc
        ora #$02
        sta $dd00
        lda #$78
        sta $d018
        lda #$d8
        sta $d016
        jsr fade                ; colores de la escena, en negro
        lda #$3b
        sta $d011
        jmp fadein

; --- bombillas al compas y brillo que recorre el titulo
cluces  ldx #38
-       txa
        lsr a
        clc
        adc beat
        and #3
        tay
        lda lcol,y
        sta $d800+40,x
        sta $d800+23*40,x
        dex
        dex
        bpl -
        lda frame
        lsr a
        lsr a
        and #63
        sta t0
        ldx #TLARGO-1
-       ldy #7
        txa
        sec
        sbc t0
        cmp #$fe                ; dos letras blancas
        bcc +
        ldy #1
+       tya
        sta $d800+TITULO,x
        dex
        bpl -
        rts
f1prev  .byte $10
        .include "creditos_datos.asm"
