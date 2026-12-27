#!/bin/bash
# tools/send.sh : sends the version named in js/version.js to every installed game. They look at update/latest.json on main; the files themselves are fetched from the commit it names.
# Nothing goes out unless it is committed, newer than the last one sent, says what is new, passes the checks and really starts. RF_APP=<folder>/Realmforge also tries it in the real program. SIGN='...' ends the commit message.
set -euo pipefail; cd "$(dirname "$0")/.."; die() { echo "Not sent: $*" >&2; exit 1; }
[ -z "$(git status --porcelain)" ] || die "there are changes that are not committed."
git fetch -q origin main || die "the repository could not be reached."; if git rev-parse -q --verify origin/main >/dev/null; then git merge-base --is-ancestor origin/main HEAD || die "GitHub has commits this copy does not have. Pull first."; fi
N=$(node -e "import('./js/version.js').then(v=>console.log(v.VERSION))"); L=$(git show origin/main:update/latest.json 2>/dev/null | node -p "JSON.parse(require('fs').readFileSync(0,'utf8')).n" 2>/dev/null || echo 0)
[ "$N" -gt "$L" ] || die "version $N is not newer than version $L, the last one sent. Raise VERSION in js/version.js and say what is new."
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; P=(); node tests/all.mjs >"$T/1" 2>&1 & P+=($!); node tests/page.mjs keys >"$T/2" 2>&1 & P+=($!); node tests/page.mjs pad >"$T/3" 2>&1 & P+=($!); for p in "${P[@]}"; do wait "$p" || { grep -h FAIL "$T"/* || true; die "a check did not pass."; }; done
P=(); node tests/page.mjs run rift 1 >"$T/4" 2>&1 & P+=($!); node tests/page.mjs run way 1 >"$T/5" 2>&1 & P+=($!); node tests/page.mjs run thread 1 >"$T/8" 2>&1 & P+=($!); for p in "${P[@]}"; do wait "$p" || { grep -h FAIL "$T"/* || true; die "a whole adventure did not come to its end."; }; done
P=(); node tests/friends.mjs menus >"$T/6" 2>&1 & P+=($!); node tests/rooms.mjs >"$T/7" 2>&1 & P+=($!); for p in "${P[@]}"; do wait "$p" || { grep -h FAIL "$T"/* || true; die "friends could not play together."; }; done
if [ -n "${RF_APP:-}" ]; then O="$T/app"; cp -a "$RF_APP" "$O"; G="$O/resources/app/game"; rm -rf "$G"; mkdir "$G"; cp -r index.html game.css icon.png fonts js "$G/"; node tools/manifest.mjs "$G/version.json" >/dev/null; xvfb-run -a node tests/desk.mjs "$O" plain friends || die "it does not start in the real program."; else echo "(Not tried in the real program: name one with RF_APP)"; fi
git push -q origin HEAD:main; AT=$(git rev-parse HEAD); mkdir -p update; node tools/manifest.mjs update/latest.json "$AT"; git add update/latest.json; git commit -q -m "Version $N is out" ${SIGN:+-m "$SIGN"}; git push -q origin HEAD:main
echo "Can a game find it?"; NODE_USE_ENV_PROXY=1 node tools/sent.cjs "$N" || die "it is on GitHub, but a game that looks now does not get it. See above."
