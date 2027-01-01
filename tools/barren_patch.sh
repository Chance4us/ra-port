#!/usr/bin/env bash
set -euo pipefail

if ! command -v xdelta3 >/dev/null 2>&1; then
    echo "Fehler: 'xdelta3' ist nicht installiert. Bitte unter Debian/Ubuntu mit 'sudo apt install xdelta3' installieren." >&2
    exit 1
fi

usage() {
    echo "Verwendung:"
    echo "  $0 create <original_BARREN.MIX> <modifizierte_BARREN.MIX> [ausgabe.vcdiff]"
    echo "  $0 apply  <original_BARREN.MIX> <patch.vcdiff> [ziel_BARREN.MIX]"
    exit 1
}

[ $# -lt 3 ] && usage
MODE="$1"

case "$MODE" in
    create)
        ORIG="$2"
        MOD="$3"
        OUT="${4:-barren_fix.vcdiff}"
        xdelta3 -f -e -s "$ORIG" "$MOD" "$OUT"
        echo "Delta-Patch erstellt: $OUT ($(du -h "$OUT" | cut -f1))"
        ;;
    apply)
        ORIG="$2"
        PATCH="$3"
        OUT="${4:-BARREN.MIX}"
        xdelta3 -f -d -s "$ORIG" "$PATCH" "$OUT"
        echo "Gepatchte Datei erstellt: $OUT"
        ;;
    *)
        usage
        ;;
esac
