# ELMINAGE ORIGINAL (PSP, EUR PSN) — MEMORIA TÉCNICA

Estado: fase de análisis (29/12/2026). Nada traducido. Traducción EN -> ES (España).
Leyenda: [V] verificado · [P] provisional · [?] pendiente de comprobar.

## Origen
- [V] `Elminage_Original_EUR_PSN_PSP-PLAYASiA.7z` -> ISO de 387.514.368 B (+ Replayers.url). Texto original en INGLÉS (versión europea).
- [V] ISO extraída con pycdlib (py7zr para el 7z). Árbol: PSP_GAME/{ICON0,PIC1,PARAM.SFO,SND0.AT3}, SYSDIR/{EBOOT.BIN,BOOT.BIN,OPNSSMP.BIN,UPDATE/}, USRDIR/{3DPARTS,ANIME,BTL,ETC,PARTS,SCP}.BIN (+ cada uno con su `X_.BIN`), GAME.CFG, MOVIE/{OP_01,OP_02,ED_01}.pmf, SND/EL2BGM_01..42.at3.
- [V] Mismo motor (Starfish, contenedor "Mps2", GAME.CFG con DATAPATH) que Elminage Gothic PSP: ver sección Herencia.

## Contenedores Mps2 (USRDIR/*.BIN)
- [V] Cabecera: "Mps2", u32 nº de entradas (@4), u32 desconocido (@0x10), tabla de 24 B/entrada desde 0x18 (u32 offset, u32 tamaño, 16 B nombre) cifrada con XOR dependiente de la posición. Entradas: SCP 19, ETC 56, BTL 199, PARTS 1, 3DPARTS 612, ANIME 2705.
- [V] Los datos no están cifrados: el texto está en claro dentro de cada .BIN.
- [V] `X_.BIN` mide exactamente 2 B × nº de entradas (SCP_ 38, ETC_ 112, BTL_ 398, PARTS_ 2, 3DPARTS_ 1224, ANIME_ 5408): un u16 por entrada, con aspecto aleatorio. Función desconocida [?] (¿clave/semilla/checksum por fichero?).
- [P] Clave de la tabla: tamaño de la entrada 0 de PARTS = 0x5B000 -> clave de ese campo 2e 60 66 b3. Aplicada a las demás entradas 0 da tamaños plausibles (SCP 0x29FA4, ETC 0x41AC4), pero el siguiente offset no coincide con inicio de fichero: sin descifrar aún la tabla completa. No hace falta si se edita en el sitio.
- [V] Anomalía: en ETC.BIN hay bytes sueltos alterados dentro de textos ingleses ("Tr\xDBining", "Jes\xDBbella", "ene\xD1ies", "Def\xD9nse", "Co\xC3tinuou\xDF"; también ids "\x8C0"). SCP.BIN no los muestra (0 casos con la misma búsqueda). [?] No se sabe si el motor los corrige al cargar, ni si es ruido real del dump. Comprobar en RAM (volcado) antes de traducir ETC.
- [V] Espacio libre (zonas de ceros ≥256 B): SCP 21 KB (máx 2.006 B), ETC 685 KB (máx 78.848), BTL 381 KB, ANIME 15,5 MB, 3DPARTS 1,0 MB, PARTS 3,5 KB. Ojo: son huecos entre ficheros/relleno, no todos son seguros para crecer sin la tabla (ver arriba).
- [V] ISO sin límite de tamaño conocido para este proyecto (ahora 369,6 MiB). iso_replace.py exige mismo tamaño; para crecer hay que reconstruir la ISO (pycdlib, como en Unchained Blades).

## SCP.BIN (guiones) — texto en claro, ASCII 1 byte
- [V] 19 entradas; la 1ª (0x800) es un sub-archivo con u32 + tabla de 19 B `[0x93][offset u32][tamaño u32][nombre 10 B "01001.bin\0"]` (igual que Gothic).
- [V] Códigos en el texto: `1B 00` fin de cadena/hablante, `1B 01` fin de mensaje/pausa, `1B 0D` salto de línea, otros: 1B04 1B0B 1B0A 1B0F 1B0E 1B2A 1B29 1B28 1B0C 1B02 1B1F... (frecuencias medidas; significado sin confirmar).
- [V] Marcas de este juego (distintas a Gothic, que usa 8A/8B): `F1 <nombre> 1B 00` = hablante; `EA <texto> 1B 01` (o `1B 0D` en medio) = mensaje; otros marcadores previos al texto: C5, 04, 7F, 00, 0D… (ejemplo "Enemy encounter!", "Touch it?"). Muchos mensajes no llevan marca fija (p. ej. "Something is left behind.", "...acquired.").
- [V] Volumen aproximado: ~10.900 mensajes con marca EA (~267.000 caracteres); 92 hablantes distintos (Fendel 1159, Azaboth 915, Makakuri 671, Roo 488, Yoroa 488, Karma 366, Clown Doll 280, "????" 1586…).
- [V] `scp_extract.py` (propio): 22.972 segmentos (racha de ASCII y códigos 1Bxx que acaba en 1B00/1B01), solo 1.389 textos únicos (147.940 caracteres): hay mucha repetición (97 textos aparecen 61 veces), así que se traduce por texto único y se aplica a todas las apariciones (merge_unicos).
- [P] Saltos/longitudes dentro de los guiones: en Gothic hay que respetar tabla de eventos (id u16, offset u16) y bloques con longitud; aquí no analizado. Plan inicial: edición en el sitio (texto ≤ original, relleno con espacios), como en Gothic (elminage_text.py).

