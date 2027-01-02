# Red Alert `.MIX` & Theater-Modding-Werkzeuge

Diese Skripte dienen dazu, Red-Alert-`.MIX`-Archive (z. B. `BARREN.MIX`) zu entpacken, Grafiken zu prüfen, zu vergleichen oder zu bereinigen und anschließend wieder als spielbare `.MIX`-Datei oder als binären Delta-Patch bereitzustellen.

---

## Übersicht der Skripte

| Skript | Aufgabe |
| :--- | :--- |
| **`unpack_mix.py`** | Entpackt eine `.MIX`-Datei (verschlüsselt oder unverschlüsselt) und benennt bekannte Dateien sowie Theater-Sprites (`.BAR`, `.TEM`, `.SNO`, `.DES`, `.INT`, `.SHP`) automatisch in Klarnamen um (`CLEAR1.BAR`, `BARREN.PAL` usw.). |
| **`clean_bar_speckles.py`** | Entfernt fehlerhafte weiße/hellgraue Pixel direkt in den entpackten Terrain-`.BAR`-Dateien und ersetzt sie durch die umliegende Nachbarfarbe. |
| **`render_bar.py`** | Exportiert alle Terrain-`IconSet`-Kacheln (`24×24`-Blöcke) aus `BARREN` als deckende RGBA-PNG-Vorschaubilder. |
| **`render_tem.py`** | Exportiert alle Terrain-`IconSet`-Kacheln aus `TEMPERATE` (`TEMPERAT.PAL`) als deckende RGBA-PNG-Vorschaubilder. |
| **`render_shp.py`** | Exportiert alle `.SHP`-Objektsprites (Bäume, Erze, Krater, Steine, Zivilgebäude) aus `BARREN` als transparente RGBA-PNGs inklusive halbtransparentem Schatten. |
| **`render_tem_shp.py`** | Exportiert die entsprechenden `.TEM`-Objektsprites aus `TEMPERATE` (`TEMPERAT.PAL`) als transparente RGBA-PNGs. |
| **`pal_to_gpl.py`** | Wandelt eine Red-Alert-`.PAL`-Farbpalette in eine `.gpl`-Farbpalette für GIMP/Krita um (inklusive Kennzeichnung von Transparenz-, Schatten- und Spielerfarben). |
| **`png_to_bar.py`** | Konvertiert bearbeitete RGBA-PNG-Grafiken wieder zurück in `.BAR`-Terrainkacheln (`IconSet`, inklusive Teil-Rastern wie `SH01.BAR`) oder `.SHP`-Sprites (inklusive Transparenz und halbtransparentem Schatten). |
| **`compare_tiles.py`** | Baut aus zwei Vorschau-Ordnern eine pixelgenaue 200-%-Vergleichstafel (4 Spalten) und markiert fehlende Dateien (`[FEHLT]`) oder abweichende Kachelabmessungen. |
| **`compare_shp.sh`** | Entpackt die Original-Sprites aus `MAIN.MIX`/`TEMPERAT.MIX` und erzeugt die 200-%-Vergleichstafel (`compare_shp_bar_tem.png`) für alle `.SHP`-Objekte zwischen `BARREN` und `TEMPERATE`. |
| **`convert_theater.py`** | Hilfsskript zur Konvertierung von Theater-Assets zwischen verschiedenen Red-Alert-Theatern. |
| **`pack_mix.py`** | Packt alle Dateien aus einem Arbeitsordner wieder in eine gültige, nach `signed int32`-CRC sortierte `.MIX`-Datei zusammen. |
| **`barren_patch.sh`** | Erstellt und wendet binäre `xdelta3`-Delta-Patches (`.vcdiff`) an, um Änderungen an `BARREN.MIX` ohne Weitergabe geschützter Originaldateien zu verteilen. |
| **`barren_fix.vcdiff`** | Fertiger binärer `xdelta3`-Delta-Patch (~5 KB) für `BARREN.MIX` (behebt Kachelgrößen, Begehbarkeit, Wasser-Crate und Grafikfehler auf Basis der Original-`BARREN.MIX`). |
| **`setup_multilang_assets.py`** | Richtet mehrsprachige Spiel-Assets für verschiedene Sprachversionen ein. |

---

## Schritt-für-Schritt-Workflow

### 1. `.MIX`-Archiv entpacken (`unpack_mix.py`)
Entpackt die originale `BARREN.MIX.orig` in einen sauberen Arbeitsordner:
```bash
cd ~/Games/ra-port
rm -rf /home/user/Games/ra1-test/clean-barren
python3 tools/unpack_mix.py build-linux/assets/redalert/allies/BARREN.MIX.orig /home/user/Games/ra1-test/clean-barren
```
*Hinweis: Eventuell übrig bleibende `0x........bin`-Dateien sind gültige Archiv-Einträge ohne Eintrag in der Namensliste – bitte einfach im Ordner belassen.*

