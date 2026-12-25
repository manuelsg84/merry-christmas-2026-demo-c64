; =====================================================================
;  MINIJUEGO DEL LAGO: recoger regalos con el joystick (puerto 2)
;  Nada de esto se ve hasta mover el joystick.  gst: 0 demo, 1 jugando, 2 final
; =====================================================================
gsave   = $0200                 ; hielo que hay debajo de cada regalo (3 x 32)
htxt    = $0300                 ; texto del marcador (40)
gvars   = $0340
gst     = gvars                 ; estado
joy     = gvars+1               ; 1 arriba 2 abajo 4 izq 8 der 16 boton
gph     = gvars+2               ; posicion x,y (entero)
gpf     = gvars+4               ;          (fraccion)
gvh     = gvars+6               ; velocidad x,y (con signo)
gvl     = gvars+8
gdir    = gvars+10              ; 0 derecha, 1 izquierda
gstun   = gvars+11              ; mareado por un choque
ginv    = gvars+12              ; sin mas choques durante un rato
gidle   = gvars+13
gsec    = gvars+14
gfin    = gvars+15
gneu    = gvars+16
gnew    = gvars+17              ; record nuevo
hudn    = gvars+18              ; columnas del marcador visibles
hudt    = gvars+19              ; y deseadas
hidx    = gvars+20
hx      = gvars+21
gon     = gvars+22              ; regalos: 3 huecos
gt      = gvars+25
gpx     = gvars+28
gpy     = gvars+31
gpi     = gvars+34
gval    = gvars+37
gsl     = gvars+40
GVN     = 41
score   = gvars+48              ; BCD: puntos lo,hi, tiempo
tsave   = $0400                 ; fila superior original del cielo
flast   = $0a                   ; ultimo copo activo (-1 = todos)
r0      = $0c                   ; punteros de trabajo
r1      = $0e
r2      = $10
r3      = $12
NOFF    = 14                    ; copos que descansan mientras se juega
PLAYT   = $60                   ; duracion en segundos (BCD)

; --- al arrancar: guardar la fila superior del bitmap
gboot   ldx #0
-       lda $a000,x
        sta tsave,x
        lda $a100,x
        sta tsave+$100,x
        inx
        bne -
; --- al preparar una escena
ginit   lda #0
        ldx #GVN-1
-       sta gvars,x
        dex
        bpl -
        lda #SPX
        sta gph
        lda #SPY
        sta gph+1
        lda #$ff
        sta flast
        rts

; --- al salir de la escena: dejar el bitmap como estaba
gquit   lda gst                 ; partida a medias: cuenta para el record
        cmp #1
        bne +
        jsr record
+       ldx #2
-       lda gon,x
        beq +
        jsr gclear
+       dex
        bpl -
-       ldx hudn
        beq +
        dex
        stx hudn
        jsr hrest
        jmp -
+       jmp ginit

; ------------------------------------------------------------------ cada fotograma
game    lda #$ff
        sta $dc00
        lda $dc00
        and #$1f
        eor #$1f
        sta joy
        jsr hud
        jsr gifts
        ldx gst
        beq _demo
        dex
        beq play
        ; --- final: el patinador vuelve al centro y el marcador se queda un rato
        jsr ghome
        lda gnew
        beq +
        lda frame               ; record nuevo: parpadea
        lsr a
        lsr a
        lsr a
        and #1
        tax
        lda reccol,x
        sta $d800+RECCOL
        sta $d800+RECCOL+1
        sta $d800+RECCOL+2
+       lda joy
        and #$0f
        bne +
        lda #1
        sta gneu
        bne _dec
+       lda gneu                ; otra partida: soltar y volver a mover
        beq _dec
        lda gfin
        cmp #190
        bcc gstart
_dec    dec gfin
        bne +
        lda #0
        sta gst
        sta hudt
+       rts
_demo   lda joy
        and #$0f
        bne gstart
        jmp ghome

; --- empezar partida
gstart  lda #1
        sta gst
        lda #0
        sta score
        sta score+1
        sta gstun
        sta ginv
        sta gidle
        sta gnew
        sta gneu
        ldx #1
-       sta gvh,x
        sta gvl,x
        sta gpf,x
        dex
        bpl -
        lda #PLAYT
        sta score+2
        lda #50
        sta gsec
        lda #40
        sta hudt
        ldx #2