## ETC.BIN (tablas CSV) — inglés + restos Shift-JIS
- [V] Hojas CSV de los desarrolladores en claro, mezcla de campos japoneses (cp932) y ingleses (p. ej. lista de BGM "Main Theme, Town1, Tavern, Shop…", misiones "Testing the Adventurers", "The Ring of Creation", diálogos en bloques de 29 col. con relleno de espacios o U+3000 `81 40`).
- [V] Contiene también texturas: 256x256 RGBA8888 (@0x830, @0x158030 = fuente de depuración ASCII "dbgfont.tga"), 480x272 (@0x58030, @0xD8030), 512x256 f5 (@0x3AF480).
- [?] Qué campos japoneses usa realmente el juego (en Gothic: volcado de RAM).

## BTL.BIN / PARTS.BIN / 3DPARTS.BIN
- [V] BTL: 199 entradas, 752 bloques GIM (64x64 f4…), datos de combate (floats), 374 cabeceras "MIG.00.1PSP"; texto ASCII escaso. 3DPARTS: 371 bloques GIM (128x128 f4…). PARTS: 1 entrada, sin GIM ni texto.
- [?] Texto en BTL/3DPARTS no analizado.

## ANIME.BIN — texturas
- [V] `gimraw_extract.py` (Gothic) funciona sin cambios: 2.558 imágenes (698 de 176x176, 682 de 48x48, 124 de 480x272, 31 de 480x512…). Formato idéntico: bloque id 4 imagen / id 5 paleta, píxeles en bloque+0x50, f4=I4, f5=I8, orden 1 = swizzle 16x8.
- [V] Hojas de interfaz con texto inglés en imagen, p. ej. @0x365C80 (512x512 f5): GAME START, FACE LOAD, DATA INSTALL, botones Character/Identification (sic: "Idenfitication" en varios), Change Party Order, Talk, Back, World Map, Magic, Item, Servant's bag, Divide GP, Gather GP, Equipment, Use/Give/Drop Item; etiquetas de estadísticas (Lv HP EP Str Int Pty Vit Agi Luc, Hit Accuracy, Resist, Attack Rate, Double-Strike, Breath, Weapon/Armor Broken, Status Recovery Rate…). Otras hojas similares junto a ella (0x3A6480, 0x3E6C80, 0x427480, 0x467C80…). Por traducir (texto de las texturas entra en el alcance: todo lo que quepa).
- [V] Atlas de fondos 480x512 f4 (@0xE50C0…) y mazmorras sin texto aparente.
- [V] PRUEBA EN PPSSPP v2.0.2 (juego NPEH00155): (1) ISO con EBOOT descifrado (ELF plano rellenado con ceros a 3.918.208 B, sustituido con iso_replace.py) ARRANCA y funciona. (2) Con la fuente @0x7338C0 puesta a cero el texto del sistema ("Memory Stick has no save data. Start a new game.") se sigue viendo: NO es la fuente de ese texto. (3) Con @0x7CB0C0 a cero desaparece todo el texto salvo el glifo "TM": **la fuente ASCII principal es @0x7CB0C0 (GIM 256x256 f4, orden 1 = swizzle)**; "TM" sale de otra fuente (páginas SJIS). @0x7338C0 sirve para otras pantallas (por determinar).
- [V] Fuentes ASCII (bloques GIM de ANIME.BIN, 4bpp): @0x7338C0 256x256 f4 (ASCII 0x20–0x7E + zona 0x7F–0xA0 de relleno "@" + katakana medio ancho 0xA1–0xDF, 25 glifos/fila, celdas de 10x16) y @0x7CB0C0 256x256 f4 (ASCII más pequeño, sin katakana). [?] Cuál usa cada pantalla: confirmar en PPSSPP. La fuente de depuración de 8 px está en ETC+0x158030.
- [P] Acentos (áéíóúñ¡¿): replicar Gothic, dibujando sobre los glifos katakana medio ancho 0xA6–0xB4 de la fuente de 0x7338C0 (font_accents.py adaptado a ese bloque GIM, no al offset crudo de Gothic). Alternativas heredadas: mapeo de caracteres (UB, fontm.py) y ancho/avance por parche de código (W3, codepatch.py).

