#!/usr/bin/env bash
set -euo pipefail
BAR_DIR="${1:-/home/user/Games/ra1-test/clean-barren}"
TEM_DIR="${2:-/home/user/Games/ra1-test/temperate}"
OUT_PNG="${3:-/home/user/Games/ra1-test/compare_shp_bar_tem.png}"
MAIN_MIX="${4:-build-linux/assets/redalert/allies/MAIN.MIX}"

TMP_WORK="/tmp/ra_shp_work"
rm -rf "$TMP_WORK"
mkdir -p "$TMP_WORK/main" "$TMP_WORK/tem" "$TMP_WORK/match"

python3 tools/unpack_mix.py "$MAIN_MIX" "$TMP_WORK/main" >/dev/null
python3 tools/unpack_mix.py "$TMP_WORK/main/TEMPERAT.MIX" "$TMP_WORK/tem" >/dev/null

rm -rf /home/user/Games/ra1-test/barren-shp-previews /home/user/Games/ra1-test/temperate-shp-previews
python3 tools/render_shp.py "$BAR_DIR" /home/user/Games/ra1-test/barren-shp-previews

cp "$TEM_DIR/TEMPERAT.PAL" "$TMP_WORK/match/"
for png in /home/user/Games/ra1-test/barren-shp-previews/*.png; do
    base=$(basename "$png" .png)
    if [ -f "$TMP_WORK/tem/$base.TEM" ]; then
        cp "$TMP_WORK/tem/$base.TEM" "$TMP_WORK/match/"
    fi
done

python3 tools/render_tem_shp.py "$TMP_WORK/match" /home/user/Games/ra1-test/temperate-shp-previews
python3 tools/compare_tiles.py /home/user/Games/ra1-test/barren-shp-previews /home/user/Games/ra1-test/temperate-shp-previews "$OUT_PNG" 2 4
rm -rf "$TMP_WORK"
