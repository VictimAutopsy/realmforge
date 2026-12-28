#!/bin/bash
# tools/characters/mpfb.sh : puts the MPFB extension into Blender, from Blender's own collection of extensions. MPFB_ZIP=<file> takes one you have
set -euo pipefail; cd "$(dirname "$0")/../.."; B=$(bash tools/characters/char where); mkdir -p .tools/mpfb .tools/blender-user; export BLENDER_USER_RESOURCES=$PWD/.tools/blender-user; Z=$PWD/.tools/mpfb/mpfb.zip
in_() { "$B" -b --factory-startup --python-exit-code 9 --python tools/characters/has_mpfb.py >/dev/null 2>&1; }
pack() {   # MakeHuman's own collection of skins, clothes, hair and eyes (CC0, 280 MB)
  D=$BLENDER_USER_RESOURCES/extensions/.user/user_default/mpfb/data; if [ -d "$D/skins" ]; then echo "- MakeHuman's collection is there"; return; fi; A=$PWD/.tools/mpfb/system_assets.zip; H=b542127a8e25547c7c29c19f2d1d2adb9a664c80396ecd694095dbc8028a0107
  [ -f "$A" ] || curl -fsSL -o "$A" https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip || { echo "- files.makehumancommunity.org could not be reached: no clothes and skins for MPFB" >&2; return 1; }
  [ "$(sha256sum "$A" | cut -d' ' -f1)" = $H ] || { echo "- MakeHuman's collection is not the one that was looked at. Nothing was unpacked" >&2; return 1; }; mkdir -p "$D"; python3 -I -m zipfile -e "$A" "$D"; echo "- MakeHuman's collection is in"
}
if in_; then echo "- MPFB is there"; pack; exit; fi
if [ -n "${MPFB_ZIP:-}" ]; then [ "$MPFB_ZIP" -ef "$Z" ] || cp "$MPFB_ZIP" "$Z"; else
  V=$("$B" --version | sed -n 's/^Blender \([0-9.]*\).*/\1/p' | head -1); J=$(curl -fsSL "https://extensions.blender.org/api/v1/extensions/?blender_version=$V&platform=linux-x64") || { echo "- extensions.blender.org could not be reached: allow that host for this environment" >&2; exit 1; }
  L=$(node -e 'const d=JSON.parse(require("fs").readFileSync(0,"utf8")).data.filter(e=>e.id==="mpfb"); if(!d.length) process.exit(1); const e=d[d.length-1]; console.log(e.archive_url, e.archive_hash.replace("sha256:",""), e.version)' <<<"$J"); read -r U H N <<<"$L"
  curl -fsSL -o "$Z" "$U"; [ "$(sha256sum "$Z" | cut -d' ' -f1)" = "$H" ] || { echo "- MPFB is not what the collection says it should be. It was not put in" >&2; exit 1; }; echo "- MPFB $N fetched"
fi
"$B" -b --command extension install-file -r user_default -e "$Z" >/dev/null; in_ || { echo "- MPFB was put in, but does not start" >&2; exit 1; }; echo "- MPFB is in"; pack