- [V] Inventario OCR (tesseract) de las 2.558 imágenes: solo ~48 contienen texto; hojas de interfaz en inglés en ANIME.BIN: 0x365C80 (menús/estadísticas), 0x3A6480, 0x3E6C80 (equipo/objetos), 0x427480 (laboratorio/alquimia, "Donate"), 0x467C80 (tiendas/PNJ), 0x4A8480 (templo: "Adventure record", "Rest", "Recover"), 0x4E8C80 (combate: Attack, Surprise, Magic, Tarot, Skill), 0x529480 (sonido/importar/exportar), 0x569C80 (EVENT LIST, ITEM LIST, TOPICS, Save), 0x610C80 (Left/Middle/Right person), 0x651480 (Painted Gallery, Recorded History, Inner Door, Chat), 0x6D2480 y 0x6F2C80 (leyenda del mapa, estadísticas), 0x7D7480 ("Loading"), 0x8EC480 ("ORIGINAL"), 0x9DC480 (aviso legal / TERM DISCLAIMER, texto largo). Las hojas 0x7450C0–0x7B88C0 (256x512 f4) y 0x73C0C0 son páginas de la fuente japonesa/kanji, no UI. Lista completa: proj/ocr_anime.txt.
- [V] Herramienta propia scp_unicos.py: `unicos` (1.389 textos únicos) y `apply` (aplica por texto único en el sitio, rellena con espacios antes de los códigos finales, lista los que no caben). Prueba de identidad: reescribir el original da un SCP.BIN idéntico byte a byte.

## EBOOT
- [V] SYSDIR/EBOOT.BIN = ~PSP cifrado (3.918.208 B). Descifrado con `pspdecrypt` (compilado de github.com/John-K/pspdecrypt; autorizado por el usuario): ELF PRX de 3.917.869 B ("Decryption successful for tag D91613F0 type 2"), idéntico en tamaño a `SYSDIR/BOOT.BIN` (que está a ceros, marcador de posición). Copia de trabajo: EBOOT_dec.bin.
- [V] Segmentos: LOAD 0 (0xC0, 3.471.316 B, RWX), LOAD 1 (bss, 4.151.696 B en memoria), reubicaciones PRX (tipo 0x700000A0). Relleno de ceros ≥64 B: 78 KB en 165 zonas (máx 5.337 B).
- [V] Textos ingleses NUL-terminados: ~2.200 cadenas entre 0xF0000 y 0x131000 (sistema, combate, subida de nivel, hechizos "Spell Resist -Ma", "Double Damage -Chi", "Attack Attrib. -Fir", "%s leveled up!", "The whole party was annihilated."), más ~270 en 0x140000–0x150000 ("Select an item to use."). Lista en `eboot_strings.tsv` (offset, espacio máximo hasta el siguiente dato, original). Hay cadenas de depuración/fatal error mezcladas: no traducir.
- [V] El ELF contiene PNG incrustados (marcas "tEXtSoftware" desde 0x145EC5): imágenes con posible texto, por revisar.
- [?] Hacer crecer cadenas exige reubicar y parchear reubicaciones PRX (lui/addiu); alternativa: abreviar. Pendiente estudiar.
- [V] PPSSPP acepta el ELF plano en lugar del EBOOT cifrado. En consola real, solo con CFW (sin probar).

## Herencia: herramientas revisadas
- Elminage Gothic (psp/):
  - [V] Reutilizable sin cambios: gimraw_extract.py, gimraw_lib.py (imágenes ANIME), iso_replace.py (mismo tamaño).
  - [P] Adaptar: elminage_text.py (PAT usa 8A/8B y cp932; aquí F1/EA y ASCII), merge_unicos.py (flujo por textos únicos), etc_csv_text.py (extraía japonés; ahora el origen es inglés), ui_relabel.py/ui_view.py/ui_rows.py (redibujo de botones; offsets de hojas distintos), eboot_text.py/eboot_inline.py (requieren EBOOT descifrado), font_accents.py (offset de fuente distinto).
  - [P] Dependen del emulador headless/depurador (ppsspp_ctl.py, ram_dump.py, tex_find.py, tex_dump.py): el PPSSPP del usuario es GUI v2.0.2; el parche de texlog.txt no existe allí.
  - No necesarias: lzss.py, brute*.c, glyph_search*.c, scp_rest/scp_wrap (a revisar cuando se traduzca SCP).