-       lda gon,x               ; regalos escalonados
        bne +
        lda gtini,x
        sta gt,x
+       dex
        bpl -
        ldx #39
-       lda htxt0,x
        sta htxt,x
        dex
        bpl -
        ldx #7
-       jsr hdigit
        dex
        bpl -
        lda flast               ; menos copos: borrar los que descansan
        bpl _r
        ldx #NOFF-1
        stx flast
-       lda ohi,x
        beq +
        sta r0+1
        eor #$c0                ; $60xx -> $a0xx
        sta r1+1
        lda olo,x
        sta r0
        sta r1
        ldy #0
        tya
        sta ohi,x
        lda (r1),y
        sta (r0),y
+       dex
        bpl -
_r      jmp gpose

; ------------------------------------------------------------------ jugando
play    dec gsec                ; reloj
        bne _t
        lda #50
        sta gsec
        php
        sei
        sed
        lda score+2
        sec
        sbc #1
        sta score+2
        plp
        lda score+2
        bne _t
        jmp gover
_t      lda joy                 ; 8 segundos sin tocar nada: vuelve la demo
        bne +
        lda frame
        and #1
        bne ++
        inc gidle
        lda gidle
        cmp #200
        bcc ++
        jsr record
        lda #0
        sta gst
        sta hudt
        jmp ghome
+       lda #0
        sta gidle
+       lda ginv
        beq +
        dec ginv
+       lda gstun
        beq +
        dec gstun
+
        ; --- fisica: rozamiento 1/32, empuje e inercia
        ldx #1
_ax     lda gvl,x
        sta t0
        lda gvh,x
        sta t1
        .for i := 0, i < 5, i += 1
        lda t1
        cmp #$80
        ror t1
        ror t0
        .next
        lda gvh,x
        bmi +
        ora gvl,x
        beq _st                 ; parado
        clc                     ; positivo: resta uno mas y asi llega a cero
        bcc ++
+       sec
+       lda gvl,x
        sbc t0
        sta gvl,x
        lda gvh,x
        sbc t1
        sta gvh,x
_st     lda gstun
        bne _mv
        lda joy
        and jpos,x
        beq +
        lda gvl,x
        clc
        adc accel,x
        sta gvl,x
        bcc +
        inc gvh,x
+       lda joy
        and jneg,x
        beq _mv
        lda gvl,x
        sec
        sbc accel,x
        sta gvl,x
        bcs _mv
        dec gvh,x
_mv     lda gpf,x
        clc
        adc gvl,x
        sta gpf,x
        lda gph,x
        adc gvh,x
        sta gph,x
        dex
        bpl _ax
        ; --- borde del lago: rebote suave
        ldx #1
        lda gph+1
        cmp #YMIN
        bcs +
        lda #YMIN
        sta gph+1
        lda gvh+1
        bpl ++
        jsr bounce
        jmp ++
+       cmp #YMAX+1
        bcc +
        lda #YMAX
        sta gph+1
        lda gvh+1
        bmi +
        jsr bounce
+       lda gph+1
        sec
        sbc #YMIN
        tay
        ldx #0
        lda bxl,y
        cmp gph
        bcc +
        sta gph
        lda gvh
        bpl ++
        jsr bounce
        jmp ++
+       lda bxr,y
        cmp gph
        bcs +
        sta gph
        lda gvh
        bmi +
        jsr bounce
+
        ; --- choque con otros patinadores
        lda ginv
        bne gpose
        ldx #2
_cr     lda gph
        sec
        sbc s_x,x
        sta t0
        clc
        adc #8
        cmp #17
        bcs _nc
        lda gph+1
        sec
        sbc s_y,x
        sta t1
        clc
        adc #3
        cmp #7
        bcs _nc
        ldy #1                  ; sale despedido hacia el lado contrario
        lda t0
        bpl +
        ldy #$fe
+       sty gvh
        lda #$80
        sta gvl
        ldy #0
        lda t1
        bpl +
        dey
+       sty gvh+1
        sta gvl+1
        lda #35
        sta gstun
        lda #90
        sta ginv
        lda #SFX_CR-sfxt0
        jsr sfx
        php                     ; -5 puntos
        sei
        sed
        lda score
        sec
        sbc #5
        sta score
        lda score+1
        sbc #0
        sta score+1
        bcs +
        lda #0
        sta score
        sta score+1
