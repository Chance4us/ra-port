#!/usr/bin/env python3
import os, sys, struct

def ra_crc(name):
    name = name.upper()
    while len(name) % 4:
        name += "\x00"
    crc = 0
    for i in range(0, len(name), 4):
        v = struct.unpack("<I", name[i:i+4].encode("ascii"))[0]
        crc = (((crc << 1) | (crc >> 31)) + v) & 0xFFFFFFFF
    return crc

def main():
    if len(sys.argv) < 3:
        print("Verwendung: python3 tools/pack_mix.py <input_dir> <output.mix>")
        sys.exit(1)

    in_dir = os.path.abspath(sys.argv[1])
    out_mix = os.path.abspath(sys.argv[2])

    entries = []
    for fn in sorted(os.listdir(in_dir)):
        fp = os.path.join(in_dir, fn)
        if not os.path.isfile(fp):
            continue
        if fn.startswith("0x") and fn.endswith(".bin") and len(fn) == 14:
            cid = int(fn[:-4], 16)
        else:
            cid = ra_crc(fn)
        with open(fp, "rb") as f:
            entries.append((cid, f.read()))

    entries.sort(key=lambda x: struct.unpack("<i", struct.pack("<I", x[0]))[0])
    body, idx = bytearray(), bytearray()
    for cid, blob in entries:
        idx.extend(struct.pack("<III", cid, len(body), len(blob)))
        body.extend(blob)

    mix_bytes = struct.pack("<IHI", 0, len(entries), len(body)) + idx + body
    with open(out_mix, "wb") as f:
        f.write(mix_bytes)

    print(f"Gepackt: {len(entries)} Dateien -> {out_mix} ({len(mix_bytes)/1024:.1f} KB)")

if __name__ == "__main__":
    main()
