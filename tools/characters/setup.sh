#!/bin/bash
# tools/characters/setup.sh : everything the making of characters needs, on a fresh computer (Linux, x64). Safe to run again: what is there is kept.
#   .tools/blender/       Blender itself (not in the repository)
#   .tools/mpfb/          the MPFB extension (MakeHuman for Blender, GPL; what it makes is CC0)
#   .tools/py/            scipy and Pillow for Blender's own Python: what the surfaces are painted with
#   .tools/node/          three.js and its loaders, for looking at the finished file as a browser sees it
#   assets_src/base/      the CC0 human: base body, more than a thousand shapes for it, painted skins, eyes, brows, lashes, teeth, hair
set -euo pipefail; cd "$(dirname "$0")/../.."; R=$PWD; mkdir -p .tools assets_src public/models; say() { echo "- $*"; }
SERIES=${BLENDER_SERIES:-4.5}; CC0=ara3d-data@1.4.0; CC0SUM=31493adf286a733f5c066eef152b1ce3c6e616f2e6a99041e69ab7a33caabb1e; THREE=0.184.0
newer() { [ "$(printf '%s\n4.2\n' "$1" | sort -V | head -1)" = 4.2 ]; }
have() { V=$("$1" --version 2>/dev/null | sed -n 's/^Blender \([0-9.]*\).*/\1/p' | head -1) || true; [ -n "$V" ] && newer "$V"; }
T=$(mktemp -d "$R/.tools/get.XXXX"); trap 'rm -rf "${T:?}"' EXIT

if have "$R/.tools/blender/blender"; then say "Blender $V is there (.tools/blender)"
elif have blender; then say "Blender $V is installed on this computer"
elif [ -e .tools/blender ]; then echo "There is something in .tools/blender that does not start. Look at it, take it away, and run this again. On Ubuntu it may only want: apt-get install -y libxi6 libxxf86vm1 libxfixes3 libxrender1 libgl1 libegl1 libxkbcommon0 libsm6" >&2; exit 1
else
  U=https://download.blender.org/release/Blender$SERIES
  F=$(curl -fsSL "$U/" | grep -o "blender-$SERIES\.[0-9]*-linux-x64\.tar\.xz" | sort -uV | tail -1) || { echo "download.blender.org could not be reached. Allow that host for this environment, then run this again." >&2; exit 1; }
  N=${F%-linux-x64.tar.xz}; say "fetching $F"; curl -fsSL -o "$T/$F" "$U/$F"; curl -fsSL -o "$T/sums" "$U/$N.sha256"; (cd "$T" && grep " $F\$" sums | sha256sum -c --quiet -) || { echo "The download is not what Blender says it should be." >&2; exit 1; }
  mkdir "$T/b"; tar -xJf "$T/$F" -C "$T/b" --strip-components=1; mv "$T/b" .tools/blender; have "$R/.tools/blender/blender" || { echo "Blender is in .tools/blender, but does not start. On Ubuntu: apt-get install -y libxi6 libxxf86vm1 libxfixes3 libxrender1 libgl1 libegl1 libxkbcommon0 libsm6" >&2; exit 1; }; say "Blender $V is in .tools/blender"
fi

if [ -f assets_src/base/base.pack ]; then say "the CC0 human is there (assets_src/base)"
else
  (cd "$T" && npm pack --silent "$CC0" >/dev/null); F=$(ls "$T"/ara3d-data-*.tgz); [ "$(sha256sum "$F" | cut -d' ' -f1)" = "$CC0SUM" ] || { echo "The CC0 human is not the one that was looked at. Nothing was unpacked." >&2; exit 1; }
  mkdir "$T/h"; tar -xzf "$F" -C "$T/h" --strip-components=1; mkdir -p assets_src/base/textures assets_src/base/proxies; A=$T/h/assets
  for k in eyes eyebrows eyelashes teeth hair; do cp "$A"/proxies/${k}_* assets_src/base/proxies/; cp "$A"/textures/${k}_* assets_src/base/textures/; done; for f in "$A"/textures/skin_*; do case $f in *_bare.jpg) ;; *) cp "$f" assets_src/base/textures/ ;; esac; done
  cp "$A"/{LICENSE.txt,targets.pack,base.pack} assets_src/base/; say "the CC0 human is in assets_src/base"
