#!/bin/bash
# desktop/build.sh <folder>  ->  <folder>/Realmforge (the program for Steam Deck and Linux) and <folder>/Realmforge-SteamDeck.tar.xz. Fetches Electron into <folder> the first time.
set -e; HERE="$(cd "$(dirname "$0")" && pwd)"; mkdir -p "$1"; W="$(cd "$1" && pwd)"; bash "$HERE/get.sh" "$W"; D="$W/Realmforge"; rm -rf "$D"; mkdir -p "$D"; unzip -q "$W/e-linux-x64.zip" -d "$D"
rm -f "$D/resources/default_app.asar"; find "$D/locales" -type f ! -name 'en-US.pak' -delete; A="$D/resources/app"; mkdir -p "$A/game"; cp "$HERE"/{main.js,preload.js,update.js,near.js,package.json,source.json} "$A/"; cp -r "$HERE/lib" "$A/"
cd "$HERE/.."; cp -r index.html game.css icon.png fonts js sound art "$A/game/"; node tools/manifest.mjs "$A/game/version.json"; mv "$D/electron" "$D/realmforge-bin"; cp "$HERE/Realmforge.sh" "$D/"; chmod +x "$D/Realmforge.sh"
[ -n "$NOPACK" ] || { cd "$W"; rm -f Realmforge-SteamDeck.tar.xz; tar -c Realmforge | xz -T0 -3 > Realmforge-SteamDeck.tar.xz; ls -l Realmforge-SteamDeck.tar.xz; }
