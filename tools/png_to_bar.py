#!/usr/bin/env python3
import os, sys, zlib, struct

def load_palette(pal_path):
    raw = open(pal_path, "rb").read()
    return [(min(255, raw[i*3] * 4), min(255, raw[i*3+1] * 4), min(255, raw[i*3+2] * 4)) for i in range(256)]

def read_rgba_png(path):
    data = open(path, "rb").read()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("Keine gueltige PNG-Datei")
    pos, w, h, bit_depth, color_type = 8, 0, 0, 8, 6
    idat = bytearray()
    while pos < len(data):
        ln, tag = struct.unpack(">I4s", data[pos:pos+8])
        chunk = data[pos+8:pos+8+ln]
        pos += 12 + ln
        if tag == b"IHDR":
            w, h, bit_depth, color_type, _, _, _ = struct.unpack(">IIBBBBB", chunk)
        elif tag == b"IDAT":
            idat.extend(chunk)
        elif tag == b"IEND":
            break
    if bit_depth != 8 or color_type not in (2, 6):
        raise ValueError(f"Nur 8-Bit RGB/RGBA PNGs unterstuetzt (got {bit_depth}/{color_type})")
    bpp = 4 if color_type == 6 else 3
    raw = zlib.decompress(bytes(idat))
    stride = w * bpp
    recon = bytearray(h * stride)
    p = 0
    for y in range(h):
        ftype = raw[p]; p += 1
        row = bytearray(raw[p:p+stride]); p += stride
        prev = recon[(y-1)*stride:y*stride] if y > 0 else bytes(stride)
        for i in range(stride):
            a = row[i - bpp] if i >= bpp else 0
            b = prev[i]
            c = prev[i - bpp] if i >= bpp else 0
            if ftype == 1: row[i] = (row[i] + a) & 0xFF
            elif ftype == 2: row[i] = (row[i] + b) & 0xFF
            elif ftype == 3: row[i] = (row[i] + ((a + b) >> 1)) & 0xFF
            elif ftype == 4:
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                row[i] = (row[i] + pr) & 0xFF
        recon[y*stride:(y+1)*stride] = row
    if bpp == 4:
        return w, h, bytes(recon)
    rgba = bytearray(w * h * 4)
    for i in range(w * h):
        rgba[i*4:i*4+3] = recon[i*3:i*3+3]
        rgba[i*4+3] = 255
    return w, h, bytes(rgba)
    return w, h, bytes(rgba)

def lcw_compress_raw(raw):
    out = bytearray()
    pos, n = 0, len(raw)
    while pos < n:
        run_val = raw[pos]
        run_len = 1
        while pos + run_len < n and raw[pos + run_len] == run_val and run_len < 65535:
            run_len += 1
        if run_len >= 4:
            out.append(0xFE)
            out.extend(struct.pack("<HB", run_len, run_val))
            pos += run_len
        else:
            lit = bytearray()
            while pos < n and len(lit) < 63:
                if pos + 3 < n and raw[pos] == raw[pos+1] == raw[pos+2] == raw[pos+3]:
                    break
                lit.append(raw[pos])
                pos += 1
            out.append(0x80 | len(lit))
            out.extend(lit)
    out.append(0x80)
    return bytes(out)

def build_color_matcher(pal, skip_indices):
    cache = {}
    valid = [i for i in range(256) if i not in skip_indices]
    def match(r, g, b):
        key = (r, g, b)
        if key not in cache:
            cache[key] = min(valid, key=lambda j: (r-pal[j][0])**2 + (g-pal[j][1])**2 + (b-pal[j][2])**2)
        return cache[key]
    return match

