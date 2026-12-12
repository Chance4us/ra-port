# Red Alert 1 Linux Port – Asset & Language Setup Guide

This repository contains **only open-source engine code** (licensed under GPLv3).  
No copyrighted Westwood / Electronic Arts game files (`.MIX`, `.VQA`, `.AUD`, `.SHP`, or original `.PKT`/`.INI` assets) are included in this repository.

To run the game, place the files from your own legal copy of *Command & Conquer: Red Alert* (plus *Counterstrike* and *Aftermath*) into `build-linux/assets/` (or symlink `assets -> build-linux/assets`).

---

## 1. Required Directory Layout

```text
assets/
├── redalert/
│   ├── allies/
│   │   ├── MAIN.MIX
│   │   ├── INSTALL/
│   │   │   ├── REDALERT.MIX
│   │   │   └── MISSION.INI
│   │   └── (extracted expansion & extra MIX files below)
│   └── soviet/
│       ├── MAIN.MIX
│       ├── INSTALL/
│       │   ├── REDALERT.MIX
│       │   └── MISSION.INI
│       └── (extracted expansion & extra MIX files below)
├── counterstrike/
│   └── MAIN.MIX
└── aftermath/
    └── MAIN.MIX
```

---

## 2. Expansion & Extra `.MIX` Files to Extract / Copy

Linux file lookups are case-sensitive (`UPPERCASE.MIX`). Copy or extract the following archives from your *Counterstrike*, *Aftermath*, and *The Lost Files / Portable* installations into **both** `assets/redalert/allies/` and `assets/redalert/soviet/`:

| File | Source Archive | Purpose |
| :--- | :--- | :--- |
| `EXPAND.MIX` | `counterstrike/MAIN.MIX` | Counterstrike missions & skirmish maps |
| `EXPAND2.MIX` | `aftermath/MAIN.MIX` | Aftermath missions & skirmish maps |
| `HIRES1.MIX` | `aftermath/MAIN.MIX` | High-res Aftermath unit graphics (Chrono Tank, MAD Tank, Mechanic, Shock Trooper, etc.) |
| `LORES1.MIX` | `aftermath/MAIN.MIX` | Low-res Aftermath unit graphics |
| `CS_SCORES.MIX` | `counterstrike/MAIN.MIX` | Counterstrike soundtrack |
| `AM_SCORES.MIX` | `aftermath/MAIN.MIX` | Aftermath soundtrack |
| `AM_SOUNDS.MIX` | `aftermath/MAIN.MIX` | Aftermath unit & weapon sound effects |
| `CS_GENERAL.MIX` | `counterstrike/MAIN.MIX` | Counterstrike mission & briefing data |
| `AM_GENERAL.MIX` | `aftermath/MAIN.MIX` | Aftermath mission & briefing data |
| `MOVIES-TLF.MIX` | *The Lost Files* / *Portable* | Ant campaign intro briefing video (`ANTINTRO.VQA`) |
| `SCORES-EXTRA.MIX` | *Portable* / Remix pack | Extra soundtrack tracks |
| `BARREN.MIX`, `CAVE.MIX`, `DESERT.MIX`, `JUNGLE.MIX`, `WINTER.MIX` | Terrain packs | Additional theater tilesets for custom/skirmish maps |

---

## 3. Multi-Language Support (Deutsch / Français / English)

In the main menu under **Options**, you can switch live between:
* **Deutsch** (`MapLanguage=0`): Uses `BASE_MISSIONS.PKT` + built-in `GerMisStr` dictionary (`CODE/NETDLG.CPP`) and `MISSION.GER`.
* **Français** (`MapLanguage=2`): Uses `MISSIONS_FR.PKT` + `FreMisStr` dictionary (`CODE/NETDLG.CPP`) and `MISSION.FRE`.
* **English** (`MapLanguage=3`): Uses `BASE_MISSIONS.PKT` and original `MISSION.INI`.

To generate the helper packet/briefing files (`BASE_MISSIONS.PKT`, `MISSIONS_FR.PKT`, `MISSION.FRE`) from your own extracted `MISSIONS.PKT` / `CSTRIKE.PKT` / `AFTMATH.PKT`, run:

```bash
python3 tools/setup_multilang_assets.py
```
