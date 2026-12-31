#!/usr/bin/env python3
import os, sys

def main():
    if len(sys.argv) < 3:
        print("Verwendung: python3 tools/pal_to_gpl.py <input.pal> <output.gpl> [Palettenname]")
        sys.exit(1)

    pal_path = sys.argv[1]
    gpl_path = sys.argv[2]
    name = sys.argv[3] if len(sys.argv) >= 4 else os.path.splitext(os.path.basename(pal_path))[0]

    raw = open(pal_path, "rb").read()
    if len(raw) < 768:
        raise ValueError("Ungueltige .PAL-Datei (muss 768 Bytes gross sein)")

    os.makedirs(os.path.dirname(os.path.abspath(gpl_path)), exist_ok=True)
    lines = [
        "GIMP Palette",
        f"Name: {name}",
        "Columns: 16",
        "#",
    ]
    for i in range(256):
        r = min(255, raw[i*3] * 4)
        g = min(255, raw[i*3+1] * 4)
        b = min(255, raw[i*3+2] * 4)
        tag = f"Index {i:03d}"
        if i == 0: tag += " (Transparent SHP)"
        elif i == 4: tag += " (Schatten SHP)"
        elif i in (15, 255): tag += " (Weiss UI - meiden)"
        elif 16 <= i <= 31: tag += " (Spielerfarbe)"
        lines.append(f"{r:3d} {g:3d} {b:3d}\t{tag}")

    with open(gpl_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"GIMP-Palette erstellt: {gpl_path}")

if __name__ == "__main__":
    main()
