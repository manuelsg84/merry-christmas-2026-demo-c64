; marcador del minijuego (va en $c800 para dejar sitio a los sprites)
; ------------------------------------------------------------------ marcador
hud     lda hudn
        cmp hudt
        beq _dig
        bcs _close
        jsr _one                ; se despliega de izquierda a derecha
_one    ldx hudn
        inc hudn
        jmp hcell
_close  jsr _two
        jsr _two
        lda hudn
        bne +
        lda #$ff                ; y al recogerse vuelve toda la nieve
        sta flast
+       rts
_two    dec hudn
        ldx hudn
        jmp hrest
_dig    lda hudn                ; una cifra por fotograma
        beq _r
        ldx hidx
        inx
        cpx #8
        bcc +
        ldx #0
+       stx hidx
        jsr hdigit
        tya
        tax
        jmp hcell
_r      rts
hdigit  ldy dsrc,x              ; cifra X -> texto ; Y = columna
        cpy #3
        bcs +
        lda score,y
        jmp ++
+       lda best-3,y
+       ldy dnib,x
        beq +
        lsr a
        lsr a
        lsr a
        lsr a
+       and #15
        ldy dcol,x
        sta htxt,y
        rts
hptr    stx hx                  ; columna X: r0 visible, r1 limpia
        lda coll,x
        sta r0
        sta r1
        lda colh,x
        ora #>BMP
        sta r0+1
        eor #$c0
        sta r1+1
        rts
hcell   jsr hptr
        lda htxt,x
        ldy #1                  ; letras blancas, cifras amarillas
        cmp #10
        bcs +
        ldy #7
+       asl a
        asl a
        asl a
        pha
        lda #0
        sta SCREEN,x
        sta FCELL,x
        tya
        sta $d800,x
        pla
        tax
        ldy #0
-       lda font,x
        sta (r0),y
        sta (r1),y
        inx
        iny
        cpy #8
        bne -
        rts
hrest   jsr hptr
        lda $9400,x
        sta SCREEN,x
        lda $9800,x
        sta $d800,x
        lda $9c00,x
        sta FCELL,x
        lda r0
        sta r2
        lda r0+1
        eor #(>BMP)^(>tsave)
        sta r2+1
        ldy #7
-       lda (r2),y
        sta (r0),y
        sta (r1),y
        dey
        bpl -
        rts