fi

# faces of real people: GNM Head (Google, Apache 2.0, GNM-LICENSE.txt), out of its own repository: version 3 was kept there until September 2026
if [ -f assets_src/base/gnm/gnm_head.npz ]; then say "the scanned faces are there (assets_src/base/gnm)"
else
  G=https://raw.githubusercontent.com/google/GNM; mkdir -p "$T/g"; curl -fsSL -o "$T/g/gnm_head.npz" $G/fdfa4f132d3aa1dec54948493de1fb6bfbf5a02d/gnm/shape/data/versions/v3_0/gnm_head.npz
  curl -fsSL -o "$T/g/identity_decoder_model.npz" $G/69a73d4e70c0daacdb2af9e71cc8e52260868781/gnm/shape/data/semantic_sampler/identity_decoder_model.npz; curl -fsSL -o "$T/g/head_sparse_68.txt" $G/69a73d4e70c0daacdb2af9e71cc8e52260868781/gnm/shape/data/landmarks/head_sparse_68.txt
  (cd "$T/g" && sha256sum -c --quiet - <<'L'
66ec5b3b036bf72e1cdbc7c76de5fc69d11396370ee079609f62cf347db314f8  gnm_head.npz
8fea40438bcf168a4e921964900576f45b480fad5bb7bd73601aab6f7b2ea309  identity_decoder_model.npz
d8b6066a87ca37c48bcf4d0834542db841709b65cb983e873fa1e441a22219d0  head_sparse_68.txt
L
  ) || { echo "The scanned faces are not the ones that were looked at. Nothing was unpacked." >&2; exit 1; }
  mv "$T/g" assets_src/base/gnm; say "the scanned faces are in assets_src/base/gnm"
fi

if [ -d .tools/py/scipy ] && [ -d .tools/py/PIL ]; then say "scipy and Pillow are there"
else
  mkdir -p "$T/w" "$T/py"; python3 -m pip download --quiet --disable-pip-version-check --no-deps --only-binary=:all: --python-version 3.11 --platform manylinux_2_17_x86_64 -d "$T/w" scipy==1.14.1 pillow==11.0.0
  (cd "$T/w" && sha256sum -c --quiet - <<'L'
fef8c87f8abfb884dac04e97824b61299880c43f4ce675dd2cbeadd3c9b466d2  scipy-1.14.1-cp311-cp311-manylinux_2_17_x86_64.manylinux2014_x86_64.whl
6f4dba50cfa56f910241eb7f883c20f1e7b1d8f7d91c750cd0b318bad443f4d5  pillow-11.0.0-cp311-cp311-manylinux_2_17_x86_64.manylinux2014_x86_64.whl
L
  ) || { echo "scipy or Pillow is not the one that was looked at. Nothing was unpacked." >&2; exit 1; }
  for f in "$T"/w/*.whl; do python3 -m zipfile -e "$f" "$T/py"; done; rm -rf .tools/py; mv "$T/py" .tools/py; say "scipy and Pillow are in .tools/py"
fi
bash tools/characters/packs.sh

[ -f assets_src/base/gnm/wrap.npz ] || .tools/blender/blender -b --factory-startup --python-exit-code 9 --python tools/characters/scans.py -- wrap >/dev/null && say "our own mesh knows how to lie on them"
if [ -d .tools/node/node_modules/three ]; then say "three.js is there"; else mkdir -p .tools/node; echo '{"private":true}' > .tools/node/package.json; npm install --silent --no-audit --no-fund --ignore-scripts --prefix .tools/node "three@$THREE"; say "three.js $THREE is in .tools/node"; fi
[ -d .tools/node/node_modules/meshoptimizer ] || npm install --silent --no-audit --no-fund --ignore-scripts --no-save --prefix .tools/node "three@$THREE" "meshoptimizer@1"   # for game.mjs: fewer triangles
bash tools/characters/mpfb.sh || say "MPFB is not there. Characters can be made from assets_src/base without it"
