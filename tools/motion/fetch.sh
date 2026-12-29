#!/usr/bin/env bash
# The takes that clips.mjs names, into assets_src/motion (not in the repository). Both may be used for anything, also sold: Carnegie Mellon's motion capture database (as .bvh by B. Hahne) and Mesh2Motion (CC0)
set -euo pipefail; cd "$(dirname "$0")/../.."; D=assets_src/motion; mkdir -p "$D/cmu" "$D/m2m"
node -e "import('./tools/motion/clips.mjs').then(m => console.log([...new Set(m.NEED), 'm2m/rest-pose.glb'].join('\n')))" | while read -r f; do [ -s "$D/$f" ] && continue; n=$(basename "$f"); case $f in
  cmu/*) u="https://raw.githubusercontent.com/una-dinosauria/cmu-mocap/master/data/$(printf %03d "$((10#${n%%_*}))")/$n";; *) u="https://raw.githubusercontent.com/Mesh2Motion/mesh2motion-app/main/static/assets/human/animations/$n";; esac; curl -sfL -o "$D/$f.part" "$u" && mv "$D/$f.part" "$D/$f" || { echo "could not fetch $f"; exit 1; }; done; ls "$D/cmu" "$D/m2m" | wc -l