---

### 2. Weiße Pixel-Sprenkel direkt in den `.BAR`-Dateien bereinigen *(optional)* (`clean_bar_speckles.py`)
Korrigiert Pixelfehler direkt in den `.BAR`-Dateien im Arbeitsordner:
```bash
python3 tools/clean_bar_speckles.py /home/user/Games/ra1-test/clean-barren
```

---

### 3. Vorschaubilder & Vergleichstafeln erzeugen (`render_*.py`, `compare_tiles.py`, `compare_shp.sh`)
Exportiert Terrain-Kacheln und `.SHP`-Sprites in getrennte Vorschau-Ordner und erzeugt pixelgenaue 200-%-Vergleichstafeln (4 Spalten, links `BARREN`, rechts `TEMPERATE`):
```bash
# Terrain-Kacheln exportieren und vergleichen
python3 tools/render_bar.py /home/user/Games/ra1-test/clean-barren /home/user/Games/ra1-test/clean-barren-previews
python3 tools/render_tem.py /home/user/Games/ra1-test/temperate /home/user/Games/ra1-test/clean-temperate-previews
python3 tools/compare_tiles.py /home/user/Games/ra1-test/clean-barren-previews /home/user/Games/ra1-test/clean-temperate-previews /home/user/Games/ra1-test/compare_bar_tem.png 2 4

# .SHP-Objekte (Bäume, Erze, Felsen, Krater, Zivilgebäude) exportieren und vergleichen
./tools/compare_shp.sh /home/user/Games/ra1-test/clean-barren /home/user/Games/ra1-test/temperate /home/user/Games/ra1-test/compare_shp_bar_tem.png
```

---

### 4. Kacheln direkt kopieren oder in GIMP bearbeiten (`pal_to_gpl.py`, `png_to_bar.py`)
* **Direkt kopieren:** Im Arbeitsordner `/home/user/Games/ra1-test/clean-barren/` kannst du einzelne `.BAR`-Dateien direkt kopieren oder ersetzen (z. B. `cp B1.BAR B4.BAR`), solange die Kachelabmessungen (`MapWidth × MapHeight`) zusammenpassen.
* **GIMP-Farbpalette erzeugen & PNGs bearbeiten:**
```bash
# Farbpalette für GIMP erzeugen (256 Originalfarben inkl. Transparenz-, Schatten- und Spielerfarben)
python3 tools/pal_to_gpl.py /home/user/Games/ra1-test/clean-barren/BARREN.PAL /home/user/Games/ra1-test/BARREN.gpl "Red Alert BARREN"
for gdir in ~/.config/GIMP/*/palettes; do [ -d "$gdir" ] && cp /home/user/Games/ra1-test/BARREN.gpl "$gdir/"; done

# Bearbeitete RGBA-PNG-Grafik wieder zurück in .BAR schreiben
python3 tools/png_to_bar.py /home/user/Games/ra1-test/clean-barren-previews/SH01.png /home/user/Games/ra1-test/clean-barren/SH01.BAR
```
*Danach erscheint **„Red Alert BARREN“** in GIMP unter **Fenster → Andockbare Dialoge → Paletten** (wichtig: beim Malen immer einen harten 1-Pixel-Pinsel ohne Kantenglättung verwenden). `png_to_bar.py` erkennt automatisch Terrain-Kacheln (`IconSet`) und `.SHP`-Sprites (inklusive Transparenz und halbtransparentem Schatten).*

---

### 5. Arbeitsordner wieder zu `BARREN.MIX` zusammenpacken & ins Spiel kopieren (`pack_mix.py`)
Packt alle Dateien aus dem Arbeitsordner in eine neue `BARREN.MIX` und verteilt sie auf beide Fraktionsordner:
```bash
python3 tools/pack_mix.py /home/user/Games/ra1-test/clean-barren build-linux/assets/redalert/allies/BARREN.MIX
cp build-linux/assets/redalert/allies/BARREN.MIX build-linux/assets/redalert/soviet/BARREN.MIX
```

---

### 6. Im Spiel testen
```bash
cd ~/Games/ra-port/build-linux && ./redalert_linux
```

---

