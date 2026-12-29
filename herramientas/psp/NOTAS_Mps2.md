# Contenedor "Mps2" (Elminage Gothic PSP, Starfish)

- Cabecera: "Mps2" + u32 nº de entradas (offset 4) + u32 desconocido (offset 0x10).
- Tabla de entradas cifrada desde 0x18, 24 bytes por entrada: u32 offset absoluto, u32 tamaño, 16 bytes de nombre.
- El cifrado es XOR con una clave fija que depende solo de la posición (es la misma en todos los .BIN).
- Clave conocida en los campos de offset (SCP.BIN): se saca de cifrado ^ inicio real del archivo.
  Los inicios reales están alineados a 0x800 y se detectan por los huecos de ceros entre archivos.
- Los datos NO están cifrados: SCP.BIN contiene guiones con texto Shift-JIS en claro.
- Las pruebas de fuerza bruta con generadores LCG habituales (MSVC, glibc...) no dieron resultado.
- Para reconstruir: nuevo_cifrado = cifrado_viejo ^ plano_viejo ^ plano_nuevo (hace falta saber el valor plano exacto).

## Emulador para pruebas (sin pantalla)
- Compilar PPSSPP v1.19.3 (la última pide SDL3): cmake .. -DHEADLESS=ON && make PPSSPPHeadless
- Lanzar: PPSSPPHeadless juego.iso --graphics=software --debugger=45000 --timeout=3000
- Controlar con ppsspp_ctl.py 45000 "resume; press circle 0.3; wait 3; vram captura.png"
  (la captura se saca leyendo la VRAM en 0x04000000 o 0x04088000, formato 8888; el
  comando gpu.buffer.screenshot no funciona en modo sin pantalla). shot2.sh junta dos capturas.
- En juegos japoneses se confirma con círculo.

## Elminage Gothic
- El texto ASCII de un byte se ve bien en los diálogos (letra monoespaciada).

## SCP.BIN por dentro (Elminage Gothic)
- Cada entrada de SCP.BIN es un archivo con: u32 (0x10e20 en el primero) + tabla de entradas de 19 bytes:
  [0x93][offset u32][tamaño u32][nombre 10 bytes "01010.bin\0"], offsets absolutos dentro del archivo.
  Algunos bytes de la tabla salen alterados (0x93->0x42, '.'->0xE1...): sin explicar todavía.
- El texto está en claro (no comprimido). Probados descompresores LZSS: no aplican.
- Guion: cabecera con tabla de eventos (id u16, offset u16) terminada en FFFFFFFF.
  "08 01 00 XX XX" parece salto/llamada a offset absoluto; "0B" fin; "09 08 01 00 LL 00" bloque con longitud.
  Para hacer crecer textos hay que recalcular esos offsets y longitudes (pendiente).
- elminage_text.py: inserta en el sitio; FALLBACK quita tildes hasta tener fuente.
- merge_unicos.py: aplica traducciones por texto único (tr_*.tsv: id<TAB>texto) a todas las apariciones.

## ETC.BIN (Elminage Gothic)
- Son hojas CSV de los desarrolladores en Shift-JIS, en claro: objetos, monstruos, hechizos, habilidades,
  misiones, ayudas, nombres de PNJ... etc_csv_text.py las sustituye campo a campo (relleno con espacios).
- Para saber qué textos usa el juego: volcado de RAM (ram_dump.py) y quedarse con los que aparecen.
- OJO: si se acepta la "instalación de datos" al arrancar, el juego lee ETC.BIN/BTL.BIN... de la copia
  instalada en la tarjeta (SAVEDATA/ULJM06091_02_INST). Hay que borrarla o no instalar.
- Los botones de menú (仲間を呼ぶ, 順番変更...) no son texto: son imágenes.
- Mensajes del sistema y de combate están en el EBOOT (cifrado en el disco).

## EBOOT (PSP en general)
- Para sacar el EBOOT descifrado: PPSSPPHeadless con g_Config.iDumpFileTypes = 7 (en headless/Headless.cpp)
  y crear la carpeta ~/.ppsspp/PSP/SYSTEM/DUMP; se guarda como <ID>_EBOOT.BIN (ELF en claro).
- En Elminage el ELF descifrado mide lo mismo que el cifrado: se puede sustituir en la ISO sin rehacerla.
- eboot_text.py: extrae/inserta cadenas Shift-JIS terminadas en 0, rellenando con ceros.
- Guiones: además de diálogos hay opciones/mensajes "texto 1B00" sueltos (scp2.tsv / tr2_*.tsv).

