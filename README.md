# 🎄 Feliz Navidad 2026 · Commodore 64

Demo navideña de dos escenas para Commodore 64 (PAL), en ensamblador 6502. *[English below](#english)*

![El pueblo](docs/pueblo.png)
![El lago helado](docs/lago.png)

## Cómo verla

Descarga el ZIP desde **Releases** y arrastra a [VICE](https://vice-emu.sourceforge.io/) el disco (`.d64`), la cinta (`.tap`) o el programa (`.prg`).
En un C64: `LOAD"NAVIDAD26",8,1` y `RUN`. El programa (`.prg`) está probado en un Ultimate 64 Elite II; el disco y la cinta, de momento, solo en VICE.

| Control | Acción |
|---|---|
| ESPACIO | Cambiar de escena |
| F1 | Créditos |
| Joystick, puerto 2 | Ver abajo |

<details>
<summary>🥚 Easter eggs (¡spoilers!)</summary>

- **Pueblo:** con el botón, Santa suelta un regalo. Intenta colarlo por la chimenea.
- **Lago:** al mover el joystick controlas al patinador azul. Tienes 60 segundos para recoger regalos (10 puntos; el dorado, 50) sin chocar (−5).

![Minijuego](docs/minijuego.png)
</details>

## Cómo está hecha

- **Gráficos:** las escenas 3D se calculan en el PC con Python (`tools/render_*.py`) y se convierten a bitmap multicolor.
- **Nieve y humo del tren:** puntos dibujados en el bitmap en tiempo real, que se borran con una copia limpia.
- **Sprites:** en el pueblo se reutilizan a mitad de pantalla para mostrar más de 8. En el lago, la prioridad del VIC-II oculta el tren en los túneles y a los patinadores tras la valla.
- **Música:** reproductor propio de 3 voces; los efectos toman prestada la voz 2.
- **Cinta:** cargador turbo propio con franjas de colores.

## Compilar

Hacen falta [64tass](https://tass64.sourceforge.net/) y Python 3.

```sh
make            # build/navidad26_dos.prg y la cinta turbo
make disco      # imagen .d64 (necesita c1541, incluido en VICE)
make graficos   # regenerar los dibujos (necesita numpy y pillow)
```

## Créditos

Desarrollada por **Manuel Sánchez**, con la ayuda de **Claude** (IA de Anthropic).

Música de dominio público con arreglos propios: *Noche de Paz* (F. X. Gruber, 1818) y *El vals de los patinadores* (É. Waldteufel, 1882).

Licencia [MIT](LICENSE).

---

## English

A two-scene Christmas demo for the Commodore 64 (PAL), written in 6502 assembly.

**Running it:** download the ZIP from **Releases** and drop the disk (`.d64`), tape (`.tap`) or program (`.prg`) onto [VICE](https://vice-emu.sourceforge.io/). On a C64: `LOAD"NAVIDAD26",8,1`, then `RUN`. The program (`.prg`) has been tested on an Ultimate 64 Elite II; the disk and tape versions, so far, only in VICE.

**Controls:** SPACE switches scene, F1 shows the credits, joystick in port 2.

<details>
<summary>🥚 Easter eggs (spoilers!)</summary>

- **Village:** press fire and Santa drops a present. Try to get it down the chimney.
- **Lake:** move the joystick to control the blue skater. You have 60 seconds to collect presents (10 points; the golden one, 50) without bumping into anyone (−5).
</details>

**How it works:** the 3D scenes are rendered on a PC with Python and converted to multicolour bitmaps; snow and train smoke are plotted into the bitmap in real time; sprites are reused mid-screen in the village, while VIC-II sprite priority hides the train in the tunnels; the 3-voice music player, the sound effects and the tape turbo loader were written for this demo.

**Building:** you need [64tass](https://tass64.sourceforge.net/) and Python 3, then run `make`. `make disco` builds the disk image (needs `c1541`) and `make graficos` regenerates the artwork (needs numpy and pillow).

**Credits:** developed by **Manuel Sánchez**, with help from **Claude** (Anthropic's AI). Public domain music with original arrangements: *Silent Night* (F. X. Gruber, 1818) and *The Skaters' Waltz* (É. Waldteufel, 1882). [MIT](LICENSE) licence.