### 7. Fertigen Delta-Patch `tools/barren_fix.vcdiff` anwenden oder neu erzeugen (`barren_patch.sh`)
Im Verzeichnis `tools/` liegt bereits der fertige binäre `xdelta3`-Patch **`tools/barren_fix.vcdiff`**. Er enthält ausschließlich unsere Anpassungen (Kachelgrößen, Begehbarkeit, Paletten-/Grafik-Fixes und `WWCRATE.BAR`) und funktioniert nur mit der vom Nutzer selbst bereitgestellten Original-`BARREN.MIX`:
```bash
# 1. Fertigen Patch auf eine vorhandene Original-BARREN.MIX anwenden
./tools/barren_patch.sh apply build-linux/assets/redalert/allies/BARREN.MIX.orig tools/barren_fix.vcdiff build-linux/assets/redalert/allies/BARREN.MIX
cp build-linux/assets/redalert/allies/BARREN.MIX build-linux/assets/redalert/soviet/BARREN.MIX

# 2. Optional: Delta-Patch nach eigenen Änderungen neu erzeugen
./tools/barren_patch.sh create build-linux/assets/redalert/allies/BARREN.MIX.orig build-linux/assets/redalert/allies/BARREN.MIX tools/barren_fix.vcdiff
```

---

### 8. Karten & Einzelmissionen aus `.MIX`-Archiven entpacken und konvertieren (`unpack_mix.py`, `convert_theater.py`)

Alle Karten in Red Alert 1 (sowohl Einzelspieler-Missionen als auch Mehrspieler-/Skirmish-Karten und RAED-Exporte) liegen als Text-`.INI`-Dateien mit Base64-komprimiertem `[MapPack]` vor.

#### Wo welche Karten gespeichert sind:

| Archiv-Pfad | Enthaltene Karten |
| :--- | :--- |
| **`MAIN.MIX` → `GENERAL.MIX`** | Alle Standard-Multiplayer-/Skirmish-Karten (z. B. *Marooned II*, *Central Conflict*) sowie alle Einzelspieler-Kampagnenmissionen des Hauptspiels (Allied & Soviet) |
| **`EXPAND.MIX`** | Einzelspieler-Missionen und Multiplayer-Karten aus *Counterstrike* (*Gegenangriff*) |
| **`EXPAND2.MIX`** | Einzelspieler-Missionen und Multiplayer-Karten aus *The Aftermath* (*Vergeltungsschlag*) |

#### Schritt A: Karten aus `GENERAL.MIX` entpacken & per Kartennamen finden
Da Karten-Dateinamen in `GENERAL.MIX` teilweise als `0x........bin` entpackt werden, ihr Inhalt aber reiner INI-Klartext ist, lässt sich jede Karte direkt über `Name=` finden:
```bash
mkdir -p /tmp/ra_main /tmp/ra_gen
python3 tools/unpack_mix.py build-linux/assets/redalert/allies/MAIN.MIX /tmp/ra_main >/dev/null
python3 tools/unpack_mix.py /tmp/ra_main/GENERAL.MIX /tmp/ra_gen >/dev/null

# Alle enthaltenen Kartennamen auflisten oder gezielt suchen:
grep -rni "^Name=" /tmp/ra_gen/
```

#### Schritt B: Karte in andere Theater konvertieren (`convert_theater.py`)
`convert_theater.py` erkennt das Ausgangs-Theater automatisch und erzeugt für alle passenden Ziel-Theater (`TEMPERATE`, `SNOW`, `DESERT`, `WINTER`, `JUNGLE`, `BARREN` bzw. `INTERIOR`, `CAVE`) eigene Dateien (`<name>_<THEATER>.<ext>`):

```bash
mkdir -p /tmp/ra_conv

# 1. Multiplayer-/Skirmish-Karte (Endung .mpr für den Skirmish-Browser)
cp /tmp/ra_gen/0x1E00E5FE.bin /tmp/ra_conv/marooned2.mpr
python3 tools/convert_theater.py /tmp/ra_conv/marooned2.mpr
cp /tmp/ra_conv/marooned2_*.mpr build-linux/assets/redalert/allies/
cp /tmp/ra_conv/marooned2_*.mpr build-linux/assets/redalert/soviet/

# 2. Einzelspieler-Kampagnenmission (Endung .ini behalten, z. B. SCG01EA.INI)
# Hinweis: Eine konvertierte Einzelmission überschreibt das Original nur, wenn sie
# wieder denselben Missionsnamen (z. B. SCG01EA.INI) im Spielordner trägt.
cp /tmp/ra_gen/<missionsdatei>.bin /tmp/ra_conv/SCG01EA.INI
python3 tools/convert_theater.py /tmp/ra_conv/SCG01EA.INI
cp /tmp/ra_conv/SCG01EA_BARREN.INI build-linux/assets/redalert/allies/SCG01EA.INI

rm -rf /tmp/ra_main /tmp/ra_gen /tmp/ra_conv
```
