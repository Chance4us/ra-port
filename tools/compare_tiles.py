#!/usr/bin/env python3
import os, sys, glob, zlib, struct

GLYPHS = {
    "A":(14,17,17,31,17,17,17),"B":(30,17,17,30,17,17,30),"C":(14,17,16,16,16,17,14),
    "D":(28,18,17,17,17,18,28),"E":(31,16,16,30,16,16,31),"F":(31,16,16,30,16,16,16),
    "G":(14,17,16,23,17,17,15),"H":(17,17,17,31,17,17,17),"I":(31,4,4,4,4,4,31),
    "J":(7,2,2,2,18,18,12),"K":(17,18,20,24,20,18,17),"L":(16,16,16,16,16,16,31),
    "M":(17,27,21,21,17,17,17),"N":(17,25,21,19,17,17,17),"O":(14,17,17,17,17,17,14),
    "P":(30,17,17,30,16,16,16),"Q":(14,17,17,17,21,18,13),"R":(30,17,17,30,20,18,17),
    "S":(15,16,16,14,1,1,30),"T":(31,4,4,4,4,4,4),"U":(17,17,17,17,17,17,14),
    "V":(17,17,17,17,17,10,4),"W":(17,17,17,21,21,27,17),"X":(17,17,10,4,10,17,17),
    "Y":(17,17,10,4,4,4,4),"Z":(31,1,2,4,8,16,31),"0":(14,19,21,21,25,17,14),
    "1":(4,12,4,4,4,4,14),"2":(14,17,1,6,8,16,31),"3":(30,1,1,14,1,1,30),
    "4":(2,6,10,18,31,2,2),"5":(31,16,30,1,1,17,14),"6":(14,16,16,30,17,17,14),
    "7":(31,1,2,4,8,8,8),"8":(14,17,17,14,17,17,14),"9":(14,17,17,15,1,1,14),
    "_":(0,0,0,0,0,0,31),"-":(0,0,0,31,0,0,0),"[":(14,8,8,8,8,8,14),"]":(14,2,2,2,2,2,14),
}

def read_png(path):
    data = open(path, "rb").read()
    pos, w, h, ct, idat = 8, 0, 0, 6, bytearray()
    while pos < len(data):
        ln, tag = struct.unpack(">I4s", data[pos:pos+8]); chunk = data[pos+8:pos+8+ln]; pos += 12 + ln
        if tag == b"IHDR": w, h, _, ct, _, _, _ = struct.unpack(">IIBBBBB", chunk)
        elif tag == b"IDAT": idat.extend(chunk)
    bpp = 4 if ct == 6 else 3
    raw = zlib.decompress(bytes(idat)); stride = w * bpp; recon = bytearray(h * stride); p = 0
    for y in range(h):
        ft = raw[p]; p += 1; row = bytearray(raw[p:p+stride]); p += stride
        prev = recon[(y-1)*stride:y*stride] if y > 0 else bytes(stride)
        for i in range(stride):
            a = row[i - bpp] if i >= bpp else 0; b = prev[i]; c = prev[i - bpp] if i >= bpp else 0
            if ft == 1: row[i] = (row[i] + a) & 0xFF
            elif ft == 2: row[i] = (row[i] + b) & 0xFF
            elif ft == 3: row[i] = (row[i] + ((a + b) >> 1)) & 0xFF
            elif ft == 4:
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                row[i] = (row[i] + (a if (pa <= pb and pa <= pc) else (b if pb <= pc else c))) & 0xFF
        recon[y*stride:(y+1)*stride] = row
    if bpp == 4: return w, h, bytes(recon)
    out = bytearray(w * h * 4)
    for i in range(w * h): out[i*4:i*4+3] = recon[i*3:i*3+3]; out[i*4+3] = 255
    return w, h, bytes(out)

def write_png(path, w, h, rgba):
    def chunk(tag, d): return struct.pack(">I", len(d)) + tag + d + struct.pack(">I", zlib.crc32(tag + d) & 0xFFFFFFFF)
    raw = bytearray()
    for y in range(h): raw.append(0); raw.extend(rgba[y*w*4:(y+1)*w*4])
    open(path, "wb").write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(bytes(raw), 6)) + chunk(b"IEND", b""))

