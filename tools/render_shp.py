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

def lcw_decompress(src, dst_len):
    out = bytearray()
    pos, n = 0, len(src)
    while pos < n and len(out) < dst_len:
        cmd = src[pos]; pos += 1
        if cmd == 0x80:
            break
        elif (cmd & 0x80) == 0:
            cnt = ((cmd >> 4) & 0x07) + 3
            rel = ((cmd & 0x0F) << 8) | src[pos]; pos += 1
            start = len(out) - rel
            for i in range(cnt):
                out.append(out[start + i] if 0 <= start + i < len(out) else 0)
        elif (cmd & 0xC0) == 0x80:
            cnt = cmd & 0x3F
            out.extend(src[pos:pos+cnt]); pos += cnt
        elif cmd == 0xFE:
            cnt = struct.unpack("<H", src[pos:pos+2])[0]; pos += 2
            val = src[pos]; pos += 1
            out.extend(bytes([val]) * cnt)
        elif cmd == 0xFF:
            cnt = struct.unpack("<H", src[pos:pos+2])[0]; pos += 2
            off = struct.unpack("<H", src[pos:pos+2])[0]; pos += 2
            for i in range(cnt):
                out.append(out[off + i] if off + i < len(out) else 0)
        else:
            cnt = (cmd & 0x3F) + 3
            off = struct.unpack("<H", src[pos:pos+2])[0]; pos += 2
            for i in range(cnt):
                out.append(out[off + i] if off + i < len(out) else 0)
    return bytes(out[:dst_len])

def decode_shp_frame0(blob, pal):
    if len(blob) < 14:
        return None
    frames, _, _, w, h, _, _ = struct.unpack("<HHHHHHH", blob[:14])
    if frames == 0 or frames > 512 or w == 0 or h == 0 or w > 512 or h > 512:
        return None
    if len(blob) < 14 + (frames + 1) * 8:
        return None
    off0 = struct.unpack("<I", blob[14:18])[0] & 0x00FFFFFF
    off1 = struct.unpack("<I", blob[22:26])[0] & 0x00FFFFFF
    if off0 >= len(blob) or off1 > len(blob) or off1 <= off0:
        return None
    raw = lcw_decompress(blob[off0:off1], w * h)
    if len(raw) < w * h:
        return None
    rgba = bytearray(w * h * 4)
    for i, c in enumerate(raw):
        if c == 0:
            rgba[i*4:i*4+4] = b"\x00\x00\x00\x00"
        elif c == 4:
            rgba[i*4:i*4+4] = b"\x00\x00\x00\x80"
        else:
            r, g, b = pal[c]
            rgba[i*4:i*4+4] = bytes((r, g, b, 255))
    return w, h, bytes(rgba)

def main():
    if len(sys.argv) < 3:
        print("Verwendung: python3 tools/render_shp.py <entpackter_ordner> <ausgabe_ordner>")
        sys.exit(1)
    in_dir, out_dir = sys.argv[1], sys.argv[2]
    os.makedirs(out_dir, exist_ok=True)
    pal = load_palette(os.path.join(in_dir, "BARREN.PAL"))
    ok = 0
    for fp in sorted(glob.glob(os.path.join(in_dir, "*"))):
        if not os.path.isfile(fp) or fp.upper().endswith(".PAL"):
            continue
        res = decode_shp_frame0(open(fp, "rb").read(), pal)
        if res:
            w, h, rgba = res
            name = os.path.splitext(os.path.basename(fp))[0]
            write_rgba_png(os.path.join(out_dir, f"{name}.png"), w, h, rgba)
            ok += 1
    print(f"Fertig: {ok} .SHP-Sprites als RGBA-PNGs nach {out_dir} gerendert!")

if __name__ == "__main__":
    main()
