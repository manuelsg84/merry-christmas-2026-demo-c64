; =====================================================================
;  TURBO CHRISTMAS - cargador turbo de cinta con franjas       64tass
;  Pulsos: corto 224 ciclos = 0, largo 448 = 1, bit alto primero.
;  Piloto $02..., cuenta $09-$01, inicio, fin, ejecucion, datos, XOR.
; =====================================================================
        .cpu "6502"
        .weak
STEP    = 0                     ; bolas/256 por pagina (0 = una bola por pagina)
        .endweak
UMBRAL  = 336                   ; ciclos: frontera entre corto y largo
WIDE    = 19                    ; base del arbol (10 filas = 100 bolas)
BASE    = 18*40+(40-WIDE)/2     ; celda inferior izquierda del arbol
dst     = $fb
cel     = $fd
        * = $0801
        .word (+), 2026
        .null $9e, format("%d", start)
+       .word 0
start   ldx #0                  ; pasar el cargador a $c000
-       lda code,x
        sta $c000,x
        lda code+$100,x
        sta $c100,x
        lda code+$200,x
        sta $c200,x
        inx
        bne -
        jmp $c000

code    .logical $c000
        lda #0
        sta $d020
        sta $d021
        ldx #0
-       lda msg,x
        beq +
        jsr $ffd2
        inx
        bne -
+       lda #10                 ; dibujar el arbol apagado
        sta rows
        jsr treeini
-       lda #'*'
        ldx #11
        jsr ball
        lda rows
        bne -
        jsr treeini
        sei
        lda #$7f
        sta $dc0d
        sta $dd0d
        lda $dc0d
        lda $dd0d
        lda #<UMBRAL
        sta $dd04
        lda #>UMBRAL
        sta $dd05
        lda $01                 ; motor en marcha
        and #%11011111
        sta $01
        ldx #$19                ; temporizador: arrancar, recargar, un disparo

sync    jsr rdbit               ; buscar el piloto bit a bit
        rol byt
        lda byt
        cmp #$02
        bne sync
-       jsr rdbyte
        cmp #$02
        beq -
        ldy #9
-       sty cnt                 ; cuenta atras 9..1
        cmp cnt
        bne sync
        dey
        beq +
        jsr rdbyte
        jmp -
+
-       jsr rdbyte              ; Y=0: inicio, fin, ejecucion
        sta head,y
        iny
        cpy #6
        bne -
        lda head
        sta dst
        lda head+1
        sta dst+1
        ldy #0
        sty chk
load    jsr rdbyte
        sta (dst),y
        eor chk
        sta chk
        inc dst
        bne +
        inc dst+1
        .if STEP
        lda acc
        clc
        adc #STEP
        sta acc
        bcc +
        .endif
        jsr light               ; una bola mas
+       lda dst
        cmp head+2
        bne load
        lda dst+1
        cmp head+3
        bne load
        jsr rdbyte
        cmp chk
        bne fail
-       jsr light               ; completar la copa
        lda rows
        bne -
        lda #0
        sta $d020
        jmp (head+4)

fail    lda $01
        ora #%00100000          ; parar motor
        sta $01
        lda #2
        sta $d020
        ldx #0
-       lda err,x
        beq *
        and #$3f
        sta $0400+22*40+4,x
        lda #1
        sta $d800+22*40+4,x
        inx
        bne -

; --- leer un byte (A) / un bit (acarreo).  X = $19 siempre
rdbyte  lda #1
        sta byt
-       jsr rdbit
        rol byt
        bcc -
        lda byt
        rts
rdbit   lda #$10
-       bit $dc0d               ; flanco de la cinta
        beq -
        lda $dd0d               ; bit 0 = el temporizador vencio: pulso largo
        stx $dd0e
        inc $d020               ; franjas!
        lsr a
        rts

; --- arbol de progreso, de abajo arriba
treeini lda #10
        sta rows
        lda #WIDE
        sta wid
        sta left
        lda #<($d800+BASE)
        sta cel
        lda #>($d800+BASE)
        sta cel+1
        rts
light   lda rows
        beq _x
        lda left                ; color segun la posicion
        clc
        adc rows
        and #3
        tay
        lda bcol,y
        ldy #0
        sta (cel),y
        jmp advance
_x      ldy #0
        rts
ball    pha                     ; asterisco apagado (A=caracter X=color)
        txa
        ldy #0
        sta (cel),y
        lda cel+1
        pha
        sec
        sbc #$d4
        sta cel+1
        pla
        tay
        pla
        sty byt
        ldy #0
        sta (cel),y
        lda byt
        sta cel+1
advance inc cel
        bne +
        inc cel+1
+       dec left
        bne _r
        dec rows
        lda cel                 ; fila superior, dos bolas menos
        sec
        sbc wid
        sta cel
        bcs +
        dec cel+1
+       lda cel
        sec
        sbc #39
        sta cel
        bcs +
        dec cel+1
+
        dec wid
        dec wid
        lda wid
        sta left
_r      ldy #0
        rts

bcol    .byte 5,2,13,7
byt     .byte 0
cnt     .byte 0
chk     .byte 0
        .if STEP
acc     .byte 0
        .endif
rows    .byte 0
wid     .byte 0
left    .byte 0
head    .fill 6,0
msg     .byte $93,$8e,$05,17,17
        .fill 12,32
        .text "turbo christmas",13,17
        .fill 7,32
        .text "cargando feliz navidad 26",0
err     .text "error: rebobina y carga de nuevo",0
        .cerror * > $c300, "cargador demasiado largo"
        .here
