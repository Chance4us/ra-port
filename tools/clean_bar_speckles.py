#!/usr/bin/env python3
import os, sys, glob, struct
from collections import Counter

BAD_INDICES = {15, 79, 112, 113, 128, 129, 130, 228, 255}

def clean_iconset(blob):
    if len(blob) < 0x28:
        return blob, 0
    w, h, cnt, alloc, mw, mh, total_sz, icons_off = struct.unpack("<hhhhhhii", blob[:0x14])
    if w != 24 or h != 24 or cnt <= 0 or icons_off < 0x28 or icons_off + 576 * cnt > len(blob):
        return blob, 0

    out = bytearray(blob)
    fixed = 0
    for s in range(cnt):
        base = icons_off + s * 576
        tile = out[base:base + 576]
        if not any(b in BAD_INDICES for b in tile):
            continue
        valid_tile = [b for b in tile if b not in BAD_INDICES and b != 0]
        fallback = Counter(valid_tile).most_common(1)[0][0] if valid_tile else 20

        for py in range(24):
            for px in range(24):
                idx = base + py * 24 + px
                if out[idx] not in BAD_INDICES:
                    continue
                neighbors = []
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        ny, nx = py + dy, px + dx
                        if 0 <= ny < 24 and 0 <= nx < 24:
                            v = tile[ny * 24 + nx]
                            if v not in BAD_INDICES and v != 0:
                                neighbors.append(v)
                out[idx] = Counter(neighbors).most_common(1)[0][0] if neighbors else fallback
                fixed += 1
    return bytes(out), fixed

def main():
    if len(sys.argv) < 2:
        print("Verwendung: python3 tools/clean_bar_speckles.py <ordner_mit_bar_dateien>")
        sys.exit(1)
    target_dir = sys.argv[1]
    total_fixed, files_changed = 0, 0
    for fp in sorted(glob.glob(os.path.join(target_dir, "*.BAR"))):
        cleaned, cnt = clean_iconset(open(fp, "rb").read())
        if cnt > 0:
            with open(fp, "wb") as f:
                f.write(cleaned)
            total_fixed += cnt
            files_changed += 1
    print(f"Bereinigt: {total_fixed} weisse Pixel in {files_changed} .BAR-Dateien ersetzt!")

if __name__ == "__main__":
    main()
