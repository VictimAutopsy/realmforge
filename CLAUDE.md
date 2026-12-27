# Realmforge: notes for working on it

A co-op fantasy action game after the owner's Game Bible (not in this repository). This is its core: fighting, companions, choices that come back. README says how it is built and why.

## What the owner wants
- **A long campaign, planned as a whole before it is built.** A chapter is a place to live in for an hour or two, never a corridor with some fights and a boss at its end. The plan is the owner's Game Bible v0.4 (a private document, not in here: it gives the whole story away). Read it before building any chapter, and start with the opening it fixes.
- **The core has to work before anything is built on it.** Bigger ideas are proposed first and built once picked; bug fixes, just do.
- Tested on a **Steam Deck** (1280 × 800). A controller must do everything, in every menu, and prompts show the buttons in use.
- **Not every attack announced by a red mark on the ground**: warnings should come from the world itself. For the visual phase, not before: plan and concept pictures in `docs/attack-warnings.md`.
- Words on screen are short and plain. After a change: a brief report, honest about what no person has tried.

## Rules of the code
- `js/sim` never touches pictures, input, `Math.random` or the clock. The same start and buttons must give the same end (`tests/net.mjs`, `tests/rules.mjs`).
- Everything in the world is plain data. A change that makes old saves wrong raises `VERSION` in `js/sim/sim.js`: an old adventure is then not offered.
- `js/version.js` has the number and news of the game. No build step: the files here are what is played.
- `RF` in the page hands the insides to the tests; `RFSKIP` runs without drawing.
- three.js is served from `js/lib`, letters from `fonts`: the desktop program lets the game reach nothing outside.

- **Nothing may be made for the first time while one plays**: a new shader stops the picture. `Show.warm` makes and draws everything once behind the loading screen; a new kind of body, mark or effect belongs in it.
  The number of lights never changes (a light that is not needed gets intensity 0, never `visible = false`), and materials that come and go are kept, not disposed. `tests/hitch.mjs` guards it.
- **Attacks** are lines in `MOVES` (`then`, `hold`, `step`, `stage`…, explained there). A first blow gives at least 24 ticks of warning, one that follows another 16; a held one glints 23 ticks before it lands. Marks on the ground must have
  a way out. Whoever was hit can move again before anything else can hit. `tests/rules.mjs` guards all of it; `tests/lands.mjs` and `tests/fights.mjs` show what a change does to the difficulty. Run them before and after.
