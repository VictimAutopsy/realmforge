# Realmforge: notes for working on it

A co-op fantasy action game after the owner's Game Bible (not in this repository). This is its core: fighting, companions, choices that come back. README says how it is built and why.
**Read `docs/where-we-are.md` first**: the state, what the owner has decided, what is open. Keep it up to date.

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

## Making characters (the owner's rule, 28 December)
**Every character, and every change to one, is made by a script that runs in Blender without a window** (`blender -b --python …`), and nobody exports what has not been looked at. No AI model generators. There is one way in, and it does this by itself:

    bash tools/characters/setup.sh          # once on a fresh computer: Blender 4.5 LTS and MPFB into .tools/, the CC0 human into assets_src/base/, three.js for the check. None of it is in the repository
    tools/characters/char make <name>       # runs tools/characters/people/<name>.py, then always draws front, three-quarter, side and the face
    tools/characters/char ok <name>         # only after LOOKING at assets_src/previews/<name>/sheet.png
    tools/characters/char export <name>     # public/models/<name>.glb with Draco, opened again with three.js. Refuses if the shape is not the one that was looked at

- **Look at the sheet with the Read tool every time**: the outline (would one know who it is in black?), the proportions, the skin and where it shines, what comes through the clothes, hands, collar, hair line. What is wrong is mended in the script and made again. Then look at `three.png` too: that is how a browser sees it. Never `ok` in the same command as `make`.
- `human.py` is the CC0 body with more than a thousand shapes (`shapes('nose')`), `mpfb_human.py` the same through MPFB, with its clothes, hair and small skeleton (`game_engine`, 53 bones; `mixamo`). `studio.py` is the room, always the same light. Start from `people/base_female.py`, `base_male.py` or `mpfb_man.py`. Nobody is ever without clothes, not in a preview either.
- **Somebody dressed** (Rhea, `people/rhea.py`, is the first; start the next one from her): `figure.py` is the body with its bones (`Figure`: `X` places, `J` bones, `weigh`, `add`, `skin`, `fit` for a piece out of a pack), `wear.py` what is worn. A piece is a flat drawing first (`Sheet`, in metres: heights, colour, roughness, outline),
  laid over the body on a `Chart` (`tube` round a limb, `hang` for what hangs, `dome` for a shoulder, `along` for a strap); `Atlas` puts all drawings into one picture, so the game draws her clothes at once. Hard plates hang on one bone, cloth follows the skin. `drape.py` lets Blender work out how cloth falls and keeps the answer in `assets_src/work/drape`; a narrow hanging piece crumples, draw its folds instead. `Atlas.dusk` paints the shade under plates and belts.
  **What somebody wears is one kit** (the owner's word: a uniform, nothing out of the lost and found): left matches right, few materials, the same edge and pattern on everything, cut close to the body. 
- **Hair** (the owner's wish: one system for everybody) is made as the large engines make it: **every strand is a curve of its own**. Bands on a cap looked like a wig, and strips with painted hair still looked off to the owner; don't go back to either.
  `Groom` in `hair.py` combs strands from the skin to where they are bound: `comb` (how many, how high they stand, `levels`: big locks out of smaller ones, `lo`/`hi`: how thick hair must grow there), `lock` for what comes loose, `put_` for anything else (her tail, long like Lara Croft's because the owner asked; it is pushed off her armour by a measured line of her back, `back` in `rhea.py`: measure again when her armour changes). `write` makes `<name>.hair` beside the glb: the strands, how much sky each spot sees, and a small volume of how dense the hair is. `look` is the same hair for Blender's pictures and is never exported.
  `js/view/strands.js` draws it (`new Strands(buffer, { sun, q }).wear(figure)`, then `before(height)` once a picture): ribbons that turn to the eye, light after Marschner, and shade by counting the hairs towards the sun through that volume, so it comes softly. `q` or `many(q)` draws fewer and wider strands, for far off and for weak computers.
  **Nothing at random per dot**: that looks like static, the owner saw it at once (large engines hide it by blending pictures over time, this game does not). Where strands are finer than a dot, whole ones are left out. The canvas needs several samples a dot (`antialias`).
  Judge it in `game.png`, or with `node tools/characters/see.mjs <out.png> face,front,side,back,far,sun,turn,body <a.glb> [b.glb]`, which draws it under the game's sun; `three.png` shows no hair. `SIZE=1000` for a closer look.
- `SHOTS='front face face_side chest pose pose_back'` draws only those and `ONLY='head hair'` or `ONLY='dress' WORN='boots belts'` (for Rhea) makes only that part: for trying things out, it does not count as looked at. A figure with `scene['pose']` is also drawn standing naturally: compare that one with the painting, and see there whether anything tears.
- What was free: `packs.sh` fetches MakeHuman's packs, only the CC0 ones (those marked CC-BY want credits). Rhea no longer wears anything out of them.
- Pictures are drawn with Cycles (`SAMPLES=48` for a finer one). `ENGINE=eevee SAMPLES=4` takes some 20 seconds, also without a graphics chip (its EGL errors mean nothing): good for trying things out, a little darker and rougher. The last look before `ok` is with Cycles. The Python package `bpy` cannot write Draco: it has to be the real Blender. One character takes a minute or two on four processors: one at a time, in the background.
- Cloth and hair may not be see-through, or a browser draws them in the wrong order (the first overalls lost their straps, and Blender showed nothing of it). `studio.solid` cuts them out instead, and the check after `export` refuses the rest; only eyes, brows and lashes may be.
- It needs `download.blender.org`, `extensions.blender.org` and `files.makehumancommunity.org` to be allowed for the environment.
- **The game does not read `public/models/` yet.** It still draws the people of `art/people/people.bin` (below) and the heroes of `js/view/models.js`. To change over: the loaders of three.js and the Draco decoder into `js/lib` (the desktop program reaches nothing outside), `public` into `parts` in `tools/manifest.mjs` and the copy in `tools/send.sh` and `desktop/build.sh`, and everything warmed in `Show.warm`.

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

## The whole story as text, and the Weaver
`js/tale` is the campaign from the festival to the last thread, played as words (title screen, `js/ui/tale.js`). It is the plan of the 3D chapters made playable, and the same Weaver is meant to lead them. The festival is being built in 3D, step by step (below).
- `cast.js` people, sides, truths, promises and the sixteen pieces with their steps; `act1`–`act3`, `turns` (other versions, chosen by deeds), `between` (calm, trouble, visits) the scenes; `book.js` explains how a scene is written and has what the powers do; `echo.js` small deeds that come back; `end.js` the endings.
- `arcs.js` is what becomes of people, asked for by the owner (“what makes a good story is the feelings the player builds about the character and world”). Each of the four has a story in five parts: who they are, what they want, a test, and what it made of them. The test is written down as `ofrhea` in/out, `ofidris` home/away, `oflyra` stop/build, `ofbram` lead/back, and the last evening, the battle, the last hour, the ending and the year after all ask for it. Whoever one plays has the same test in the second person (`own.*3`). The Weaver deals the parts out (`heart`: steps `walk` and `home`), always to whoever has had the least. There is also a meal in every land before it is hurt, somebody who minds what was done (`mind.*`, `rift`), pairs (`pair.*`), and `SIGN`: each of the five great ones seen going wrong while it can still be said.
- **As text it is a choose-your-own-adventure book**, asked for by the owner, who could not follow it: “I make a decision and the next prompt it feels like I'm somewhere else.” Whoever reads has to understand where they are, what is going on, what each choice means and what it did. So every scene needs a page in `js/tale/pages/` (`pages.js` explains and puts them together):
  how one got here from the last page, what there is to decide and why it matters, a few words under every choice, and what a choice leads to. `change.js` turns what a choice did into plain lines (a new fact in `f` that matters needs its line there), `sofar.js` writes the page before every chapter. After a choice the screen shows what came of it, then the chapter page if one begins, then the next scene (`stage` in `js/ui/tale.js`).
- What happens on the way to a place comes before arriving there, and visits at the refuge come between chapters. Moving a step breaks the sentences that lead from one page to the next.
- **One page hands over to the next.** Every result says how that scene ends and gets people out of it; every lead starts where the last page left the reader. A scene may not take for granted what was not chosen, met or learnt: ask `t.seen`, `t.f`, `t.know` (anything in a scene or a page can be a function), and give the other case its own words.
  `t.seen` and `t.met` already count the scene itself when its text is made, and `t.know` is changed by it before its question is shown. Reading scenes one at a time does not find these breaks: print whole campaigns and have them read from beginning to end, by somebody who does not know the story.
- `known.js` is the column beside the page: one line for everybody and every special word, found in the text by name, and what one is trying to do. Whoever is new in the story needs a line there, and nothing in it may give anything away.
- **Nobody speaks before the reader knows who they are.** The owner was 16 choices in and did not know anybody: the first scenes used to throw people at the page. Say who, where and why before anything happens to them; name a speaker instead of “somebody says”.
- `weaver.js` is the gamemaster in three minds: the Author (which scene, who becomes the enemy), the Director (when to leave people alone), the Architect (the powers move by themselves). `mind.js` is what it thinks with: it learns what these people value from every choice and from what they left lying,
  guesses what they will do, looks for the choice that would be hard for *them*, and plays ahead in its head with the real rules (`dream`). It is **built in**: no internet, no outside model, no key (the owner asked for an AI of the game's own). It chooses among written scenes and never invents a fact.
- Everything is plain data, `replay(seed, hero, picks)` gives the same campaign again. A change to scenes makes older picks mean something else, so one step back is only offered in the version a story was begun in; `TALE` goes up when an old state cannot go on at all.
- `tests/tale.mjs` plays hundreds of campaigns as eight kinds of people: no dead ends, every truth known, every promise closed, all endings, all enemies, nobody dead walks about, two who act differently share at most half of their scenes. Run it after every new scene, and read one through.

### The words of the story
The owner asked for writing that fits the setting and sounds as if a person wrote it. Every line was rewritten for that. Keep to it:
- Second person, present, contractions, and never "one does". No translated-sounding "somebody who", no neat sayings at the end of a paragraph. If it could be on a poster, cut it.
- People interrupt, dodge, talk past each other and joke at the wrong moment. Nobody explains the theme. Grief stands next to something small and silly (a goat, socks, soup).
- Everyone has a voice. Rhea: blunt, counts people. Idris: talks too much when he is scared, stops short about home. Lyra: exact, corrects herself, CAPITALS for a word she means. Bram: slow, warm, dry, uses names. Marrow: brisk. Varek: formal. Maerwyn: tired and clear.
  Elowen: quick, in earnest. Caelan: does not finish sentences. Fara: chatters. Nemea: perfect manners. Ilyth (they): gentle, courteous, frightening. Tern: nervous, too honest. Seren: fierce. Dorian: numbers. Jory: his stove. Rook: theatre, and "Denny!".
- Whoever is played is "you" on the page: a scene that names one of the four has to ask `t.hero` and `has(t, id)` first. A scene must also be true after everything that may have happened before it (who is dead, what is flooded), or ask for it in `when`.
- `chat.js`: what the companions say to each other, two exchanges for a scene with four different people, so that one is always there. The first that can happen is added to the scene. It may not end the scene or leave the place, because the choice still follows.
- About 130 words for a scene. A page that is still too full is set closer by itself (`tight`).
- The pieces of the Loom are kept in "the tin", a biscuit tin.

## The story in 3D
One story, one save: `w.run.tale` **is** the state of the text, and a choice made in 3D is a choice of `js/tale` (`make` in `js/sim/fest.js`). Nothing is decided twice. `js/ui/evening.js` keeps both (`tale` for the text, `fest` for where one stands) and hands over at the end of what is built; whoever has read on is not sent back.
- **Two places.** `CHARTS` in `js/sim/geo.js` says what is where: '' is Whisperwood, `haven` (`js/sim/haven.js`) the city. `chart(id)` changes over, for solids, ways and heights alike; `w.mod.map` says which one a world is in. +z is north, and **east is -x**.
  `MODES` in `js/sim/story.js` says who leads a world: `fest.js` has its own `begin`, `nearest`, `used`, `decide`, `tick`, `goal`. It goes by `w.run.stage`: before, busy, gate, walk, square, supper.
- `begin()` in `js/main.js` changes the picture (`grow(then, place)`) when a world is somewhere else than `show.place`. A page that starts a world is still `mode === 'title'` meanwhile: ask `busy` too.
- `js/view/city.js` builds everything out of boxes and tubes into large pieces (`Yard`; helpers such as `brazier` or `tower` move its frame, so call `Y.at` again after them). It has four lights and no more: **windows, lanterns and fires shine through one picture seen from above** (`CITY`, `U.lamp` in `kit.js`), read by every painted material.
- **What things are made of** (`js/view/surf.js`, `art/surf/`): 17 painted surfaces, each with its colour and how it lies, in two texture arrays, so the whole town stays one material. `K` names them; `MADE` in `city.js` says what a colour is usually made of, `kind` says otherwise. They are painted by `tools/art/surfaces.py <out> [names]` (numpy, scipy, Pillow), seamless, without any light in them; a colour given to a shape is what it looks like from afar, because the middle colour of the surface is taken out again.
  Each corner has `tc` (colour, number), `tu` (where on the surface, how much of a second one shows) and `ed` (how far each side of the shape is: there it is worn round and light). Wood, cloth and iron run along the longer side of each piece, stone and plaster as they lie in the world. `surfaces()` has to be done before a `City` is made (`grow` in `main.js`); `RFSMALL = 256` makes it quick in a test.
- **The picture** (`js/view/lens.js`, only in the town and not on low): shade where things meet, light that spills over, the grade. `see()` in `show.js` draws; `U.open` (how high the town stands around a place) keeps streets and wall feet dark, `haze` in `kit.js` hangs smoke over the square.
- **The people** (asked for by the owner: nothing flat, everything as in life). `js/view/crowd.js` says who stands where, what they do and what they wear (`CAST`: colours and what they may have on, from the Bible); `js/view/folk.js` draws them, more than a thousand; `js/view/moves.js` is how they move, worked out from joints once while loading and kept as a table (`DOES`: several ways for each thing, `GRIP`: how closed the hands are). Fourteen figures lie in `art/people/people.bin`, each in five finenesses, the finest only within 5 m. Hats, beards, aprons, cloaks and what is in the hand are options (`OPT`, a bit each); the face is a little different for everybody (`face_`).
  They are made by `tools/art/people/`: `cast.py` is one function a figure, `folk.py` how cloth is cut and hung (Blender's cloth, `pip install bpy`), `faces.py` the skins, `weave.py` the cloth close up, `pack.py` what goes into the game. `BASE=<ara3d-data's assets> PY=<python with bpy> bash lods.sh farmer`, then `pack.py join` with all fourteen names in the order of `people.bin`. `look.mjs` shows them in the game's own shader. What lies over something is drawn a little nearer (`bias_`), or what is under it shows through.
  They are not in the world, so they cannot be touched or talked to. Whoever has something to say is an `npc` in `fest.js`, with a body in `PEOPLE` (`js/view/models.js`), baked into one piece per bone.
- Words: a line of talk is short, at most 130 letters, and nobody tells what one can see. `HEARD` is what passers-by say to each other. Gestures: `GEST` in `js/view/rig.js`; `calm` puts weapons on the back and lets people stand up straight.
- **Depth** (the owner's word: "I don't want just flat looking textures. I want everything to have dimensions to it"): anything one can walk up to is built in its real shape. `geo3.js` (`Geo`) makes bevelled boxes, turned things (`lathe`), bent ones (`sweep`), sawn boards (`cut`), balls and leaves; `parts.js` has the parts of houses and the class `Kit`, `goods.js` everything that stands about.
  A part is a function `(g, q)`: `q` 1 near, 0 the same thing in few triangles. `kit.put(name, x, y, z, yaw, { s, rx, rz, a, b, u, v, max })` puts one down (`a`, `b`: its two colours, `max`: not drawn beyond), `City.set` does it in the measure of what is being built. `Kit.frame` shares near and far ones out again while one walks, a fifth of the kinds in each picture; the simple ones throw the shadows, within 34 m. It needs `world.dir`, which way one looks.
  House walls have real openings (`open`), roofs lie in rows (`tiles`, `spire`). Up close the surfaces themselves have height (`SURF.relief`, `art/surf/*.h.webp`, how deep in `index.json`); off in the low setting. `index.json` is a list whose order is the order of `K`. The tests `town.mjs` and `hang.mjs` know the kit.
- Ropes overhead are tied with `hook()` in `js/view/city.js`, which looks for the wall that is really there; string them after the walls are built (`strings()`). A lantern on a rope gets the rope's height as `up`, for its string. `node tests/hang.mjs` finds every piece of the town that touches nothing.
- Nobody here can listen, and the owner found two crowds that were worked out by the computer awful, though they passed every measurement. **The town's sounds are recordings** (`sound/`, played by `js/ui/town.js`, cut by `tools/sound/cut.py`, the band by `tools/sound/band.py`); never make a crowd by calculation again. Each sound has its place in the town and gets fainter and duller with distance; groups of people swell and fade by themselves, at random and never with an oscillator; a drum never carries further than its tune. A new sound needs a line in `sound/CREDITS.txt`; `node tests/sound.mjs` checks it. Names of free recordings can be wrong (a "laugh" was a sheep): look at what is in one before using it.
- `node tests/town.mjs [folder]` looks at the whole town with rays: does everybody stand on something, is anything in the way that the rules do not know, does one see the back of anything, does the crowd walk evenly. `node tests/town.mjs walk`: are those with a name drawn where they are. **Run both after any change to the town or to who is in it, and look all round from the ground as well, in every direction, not only at the good view.** A `row()` of houses looks to the left of the way it is given: version 18 had two of them the wrong way round. Whatever moves in the world has to be in `before()` of `show.js`, or it is drawn jumping.
- `node tests/fest.mjs` (the rules, all four, 20 s) · `node tests/page.mjs fest keys|pad|all` (the real page; `all` also looks for anything made while one plays).

## Deciding together
`js/sim/vote.js` (the owner's rule): only real people vote, companions never; alone one decides at once. Most votes win. A tie is rock, paper, scissors between whoever first spoke for each side, and the winner's answer is what happens.
Hands are hidden until all are in. Whoever says nothing for ten seconds, or leaves, throws whatever comes. `tests/rules.mjs` has every case, `tests/friends.mjs vote` two real pages, one of them with a controller.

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
`tools/story/` prints a whole campaign, shows everything about a scene, finds pages that are too tall, and tries old stories in the new version: see `docs/where-we-are.md`.
`node tests/friends.mjs menus|pad|vote|play|run` (two or three pages together) · `node tests/rooms.mjs` · `desk.mjs … friends` (two real programs) · `node tests/all.mjs` (two minutes) · `node tests/page.mjs keys|pad|fest keys|fest pad|fest all|tale|kits|run rift 2|run way 2` · `node tests/hitch.mjs` (80 s) · `xvfb-run -a node tests/desk.mjs <folder>/Realmforge` · pictures: `tests/look.mjs`

## Sending a version to installed games
1. Raise `VERSION` in `js/version.js`, say what is new in `NEWS`. Commit.
2. `RF_APP=<folder>/Realmforge bash tools/send.sh` (`bash desktop/build.sh <folder>` makes that program).

Installed games look when they open and every five minutes, fetch only what changed, check each file, and go back by themselves if the new one does not start.
Only the game is replaced, never the program. If a version needs a newer program, raise `SHELL` in `js/version.js` and `desktop/update.js`: everybody then downloads once more.
`desktop/main.js` and `update.js` came from ERODE, where they are tested harder; carry fixes both ways.

This repository can be read by anyone: installed games fetch from it without a key. No names, addresses, keys or passwords, and not the Bible itself.
