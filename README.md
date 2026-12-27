# Realmforge: the core

One short road through Whisperwood that proves the core of the game before anything is built on it: moving, fighting, companions, choices that come back,
and a boss. Runs in a browser. Three.js is the only library, kept in `js/lib`; every model, texture and sound is made in code.

    node serve.mjs            # then open http://localhost:8080
    node tests/all.mjs        # the rules, whole adventures played by bots, two machines over a bad line (15 s)
    node tests/page.mjs keys  # the real page by keys and mouse; also: pad, run rift 2, run way 2 (needs Playwright)
    node tests/look.mjs shots title,arena,rift-l1-15-enforcer-side      # pictures of set moments
    node tests/fights.mjs .6 12 adventurer      # how long fights take and how often one falls

## On a Steam Deck

1. Get `Realmforge-SteamDeck.tar.xz` onto the Deck (made by `bash desktop/build.sh <folder>`), right-click it in Desktop Mode and extract it, for example to your home folder.
2. Steam: Add a Game, Add a Non-Steam Game, Browse, choose `Realmforge.sh` in that folder.
3. Back in Gaming Mode, in the game's controller settings, choose a Gamepad layout.

If the game finds no controller, or X opens a keyboard, Steam is sending the buttons as a mouse and keyboard, as it does in Desktop Mode: hold ☰ for about three seconds, or start
the game from Gaming Mode.

It keeps itself up to date from then on. Settings has "Frames a second" for telling how it runs. Saves are in `~/.config/Realmforge`.

## How it is made

- `js/sim` is the game. It knows nothing of pictures, keys or cameras, runs 60 steps a second, and the same start with the same buttons always gives the same end.
  Everything in it is plain data, so saving, joining and correcting a guest are the same thing: a copy of the world.
- `js/view` draws it and never changes it. The swing on screen is driven by the same numbers that decide when it hits.
- `js/ui` holds input, sound and what is on screen. `js/main.js` ties them together.
- `js/sim/data.js` has every number of every move. Change how a fight feels there, then run the tests.

To carry this to Unreal later: `js/sim` and `data.js` are the specification. The tests say what must stay true.

## Where it departs from the Game Bible, and why

| The bible | Here | Why |
|---|---|---|
| Unreal 5 | Browser first | The question is whether the core is fun. This answers it from a link, and the rules carry over |
| Moves live in the engine's ability and animation systems | Moves are tables of steps; animation follows them | Both cameras, every machine and every test then agree on when a blow lands |
| A small language model may help the Weaver | No model: story pieces with conditions, a stress measure, a book of promises | It can be tested. 120 whole runs left no promise hanging. A model could be added for wording later |
| Two cameras, one set of rules | The same, and a foe you cannot see warns for longer before it strikes | First person sees less, and would otherwise be the harder way to play |

Kept from the bible and built: the combat verbs, input buffering, capped group attacks, fail-forward, two ways to learn what matters, host decides and guests
feel their own moves at once, one invisible director that the screen never mentions, companions who play by the same rules.

## Not here yet

Playing with other people over a real line (the rules for it are tested on a pretend one), voices, more than two heroes, gear and levels, the other regions,
and anybody's opinion: bots play it well, but no person has judged how it feels.
