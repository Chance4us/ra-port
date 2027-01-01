# Red Alert `.MIX` & Theater-Modding-Werkzeuge

Diese Skripte dienen dazu, Red-Alert-`.MIX`-Archive (z. B. `BARREN.MIX`) zu entpacken, Grafiken zu prüfen oder zu bereinigen und anschließend wieder als spielbare `.MIX`-Datei zusammenzupacken.

---

## Übersicht der Skripte

| Skript | Aufgabe |
| :--- | :--- |
| **`unpack_mix.py`** | Entpackt eine `.MIX`-Datei (verschlüsselt oder unverschlüsselt) und benennt bekannte Dateien automatisch in Klarnamen um (`CLEAR1.BAR`, `BARREN.PAL` usw.). |
| **`clean_bar_speckles.py`** | Entfernt fehlerhafte weiße/hellgraue Pixel direkt in den entpackten Terrain-`.BAR`-Dateien und ersetzt sie durch die umliegende Nachbarfarbe. |
| **`render_bar.py`** | Exportiert alle Terrain-`IconSet`-Kacheln (`24×24`-Blöcke) als deckende RGBA-PNG-Vorschaubilder. |
| **`render_shp.py`** | Exportiert alle `.SHP`-Objektsprites (Bäume, Erze, Krater, Steine) als transparente RGBA-PNGs inklusive halbtransparentem Schatten. |
| **`barren_patch.sh`** | Erstellt und wendet binäre `xdelta3`-Delta-Patches (`.vcdiff`) an, um Änderungen an `BARREN.MIX` ohne Weitergabe geschützter Originaldateien zu verteilen. |
| **`pack_mix.py`** | Packt alle Dateien aus einem Arbeitsordner wieder in eine gültige, nach `signed int32`-CRC sortierte `.MIX`-Datei zusammen. |

---

## Schritt-für-Schritt-Workflow

### 1. `.MIX`-Archiv entpacken
Entpackt die originale `BARREN.MIX.orig` in einen sauberen Arbeitsordner:
```bash
cd ~/Games/ra-port
rm -rf /home/user/Games/ra1-test/clean-barren
python3 tools/unpack_mix.py build-linux/assets/redalert/allies/BARREN.MIX.orig /home/user/Games/ra1-test/clean-barren
```
*Hinweis: Eventuell übrig bleibende `0x........bin`-Dateien sind gültige Archiv-Einträge ohne Eintrag in der Namensliste – bitte einfach im Ordner belassen.*

---

### 2. Weiße Pixel-Sprenkel direkt in den `.BAR`-Dateien bereinigen *(optional)*
Korrigiert Pixelfehler direkt in den `.BAR`-Dateien im Arbeitsordner:
```bash
python3 tools/clean_bar_speckles.py /home/user/Games/ra1-test/clean-barren
```

---

### 3. Vorschaubilder als RGBA-PNGs erzeugen *(zum Anschauen / Bearbeiten)*
Exportiert Terrain-Kacheln und `.SHP`-Sprites in getrennte Vorschau-Ordner:
```bash
python3 tools/render_bar.py /home/user/Games/ra1-test/clean-barren /home/user/Games/ra1-test/clean-barren-previews
python3 tools/render_shp.py /home/user/Games/ra1-test/clean-barren /home/user/Games/ra1-test/barren-shp-previews
```

---

### 4. Kacheln austauschen oder anpassen
Im Arbeitsordner `/home/user/Games/ra1-test/clean-barren/` kannst du einzelne `.BAR`-Dateien direkt kopieren oder ersetzen (z. B. `cp B1.BAR B4.BAR`), solange die Kachelabmessungen (`MapWidth × MapHeight`) zusammenpassen.

---

### 5. Arbeitsordner wieder zu `BARREN.MIX` zusammenpacken & ins Spiel kopieren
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
h × MapHeight`) zusammenpassen.

---

### 5. Arbeitsordner wieder zu `BARREN.MIX` zusammenpacken & ins Spiel kopieren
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

### Bearbeitete PNG-Grafiken wieder zurück in `.BAR` umwandeln (`png_to_bar.py`)
Wenn du ein Vorschaubild (z. B. `HILL01.png` oder einen Baum `T01.png`) in GIMP/Krita bearbeitet hast, spielst du es so in den Arbeitsordner zurück:
```bash
python3 tools/png_to_bar.py /home/user/Games/ra1-test/clean-barren-previews/HILL01.png /home/user/Games/ra1-test/clean-barren/HILL01.BAR
```
*Hinweis: Das Skript erkennt automatisch Terrain-Kacheln (`IconSet`) und `.SHP`-Sprites (inklusive Transparenz und halbtransparentem Schatten).*

---

### GIMP-Farbpalette (`.gpl`) aus `BARREN.PAL` erzeugen (`pal_to_gpl.py`)
Damit du beim Bearbeiten der PNGs in GIMP exakt die 256 Originalfarben von Red Alert (inklusive Kennzeichnung von Transparenz-, Schatten- und Spielerfarben) zur Auswahl hast:
```bash
python3 tools/pal_to_gpl.py /home/user/Games/ra1-test/clean-barren/BARREN.PAL /home/user/Games/ra1-test/BARREN.gpl "Red Alert BARREN"
for gdir in ~/.config/GIMP/*/palettes; do [ -d "\(gdir" ] && cp /home/user/Games/ra1-test/BARREN.gpl "\)gdir/"; done
```
*Danach erscheint **„Red Alert BARREN“** in GIMP unter **Fenster → Andockbare Dialoge → Paletten** (wichtig: beim Malen immer einen harten 1-Pixel-Pinsel ohne Kantenglättung verwenden).*

---

### Zwei Theater nebeneinander vergleichen (`compare_tiles.py` & `render_tem.py`)
Erzeugt eine pixelgenaue 200-%-Vergleichstafel (links `BARREN`, rechts `TEMPERATE`), inklusive Markierung fehlender Kacheln oder abweichender Abmessungen:
```bash
python3 tools/render_tem.py /home/user/Games/ra1-test/temperate /home/user/Games/ra1-test/clean-temperate-previews
python3 tools/compare_tiles.py /home/user/Games/ra1-test/clean-barren-previews /home/user/Games/ra1-test/clean-temperate-previews /home/user/Games/ra1-test/compare_bar_tem.png 2
```

---

### Binären Delta-Patch für `BARREN.MIX` erstellen & anwenden (`barren_patch.sh`)
Da `BARREN.MIX` nicht direkt im Repository verteilt werden soll, erzeugt `barren_patch.sh` mithilfe von `xdelta3` (`sudo apt install xdelta3`) einen kompakten binären Differenz-Patch (`.vcdiff`). Dieser enthält ausschließlich unsere Anpassungen (Kachelgrößen, Begehbarkeit, Paletten-Fixes und bereinigte Grafiken) und funktioniert nur in Kombination mit der vom Nutzer selbst bereitgestellten Original-`BARREN.MIX`:

```bash
# 1. Delta-Patch aus Original- und modifizierter BARREN.MIX erzeugen
./tools/barren_patch.sh create /pfad/zur/original/BARREN.MIX build-linux/assets/redalert/allies/BARREN.MIX barren_fix.vcdiff

# 2. Delta-Patch auf eine lokal vorhandene Original-BARREN.MIX anwenden
./tools/barren_patch.sh apply /pfad/zur/original/BARREN.MIX barren_fix.vcdiff build-linux/assets/redalert/allies/BARREN.MIX
cp build-linux/assets/redalert/allies/BARREN.MIX build-linux/assets/redalert/soviet/BARREN.MIX
```
