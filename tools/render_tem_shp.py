#!/usr/bin/env python3
import os, sys, glob
from render_bar import load_palette, write_rgba_png
from render_shp import decode_shp_frame0

def main():
    if len(sys.argv) < 3:
        print("Verwendung: python3 tools/render_tem_shp.py <temperate_ordner> <ausgabe_ordner>")
        sys.exit(1)
    in_dir, out_dir = sys.argv[1], sys.argv[2]
    os.makedirs(out_dir, exist_ok=True)
    pal = load_palette(os.path.join(in_dir, "TEMPERAT.PAL"))
    count = 0
    for fp in sorted(glob.glob(os.path.join(in_dir, "*"))):
        if not os.path.isfile(fp) or fp.upper().endswith(".PAL"):
            continue
        res = decode_shp_frame0(open(fp, "rb").read(), pal)
        if not res:
            continue
        w, h, rgba = res
        name = os.path.splitext(os.path.basename(fp))[0] + ".png"
        write_rgba_png(os.path.join(out_dir, name), w, h, rgba)
        count += 1
    print(f"Fertig: {count} .TEM-SHP-Sprites als RGBA-PNGs nach {out_dir} gerendert!")

if __name__ == "__main__":
    main()