+       plp
        jmp gpose
_nc     dex
        bpl _cr

; ------------------------------------------------------------------ postura del jugador
gpose   lda gstun
        bne _spin
        lda joy
        and #$10
        bne _spin
        lda joy
        and #$0c
        beq +
        lsr a
        lsr a
        and #1                  ; izquierda = 1
        sta gdir
+       lda joy
        and #$0f
        beq stand
        lda frame               ; impulso
        lsr a
        lsr a
        lsr a
        and #2
        ora gdir
        bpl size                ; siempre
_spin   lda frame
        lsr a
spin    lsr a
        and #3
        clc
        adc #S_SPIN
        ldy gph+1               ; lejos = dibujo pequeno
        cpy #YBIG
        bcs put
        adc #4
        bne put
stand   lda gdir
size    ldy gph+1
        cpy #YBIG
        bcc +
        ora #4
+       clc
        adc #S_SKATE
put     sta s_p+3
        lda gph
        sta s_x+3
        lda gph+1
        sta s_y+3
        rts

; --- volver al centro y hacer piruetas (la demo de siempre)
ghome   lda gph
        cmp #SPX
        beq _y
        bcc +
        dec gph
        lda #1
        bne ++
+       inc gph
        lda #0
+       sta gdir
_y      lda frame
        and #1
        beq _go
        lda gph+1
        cmp #SPY
        beq _go
        bcc +
        dec gph+1
        bne _go
+       inc gph+1
_go     lda gph
        eor #SPX
        bne +
        lda gph+1
        eor #SPY
        bne +
        lda frame
        lsr a
        lsr a
        jmp spin
+       lda frame
        lsr a
        lsr a
        lsr a
        and #2
        ora gdir
        jmp size

; --- v = -v/2 en el eje X
bounce  lda #0
        sec
        sbc gvl,x
        sta gvl,x
        lda #0
        sbc gvh,x
        cmp #$80
        ror a
        sta gvh,x
        ror gvl,x
        rts

; --- fin del tiempo
gover   lda #2
        sta gst
        lda #250
        sta gfin
        lda #0
        sta gneu
        jsr record
        lda #SFX_END-sfxt0
        jsr sfx
        jmp ghome
record  lda best
        cmp score
        lda best+1
        sbc score+1
        bcs +
        lda score
        sta best
        lda score+1
        sta best+1
        lda #1
        sta gnew
+       rts

; ------------------------------------------------------------------ regalos: un hueco por fotograma
gifts   lda frame
        and #3
        cmp #3
        beq _r
        tax
        stx gsl
        lda gon,x
        beq _free
        lda gst
        cmp #1
        bne _rm
        lda gpx,x               ; lo toca el jugador?
        sec
        sbc gph
        clc
        adc #11
        cmp #23
        bcs _no
        lda gpy,x
        sec
        sbc gph+1
        clc
        adc #5
        cmp #11
        bcs _no
        lda #SFX_OK-sfxt0
        ldy gval,x
        cpy #$50
        bne +
        lda #SFX_GOLD-sfxt0
+       jsr sfx
        php
        sei
        sed
        lda score
        clc
        adc gval,x
        sta score
        lda score+1
        adc #0
        cmp #$10
        bcc +
        lda #$99                ; tope 999
        sta score
        lda #9
+       sta score+1
        plp
_rm     jsr gclear
        ldx gsl
        lda #0
        sta gon,x
        jsr random
        and #15
        adc #8
        sta gt,x
_r      rts
_no     dec gt,x                ; caduca a los 8 segundos
        beq _rm
        rts
_free   lda gst
        cmp #1
        bne _r
        dec gt,x
        bne _r
        inc gt,x                ; si el sitio no vale, otro intento
        jsr random
        and #31
        cmp #NPOS
        bcs _r
        tay
        lda tgx,y               ; no encima del jugador
        sec
        sbc gph
        clc
        adc #26
        cmp #53
        bcc _r
        ldx #2                  ; ni pegado a otro regalo
-       lda gon,x
        beq +
        lda tgx,y
        sec
        sbc gpx,x
        clc
        adc #23
        cmp #47
        bcc _r
