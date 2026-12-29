#!/usr/bin/env python3
"""LZSS estilo Okumura (anillo 4096, r inicial 0xFEE, bit de bandera 1=literal, LSB primero,
referencia de 2 bytes: pos = b0 | (b1&0xF0)<<4, long = (b1&0x0F)+3).
Cabecera: u32 tamaño descomprimido. Usado en Elminage Gothic (PSP) SCP.BIN."""
import struct
def decompress(d, fill=0, r0=0xFEE, has_header=True):
    pos = 0; size = None
    if has_header: size = struct.unpack_from('<I', d, 0)[0]; pos = 4
    ring = bytearray([fill]) * 4096; r = r0; out = bytearray(); flags = 0; nb = 0
    while pos < len(d) and (size is None or len(out) < size):
        if nb == 0: flags = d[pos]; pos += 1; nb = 8
        if flags & 1:
            c = d[pos]; pos += 1; out.append(c); ring[r] = c; r = (r + 1) & 0xFFF
        else:
            if pos + 1 >= len(d): break
            b0, b1 = d[pos], d[pos+1]; pos += 2
            p = b0 | ((b1 & 0xF0) << 4); n = (b1 & 0x0F) + 3
            for k in range(n):
                c = ring[(p + k) & 0xFFF]; out.append(c); ring[r] = c; r = (r + 1) & 0xFFF
        flags >>= 1; nb -= 1
    return bytes(out[:size] if size else out)
def compress(data, fill=0, r0=0xFEE):
    """Compresor simple (búsqueda voraz en el anillo). Devuelve con cabecera de tamaño."""
    ring = bytearray([fill]) * 4096; r = r0
    out = bytearray(struct.pack('<I', len(data))); i = 0; n = len(data)
    # índice de posiciones por pares de bytes para acelerar
    from collections import defaultdict
    while i < n:
        flagpos = len(out); out.append(0); flags = 0
        for bit in range(8):
            if i >= n: break
            best_len = 0; best_p = 0
            maxl = min(18, n - i)
            if maxl >= 3:
                # buscar en el anillo (simulando escritura progresiva)
                first = data[i]
                for back in range(1, 4096 - 18):
                    p = (r - back) & 0xFFF
                    if ring[p] != first: continue
                    l = 0
                    while l < maxl:
                        src = (p + l) & 0xFFF
                        # si la copia solapa lo que se va escribiendo
                        c = data[i + (src - r) % 4096] if ((src - r) & 0xFFF) < l else ring[src]
                        if c != data[i + l]: break
                        l += 1
                    if l > best_len:
                        best_len = l; best_p = p
                        if l == maxl: break
            if best_len >= 3:
                out += bytes([best_p & 0xFF, ((best_p >> 4) & 0xF0) | (best_len - 3)])
                for k in range(best_len): ring[r] = data[i + k]; r = (r + 1) & 0xFFF
                i += best_len
            else:
                flags |= 1 << bit; out.append(data[i]); ring[r] = data[i]; r = (r + 1) & 0xFFF; i += 1
        out[flagpos] = flags
    return bytes(out)