## Fuente y tildes (hecho)
- La fuente está SIN comprimir en ANIME.BIN. ASCII medio ancho: offset 0x401910, 4bpp swizzled 256x128,
  celdas 10x16, 25 por fila desde 0x20. Kanji en 0x437910...
- font_accents.py dibuja á é í ó ú ñ ¡ ¿ Á É Í Ó Ú Ñ ü sobre katakana medio ancho 0xA6-0xB4.
  elminage_text.enc() ya convierte esos caracteres (todas las herramientas lo usan).
- fix_signos.py: quita ¡¿ en las frases que dejan de caber.
- Para encontrar texturas: PPSSPP parcheado (GPU/Software/SoftGpu.cpp, Execute_Prim) escribe /tmp/texlog.txt
  con cada textura usada; tex_dump.py PUERTO carpeta las vuelca a PNG (des-swizzle).
- eboot_text.py extract_nl: añade cadenas con salto de línea ({N}) con ids 5000+.
## Trampas
- PSP_GAME/INSDIR tiene otra copia de ETC/ANIME/BTL/PARTS/3DPARTS CIFRADA (PGD). La instalación copia esa,
  así que con datos instalados se ve el japonés. Hay que rechazar la instalación.
- Los botones Sí/No de la instalación son del sistema de la PSP (idioma de la consola).
- Muchos menús, botones y algunos mensajes son IMÁGENES (hojas de etiquetas en texturas CLUT8 de ANIME.BIN?).
  Pendiente: localizarlas y redibujarlas en castellano.

## Menús/botones en imagen (ANIME.BIN)
- Imágenes = bloques GIM sin cabecera MIG (id 4 imagen, id 5 paleta). gimraw_extract.py las saca todas a PNG;
  gimraw_lib.py lee/escribe índices (con swizzle).
- OJO: los píxeles empiezan en bloque+0x50 (no +0x40); corregido en gimraw_lib.
- Tabla de recortes de sprites dentro de ANIME.BIN: registros de 7 int32 (tex, x, y, w, h, 0, 0).
  layout_rects.py los saca todos (recortes_anime.tsv); rects_on_sheet.py dibuja los que encajan en una hoja.
  Sirve para hojas de palabras pegadas (laboratorio 1b2c80): cada palabra = un recorte.
- cell_detect.py (celdas por islas opacas) — poco fiable aquí; mejor medir bandas/separadores.
- Hojas de interfaz: offsets b0c80, f1480, 131c80, 1f3480, 233c80, 274480, 2b4c80, 380480, 3c0c80 (botones),
  1b2c80 (laboratorio, palabras) y 2f5480 (opciones/guardado/leyenda del mapa), hechas, 172480 vacía, 33fc80 iconos.
- ui_view.py: vista x2 con las filas de borde inferior numeradas (y.columna).
- ui_relabel.py: config TSV "offset y_borde cols texto" (botones) o "B offset x0 y0 x1 y1 texto c|l" (cajas).
  Borra el japonés, repara el marco superior, limpia huecos y dibuja el texto con colores de la propia paleta.
- Traducciones de botones en elminage_traduccion/ui_tr/hoja_*.tsv (todo.tsv = todas juntas).

## Pantalla de título
- Logo = imagen GIM 480x272 en ANIME.BIN bloque 0x501c80 (fondo transparente).
- logo_text.py borra zonas y escribe texto con contorno (config ui_tr/logo.tsv): subtítulo y "Traducción: Glutenkill".
- Para probar: borrar SAVEDATA/ULJM06091_02_INST y rechazar la instalación (derecha + círculo en el diálogo).

## Revisión de imágenes con texto (hecha)
- ANIME 0x614480: pantalla de aviso legal (免責事項) entera pintada -> traducida (ui_tr/hoja_614480.tsv).
- BTL 0x324480: carta おみくじ de la habilidad Augurio -> 'AUGURIO' (omikuji_card.py). La otra carta (0x327980) son garabatos, se deja.
- 3DPARTS: texturas DP_xxx de relleno (no salen). PARTS.BIN = geometría 3D, sin texto.
- Iconos 48x48 y retratos/monstruos: sin texto. Periódico 'Hanoy News Papers' ya en inglés.
- Logo STAR★FISH y LOADING: marca / inglés, no se tocan.