def update_iconset(blob, img_w, img_h, rgba, match_fn):
    if len(blob) < 0x28:
        return None
    w, h, cnt, alloc, mw, mh, total_sz, icons_off, pal_off, rem_off, trans_off, cmap_off, map_off = struct.unpack("<hhhhhhiiiiiii", blob[:0x28])
    if w != 24 or h != 24 or cnt <= 0 or icons_off < 0x28 or map_off <= icons_off or map_off > len(blob):
        return None
    if mw <= 0 or mh <= 0:
        mw, mh = cnt, 1
    if img_w != mw * 24 or img_h != mh * 24:
        raise ValueError(f"Bildgroesse {img_w}x{img_h} passt nicht zu Template {mw*24}x{mh*24}")
    tile_map = blob[map_off:map_off + mw * mh] if (map_off > 0 and map_off + mw * mh <= len(blob)) else bytes(range(min(cnt, mw * mh)))
    out = bytearray(blob)
    for ty in range(mh):
        for tx in range(mw):
            idx = ty * mw + tx
            if idx >= len(tile_map): continue
            sub = tile_map[idx]
            if sub == 255 or sub >= (map_off - icons_off) // 576: continue
            dst = icons_off + sub * 576
            for py in range(24):
                for px in range(24):
                    p = ((ty * 24 + py) * img_w + (tx * 24 + px)) * 4
                    out[dst + py * 24 + px] = match_fn(rgba[p], rgba[p+1], rgba[p+2])
    return bytes(out)

def update_shp(blob, img_w, img_h, rgba, match_fn, frame_idx=0):
    if len(blob) < 14:
        return None
    frames, _, _, w, h, _, _ = struct.unpack("<HHHHHHH", blob[:14])
    if frames == 0 or frames > 512 or w == 0 or h == 0 or len(blob) < 14 + (frames + 1) * 8:
        return None
    if frame_idx < 0 or frame_idx >= frames:
        raise ValueError(f"Frame {frame_idx} nicht vorhanden (0..{frames-1})")
    if img_w != w or img_h != h:
        raise ValueError(f"Sprite-Groesse {img_w}x{img_h} passt nicht zu SHP {w}x{h}")
    raw_idx = bytearray(w * h)
    for i in range(w * h):
        r, g, b, a = rgba[i*4:i*4+4]
        if a < 64: raw_idx[i] = 0
        elif a < 200: raw_idx[i] = 4
        else: raw_idx[i] = match_fn(r, g, b)
    comp = lcw_compress_raw(bytes(raw_idx))
    entries = []
    for f in range(frames + 1):
        off_u32, ref_u32 = struct.unpack("<II", blob[14 + f*8 : 22 + f*8])
        entries.append([off_u32 & 0x00FFFFFF, (off_u32 >> 24) & 0xFF, ref_u32])
    old_start = entries[frame_idx][0]
    old_end = entries[frame_idx + 1][0]
    delta = len(comp) - (old_end - old_start)
    entries[frame_idx][1] = 0x80
    entries[frame_idx][2] = 0
    for f in range(frame_idx + 1, frames + 1):
        entries[f][0] += delta
    hdr = bytearray(blob[:entries[0][0]])
    for f in range(frames + 1):
        struct.pack_into("<II", hdr, 14 + f*8, (entries[f][0] & 0x00FFFFFF) | (entries[f][1] << 24), entries[f][2])
    struct.pack_into("<H", hdr, 10, max(len(comp), struct.unpack("<H", blob[10:12])[0]))
    return bytes(hdr) + blob[entries[0][0]:old_start] + comp + blob[old_end:]

def main():
    if len(sys.argv) < 3:
        print("Verwendung: python3 tools/png_to_bar.py <bild.png> <ziel_bar_datei_im_arbeitsordner> [frame_index]")
        sys.exit(1)
    png_path, bar_path = sys.argv[1], sys.argv[2]
    frame_idx = int(sys.argv[3]) if len(sys.argv) >= 4 else 0
    work_dir = os.path.dirname(os.path.abspath(bar_path))
    pal = load_palette(os.path.join(work_dir, "BARREN.PAL"))
    img_w, img_h, rgba = read_rgba_png(png_path)
    orig = open(bar_path, "rb").read()
    # Für Terrain-Kacheln weiße UI-Indizes (15, 255) meiden; für SHPs Index 0 (Transparenz) und 4 (Schatten) reservieren
    res = update_iconset(orig, img_w, img_h, rgba, build_color_matcher(pal, {15, 255}))
    if res is None:
        res = update_shp(orig, img_w, img_h, rgba, build_color_matcher(pal, {0, 4, 15, 255}), frame_idx=frame_idx)
    if res is None:
        raise ValueError(f"Unbekanntes Zielformat in {bar_path}")
    with open(bar_path, "wb") as f:
        f.write(res)
    print(f"Aktualisiert: {png_path} -> {bar_path} (Frame {frame_idx})")

if __name__ == "__main__":
    main()