def draw_text(canvas, cw, x, y, text, scale=2, color=(235, 235, 235, 255)):
    cx = x
    for ch in text.upper():
        g = GLYPHS.get(ch)
        if g:
            for gy, bits in enumerate(g):
                for gx in range(5):
                    if (bits >> (4 - gx)) & 1:
                        for sy in range(scale):
                            for sx in range(scale):
                                p = ((y + gy * scale + sy) * cw + (cx + gx * scale + sx)) * 4
                                canvas[p:p+4] = bytes(color)
        cx += 6 * scale

def blit_scaled(canvas, cw, dx, dy, src, sw, sh, scale=2):
    for y in range(sh):
        for x in range(sw):
            sp = (y * sw + x) * 4; r, g, b, a = src[sp:sp+4]
            if a == 0: continue
            for sy in range(scale):
                for sx in range(scale):
                    dp = ((dy + y * scale + sy) * cw + (dx + x * scale + sx)) * 4
                    canvas[dp:dp+4] = bytes((r, g, b, 255))

def draw_rect(canvas, cw, x, y, w, h, color):
    for ix in range(x, x + w):
        for iy in (y, y + h - 1): canvas[(iy*cw+ix)*4:(iy*cw+ix)*4+4] = bytes(color)
    for iy in range(y, y + h):
        for ix in (x, x + w - 1): canvas[(iy*cw+ix)*4:(iy*cw+ix)*4+4] = bytes(color)

def main():
    if len(sys.argv) < 4:
        print("Verwendung: python3 tools/compare_tiles.py <ordner_links> <ordner_rechts> <ausgabe.png> [scale=2] [cols=4]")
        sys.exit(1)
    dir_a, dir_b, out_png = sys.argv[1], sys.argv[2], sys.argv[3]
    scale = int(sys.argv[4]) if len(sys.argv) >= 5 else 2
    cols = int(sys.argv[5]) if len(sys.argv) >= 6 else 4
    names = sorted({os.path.basename(p) for p in glob.glob(os.path.join(dir_a, "*.png")) + glob.glob(os.path.join(dir_b, "*.png"))})
    items = []
    for fn in names:
        pa, pb = os.path.join(dir_a, fn), os.path.join(dir_b, fn)
        ia = read_png(pa) if os.path.exists(pa) else None
        ib = read_png(pb) if os.path.exists(pb) else None
        wa, ha = (ia[0]*scale, ia[1]*scale) if ia else (48*scale, 48*scale)
        wb, hb = (ib[0]*scale, ib[1]*scale) if ib else (48*scale, 48*scale)
        items.append((fn, ia, ib, wa, ha, wb, hb))
    cell_w = max(wa + wb + 48 for _, _, _, wa, _, wb, _ in items)
    rows = [items[i:i+cols] for i in range(0, len(items), cols)]
    row_heights = [max(max(it[4], it[6]) for it in r) + 34 for r in rows]
    max_w, total_h = cols * cell_w + 20, sum(row_heights) + 20
    canvas = bytearray([26, 28, 32, 255] * (max_w * total_h)); cy = 12
    for r, rh in zip(rows, row_heights):
        for ci, (fn, ia, ib, wa, ha, wb, hb) in enumerate(r):
            cx = 16 + ci * cell_w
            lbl = os.path.splitext(fn)[0] + (" [FEHLT]" if (not ia or not ib) else "")
            draw_text(canvas, max_w, cx, cy, lbl, 2); oy = cy + 20
            if ia: blit_scaled(canvas, max_w, cx, oy, ia[2], ia[0], ia[1], scale)
            else: draw_rect(canvas, max_w, cx, oy, wa, ha, (220, 60, 60, 255))
            if ib: blit_scaled(canvas, max_w, cx + wa + 16, oy, ib[2], ib[0], ib[1], scale)
            else: draw_rect(canvas, max_w, cx + wa + 16, oy, wb, hb, (220, 60, 60, 255))
        cy += rh
    write_png(out_png, max_w, total_h, bytes(canvas))
    print(f"Fertig: {len(items)} Kachelpaare ({max_w}x{total_h} px, 200% Zoom) nach {out_png} montiert!")

if __name__ == "__main__":
    main()
