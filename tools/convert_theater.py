#!/usr/bin/env python3
import sys, os, re

OUTDOOR_THEATERS = ["TEMPERATE", "SNOW", "DESERT", "WINTER", "JUNGLE", "BARREN"]
INDOOR_THEATERS = ["INTERIOR", "CAVE"]

def convert_map(src_path):
    if not os.path.isfile(src_path):
        print(f"Fehler: Datei '{src_path}' nicht gefunden.")
        sys.exit(1)

    with open(src_path, "rb") as f:
        raw = f.read().decode("latin-1")

    m = re.search(r"^Theater=([A-Za-z]+)\s*$", raw, re.MULTILINE | re.IGNORECASE)
    if not m:
        print("Fehler: Kein 'Theater=...' Eintrag in der Karte gefunden.")
        sys.exit(1)

    src_theater = m.group(1).upper()
    if src_theater in OUTDOOR_THEATERS:
        targets = OUTDOOR_THEATERS
    elif src_theater in INDOOR_THEATERS:
        targets = INDOOR_THEATERS
    else:
        print(f"Unbekanntes Theater: '{src_theater}'")
        sys.exit(1)

    base, ext = os.path.splitext(src_path)
    print(f"Quellkarte: {src_path} (Erkanntes Theater: {src_theater})")

    for target in targets:
        if target == src_theater:
            continue
        out_text = re.sub(
            r"^Theater=[A-Za-z]+(\r?\n)",
            rf"Theater={target}\1",
            raw,
            count=1,
            flags=re.MULTILINE | re.IGNORECASE,
        )
        out_text = re.sub(
            r"^(Name=.*?)(\r?\n)",
            rf"\1 ({target})\2",
            out_text,
            count=1,
            flags=re.MULTILINE,
        )
        out_path = f"{base}_{target}{ext}"
        with open(out_path, "wb") as f:
            f.write(out_text.encode("latin-1"))
        print(f"  -> Erstellt: {out_path}")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Verwendung: python3 tools/convert_theater.py <pfad/zur/karte.mpr>")
        sys.exit(1)
    convert_map(sys.argv[1])
