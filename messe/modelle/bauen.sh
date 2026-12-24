#!/bin/bash
# Baut die 3D-Modelle (szene.py) mit den Blender-Hilfen der medien-werkstatt und legt sie als ../modelle.js ab.
# Braucht nur zum Bauen Blender und das Repo medien-werkstatt; das Spiel selbst braucht beides nicht.
set -euo pipefail
hier="$(cd "$(dirname "$0")" && pwd)"
blender="${BLENDER:-$HOME/tools/blender/5.3.1/blender}"
werkstatt="${WERKSTATT:-$HOME/projects/medien-werkstatt}"
tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
cp "$hier/szene.py" "$tmp/"; mkdir "$tmp/tmp"
echo '{"breite":960,"hoehe":540,"fps":1,"dauer":1,"takte":[],"bilder":[],"schriften":{},"stil":{}}' > "$tmp/auftrag.json"
cd "$tmp"
PYTHONDONTWRITEBYTECODE=1 systemd-run --user --scope -q -p MemoryMax=3G -p MemorySwapMax=0 timeout 280 \
  "$blender" -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$werkstatt/sandbox/blender/huelle.py" > lauf.txt 2>&1 || true
grep -E "MW-ERGEBNIS|SZENE-FEHLER" lauf.txt || tail -20 lauf.txt
test -f aus/szene.glb
{ echo "/* Erzeugt mit modelle/bauen.sh aus modelle/szene.py – nicht von Hand ändern. */"
  printf 'const MODELLE_GLB="'; base64 -w0 aus/szene.glb; echo '";'; } > "$hier/../modelle.js"
if [ -n "${GLB_NACH:-}" ]; then cp aus/szene.glb "$GLB_NACH"; fi
ls -l "$hier/../modelle.js"