+       dex
        bpl -
        ldx gsl
        lda tgx,y
        sta gpx,x
        lda tgy,y
        sta gpy,x
        tya
        sta gpi,x
        lda #100
        sta gt,x
        inc gon,x
; --- dibujar el regalo X
gdraw   jsr random
        and #7
        tay
        lda gcval,y
        sta gval,x
        lda gcbox,y
        sta t0
        lda gcrib,y
        sta t1
        jsr gptr
        ldx #3
-       ldy cel4,x              ; colores de sus 4 celdas
        lda (r3),y
        and #$f0
        ora t0
        sta (r0),y
        lda t1
        sta (r1),y
        lda #0                  ; la nieve no lo pisa
        sta (r2),y
        dex
        bpl -
        jsr gbmp
        jsr _run
        jsr gdown
_run    ldy #0
-       lda (r1),y
        sta gsave,x
        and gmask,x
        ora gbits,x
        sta (r1),y
        sta (r0),y
        inx
        iny
        cpy #16
        bne -
        rts
; --- borrar el regalo X (conserva X)
gclear  stx gsl
        jsr gptr
        ldx #3
-       ldy cel4,x
        lda (r3),y
        sta (r0),y
        lda r3+1                ; $98xx: memoria de color original
        pha
        clc
        adc #4
        sta r3+1
        lda (r3),y
        sta (r1),y
        lda r3+1                ; $9cxx: tabla de nieve original
        clc
        adc #4
        sta r3+1
        lda (r3),y
        sta (r2),y
        pla
        sta r3+1
        dex
        bpl -
        jsr gbmp
        jsr _run
        jsr gdown
        jsr _run
        ldx gsl
        rts
_run    ldy #0
-       lda gsave,x
        sta (r1),y
        sta (r0),y
        inx
        iny
        cpy #16
        bne -
        rts
gptr    ldy gpi,x               ; r0 pantalla, r1 color, r2 nieve, r3 originales
        lda tcl,y
        sta r0
        sta r1
        sta r2
        sta r3
        lda tch,y
        ora #>SCREEN
        sta r0+1
        lda tch,y
        ora #$d8
        sta r1+1
        lda tch,y
        ora #>FCELL
        sta r2+1
        lda tch,y
        ora #$94
        sta r3+1
        rts
gbmp    ldx gsl                 ; r0 bitmap visible, r1 copia limpia, X = 32*hueco
        ldy gpi,x
        lda tol,y
        sta r0
        sta r1
        lda toh,y
        ora #>BMP
        sta r0+1
        eor #$c0
        sta r1+1
        txa
        asl a
        asl a
        asl a
        asl a
        asl a
        tax
        rts
gdown   lda r0                  ; una fila de celdas mas abajo
        clc
        adc #<320
        sta r0
        sta r1
        lda r0+1
        adc #>320
        sta r0+1
        eor #$c0
        sta r1+1
        rts

; ------------------------------------------------------------------ quien tapa a quien
gprio   ldy #3                  ; un patinador mas cercano que el regalo va delante
_s      ldx v_c,y
        lda s_x,x
        sta t0
        lda s_y,x
        sta t1
        ldx #2
_g      lda gon,x
        beq _n
        lda t1
        sec
        sbc gpy,x
        cmp #20
        bcs _n
        lda t0
        sbc gpx,x
        clc
        adc #17
        cmp #36
        bcs _n
        lda bit0,y
        eor #$ff
        and v_pri
        sta v_pri
        jmp _e
_n      dex
        bpl _g
_e      dey
        bpl _s
        rts

best    .byte 0,0               ; record (BCD), se conserva entre partidas
gtini   .byte 6,18,34
reccol  .byte 7,2
accel   .byte 15,5              ; empuje horizontal y en profundidad
jneg    .byte 4,1
jpos    .byte 8,2
cel4    .byte 0,1,40,41
gcbox   .byte 2,5,4,2,6,4,2,7   ; caja, lazo y valor; el ultimo es el dorado
gcrib   .byte 7,1,7,1,1,1,7,2
gcval   .byte $10,$10,$10,$10,$10,$10,$10,$50
dsrc    .byte 1,0,0,2,2,4,3,3   ; score+1, score, tiempo, best+1, best
dnib    .byte 0,1,0,1,0,0,1,0