- Wizardry III (herramientas/): [P] codepatch.py/mips.py (parche MIPS del avance de caracteres con ELF plano; requiere capstone), fontpatch*.py (celdas libres de la fuente), enc_fit (quitar acentos si no caben) y los procedimientos del anexo (probar con nombre de ISO nuevo cada vez, ISO a F:\Retro Games\Psp vía device_commit_files). No aplicables: SCB, TM2, umddata.bin, toc.json.
- Unchained Blades (ub_tools/): [P] fontm.py (mapeo de acentos a símbolos ASCII en la fuente: á→@ é→# …; nunca escribir esos símbolos literales), textool.py/gimr.py/texdb.py/lab.py (redibujo de texturas, hojas de contacto), isopatch.py (ISO que crece), ocrhit.py (OCR de texturas con tesseract). No aplicables: cpk*.py/kbd.py (CPK).
- Técnica de contadores/concordancia, "Traducción: Glutenkill" en la pantalla de título: aplicar.

## Pendiente (orden sugerido)
1. Medir la geometría de la fuente @0x7CB0C0 (celdas, ancho/avance) y dibujar acentos; decidir si encoger. Comprobar si @0x7338C0 la usan diálogos/menús.
2. (Hecho) El ELF plano arranca en PPSSPP.
3. Decidir si los bytes alterados de ETC.BIN son reales (volcado de RAM).
4. Extraer SCP.BIN completo (adaptando PAT) y medir cuántos mensajes ya no caben en español.
5. Inventario de texturas con texto inglés (OCR) y de cadenas del EBOOT.

## Estado final (v9) — verificado
- [V] SCP.BIN: 1.389 textos únicos, 100% traducidos. Acentos en celdas 0xA6–0xB4 (font_acc.py). Sin ª/º.
- [V] ETC.BIN: 1.594 campos traducidos en sitio, relleno con espacios al tamaño original.
- [V] EBOOT: descifrado con pspdecrypt, relleno a 3.918.208 B; 929 cadenas aplicadas con eb_apply.py (límite = espacio hasta el siguiente dato; se comprueban especificadores printf). Quedan sin traducir solo cadenas de depuración/sistema, nombres internos de Tarot y géneros ID3.
- [V] Texturas ANIME.BIN (GIM 256 col, paleta con alfa): ui_relabel2/3.py (botones), title_logo.py (título), tx_relabel.py (atlas de texto sobre transparente; modo "grey" para la leyenda del mapa; FW= para fuente fina). Cadena completa: build_anime.sh → ANIME_t12.bin.
- [V] BTL.BIN, 3DPARTS.BIN, PARTS.BIN: sin texto traducible.
- [V] Probado en PPSSPP: arranque, título, mensaje de Memory Stick, menú de ciudad, tutorial y Bar de Marcia en español.
- [?] Sin verificar en juego: posada, tienda, templo, pantalla de estado, combate, mazmorra. Hoja 0x6F2C80 solo parcial (estados y efectos). Añadido en v10: Vend./Comp., Icono cara/Cargar cara, abreviaturas de tipo de monstruo (texto girado, opción "v" de tx_relabel.py) y aviso legal (hoja 0x9DC480, env BG=0 FONTFILE=DejaVuSansMono). Sin traducir: nombres Ildorah/Ashtare.
- Entrega: iso_replace.py (mismo tamaño, en sitio) sobre ANIME.BIN, SCP.BIN, ETC.BIN y SYSDIR/EBOOT.BIN.

## Actualización (v20)
- **Verificado en emulador (PPSSPP 2.0.2):** menú de ciudad, posada, estado de personaje, opciones, mapa mundial, páginas de Cargar sonido.
- **Decisiones nuevas:** "Taberna Marcia" (antes "Bar de Marcia"); trampas: Derrumbe, Agujas Veneno, Gas Veneno, Bomba, Mal Cobra, Ojo Demon., Castigo Clérigo, Mímico, Teletransporte; "No muerto" abreviado NoM (provisional); abreviaturas verticales de la hoja de estado (Qui, NoM, Ele, Ins, Ani, Mít, Fan, Dem, Dra, Gue, Mag, Clé, Lad, Bes) son suposiciones provisionales.
- **Herramientas nuevas:** `helppage.py` (páginas de ayuda a pantalla completa), `scp2_apply.py` (textos SCP omitidos, búsqueda exacta por bytes con relleno), `ui_relabel3.py` con `BGNPY=1` y fondos limpios `clean*.npy`, `tx_relabel.py` con `HMAX`, `ALPHAMIN`, `FONTFILE`.
- **Pendiente / no traducido:** subtítulos del vídeo de introducción (MOVIE); fila "Save" de la lista de grupos (probablemente dato de la partida guardada antigua); ayuda inglesa "Select a character to check." de la posada (origen no localizado); etiquetas japonesas sobrantes de la hoja 0x7D7480 (sin uso aparente).
