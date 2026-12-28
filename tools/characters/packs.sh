#!/bin/bash
# The pieces other people made and gave away, from MakeHuman's packs, into assets_src/packs (not in the repository). Only CC0 ones: they may be used for anything, nobody has to be named. Called by setup.sh
set -euo pipefail; cd "$(dirname "$0")/../.."; mkdir -p assets_src/packs; B=https://files.makehumancommunity.org/asset_packs
while read -r p h; do f=assets_src/packs/${p}_cc0.zip; [ -f "$f" ] || { curl -fsSL -o "$f.part" "$B/$p/${p}_cc0.zip" || { echo "- $p could not be fetched" >&2; continue; }; [ "$(sha256sum "$f.part" | cut -d' ' -f1)" = "$h" ] || { echo "- $p is not what was looked at: left alone as $f.part" >&2; continue; }; mv "$f.part" "$f"; }; done <<'L'
suits02 437f4d7ab92b698c1fb1047e7d62b22c11f195b2473e936118661dc8e6b7eb7a
L
echo "- the packs are there (assets_src/packs)"
