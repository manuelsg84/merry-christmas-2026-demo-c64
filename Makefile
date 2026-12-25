# Feliz Navidad 2026 - demo para Commodore 64
#   make              PRG y cinta turbo      make disco         imagen .d64 (necesita c1541, de VICE)
#   make graficos     regenerar los dibujos (necesita numpy y pillow)
#   make zip          paquete para descargar  make run          probarla en VICE
TASS   ?= 64tass
PYTHON ?= python3
VICE   ?= x64sc
C1541  ?= c1541
A = assets
# musica del lago: vals o swing (al cambiarla: make -B dos MUSICA=swing)
MUSICA ?= vals

all: dos

# demo de dos escenas: pueblo (Noche de Paz) y lago (vals de los patinadores); ESPACIO cambia, F1 creditos
dos: build/navidad26_dos.prg build/navidad26_dos_turbo.tap
build/navidad26_dos.prg: src/dos_escenas.asm src/juego.asm src/creditos.asm src/santa.asm src/marcador.asm src/music2.asm tools/make_creditos.py tools/make_music_noche.py tools/make_music_$(MUSICA).py $(wildcard $(A)/* $(A)/lago/*)
	@mkdir -p build/dos
	$(PYTHON) tools/make_music_noche.py build/dos/noche.asm
	$(PYTHON) tools/make_music_$(MUSICA).py build/dos/musica_lago.asm
	$(PYTHON) tools/make_creditos.py build/dos/creditos_datos.asm
	sed 's/!byte/.byte/' $(A)/lights.asm > build/dos/lights.asm
	$(TASS) -C -a -B --cbm-prg -I build/dos -I src -I $(A) -I $(A)/lago -l build/dos/labels.txt -o $@ src/dos_escenas.asm
build/navidad26_dos_turbo.tap: build/navidad26_dos.prg src/turbo.asm tools/prg2turbo.py tools/prg2tap.py
	$(TASS) -q -C -a -B --cbm-prg -D STEP=150 -o build/dos/turbo.prg src/turbo.asm
	$(PYTHON) tools/prg2turbo.py build/dos/turbo.prg $< $@ "TURBO CHRISTMAS"

# regenerar escena, sprites, recorrido y musica (necesita numpy y pillow)
assets:
	cd tools && $(PYTHON) render_scene.py ../$(A) ../build/escena.png
	cd tools && $(PYTHON) make_sprites.py ../$(A)/sprites.bin ../build/sprites.png
	cd tools && $(PYTHON) make_path.py ../$(A)/anchors.txt ../$(A)/path.asm

# regenerar graficos del lago
assets-lago:
	@mkdir -p $(A)/lago
	cd tools && $(PYTHON) render_lago.py ../$(A)/lago ../build/lago.png
	cd tools && $(PYTHON) make_sprites_lago.py ../$(A)/lago/sprites2.bin ../$(A)/lago/rutas.asm ../build/sprites_lago.png
	cd tools && $(PYTHON) make_juego.py ../$(A)/lago ../$(A)/lago/juego_datos.asm

graficos: assets assets-lago

disco: build/navidad26_dos.d64
build/navidad26_dos.d64: build/navidad26_dos.prg
	$(C1541) -format "navidad 26,26" d64 $@ -write $< "navidad26"

zip: dos disco
	$(PYTHON) tools/make_zip.py

run: build/navidad26_dos.prg
	$(VICE) -autostart $<

# versiones de una sola escena, si estan en esta carpeta
-include otras.mk

.PHONY: all assets assets-lago graficos dos disco zip run
