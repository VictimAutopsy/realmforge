# Realmforge: the core

One short road through Whisperwood that proves the core of the game before anything is built on it: moving, fighting, companions, choices that come back,
and a boss. On top of it the campaign is being built in 3D, one chapter at a time, beginning with the Festival of Threads before the castle of Havenreach; what is not in 3D yet goes on as text. Runs in a browser. Three.js is the only library, kept in `js/lib`; every model, texture and sound is made in code.
The sounds of the town are recordings: `sound/CREDITS.txt` says where each is from. Some were made with [ElevenLabs](https://elevenlabs.io) on a free account and are **not for commercial use**.

The people of the town are built on the free bodies of MakeHuman (CC0): see `art/people/CREDITS.txt`.

    node serve.mjs            # then open http://localhost:8080
    node tests/all.mjs        # the rules, whole adventures played by bots, the whole text story 2000 times, two machines over a bad line (two minutes)
    node tests/hang.mjs       # does anything in the town hang in the air
    node tests/sound.mjs      # the town's sounds: all there, named, no beat in the crowd
    node tests/town.mjs       # the town: nobody floats, nothing in the way, no backs of houses; also: walk
    node tests/page.mjs keys  # the real page by keys and mouse; also: pad, kits, fest keys, fest pad, fest all, run rift 2, run way 2 (needs Playwright)
    node tests/look.mjs shots title,arena,rift-l1-15-enforcer-side      # pictures of set moments
    node tests/hitch.mjs      # is anything made in the middle of play that would stop the picture
    node tests/film.mjs shots # pictures from the middle of real fights
    node tests/lands.mjs 12 .85 2     # which attacks land, and on whom
    node tests/fights.mjs .6 12 adventurer      # how long fights take and how often one falls

## On a Steam Deck

1. Get `Realmforge-SteamDeck.tar.xz` onto the Deck (made by `bash desktop/build.sh <folder>`), right-click it in Desktop Mode and extract it, for example to your home folder.
2. Steam: Add a Game, Add a Non-Steam Game, Browse, choose `Realmforge.sh` in that folder.
3. Back in Gaming Mode, in the game's controller settings, choose a Gamepad layout.

If the game finds no controller, or X opens a keyboard, Steam is sending the buttons as a mouse and keyboard, as it does in Desktop Mode: hold ☰ for about three seconds, or start
the game from Gaming Mode.

It keeps itself up to date from then on. Settings has "Frames a second" for telling how it runs. Saves are in `~/.config/Realmforge`.

## The whole story, as text
On the title screen: four acts to read and choose through, with five endings, led by the Weaver. Fights are only told. "Watch the Weaver" shows what it thinks of you while you play. `node tests/tale.mjs 240` plays it 240 times.

## How the enemies fight
Each kind has four or five attacks and seldom repeats itself: single blows, strings of two or three, rushes, feints, and blows it holds back for whoever dodges too soon (a glint shows when it lets go).
Whoever drinks in front of them is attacked, whoever only knows the light blow is answered from behind the shield. More enemies come for more people.

The guardian has three stages, marked on its bar. **The watch**: sweeps, stomps, and blows from above. **The floor**: waves to dodge through, and stone that breaks open. **The heart**: all of it, faster, with its core half bare.
Losing never makes anything easier: how hard it is, is what was chosen, and only the settings change it.
When the whole party falls the whole fight starts over: full health, first stage, and the ones already beaten are back.

## Gear and mastery
A chest in the grove and the guardian each offer two things, and you take one: a charm for any hero, or a weapon for the one you are. They change how a hero fights, and each takes something away. They are kept for good.
Fights you win teach your hero, more so when you fight well: at 40, 120 and 240 you choose between two ways to use a move, and may change your mind whenever you like. In a fight nothing changes until it is over.

## Playing with friends
One for each hero, and no hero twice: three for now, a fourth with the next hero (`MOST` in `js/net/together.js`). One opens a game, the others come in with six digits, or without any when they are in the same house. What the story asks is voted on, and a tie is settled with rock, paper, scissors. They may come and go in the middle of an adventure: a companion has the empty place meanwhile.
The machines talk to each other directly where they can. How they meet over the internet: `server/README.md`.

## Settings
Six pages: game, picture, sound, controller, keys and mouse, comfort. LB and RB (Q and E) turn the page, up and down choose, left and right change. The game stays in sight beside them, and every change shows at once.
Every button and key can be given another task. How hard it is can be changed on the road.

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
| A small language model may help the Weaver | A mind of the game's own (`js/tale/mind.js`): it learns what each party values, guesses, and thinks ahead with the real rules. It chooses among written scenes and invents nothing | It works without internet and can be tested: thousands of campaigns, none of them stuck, no promise forgotten |
| Two cameras, one set of rules | The same, and a foe you cannot see warns for longer before it strikes | First person sees less, and would otherwise be the harder way to play |

Kept from the bible and built: the combat verbs, input buffering, capped group attacks, fail-forward, two ways to learn what matters, host decides and guests
feel their own moves at once, one invisible director that the screen never mentions, companions who play by the same rules.

## Not here yet

Playing over the internet between two real machines (it is built, and waits for its room: `server/README.md`), voices, more than three heroes, and the other regions, which exist as text only.
