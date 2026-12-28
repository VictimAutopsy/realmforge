#!/bin/bash
# tools/story/scene.sh <id> [<id>...] : everything there is about a scene: where it stands, its text and choices, and its page
cd "$(dirname "$0")/../.."
for i in "$@"; do echo "=== $i"; awk -v id="'$i'" 'index($0,"id: " id)||(index($0,"T(")&&index($0,id)){print FILENAME":"FNR": "$0; f=1; next} f&&/^    (miss|o):/{print; next} {f=0}' js/tale/{act1,act2,act3,turns,between,arcs}.js; grep -Hn "^  '$i':" js/tale/pages/*.js; done
