#!/usr/bin/env python3
import os, sys, re, glob, struct, subprocess

def ra_crc(name):
    name = name.upper()
    while len(name) % 4:
        name += "\x00"
    crc = 0
    for i in range(0, len(name), 4):
        v = struct.unpack("<I", name[i:i+4].encode("ascii"))[0]
        crc = (((crc << 1) | (crc >> 31)) + v) & 0xFFFFFFFF
    return crc

def build_name_lookup(repo_root):
    lookup = {}
    exts = [
        ".BAR", ".DES", ".JUN", ".WIN", ".TEM", ".SNO", ".INT", ".CAV",
        ".PAL", ".SHP", ".INI", ".CPS", ".WSA", ".AUD", ".FNT", ".VQA"
    ]
    specials = [
        "BARREN.PAL",
    "CONQUER.MIX", "REDALERT.MIX", "HIRES.MIX", "LORES.MIX", "LOCAL.MIX",
    "GENERAL.MIX", "TEMPERAT.MIX", "SNOW.MIX", "INTERIOR.MIX", "DESERT.MIX",
    "SCORES.MIX", "SOUNDS.MIX", "SPEECH.MIX", "MOVIES1.MIX", "MOVIES2.MIX",
    "ALLIES.MIX", "RUSSIAN.MIX", "TRANSIT.MIX",
 "DESERT.PAL", "JUNGLE.PAL", "WINTER.PAL",
        "TEMPERAT.PAL", "SNOW.PAL", "INTERIOR.PAL", "CAVE.PAL",
        "CLEAR1.BAR", "CLEAR1.DES", "CLEAR1.TEM", "CLEAR1.SNO"
    ]
    for sp in specials:
        lookup[ra_crc(sp)] = sp

    stems = set()
    for cpp in glob.glob(os.path.join(repo_root, "CODE", "*DATA.CPP")):
        txt = open(cpp, encoding="latin-1").read()
        for m in re.findall(r'"([A-Z0-9_]{1,8})"', txt):
            stems.add(m.upper())

    
    for prefix, end in [("T", 17), ("TC", 5), ("GOLD", 4), ("GEM", 4), ("V", 18), ("ICE", 5), ("CR", 6), ("SC", 6), ("BIB", 3), ("CORPSE", 3)]:
        for i in range(1, end + 1):
            stems.add(f"{prefix}{i:02d}" if prefix in ("T", "TC", "GOLD", "GEM", "V", "ICE") else f"{prefix}{i}")
    stems.update(["MOVEFLSH", "ELECTRO", "MINE", "HEAR"])

    for st in stems:
        for ext in exts:
            fn = f"{st}{ext}"
            lookup[ra_crc(fn)] = fn
    return lookup

def main():
    if len(sys.argv) < 3:
        print("Verwendung: python3 tools/unpack_mix.py <input.mix> <output_dir>")
        sys.exit(1)

    mix_path = os.path.abspath(sys.argv[1])
    out_dir = os.path.abspath(sys.argv[2])
    repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    ra_bin = os.path.join(repo_root, "build-linux", "redalert_linux")

    env = os.environ.copy()
    env["RA_UNPACK_MIX"] = mix_path
    env["RA_UNPACK_DIR"] = out_dir
    env["SDL_VIDEODRIVER"] = "dummy"
    env["SDL_AUDIODRIVER"] = "dummy"

    res = subprocess.run([ra_bin], cwd=os.path.dirname(ra_bin), env=env, capture_output=True, text=True)
    if res.stdout:
        print(res.stdout.strip())

    lookup = build_name_lookup(repo_root)
    renamed, unknown = 0, 0
    for fn in sorted(os.listdir(out_dir)):
        if fn.startswith("0x") and fn.endswith(".bin"):
            cid = int(fn[:-4], 16)
            if cid in lookup:
                os.replace(os.path.join(out_dir, fn), os.path.join(out_dir, lookup[cid]))
                renamed += 1
            else:
                unknown += 1

    print(f"Entpackt nach {out_dir}: {renamed} Dateien benannt, {unknown} Roh-CRCs behalten.")

if __name__ == "__main__":
    main()
