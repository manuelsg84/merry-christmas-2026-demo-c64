; =====================================================================
;  SECRETO DEL PUEBLO: FUEGO (puerto 2) = Santa suelta un regalo.
;  Usa los sprites 0 (lazo) y 1 (caja), que normalmente son copos cercanos.
; =====================================================================
rvars   = $0378
rst     = rvars                 ; 0 nada, 1 cayendo, 2 en el suelo
rxl     = rvars+1
rxh     = rvars+2
ryl     = rvars+3
ryh     = rvars+4
rvl     = rvars+5
rvh     = rvars+6
rtim    = rvars+7
rfie    = rvars+8               ; fiesta en la chimenea
rbot    = rvars+9               ; boton en el fotograma anterior
RVN     = 10
CHIMX   = 167                   ; x del sprite centrado en la chimenea
CHIMY   = 128                   ; y del sprite al llegar a la boca
CHIMW   = 7                     ; margen a cada lado
GRAV    = 12
SUELO   = 215

rinit   lda #0
        ldx #RVN-1
-       sta rvars,x
        dex
        bpl -
        sta flk_msb
        lda #$10                ; un boton ya pulsado no cuenta
        sta rbot
rcopos  lda #S_FLAKE            ; los sprites vuelven a ser copos
        sta nf_p
        lda #S_FLAKE+1
        sta nf_p+1
        lda #1
        sta nf_k
        sta nf_k+1
        rts

; --- cada fotograma del pueblo.  Acarreo = hay regalo (no mover los copos)
regalo  lda rfie                ; fiesta: humo de colores
        beq _nof
        dec rfie
        ldx #2
-       lda rfie
        beq +
        lsr a
        lsr a
        lsr a
        sta t0
        txa
        clc
        adc t0
        and #3
        tay
        lda lcol,y
        jmp ++
+       lda nib+15              ; y al final, gris otra vez
+       sta lo_c+3,x
        dex
        bpl -
_nof    lda #$ff
        sta $dc00
        lda $dc00
        and #$10
        eor #$10
        tax
        eor rbot
        stx rbot
        sta t1                  ; ha cambiado?
        lda rst
        beq _espera
        cmp #1
        beq _cae
        dec rtim                ; posado: un rato y desaparece
        beq _fin
        sec
        rts
_fin    lda #0
        sta rst
        sta flk_msb
        sta nf_y                ; los copos entran de nuevo por arriba
        sta nf_y+1
        jsr rcopos
_no     clc
        rts
_espera txa
        beq _no
        lda t1
        beq _no
        lda sxl                 ; x del trineo
        sec
        sbc #86
        sta rxl
        lda sxh
        sbc #0
        sta rxh
        bcc _no
        beq +
        lda rxl
        cmp #14
        bcs _no
        bcc ++
+       lda rxl
        cmp #24
        bcc _no
+       lda up_y+2
        sta ryh
        lda #0
        sta ryl
        sta rvl
        sta rvh
        lda #1
        sta rst
        lda #253                ; $7f40 lazo, $7f80 caja
        sta nf_p
        lda #254
        sta nf_p+1
        lda #7
        sta nf_k
        lda #2
        sta nf_k+1
        lda #SFX_TIRA-sfxt0
        jsr sfx
_cae    lda rvl                 ; gravedad
        clc
        adc #GRAV
        sta rvl
        bcc +
        inc rvh
        clc
+       adc ryl
        sta ryl
        lda ryh
        adc rvh
        sta ryh
        inc rxl                 ; conserva la velocidad del trineo
        bne +
        inc rxh
+       lda rxh
        beq _chim
        lda rxl
        cmp #<336
        bcs _fin                ; se sale de la pantalla
        bcc _suelo
_chim   lda ryh                 ; justo en la boca de la chimenea?
        cmp #CHIMY
        bcc _suelo
        cmp #CHIMY+5
        bcs _suelo
        lda rxl
        sec
        sbc #CHIMX-CHIMW
        cmp #2*CHIMW+1
        bcs _suelo
        lda #200
        sta rfie
        lda #SFX_DIANA-sfxt0
        jsr sfx
        jmp _fin
_suelo  lda rxl                 ; columna de 8 pixeles bajo el regalo
        sec
        sbc #12
        sta t0
        lda rxh
        sbc #0
        lsr a
        lda t0
        ror a
        lsr a
        lsr a
        tay
        lda ryh
        sec
        sbc altura,y
        bcc _pon                ; aun en el aire
        cmp #5
        bcs +                   ; muy por debajo: ha entrado de lado, cae por delante
        lda altura,y
        bne ++
+       lda ryh
        cmp #SUELO
        bcc _pon
        lda #SUELO
+       sta ryh
        lda #2
        sta rst
        lda #75
        sta rtim
        lda #SFX_PLOF-sfxt0
        jsr sfx
_pon    lda rxl
        sta nf_x
        sta nf_x+1
        lda ryh
        sta nf_y
        sta nf_y+1
        lda rxh
        beq +
        lda #3
+       sta flk_msb
        sec
        rts
; y del sprite al posarse: montana, fachada, tejado, sombrero del muneco, cartel, nieve
altura  .byte 165,165,165,165,165,165,165,165,165,165,165
        .byte 215,215,128
        .byte 128,133,141,150,154,154,154,154,154
        .byte 215,139,139,139,215,215
        .byte 137,137,137,137,137,137,137,137,137,137
        .byte 215,215,215
        .cerror *-altura < 42
