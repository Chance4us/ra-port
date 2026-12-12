#!/usr/bin/env python3
"""
Helper script to assemble BASE_MISSIONS.PKT and MISSIONS_FR.PKT
from user-supplied original Red Alert / Counterstrike / Aftermath PKT files.
"""
import os
import sys

ASSET_DIRS = [
    "build-linux/assets/redalert/allies",
    "build-linux/assets/redalert/soviet",
]

def main():
    for d in ASSET_DIRS:
        if not os.path.isdir(d):
            continue
        print(f"Checking asset directory: {d}")
        for req in ("MISSION.INI", "MISSION.GER", "MISSION.FRE", "BASE_MISSIONS.PKT", "MISSIONS_FR.PKT"):
            p = os.path.join(d, req)
            if not os.path.isfile(p) and req == "MISSION.INI":
                p = os.path.join(d, "INSTALL", req)
            status = "OK" if os.path.isfile(p) else "MISSING"
            print(f"  [{status}] {req}")

if __name__ == "__main__":
    main()