- **Losing never makes anything easier** (the owner's word), and when the party falls the whole fight starts over: full health, first stage, everybody back. Weak players in the tests learn instead (`tests/lib.mjs`).
- Difficulty as the owner wants it: the first version was far too easy, above all with two. On Adventurer a decent player should fall now and then alone, and be pressed hard as a pair.

- **Settings** stand in `js/ui/settings.js`, one line each in `PAGES` with a first value in `FIRST`; `live()` in `main.js` makes them true. Only write what the game really does. What was kept by an older version goes through `load`.
  They are true at once, without a new start: the desktop program refuses a page that loads itself again. The quality of the picture makes a new canvas and `Show` (`grow`), so nothing may hold on to the old `show` or `#c`.
  Buttons and keys are asked for through `set.pad` and `set.keys`, never by number; only Menu (9), Escape and the menus themselves are fixed.

## The heroes
Three so far (`CLASSES` in `js/sim/data.js`), each with a different answer to the same fight:
- **Rhea, Riftbreaker** (`rift`): close by. Blocks, parries, breaks a stance.
- **Idris, Wayfarer** (`way`): from far off, drawing and aiming. No block.
- **Lyra, Threadbinder** (`thread`): the middle distance, and groups. Needles (`c1`-`c3`) turn towards their target and leave a thread (`e.th`, at most `RULES.threads`); `pull` uses up every thread at once, hurting by their number and dragging;
  `knot` gathers a group, ties it and holds it; her block is a ward that ties whoever strikes it at the last moment, or sends a bolt back. A heavy blow of anybody else breaks threads for extra damage, which is what makes her good company.
  Strong against many, weakest alone against the boss. Measured with the simulated player, alone on Adventurer: she falls about as often as the other two. How her three rings stand says which spell it is before it happens (`P.rings` in `js/view/models.js`);
  gold is only for spells, and the rings' light shows how far the knot has recovered.
A new hero needs: an entry in `CLASSES`, its moves in `MOVES`, poses in `SWING` and `HOLD` (`js/view/rig.js`), a body in `models.js`, a place in `warm()`, something for the companion's mind in `bot.js`, hints in `events()` in `main.js`, three weapons and three steps in `kit.js`, a `tint` for the weapon in `models.js`, rules in `tests/rules.mjs` and parties in `tests/runs.mjs`.

## Gear and mastery
`js/sim/kit.js` holds every weapon, charm and step of mastery with its words, `js/ui/kits.js` what somebody owns (`realmforge.kits`), `kits()` and `giftM()` in `js/main.js` the page and the choice.
- **They change how one fights, never how strong one is**, and each takes something away. After a new one, measure: the same adventures with and without it, some fifty each (`play({ kits })` in `tests/lib.mjs`). The Forked Bow first cut the falls to a quarter.
- **Never by chance**: one of two is chosen. The chest in the grove has charms, the guardian leaves a weapon of that hero, and nothing comes twice. When all is found it is mastery instead.
- **Only what is won counts.** What was done well in a fight (`well()`) is counted when it is over; a setback empties it. Losing never gives anything.
- What a hero wears is one number (`pack`), so a save and the line to a friend need no more. It travels as a choice (`WEAR + number`), is asked for again until the world has it, and is only put on outside a fight (`wear`).
- Ask `moveOf(p, mv)`, `drawOf`, `cdOf` and `hpOf`, not the tables, wherever a player is meant. A gift that is not chosen yet waits in `Kits.owed`, also after the game was closed.
- The lists in `GEAR`, `CHARMS` and `MASTERY` are only ever added to at the end: their places are in people's saves. `pack` has room for three weapons a hero and seven charms; more needs another sum.

## Playing together
**On hold** (the owner, 27 December: no way to test it yet). It is built and works in the same house. Still to do: the owner sets up the room (`server/README.md`), its address goes into `js/net/where.json`, then two real machines try it.
`SHELL` stays 1 in `js/version.js`, so that older programs keep updating: without `desktop.near` and without an address the menu entry is simply not there. The newer program is SHELL 2.
- `js/sim/net.js` keeps the worlds in step: the host's is the truth, a guest runs the same one a little ahead and is corrected (`settle`, once a picture; `Show.mend` turns the jump into a slide).
  What the story says and who falls is only shown when the host has said so (`TOLD`): put a new event of that kind in there.
- `js/net/link.js` carries messages (straight, or through the room), `js/net/together.js` keeps the seats, `js/main.js` has the menus (`NET`). A guest may leave or come at any moment; a companion has the seat meanwhile.
  `w.players` keeps its order for as long as a world lives: seats are places in that list.
- With friends the world does not stop for a menu (`goes()`), and a guest never saves, never changes the difficulty and never ends a run.
- The room servers, `server/worker.js` (Cloudflare) and `desktop/near.js` (in the house), must speak the same: `tests/rooms.mjs` holds both to it. Everything that arrives from outside is checked before it is used.
- `js/net/where.json` names the room on the internet; the desktop program lets the game go there and nowhere else. Empty: only the same house.
- **Nobody is there twice** (the owner's word): every hero once in a party, companions included. The size of a party follows from the number of heroes, up to four. The rules in `js/sim` can do more, for the tests.
- Both sides need the same version of the game.

## Checks
`node tests/friends.mjs menus|pad|play|run` (two or three pages together) · `node tests/rooms.mjs` · `desk.mjs … friends` (two real programs) · `node tests/all.mjs` (15 s) · `node tests/page.mjs keys|pad|kits|run rift 2|run way 2` · `node tests/hitch.mjs` (80 s) · `xvfb-run -a node tests/desk.mjs <folder>/Realmforge` · pictures: `tests/look.mjs`

## Sending a version to installed games
1. Raise `VERSION` in `js/version.js`, say what is new in `NEWS`. Commit.
2. `RF_APP=<folder>/Realmforge bash tools/send.sh` (`bash desktop/build.sh <folder>` makes that program).

Installed games look when they open and every five minutes, fetch only what changed, check each file, and go back by themselves if the new one does not start.
Only the game is replaced, never the program. If a version needs a newer program, raise `SHELL` in `js/version.js` and `desktop/update.js`: everybody then downloads once more.
`desktop/main.js` and `update.js` came from ERODE, where they are tested harder; carry fixes both ways.

This repository can be read by anyone: installed games fetch from it without a key. No names, addresses, keys or passwords, and not the Bible itself.
