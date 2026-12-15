#!/bin/sh
# Patch the TW3K launcher (app.asar) with playsets.js. Re-run after a Steam update replaces app.asar.
# ./install.sh            install / re-install
# ./install.sh --remove   restore the stock app.asar
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
RES="/mnt/data/SteamLibrary/steamapps/common/Total War THREE KINGDOMS/launcher/resources"
STOCK_SHA=f4e421e2c8d17957165784730a0b8b38c11b297a96cc9f0bde6929ba44f6233e
if pgrep -f '[l]auncher.exe' >/dev/null; then echo "note: launcher is running; the patch takes effect when you reopen it"; fi
if [ "$1" = "--remove" ]; then cp "$RES/app.asar.stock" "$RES/app.asar.new" && mv -f "$RES/app.asar.new" "$RES/app.asar"; echo "stock launcher restored"; exit 0; fi
cur=$(sha256sum "$RES/app.asar" | cut -d' ' -f1)
W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
# start from the stock bundle: the current one if it is unpatched, else the saved copy
python3 -I "$HERE/tools/asar.py" x "$RES/app.asar" "$W/x"
if grep -q 'playsets.js' "$W/x/index.html"; then
  [ -f "$RES/app.asar.stock" ] || { echo "patched app.asar but no stock copy"; exit 1; }
  rm -rf "$W/x"; python3 -I "$HERE/tools/asar.py" x "$RES/app.asar.stock" "$W/x"; BASE="$RES/app.asar.stock"
else
  cp "$RES/app.asar" "$RES/app.asar.stock"; BASE="$RES/app.asar.stock"
  [ "$cur" = "$STOCK_SHA" ] || echo "note: stock app.asar changed (Steam update?), patching the new one"
fi
cp "$HERE/playsets.js" "$W/x/playsets.js"
python3 -I - "$W/x/index.html" <<'PY'
import sys; p=sys.argv[1]; s=open(p, encoding='utf-8').read()
tag='<script type="text/javascript" src="main.bundle.js"></script>'
assert s.count(tag)==1, 'main.bundle.js tag not found'
open(p,'w',encoding='utf-8').write(s.replace(tag,'<script type="text/javascript" src="playsets.js"></script>'+tag))
PY
python3 -I "$HERE/tools/asar.py" p "$BASE" "$W/x" "$W/app.asar"
cp "$W/app.asar" "$RES/app.asar.new" && mv -f "$RES/app.asar.new" "$RES/app.asar"
echo "launcher patched (stock copy: app.asar.stock)"
