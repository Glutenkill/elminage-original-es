#!/usr/bin/env python3
"""Sustituye un archivo dentro de una ISO de PSP sin cambiar su tamaño ni su posición.
Uso: iso_replace.py juego.iso /PSP_GAME/USRDIR/SCP.BIN archivo_nuevo salida.iso"""
import sys, shutil, pycdlib
iso_in, path, new, iso_out = sys.argv[1:5]
iso = pycdlib.PyCdlib(); iso.open(iso_in)
rec = iso.get_record(iso_path=path); lba = rec.extent_location(); size = rec.get_data_length(); iso.close()
data = open(new, 'rb').read()
assert len(data) == size, 'el tamaño debe ser igual (%d != %d)' % (len(data), size)
if iso_out != iso_in: shutil.copyfile(iso_in, iso_out)
with open(iso_out, 'r+b') as f: f.seek(lba * 2048); f.write(data)
print('ok', path, 'LBA', lba)
