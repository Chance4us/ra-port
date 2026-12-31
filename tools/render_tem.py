#!/usr/bin/env python3
import os, sys, glob, zlib, struct

def load_palette(pal_path):
    raw = open(pal_path, "rb").read()
    return [(min(255, raw[i*3] * 4), min(255, raw[i*3+1] * 4), min(255, raw[i*3+2] * 4)) for i in range(256)]

def write_rgba_png(path, w, h, rgba):
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    raw = bytearray()
    stride = w * 4
    for y in range(h):
        raw.append(0)
        raw.extend(rgba[y * stride:(y + 1) * stride])
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(raw), 6)) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)

def decode_iconset(blob, pal):
    if len(blob) < 0x28:
        return None
    w, h, cnt, alloc, mw, mh, total_sz, icons_off, pal_off, rem_off, trans_off, cmap_off, map_off = struct.unpack("<hhhhhhiiiiiii", blob[:0x28])
    if w != 24 or h != 24 or cnt <= 0 or icons_off < 0x28 or map_off <= icons_off or map_off > len(blob) or mw <= 0 or mw > 20 or mh <= 0 or mh > 20:
        return None
    real_cnt = (map_off - icons_off) // 576
    if real_cnt <= 0:
        return None
    if mw <= 0 or mh <= 0:
        mw, mh = cnt, 1
    tile_map = blob[map_off:map_off + mw * mh] if (map_off > 0 and map_off + mw * mh <= len(blob)) else bytes(range(min(cnt, mw * mh)))
    img_w, img_h = mw * 24, mh * 24
    rgba = bytearray(img_w * img_h * 4)
    for ty in range(mh):
        for tx in range(mw):
            idx = ty * mw + tx
            if idx >= len(tile_map):
                continue
            sub = tile_map[idx]
            if sub == 255 or sub >= real_cnt:
                continue
            src = icons_off + sub * 576
            for py in range(24):
                for px in range(24):
                    c = blob[src + py * 24 + px]
                    dst = ((ty * 24 + py) * img_w + (tx * 24 + px)) * 4
                    r, g, b = pal[c]
                    rgba[dst:dst+4] = bytes((r, g, b, 255))
    return img_w, img_h, bytes(rgba)

def main():
    if len(sys.argv) < 3:
        print("Verwendung: python3 tools/render_tem.py <entpackter_temperate_ordner> <ausgabe_ordner>")
        sys.exit(1)
    in_dir, out_dir = sys.argv[1], sys.argv[2]
    os.makedirs(out_dir, exist_ok=True)
    pal = load_palette(os.path.join(in_dir, "TEMPERAT.PAL"))
    ok = 0
    for fp in sorted(glob.glob(os.path.join(in_dir, "*.TEM"))):
        res = decode_iconset(open(fp, "rb").read(), pal)
        if res:
            w, h, rgba = res
            name = os.path.splitext(os.path.basename(fp))[0]
            write_rgba_png(os.path.join(out_dir, f"{name}.png"), w, h, rgba)
            ok += 1
    print(f"Fertig: {ok} .TEM-Kacheln als RGBA-PNGs nach {out_dir} gerendert!")

if __name__ == "__main__":
    main()
